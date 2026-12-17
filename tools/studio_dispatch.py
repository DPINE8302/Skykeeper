"""Reserve the next sheet for a released lane. Workers still verify before ACK."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import subprocess

from studio_queue import REPORT_FIELDS, TIME_FIELDS, ROOT, STATES, WORKERS, api, gate_state, publish_status, read_github

REPO = "DPINE8302/Skykeeper"
LIVE = "https://dpine8302.github.io/Skykeeper/#alise"


REFILL_PAUSE_MARKER = "<!-- alise-refill-paused -->"


def refill_is_paused():
    """Block only automated reservations; a bounded manual art order can continue."""
    desk = api(f"repos/{REPO}/issues/9")
    return REFILL_PAUSE_MARKER in (desk.get("body") or "")


def next_claims(queue, status, now):
    if status["held"] or status["overlap"] or any(e["state"] == "Resolve duplicate orders" for e in status["orders"].values()):
        return []
    records = status["orders"]
    if len([e for e in records.values() if e["state"] != STATES[3]]) >= queue["maxParallel"]:
        return []
    # Use the newest shared-volume check. A stale or low reading does not
    # certify room for a new model. Existing deliveries can still finish safely.
    try:
        storage = status["storage"]
        checked = datetime.fromisoformat(storage["storageCheck"].replace("Z", "+00:00"))
        if storage["freeGB"] < 15 or not timedelta(0) <= now - checked <= timedelta(minutes=45):
            return []
    except (KeyError, TypeError, ValueError):
        return []
    available = set()
    busy = set()
    for e in records.values():
        if e.get("owner") not in WORKERS:
            continue
        if e["state"] == STATES[3]:
            available.add(e["owner"])
        else:
            busy.add(e["owner"])
    eligible = sorted(available - busy)
    phase = "signature" if not status["mastersDone"] else None
    waiting = [o for o in queue["orders"] if o["key"] not in records and
               (o["kind"] == "signature" if phase else o["kind"] != "signature")]
    slots = queue["maxParallel"] - sum(e["state"] != STATES[3] for e in records.values())
    return list(zip(waiting, eligible))[:slots]


def issue_payload(order, worker):
    bits = [
        f"Sheet: {order['key']}", f"Worker: {worker}", "",
        LIVE.replace("#alise", "?sheet="+order["key"]+"#alise"), "",
        "Reservation only while the Building Queue is on HOLD. After workspace readback and explicit production release, open the sheet desk and #9. ACK only after checking the active session, shared capacity, ownership and private OneDrive access.",
        "",
        "- [ ] Worker acknowledged this sheet",
        *(f"- [ ] {item['id']} {item['name']}" for item in order["items"]),
        "- [ ] Sheet QA reviewed",
        "- [ ] Cloud receipt verified",
        "- [ ] Scratch cleared after readback",
        "",
        "Renders delivered: Pending",
        *(f"{name}: Unknown" for name in (*REPORT_FIELDS, *TIME_FIELDS)),
        "Cloud free GB: Pending",
        "Storage check UTC: Pending",
        "",
        f"{LIVE.split('#')[0]}#usage",
        "Art gate: https://github.com/DPINE8302/Skykeeper/blob/main/coordination/STUDIO-ART-GATE.md",
        "Use measured cumulative usage and timestamps for this order. For API estimates state the actual model, rate source and assumptions. Keep Unknown when metering is unavailable. Publish a safe summary of responses and errors; keep private payloads and model files in OneDrive. CORE owns Unity review.",
    ]
    return dict(title=f"{order['key']} · {worker} · {order['title']}", body="\n".join(bits)+"\n", labels=["studio-sheet"])


def create(payload):
    return json.loads(subprocess.check_output(
        ["gh","api",f"repos/{REPO}/issues","--method","POST","--input","-"],
        input=json.dumps(payload), text=True))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--apply", action="store_true")
    p.add_argument("--seed", action="store_true")
    args = p.parse_args()
    if refill_is_paused():
        print("No new sheets: architecture art review has paused automated refill.")
        raise SystemExit(0)
    queue = json.loads((ROOT/"docs/data/studio-sheet-register.json").read_text())
    issues, held, workspace = read_github()
    status = publish_status(queue["orders"], issues, held or not gate_state(workspace))
    if args.seed:
        if held or (status["orders"] and any(k not in {o["key"] for o in queue["orders"][:6]} for k in status["orders"])):
            raise SystemExit("Initial reservation blocked by hold or a queue already in progress")
        claims = [(o,o["preferred"]) for o in queue["orders"][:6] if o["key"] not in status["orders"]]
    else:
        claims = next_claims(queue, status, datetime.now(timezone.utc))
    if not claims:
        print("No new sheets are eligible.")
    for order, worker in claims:
        if args.apply:
            # Fresh lookup prevents a duplicate or a new reservation after an art hold.
            if refill_is_paused():
                break
            current, held_now, workspace_now = read_github()
            live = publish_status(queue["orders"], current, held_now)
            occupied = [e for e in live["orders"].values() if e["state"] != STATES[3]]
            if held_now or (not args.seed and not gate_state(workspace_now)) or order["key"] in live["orders"] or len(occupied) >= queue["maxParallel"] or any(e.get("owner")==worker for e in occupied):
                continue
            issue = create(issue_payload(order, worker))
            print(order["key"], worker, issue["html_url"])
        else:
            print(order["key"], worker)
