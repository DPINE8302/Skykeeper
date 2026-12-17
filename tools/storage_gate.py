"""Run on the actual cloud volume. Read-only. Exit 2 blocks new production writes."""
import argparse
import shutil, json

MIN_FREE = 15_000_000_000

def fits(total, free, peak):
    return 0 <= peak and MIN_FREE <= free - peak <= free <= total

def plan_peak(plan):
    def size(row, key):
        value = row[key]
        if type(value) is not int or value < 0:
            raise ValueError(key)
        return value
    peak = size(plan, 'reserved_bytes')
    seen = set()
    blocked = []
    for lane in plan['lanes']:
        maker = lane['maker'].strip().casefold()
        if not maker or maker in seen:
            raise ValueError('Missing or duplicate writer')
        seen.add(maker)
        if size(lane, 'pending_bytes'):
            retry = size(lane, 'readback_bytes')
            if not retry:
                raise ValueError('Missing pending readback budget')
            peak += retry
            blocked.append(maker)
            continue
        work = size(lane, 'work_bytes')
        readback = size(lane, 'readback_bytes')
        if not work or not readback:
            raise ValueError('Budget work and readback separately')
        peak += work + readback
    if not seen or len(blocked) == len(seen):
        raise ValueError('No eligible writers')
    return peak, blocked

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path')
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan', type=argparse.FileType('r'))
    mode.add_argument('--peak-mib', type=int, help='All concurrent additional writes rounded up')
    args=p.parse_args()
    total,_,free=shutil.disk_usage(args.path)
    if args.plan:
        try:
            peak,blocked=plan_peak(json.load(args.plan))
        except (KeyError,TypeError,AttributeError,ValueError) as e:
            p.error('HOLD dispatch. Invalid plan: '+str(e))
        if blocked:
            print('HOLD pending uploads. Excluded from pass:', ', '.join(blocked))
        print('Combined additional bytes including readback:',peak)
    else:
        peak=args.peak_mib*2**20
    ok=fits(total,free,peak)
    projected = free - peak
    print(f'Free {free} bytes ({free/1e9:.3f}/{total/1e9:.3f} GB), '
          f'projected {projected} bytes ({projected / 1e9:.3f} GB; {projected / total:.2%})')
    print('PASS for eligible writers only' if ok else 'HOLD new writes. Recover storage and remeasure.')
    raise SystemExit(0 if ok else 2)
