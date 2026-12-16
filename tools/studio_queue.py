"""Publish allowlisted status for the one-sheet-at-a-time production queue."""
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]
WORKERS = {"Finn", "Theo", "Aster", "Kai", "Fern", "Sol"}
OWNERS = {"OWNER", "MEMBER", "COLLABORATOR"}
STATES = ("Ready", "In progress", "Cloud verified", "Handed off")


def field(body, name):
    match = re.search(r"(?m)^" + re.escape(name) + r": ([^\r\n]+)$", body)
    return match[1].strip() if match else ""


def number(body, name, pattern):
    value = field(body, name)
    if not re.fullmatch(pattern, value):
        return None
    try:
        return Decimal(value)
    except InvalidOperation:
        return None


def receipt(body):
    calls = number(body, "API calls", r"[0-9]{1,9}")
    dollars = number(body, "Reported cost USD", r"[0-9]{1,7}(?:\.[0-9]{1,6})?")
    renders = number(body, "Renders delivered", r"[0-9]{1,6}")
    free = number(body, "Cloud free GB", r"[0-9]{1,6}(?:\.[0-9]{1,3})?")
    timestamp = field(body, "Storage check UTC")
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", timestamp):
        timestamp = None
    return dict(apiCalls=int(calls) if calls is not None else None,
                costUSD=str(dollars) if dollars is not None else None,
                renders=int(renders) if renders is not None else None,
                freeGB=float(free) if free is not None else None,
                storageCheck=timestamp)


def preview_paths(body):
    matched = re.findall(r"(?m)^Render preview: ((?:building-queue/evidence|renders)/[A-Za-z0-9_-]{1,96}\.(?:png|webp|jpg))\s*$", body)
    return [name for name in dict.fromkeys(matched) if (ROOT / "docs" / name).is_file()][:12]


def publish_status(orders, issues, held):
    valid = {o["key"]: o for o in orders}
    reports = {}
    for issue in issues:
        actor = issue.get("user") or {}
        scheduler_issue = actor.get("login") == "github-actions[bot]" and actor.get("type") == "Bot"
        if (issue.get("author_association") not in OWNERS and not scheduler_issue) or "pull_request" in issue:
            continue
        body = issue.get("body") or ""
        match = re.search(r"(?m)^Sheet: (ST-[0-9]{2})\s*$", body)
        if not match or match[1] not in valid:
            continue
        key = match[1]
        worker = re.search(r"(?m)^Worker: ([A-Za-z]+)\s*$", body)
        owner = worker[1] if worker and worker[1] in WORKERS else None
        checked = set(re.findall(r"(?mi)^- \[x\] +([^\r\n]+)", body))
        completed = [i["id"] for i in valid[key]["items"] if any(
            line.split(" ", 1)[0] == i["id"] for line in checked)]
        claimed = bool(owner and "Worker acknowledged this sheet" in checked)
        verified = bool(claimed and len(completed) == len(valid[key]["items"])
                        and "Sheet QA reviewed" in checked
                        and "Cloud receipt verified" in checked
                        and (receipt(body)["renders"] or 0) >= len(valid[key]["items"]))
        cleared = bool(verified and "Scratch cleared after readback" in checked)
        state = STATES[3] if cleared else STATES[2] if verified else STATES[1] if claimed else STATES[0]
        reports.setdefault(key, []).append(dict(issue=issue["number"], owner=owner,
                                                state=state, complete=completed, telemetry=receipt(body),
                                                previews=preview_paths(body) if verified else [],
                                                updated=issue.get("updated_at"), closed=issue.get("state") == "closed"))
    records = {}
    for key, entries in reports.items():
        if len(entries) != 1:
            records[key] = dict(state="Resolve duplicate orders", issues=sorted(e["issue"] for e in entries))
        else:
            records[key] = entries[0]
    active = [e for e in records.values() if e["state"] in STATES[1:3]]
    overlap = len({e["owner"] for e in active}) != len(active)
    masters_done = all(records.get(o["key"], {}).get("state") == STATES[3] for o in orders if o["kind"] == "signature")
    version = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    stock = [e["telemetry"] for e in records.values() if "telemetry" in e]
    free = max((t for t in stock if t["storageCheck"] and t["freeGB"] is not None),
               key=lambda t: t["storageCheck"], default=None)
    done = [e["telemetry"] for e in records.values() if e["state"] == STATES[3]]
    return dict(held=held, active=len(active), overlap=overlap, mastersDone=masters_done,
                orders=records, updated=version, storage=free,
                usage=dict(apiCalls=sum(t["apiCalls"] for t in done if t["apiCalls"] is not None),
                           costUSD=str(sum((Decimal(t["costUSD"]) for t in done if t["costUSD"] is not None), Decimal(0))),
                           renders=sum(t["renders"] or 0 for t in done),
                           costReported=sum(t["costUSD"] is not None for t in done),
                           callsReported=sum(t["apiCalls"] is not None for t in done), handedOff=len(done)))


def gate_state(workspace_attested=False):
    """Read the committed readiness ledger. Issue checkboxes cannot open its gates."""
    intake = json.loads((ROOT / "docs/data/building-queue-status.json").read_text())["production"]
    gates = intake["gates"]
    return bool(gates["directorSheet"] and gates["directorRelease"] and
                (gates["workspace"] or workspace_attested))


def hub_snapshot(issues):
    """Use the same GitHub snapshot as the rest of Alise."""
    source = json.loads((ROOT / "docs/data/studio-sheet-register.json").read_text())
    desk = next((i for i in issues if i.get("number") == 9), {})
    flags = {label["name"] for label in desk.get("labels", [])}
    held = "production-hold" in flags or not gate_state("studio-workspace-verified" in flags)
    reports = [i for i in issues if any(label["name"] == "studio-sheet" for label in i.get("labels", []))]
    return dict(publish_status(source["orders"], reports, held), register=source)


def read_github():
    repo = "repos/DPINE8302/Skykeeper"
    desk = api(repo + "/issues/9")
    labels = {label["name"] for label in desk["labels"]}
    pages = api(repo + "/issues?labels=studio-sheet&state=all&per_page=100", "--paginate", "--slurp")
    return [issue for page in pages for issue in page], "production-hold" in labels, "studio-workspace-verified" in labels


def api(path, *flags):
    out = subprocess.check_output(["gh", "api", path, *flags], text=True)
    return json.loads(out)


if __name__ == "__main__":
    queue = json.loads((ROOT / "docs/data/studio-sheet-register.json").read_text())
    issues, held, workspace = read_github()
    print(json.dumps(publish_status(queue["orders"], issues, held or not gate_state(workspace)), separators=(",", ":")))
