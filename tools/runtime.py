"""One public, cumulative usage model. Keep message bodies and provider receipts separate."""
import csv
import re
from pathlib import Path
from collections import Counter
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP

from studio_queue import field, utc, TIME_FIELDS

NOTE = 7773684458
STARTED = {'In progress', 'Cloud verified', 'Handed off'}


def checkpoint(events, now):
    """Only consume numeric fields from the trusted, fixed studio desk record."""
    for event in events:
        if event['id'] != NOTE:
            continue
        body = event['text']
        stamp = re.search(r'^\*\*(\d{4}-\d\d-\d\d \d\d:\d\d) ICT \(\d\d:\d\d UTC\)\*\*', body, re.M)
        base = re.search(r'\*\*(\d{1,5}\.\d\d) elapsed sheet-hours pre-reset\*\*', body)
        total = re.search(r'\*\*(\d{1,5}\.\d\d) hours combined\*\*', body)
        if not (stamp and total and base):
            continue
        try:
            end = int(datetime.fromisoformat(stamp[1] + ':00+07:00').timestamp())
        except ValueError:
            continue
        hours, original = Decimal(total[1]), Decimal(base[1])
        if end <= now + 600 and hours >= original:
            return end, int(hours * 3600), int(original * 3600)
    return None


def revisions(frozen, end, balance):
    """Attribute verified portions of the continuation without increasing its total."""
    by_sheet = {w['order']: w for w in frozen}
    latest = {key: w['end'] for key, w in by_sheet.items()}
    path = Path(__file__).resolve().parents[1] / 'coordination/runtime-windows.csv'
    with path.open(newline='') as source:
        for record in csv.DictReader(source):
            key = record['sheet']
            # Preserve endpoints at the ledger's whole-second resolution.
            a, b = [round(datetime.fromisoformat(record[k].replace('Z', '+00:00')).timestamp())
                    for k in ('startUTC', 'endUTC')]
            if key not in by_sheet or by_sheet[key]['issue'] != int(record['issue']):
                continue
            if not latest[key] <= a < b <= end:
                continue
            if b - a > balance:
                break
            latest[key] = b
            balance -= b-a
            yield dict(by_sheet[key], start=a, end=b, seconds=b-a, revision=True)


def combined(progress, rows):
    studio = progress.get('studio', {'orders': {}, 'register': {'orders': []}})
    official = {s['key'] for s in studio['register']['orders']}
    started = [(key, r) for key, r in studio['orders'].items()
               if key in official and r.get('state') in STARTED and r.get('issue') in rows]
    counts = Counter(r['issue'] for _, r in started)
    windows = []
    boundary = progress['asOf'] + 1
    for key, report in sorted(started):
        issue = report['issue']
        seconds = report.get('telemetry', {}).get('elapsedSeconds')
        times = [utc(field(rows[issue]['body'], name)) for name in TIME_FIELDS]
        if times[0]:
            boundary = min(boundary, int(times[0].timestamp()))
        if counts[issue] != 1 or seconds is None or not all(times):
            continue
        start, end = [int(t.timestamp()) for t in times]
        if 0 <= seconds <= end - start:
            windows.append(dict(order=key, issue=issue, agent=report.get('owner'),
                                start=start, end=end, seconds=seconds))

    # Legacy SK agent spans end before studio work. Later status edits on old
    # threads must never extend those estimates into the studio period.
    earlier = []
    for lane in progress['lanes'] + progress.get('retired', []):
        signals = [t for t in lane['signals'] if 0 < t < boundary]
        if signals:
            start, end = min(signals), max(signals)
            earlier.append(dict(agent=lane['agent'], start=start, end=end, seconds=end-start))

    # The checkpoint is cumulative for the frozen pre-reset sheets. Add only
    # its residual. Never re-add prior checkpoints or allocate it to a maker.
    note = checkpoint(rows.get(9, {}).get('events', []), progress['asOf'])
    entries = earlier + windows
    if note:
        end, total, base = note
        frozen = [w for w in windows if w['end'] <= end]
        known = sum(w['seconds'] for w in frozen)
        # A base published to hundredths of an hour can round up by 18 seconds.
        if known >= base - 18 and total > known:
            additions = list(revisions(frozen, end, total-known))
            entries.extend(additions)
            remaining = total-known-sum(w['seconds'] for w in additions)
            entries.append(dict(start=max((w['end'] for w in frozen), default=end),
                                end=end, seconds=remaining, checkpoint=NOTE))
    # Each independent view uses one set of entries. Never add a
    # hypothetical six-slot projection to the historical work records.
    result = estimate(entries)
    slots = studio['register'].get('maxParallel')
    if slots == 6 and len(progress['lanes']) == slots and earlier:
        first = min(row['start'] for row in earlier)
        through = progress['asOf']
        result['projection'] = estimate([
            dict(agent=lane['agent'], start=first, end=through, seconds=through-first)
            for lane in progress['lanes']
        ])
    return result


def estimate(entries):
    seconds = sum(w['seconds'] for w in entries)
    hours = Decimal(seconds) / 3600
    model = dict(input=120000, output=30000, read=500, write=2500,
                 inputUSD=8, outputUSD=40)
    for suffix, read, write in [('usd', 'inputUSD', 'outputUSD'), ('thb', 'read', 'write')]:
        rate = (model['input'] * model[read] + model['output'] * model[write])
        model[suffix] = float((hours * rate / 1000000).quantize(Decimal('.01'), rounding=ROUND_HALF_UP))
    return dict(model, hours=float(hours), seconds=seconds, entries=entries,
                tokens=round(hours * (model['input'] + model['output'])))
