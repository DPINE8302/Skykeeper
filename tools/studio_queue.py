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


COUNT_PATTERN = r"[0-9]{1,12}"
USD_PATTERN = r"[0-9]{1,7}(?:\.[0-9]{1,6})?"
REPORT_FIELDS = {
    "API calls": "apiCalls",
    "API responses": "apiResponses",
    "API errors": "apiErrors",
    "Input tokens": "inputTokens",
    "Output tokens": "outputTokens",
    "Agent working seconds": "agentSeconds",
    "Estimated API cost USD": "estimatedUSD",
    "Reported cost USD": "costUSD",
}
TIME_FIELDS = ("Work started UTC", "Reported through UTC")
FIRST_PASS_ART = {
    "ST-01": "Revision requested", "ST-02": "Revision requested",
    "ST-03": "Revision requested", "ST-04": "Revisit later",
    "ST-05": "Revision requested", "ST-06": "Revisit later",
}
ART_STATES = {"Revision requested", "Revisit later", "Accepted"}


def utc(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", value):
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None


def receipt(body):
    values = {}
    for label, key in REPORT_FIELDS.items():
        value = number(body, label, USD_PATTERN if key.endswith("USD") else COUNT_PATTERN)
        values[key] = None if value is None else str(value) if key.endswith("USD") else int(value)
    if values["estimatedUSD"] is None and re.fullmatch(r"https://[^\s]+", field(body, "API rate source")):
        cached = number(body, "Cached input tokens", COUNT_PATTERN)
        in_rate = number(body, "Input USD per million", USD_PATTERN)
        cached_rate = number(body, "Cached input USD per million", USD_PATTERN)
        out_rate = number(body, "Output USD per million", USD_PATTERN)
        inputs, outputs = values["inputTokens"], values["outputTokens"]
        if (inputs is not None and outputs is not None and cached is not None and cached <= inputs
                and in_rate is not None and out_rate is not None and (not cached or cached_rate is not None)):
            cost = ((Decimal(inputs)-cached)*in_rate + cached*(cached_rate or Decimal(0)) +
                    Decimal(outputs)*out_rate) / Decimal(1_000_000)
            values["estimatedUSD"] = str(cost)
    started, through = (utc(field(body, label)) for label in TIME_FIELDS)
    if started and through and started <= through:
        gross = int((through - started).total_seconds())
        pause_text = field(body, "Paused production seconds")
        paused = number(body, "Paused production seconds", COUNT_PATTERN) if pause_text else 0
        # An explicit, malformed or impossible hold makes elapsed unknown; never silently count it.
        values["elapsedSeconds"] = gross - int(paused) if paused is not None and paused <= gross else None
    else:
        values["elapsedSeconds"] = None
    renders = number(body, "Renders delivered", r"[0-9]{1,6}")
    free = number(body, "Cloud free GB", r"[0-9]{1,6}(?:\.[0-9]{1,3})?")
    timestamp = utc(field(body, "Storage check UTC"))
    return dict(values, renders=int(renders) if renders is not None else None,
                freeGB=float(free) if free is not None else None,
                storageCheck=timestamp.strftime("%Y-%m-%dT%H:%M:%SZ") if timestamp else None)


def usage_totals(reports):
    receipts = [order["telemetry"] for order in reports if "telemetry" in order]
    completed = [order["telemetry"] for order in reports if order["state"] == STATES[3]]
    totals = dict(renders=sum(t["renders"] or 0 for t in completed), handedOff=len(completed),
                  ordersReported=len(receipts), coverage={})
    for key in REPORT_FIELDS.values():
        known = [t[key] for t in receipts if t[key] is not None]
        totals["coverage"][key] = len(known)
        totals[key] = str(sum(map(Decimal, known), Decimal(0))) if key.endswith("USD") else sum(known)
    # Earliest dashboards consumed these coverage names.
    totals["callsReported"] = totals["coverage"]["apiCalls"]
    totals["costReported"] = totals["coverage"]["costUSD"]
    return totals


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
        facts = receipt(body)
        verified = bool(claimed and len(completed) == len(valid[key]["items"])
                        and "Sheet QA reviewed" in checked
                        and "Cloud receipt verified" in checked
                        and (facts["renders"] or 0) >= len(valid[key]["items"]))
        cleared = bool(verified and "Scratch cleared after readback" in checked)
        state = STATES[3] if cleared else STATES[2] if verified else STATES[1] if claimed else STATES[0]
        art = field(body, "Art review")
        art = art if art in ART_STATES else FIRST_PASS_ART.get(key)
        reports.setdefault(key, []).append(dict(issue=issue["number"], owner=owner,
                                                state=state, art=art, complete=completed, telemetry=facts,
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
    return dict(held=held, active=len(active), overlap=overlap, mastersDone=masters_done,
                orders=records, updated=version, storage=free, usage=usage_totals(records.values()))


def gate_state(workspace_attested=False):
    """Read the committed readiness ledger. Issue checkboxes cannot open its gates."""
    intake = json.loads((ROOT / "docs/data/building-queue-status.json").read_text())["production"]
    gates = intake["gates"]
    return bool(gates["directorSheet"] and gates["directorRelease"] and
                (gates["workspace"] or workspace_attested))


def art_rework(orders):
    """Build a separate Director art overlay without altering historical handoffs."""
    path = ROOT / "docs/data/building-art-rework.json"
    state = json.loads(path.read_text())
    valid = {o["key"]: {item["id"] for item in o["items"]} for o in orders if o["kind"] != "signature"}
    good = {"Revision required", "In revision", "Pending independent review", "Art approved"}
    rows = state["rows"]
    seen = set()
    for row in rows:
        key, ident = row["sheet"], row["id"]
        if (key not in valid or ident not in valid[key] or ident in seen
                or ident in state.get("reuseExcluded", {})
                or row["status"] not in good or not isinstance(row["originalIssue"], int)
                or row["originalIssue"] <= 0):
            raise ValueError("Invalid or double-counted art rework entry: " + ident)
        if row["status"] == "Art approved" and (
                not utc(row.get("approvedUTC") or "") or row.get("approvedBy") not in {"Director", "Alise independent review"}
                or not re.fullmatch(r"[a-f0-9]{64}", row.get("nativeSHA256") or "")
                or not isinstance(row.get("proofIssue"), int) or row["proofIssue"] <= 0):
            raise ValueError("Art approval needs exact model and independent proof: " + ident)
        seen.add(ident)
    return dict(recordedUTC=state["recordedUTC"], rows=rows, total=len(rows),
                pending=sum(row["status"] != "Art approved" for row in rows))


def hub_snapshot(issues):
    """Use the same GitHub snapshot as the rest of Alise."""
    source = json.loads((ROOT / "docs/data/studio-sheet-register.json").read_text())
    desk = next((i for i in issues if i.get("number") == 9), {})
    flags = {label["name"] for label in desk.get("labels", [])}
    held = "production-hold" in flags or not gate_state("studio-workspace-verified" in flags)
    reports = [i for i in issues if any(label["name"] == "studio-sheet" for label in i.get("labels", []))]
    return dict(publish_status(source["orders"], reports, held), register=source,
                artRework=art_rework(source["orders"]))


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
