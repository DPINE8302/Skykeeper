#!/usr/bin/env python3
"""Offline Skykeeper image queue checks. No network, production writes, or scheduler."""
from __future__ import annotations

import argparse
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import os
import re
import sys
import unicodedata

SCHEMA = 1
PROJECT = "Skykeeper"
SLOTS = tuple(f"SLOT-{n:02d}" for n in range(1, 7))
WORKERS = frozenset((*SLOTS, "MASTER"))
REVIEWERS = frozenset(("QA", "CORE", "DIRECTOR", "MASTER"))
AUTHORIZERS = frozenset(("CORE", "DIRECTOR"))
PUBLIC_CODES = frozenset(("ART_REJECTED", "LEASE_EXPIRED", "QUEUE_CONFLICT", "STORAGE_LOW",
                         "SOURCE_UNAVAILABLE", "PRIVATE_STORAGE_UNAVAILABLE", "WORKSPACE_UNAVAILABLE",
                         "QA_FAILED", "HASH_MISMATCH", "INTERIORS_INCOMPLETE", "SOURCE_MISSING",
                         "UNRESPONSIVE", "TRANSFER_FAILED", "GEOMETRY_INVALID", "OTHER_BLOCKER"))
KINDS = frozenset(("BUILDINGS", "MASTER_LANDMARK"))
BLEVEL = frozenset(("BUILDING", "SMALL_LANDMARK", "MASTER_LANDMARK"))
IMAGE_STATES = frozenset(("QUEUED", "IN_PROGRESS", "READY_FOR_QA", "VERIFIED", "FAILED", "REJECTED"))
ACTIVE = frozenset(("IN_PROGRESS", "READY_FOR_QA"))
QA_STATES = frozenset(("NOT_STARTED", "PENDING", "READY_FOR_QA", "PASS", "HOLD", "FAILED", "REJECTED"))
ISSUE_CODE = re.compile(r"[A-Z][A-Z0-9_]{1,39}\Z")
STABLE_ID = re.compile(r"[A-Z0-9][A-Z0-9_-]{1,47}\Z")
EVENT_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{7,95}\Z")
HEX = re.compile(r"[a-f0-9]{64}\Z")
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z\Z")
ALLOWED_LINK = re.compile(r"(?:building-queue/evidence|renders)/[a-zA-Z0-9_-]{1,104}\.(?:html|json|png|webp|jpg|jpeg)\Z")
MAX_BYTES = 8 * 1024 * 1024
MAX_REVISION = 2**63 - 1
EVENT_FIELDS = {
    "CLAIM": ("leaseId", "expiresAt"),
    "RENEW": ("leaseId", "expiresAt"),
    "CHECKPOINT": ("leaseId", "buildingId", "candidateRevision", "expectedPreviousSha256", "sha256", "readbackSha256",
                   "bytes", "opened", "roomIds", "renderSha256"),
    "SUBMIT": ("leaseId", "expectedImageDigest"),
    "REVIEW_BUILDING": ("buildingId", "candidateRevision", "expectedDigest", "art", "enterable", "roomIds"),
    "COMPLETE_IMAGE": ("expectedImageDigest",),
    "FAIL": ("leaseId", "reasonCode"),
    "REJECT": ("reasonCode", "expectedImageDigest"),
    "EXPIRE": ("leaseId",),
    "RETRY": (),
}


class QueueError(ValueError):
    """Spec errors use fixed field descriptions, never values or paths."""


def fail(message: str) -> None:
    raise QueueError(message)


def require(expr: bool, message: str) -> None:
    if not expr:
        fail(message)


def obj(value, keys, *, optional=(), label="record"):
    require(type(value) is dict, f"{label} must be an object")
    required = set(keys)
    require(set(value) >= required, f"{label} missing required fields")
    require(set(value) <= required | set(optional), f"{label} has unexpected fields")
    return value


def seq(value, label, limit=20000):
    require(type(value) is list and len(value) <= limit, f"{label} must be a bounded array")
    return value


def uint(value, label, hi=MAX_REVISION, nullable=False):
    if nullable and value is None:
        return None
    require(type(value) is int and 0 <= value <= hi, f"{label} must be a nonnegative integer")
    return value


def boolean(value, label):
    require(type(value) is bool, f"{label} must be a boolean")
    return value


def one_of(value, values, label):
    require(type(value) is str and value in values, f"{label} is not recognized")
    return value


def match(value, expression, label):
    require(type(value) is str and expression.fullmatch(value) is not None, f"{label} has invalid format")
    return value


def stable(value, label):
    match(value, STABLE_ID, label)
    require(value not in WORKERS, f"{label} must identify an approved asset, not a staffing slot")
    return value


def digest(value, label="SHA-256"):
    return match(value, HEX, label)


def timestamp(value, label, nullable=False):
    if nullable and value is None:
        return None
    match(value, TIME, label)
    try:
        return datetime.fromisoformat(value.removesuffix("Z") + "+00:00")
    except ValueError:
        fail(f"{label} is not a valid UTC date and time")


def display_text(value, label, size=140):
    require(type(value) is str and 1 <= len(value) <= size and value == value.strip(), f"{label} must be a bounded display label")
    require(not any(ch in value for ch in ("/", "\\", "@", "%", "#", "?", "=", "<", ">", ":", "\x00")),
            f"{label} must not be or embed a path, URL, handle, or secret")
    require(not any(unicodedata.category(ch).startswith("C") for ch in value), f"{label} contains a control character")
    return value


def code(value, label):
    return match(value, ISSUE_CODE, label)


def canonical_hash(value):
    value_bytes = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
    return hashlib.sha256(value_bytes).hexdigest()


def pairs_strict(items):
    result = {}
    for key, value in items:
        require(key not in result, "duplicate JSON field")
        result[key] = value
    return result


def load_json(path):
    try:
        with Path(path).open("rb") as file:
            data = file.read(MAX_BYTES + 1)
        require(len(data) <= MAX_BYTES, "JSON input too large")
        return json.loads(data.decode("utf-8"), object_pairs_hook=pairs_strict,
                          parse_constant=lambda _: fail("non-finite JSON numbers are not accepted"))
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError):
        fail("could not read bounded UTF-8 JSON input")


def identifiers(items, label, *, sha=False):
    checked = seq(items, label, 10000)
    values = [digest(x, label) if sha else stable(x, label) for x in checked]
    require(len(values) == len(set(values)), f"{label} contains duplicates")
    return values


def approved_gates(record):
    g = obj(record, ("directorSheet", "workspace", "directorRelease"), label="production gates")
    return (boolean(g["directorSheet"], "director sheet gate") & boolean(g["workspace"], "workspace gate")
            & boolean(g["directorRelease"], "explicit Director release gate"))


def verify_public_link(link):
    return match(link, ALLOWED_LINK, "public verification link")


def validate_status(data):
    """Validates the sole static Pages input, and returns it unmodified."""
    root = obj(data, ("schemaVersion", "project", "updatedAt", "production", "counts", "slots", "queue", "qa", "storage", "failures"),
               label="public status")
    require(type(root["schemaVersion"]) is int and root["schemaVersion"] == SCHEMA and root["project"] == PROJECT,
            "not a supported Skykeeper status")
    timestamp(root["updatedAt"], "public timestamp", True)
    prod = obj(root["production"], ("state", "note", "gates"), label="public production")
    state = one_of(prod["state"], ("HOLD", "READY", "ACTIVE"), "public production state")
    display_text(prod["note"], "public production note", 160)
    all_gates = approved_gates(prod["gates"])
    require(state == "HOLD" or all_gates, "public production needs all three ready gates")
    counters = obj(root["counts"], ("assetSheet", "verified", "separateMasterLandmarks"), label="public counts")
    specs = obj(counters["assetSheet"], ("images", "buildings", "rooms"), label="asset sheet counts")
    actual = obj(counters["verified"], ("images", "buildings", "rooms", "renders"), label="verified counts")
    landmarks = obj(counters["separateMasterLandmarks"], ("intended", "verified"), label="separate master counts")
    require(type(landmarks["intended"]) is int and landmarks["intended"] == 7, "master lane must declare seven intended landmarks")
    for key, value in specs.items():
        uint(value, "asset sheet count", nullable=True)
        if value is not None:
            require(uint(actual[key], "verified count") <= value, "verified count exceeds declared sheet")
    for value in actual.values():
        uint(value, "verified count")
    if prod["gates"]["directorSheet"]:
        require(all(value is not None for value in specs.values()), "declared counts need the approved Director sheet")
    else:
        require(all(value is None for value in specs.values()) and root["queue"] == [],
                "unapproved sheet cannot publish named queue rows or counts")
    master_count = uint(landmarks["verified"], "verified master count", 7)

    ids, building_ids = set(), set()
    rows = {}
    derived_img = derived_bld = derived_master = 0
    for image in seq(root["queue"], "public queue"):
        image = obj(image, ("id", "kind", "title", "state", "qaState", "buildings"),
                    optional=("verificationLink",), label="public image")
        i = stable(image["id"], "public image ID")
        require(i not in ids and i not in building_ids, "duplicate public image ID")
        ids.add(i); rows[i] = image
        typ = one_of(image["kind"], KINDS, "public image kind")
        display_text(image["title"], "public image title")
        s = one_of(image["state"], IMAGE_STATES, "public image state")
        q = one_of(image["qaState"], QA_STATES, "public image QA state")
        if "verificationLink" in image:
            verify_public_link(image["verificationLink"])
            require(s == "VERIFIED", "unverified image may not advertise verification")
        builds = seq(image["buildings"], "public image buildings")
        require(len(builds) > 0, "public image must list its approved buildings")
        if typ == "MASTER_LANDMARK":
            require(len(builds) == 1, "master landmark belongs to its own image")
        row_complete = True
        for building in builds:
            b = obj(building, ("id", "name", "state"), label="public building")
            bid = stable(b["id"], "public building ID")
            require(bid not in building_ids and bid not in ids, "duplicate public building ID")
            building_ids.add(bid)
            display_text(b["name"], "public building name")
            bstate = one_of(b["state"], ("QUEUED", "IN_PROGRESS", "READY_FOR_QA", "VERIFIED", "FAILED", "REJECTED"),
                            "public building state")
            row_complete = row_complete and bstate == "VERIFIED"
            if bstate == "VERIFIED" and typ == "BUILDINGS":
                derived_bld += 1
        if s == "VERIFIED":
            require(q == "PASS" and row_complete, "verified public image must have passed all buildings and QA")
            if typ == "BUILDINGS":
                derived_img += 1
            else:
                derived_master += 1
        else:
            require(q != "PASS" and all(b["state"] != "VERIFIED" for b in builds),
                    "unverified image cannot expose verified children")
        if state == "HOLD" or not all_gates:
            require(s not in ACTIVE, "cannot advertise active image work behind a hold or closed gate")
    require((actual["images"], actual["buildings"], master_count) == (derived_img, derived_bld, derived_master),
            "verified public totals do not match the image ledger")
    require(actual["buildings"] > 0 or actual["rooms"] == 0, "no verified rooms without verified ordinary buildings")
    require(derived_img + derived_master > 0 or actual["renders"] == 0, "no verified renders without a verified image")

    known_slots, assigned = set(), set()
    for slot in seq(root["slots"], "public slots", 6):
        slot = obj(slot, ("id", "state", "imageId", "stage"), label="public slot")
        sid = one_of(slot["id"], SLOTS, "production slot")
        require(sid not in known_slots, "duplicate production slot")
        known_slots.add(sid)
        st = one_of(slot["state"], ("NOT_STARTED", "IDLE", "HOLD", "IN_PROGRESS", "READY_FOR_QA"), "public slot state")
        stage = one_of(slot["stage"], ("UNASSIGNED", "CLAIMED", "BUILD", "QA", "BLOCKED"), "public slot stage")
        if slot["imageId"] is None:
            require(st not in ACTIVE and stage in ("UNASSIGNED", "BLOCKED"), "unassigned worker cannot claim progress")
        else:
            i = stable(slot["imageId"], "assigned image ID")
            require(i in rows and i not in assigned and rows[i]["kind"] == "BUILDINGS",
                    "slot must own a distinct listed ordinary image")
            require(all_gates and st in ACTIVE and rows[i]["state"] == st,
                    "slot state must match its assigned image")
            require((st == "READY_FOR_QA" and stage == "QA") or (st == "IN_PROGRESS" and stage in ("CLAIMED", "BUILD")),
                    "worker phase does not match slot state")
            assigned.add(i)
    require(known_slots == set(SLOTS), "exactly six ordinary slots must be declared")
    require(assigned == {i for i, im in rows.items() if im["kind"] == "BUILDINGS" and im["state"] in ACTIVE},
            "active ordinary images must be owned by the six visible workers")

    qa = obj(root["qa"], ("state", "flags"), label="public QA")
    one_of(qa["state"], QA_STATES, "public QA state")
    for flag in seq(qa["flags"], "public QA flags", 200):
        one_of(flag, PUBLIC_CODES, "public QA flag")
    storage = obj(root["storage"], ("state", "freeBytes", "targetFreeBytes"), label="public storage")
    ss = one_of(storage["state"], ("NOT_CHECKED", "OK", "LOW", "HOLD"), "public storage state")
    free = uint(storage["freeBytes"], "free storage bytes", nullable=True)
    uint(storage["targetFreeBytes"], "target storage bytes", nullable=True)
    require((ss == "NOT_CHECKED") == (free is None), "storage checks need actual measured bytes")
    for failure in seq(root["failures"], "public failures", 500):
        obj(failure, ("imageId", "code"), label="public failure")
        require(stable(failure["imageId"], "failed image ID") in rows, "failure must reference a known image")
        one_of(failure["code"], PUBLIC_CODES, "public failure code")
    return root


def image_digest(image):
    """Bind completion to exactly one approved image and each current candidate."""
    parts = []
    for building in image["buildings"]:
        cp = building["checkpoint"]
        require(cp is not None, "image verification requires every building checkpoint")
        parts.append({
            "buildingId": building["id"], "candidateRevision": cp["candidateRevision"],
            "sha256": cp["sha256"], "plannedRoomIds": sorted(building["roomIds"]),
        })
    return canonical_hash({"imageId": image["id"], "buildings": sorted(parts, key=lambda b: b["buildingId"])})


def checked_checkpoint(cp, rooms):
    cp = obj(cp, ("candidateRevision", "sha256", "readbackSha256", "bytes", "opened", "roomIds", "renderSha256"), label="checkpoint")
    require(uint(cp["candidateRevision"], "candidate revision") >= 1, "candidate revision must be positive")
    digest(cp["sha256"]); digest(cp["readbackSha256"])
    require(cp["sha256"] == cp["readbackSha256"], "source and readback digests differ")
    require(uint(cp["bytes"], "artifact size") > 0, "artifact byte count must be positive")
    require(boolean(cp["opened"], "artifact reopened flag"), "artifact must have been reopened")
    require(set(identifiers(cp["roomIds"], "checkpoint room IDs")) <= rooms, "checkpoint claims a room outside the approved sheet")
    identifiers(cp["renderSha256"], "render SHA-256", sha=True)
    return cp


def checked_review(ev, b, owner):
    ev = obj(ev, ("candidateRevision", "sha256", "art", "enterable", "roomIds", "reviewer", "at"), label="independent review")
    one_of(ev["reviewer"], REVIEWERS, "independent reviewer")
    require(ev["reviewer"] != owner, "owner must not independently sign their own work")
    timestamp(ev["at"], "review UTC time")
    uint(ev["candidateRevision"], "review candidate revision")
    digest(ev["sha256"])
    boolean(ev["art"], "art gate")
    boolean(ev["enterable"], "enterability gate")
    cp = b["checkpoint"]
    require(cp is not None and (ev["candidateRevision"], ev["sha256"]) == (cp["candidateRevision"], cp["sha256"]),
            "review does not bind to current hash and revision")
    require(set(identifiers(ev["roomIds"], "reviewed room IDs")) <= set(b["roomIds"]),
            "review names rooms outside approved building")
    return ev


def complete_building(b, owner):
    cp, ev = b["checkpoint"], b["review"]
    if cp is None or ev is None:
        return False
    rooms = set(b["roomIds"])
    checked_checkpoint(cp, rooms)
    checked_review(ev, b, owner)
    return (cp["candidateRevision"] >= b["minCandidateRevision"] and ev["art"] and ev["enterable"]
            and set(cp["roomIds"]) == rooms and set(ev["roomIds"]) == rooms)


def validate_ledger(data):
    """Private state transport. Unknown private values only under privateMeta; still never copied out."""
    root = obj(data, ("schemaVersion", "project", "revision", "updatedAt", "production", "images", "events"),
               optional=("privateMeta",), label="private ledger")
    require(type(root["schemaVersion"]) is int and root["schemaVersion"] == SCHEMA and root["project"] == PROJECT,
            "not a supported Skykeeper ledger")
    revision = uint(root["revision"], "ledger revision")
    updated = timestamp(root["updatedAt"], "ledger timestamp", True)
    if "privateMeta" in root:
        require(type(root["privateMeta"]) is dict, "private metadata must be an object")
    prod = obj(root["production"], ("state", "gates"), label="private production")
    global_state = one_of(prod["state"], ("HOLD", "READY", "ACTIVE"), "private production state")
    all_gates = approved_gates(prod["gates"])
    require(global_state == "HOLD" or all_gates, "private production needs all three ready gates")
    iids, bids, rooms_global, workers, lease_ids = set(), set(), set(), set(), set()
    master_count = 0
    for im in seq(root["images"], "approved image ledger"):
        obj(im, ("id", "kind", "title", "priority", "state", "buildings", "lease", "lastWorker", "reasonCode"),
            optional=("verificationLink", "privateMeta"), label="private approved image")
        iid = stable(im["id"], "Director image ID")
        require(iid not in iids and iid not in bids, "duplicate image ID")
        iids.add(iid)
        display_text(im["title"], "approved public image title")
        if "privateMeta" in im:
            require(type(im["privateMeta"]) is dict, "image private metadata must be an object")
        uint(im["priority"], "image priority", 1000000)
        kind = one_of(im["kind"], KINDS, "approved image kind")
        step = one_of(im["state"], IMAGE_STATES, "private image state")
        if kind == "MASTER_LANDMARK":
            master_count += 1
        owner = im["lastWorker"]
        if owner is not None:
            one_of(owner, WORKERS, "previous owning worker")
            require((owner == "MASTER") == (kind == "MASTER_LANDMARK"), "master and ordinary lanes cannot share a worker")
        lease = im["lease"]
        if step in ACTIVE:
            require(all_gates and global_state != "HOLD", "cannot record active image work behind a hold")
            require(lease is not None and owner is not None, "active image needs one owner and lease")
            obj(lease, ("id", "worker", "expiresAt"), label="active lease")
            match(lease["id"], EVENT_ID, "lease ID")
            require(lease["worker"] == owner and owner not in workers and lease["id"] not in lease_ids,
                    "worker or lease already owns another image")
            timestamp(lease["expiresAt"], "lease deadline")
            workers.add(owner); lease_ids.add(lease["id"])
        else:
            require(lease is None, "closed or queued image cannot retain a lease")
        if im["reasonCode"] is not None:
            code(im["reasonCode"], "image reason code")
            require(step in ("FAILED", "REJECTED"), "only a failed or rejected image has current reason code")
        else:
            require(step not in ("FAILED", "REJECTED"), "failed or rejected image requires a reason code")
        if "verificationLink" in im:
            verify_public_link(im["verificationLink"])
            require(step == "VERIFIED", "verification link requires verified image")
        builds = seq(im["buildings"], "approved image buildings", 200)
        require(bool(builds), "approved image must contain buildings")
        require(kind != "MASTER_LANDMARK" or len(builds) == 1, "master landmark must be separate and indivisible")
        for b in builds:
            obj(b, ("id", "name", "kind", "roomIds", "minCandidateRevision", "checkpoint", "review"),
                optional=("privateMeta",), label="private approved building")
            bid = stable(b["id"], "Director building ID")
            require(bid not in bids and bid not in iids, "duplicate approved building ID")
            bids.add(bid)
            display_text(b["name"], "approved public building name")
            if "privateMeta" in b:
                require(type(b["privateMeta"]) is dict, "building private metadata must be an object")
            bkind = one_of(b["kind"], BLEVEL, "approved building kind")
            require((bkind == "MASTER_LANDMARK") == (kind == "MASTER_LANDMARK"),
                    "small landmarks remain ordinary; master landmarks need separate image")
            rooms = set(identifiers(b["roomIds"], "Director room IDs"))
            require(not (rooms_global & rooms), "room ID belongs to multiple buildings")
            rooms_global |= rooms
            require(uint(b["minCandidateRevision"], "minimum candidate revision") >= 1, "minimum candidate revision must be positive")
            if b["checkpoint"] is not None:
                checked_checkpoint(b["checkpoint"], rooms)
            if b["review"] is not None:
                checked_review(b["review"], b, owner)
            if step == "READY_FOR_QA":
                cp = b["checkpoint"]
                require(cp is not None and set(cp["roomIds"]) == rooms and cp["candidateRevision"] >= b["minCandidateRevision"],
                        "submitted image lacks fresh full-room checkpoint")
            if step == "VERIFIED":
                require(owner is not None, "verified images require an attributable producing worker")
                require(complete_building(b, owner), "image cannot be verified without all art, rooms, enterability, and hash checks")
    require(master_count <= 7, "more than seven master landmark images")
    events = root["events"]
    require(type(events) is dict and len(events) <= 20000, "event replay index must be a bounded map")
    if events:
        require(updated is not None and revision >= len(events), "event replay index needs a declared ledger revision and timestamp")
    for key, signal in events.items():
        match(key, EVENT_ID, "stored event ID")
        digest(signal, "stored event fingerprint")
    return root


def guard_lease(im, event, at, *, owner=True, expired=False):
    lease = im["lease"]
    require(lease is not None, "image has no lease")
    if "leaseId" in event:
        match(event["leaseId"], EVENT_ID, "expected lease ID")
        require(event["leaseId"] == lease["id"], "lease token is stale")
    if owner:
        require(event["actor"] == lease["worker"], "event actor does not own this image")
    deadline = timestamp(lease["expiresAt"], "lease deadline")
    require((at >= deadline) if expired else (at < deadline), "lease is not expired" if expired else "lease expired; needs explicit recovery")
    return lease


def guard_deadline(exp, at):
    deadline = timestamp(exp, "lease expiry")
    ttl = (deadline - at).total_seconds()
    require(0 < ttl <= 4 * 60 * 60, "lease must be future and no longer than four hours")


def guard_image_digest(im, signal):
    digest(signal, "expected image digest")
    require(image_digest(im) == signal, "image digest conflict; inspect fresh approved revision")


def building_for(im, expected):
    stable(expected, "checkpoint or review building ID")
    matches = [b for b in im["buildings"] if b["id"] == expected]
    require(len(matches) == 1, "building is not assigned to this approved image")
    return matches[0]


def guard_summary(code_, ledger, im):
    summary = {"result": code_, "dryRun": True, "ledgerRevision": ledger["revision"], "imageState": im["state"]}
    if im["buildings"] and all(b["checkpoint"] is not None for b in im["buildings"]):
        summary["imageDigest"] = image_digest(im)
    return summary


def apply_event(ledger, event):
    """Pure function: return (new transient ledger, safe summary), never write."""
    validate_ledger(ledger)
    common = ("type", "eventId", "expectedRevision", "at", "actor", "imageId")
    require(type(event) is dict, "event must be an object")
    name = one_of(event.get("type"), EVENT_FIELDS, "event type")
    obj(event, (*common, *EVENT_FIELDS[name]), label="metadata-only event")
    event_id = match(event["eventId"], EVENT_ID, "event ID")
    expected = uint(event["expectedRevision"], "expected ledger revision")
    at = timestamp(event["at"], "event UTC time")
    actor = one_of(event["actor"], WORKERS | REVIEWERS, "event actor")
    iid = stable(event["imageId"], "event approved image ID")
    refs = {im["id"]: im for im in ledger["images"]}
    require(iid in refs, "image is not present in the Director-approved manifest")
    signal = canonical_hash(event)
    prior = ledger["events"].get(event_id)
    if prior is not None:
        require(prior == signal, "event ID was already used for different content")
        return copy.deepcopy(ledger), guard_summary("DUPLICATE", ledger, refs[iid])
    require(expected == ledger["revision"], "ledger revision conflict; reload before retry")
    require(expected < MAX_REVISION, "ledger revision limit")
    require(len(ledger["events"]) < 20000, "event index capacity reached; archive externally")
    prev_time = timestamp(ledger["updatedAt"], "previous ledger timestamp", True)
    require(prev_time is None or at >= prev_time, "event time precedes the current ledger")
    require(ledger["production"]["state"] != "HOLD" and approved_gates(ledger["production"]["gates"]),
            "HOLD: Director sheet, workspace, and explicit Director release are required before any event")

    new = copy.deepcopy(ledger)
    im = next(im for im in new["images"] if im["id"] == iid)
    s, lane = im["state"], im["kind"]
    noop = False

    if name == "CLAIM":
        require(s == "QUEUED", "only a queued image can be claimed")
        one_of(actor, WORKERS, "producing worker")
        require((actor == "MASTER") == (lane == "MASTER_LANDMARK"), "only the master can claim its separate lane")
        require(not any(other["lease"] and other["lease"]["worker"] == actor for other in new["images"]),
                "worker already owns an image; finish or explicitly recover its lease first")
        lease_id = match(event["leaseId"], EVENT_ID, "new lease ID")
        require(not any(other["lease"] and other["lease"]["id"] == lease_id for other in new["images"]),
                "lease ID already in use")
        candidates = [other for other in new["images"] if other["kind"] == lane and other["state"] == "QUEUED"]
        require(min(candidates, key=lambda im: (im["priority"], im["id"]))["id"] == iid,
                "another approved image has higher priority in this lane")
        guard_deadline(event["expiresAt"], at)
        im.update(state="IN_PROGRESS", lease={"id": lease_id, "worker": actor, "expiresAt": event["expiresAt"]},
                  lastWorker=actor, reasonCode=None)

    elif name == "RENEW":
        require(s in ACTIVE, "only active leases can be renewed")
        lease = guard_lease(im, event, at)
        guard_deadline(event["expiresAt"], at)
        require(timestamp(event["expiresAt"], "renewed lease expiry") > timestamp(lease["expiresAt"], "previous lease expiry"),
                "renewal must extend the exact current lease")
        lease["expiresAt"] = event["expiresAt"]

    elif name == "CHECKPOINT":
        require(s == "IN_PROGRESS", "only an owner with an active production lease can checkpoint")
        guard_lease(im, event, at)
        b = building_for(im, event["buildingId"])
        old = b["checkpoint"]
        exp_digest = event["expectedPreviousSha256"]
        if exp_digest is not None:
            digest(exp_digest, "previous checkpoint digest")
        cp = {k: event[k] for k in ("candidateRevision", "sha256", "readbackSha256", "bytes", "opened", "roomIds", "renderSha256")}
        checked_checkpoint(cp, set(b["roomIds"]))
        cp["roomIds"] = sorted(cp["roomIds"])
        cp["renderSha256"] = sorted(cp["renderSha256"])
        require(cp["candidateRevision"] >= b["minCandidateRevision"], "rejected candidate must be replaced by a newer revision")
        require(exp_digest == (old["sha256"] if old else None), "checkpoint previous digest conflict")
        if old is not None and old["candidateRevision"] == cp["candidateRevision"]:
            require(old == cp, "same image and candidate revision cannot represent changed bytes or evidence")
            noop = True
        else:
            require(old is None or cp["candidateRevision"] > old["candidateRevision"], "candidate revision must advance")
            b["checkpoint"] = cp
            b["review"] = None

    elif name == "SUBMIT":
        require(s == "IN_PROGRESS", "only an actively owned image may be submitted")
        guard_lease(im, event, at)
        guard_image_digest(im, event["expectedImageDigest"])
        for b in im["buildings"]:
            cp = b["checkpoint"]
            require(cp is not None and cp["candidateRevision"] >= b["minCandidateRevision"]
                    and set(cp["roomIds"]) == set(b["roomIds"]),
                    "all buildings need fresh checkpoints and all planned rooms before QA")
        im["state"] = "READY_FOR_QA"

    elif name == "REVIEW_BUILDING":
        require(s == "READY_FOR_QA", "independent review requires a submitted image")
        guard_lease(im, event, at, owner=False)
        one_of(actor, REVIEWERS, "independent reviewer")
        b = building_for(im, event["buildingId"])
        ev = {"candidateRevision": event["candidateRevision"], "sha256": event["expectedDigest"],
              "art": event["art"], "enterable": event["enterable"], "roomIds": event["roomIds"],
              "reviewer": actor, "at": event["at"]}
        checked_review(ev, b, im["lastWorker"])
        ev["roomIds"] = sorted(ev["roomIds"])
        if b["review"] is not None:
            # Exact reviewed content is idempotent even if the re-report happened later.
            require({k: v for k, v in b["review"].items() if k != "at"} == {k: v for k, v in ev.items() if k != "at"},
                    "this revision already has different independent review evidence")
            noop = True
        else:
            b["review"] = ev

    elif name == "COMPLETE_IMAGE":
        require(s == "READY_FOR_QA", "only an image submitted for QA may complete")
        guard_lease(im, event, at, owner=False)
        one_of(actor, REVIEWERS, "independent completion reviewer")
        require(actor != im["lastWorker"], "producer cannot mark their own image complete")
        guard_image_digest(im, event["expectedImageDigest"])
        require(all(complete_building(b, im["lastWorker"]) for b in im["buildings"]),
                "every building needs independent art, all enterable rooms, and exact readback evidence")
        im.update(state="VERIFIED", lease=None, reasonCode=None)

    elif name == "FAIL":
        require(s in ACTIVE, "only an active owned image can be failed")
        guard_lease(im, event, at)
        im.update(state="FAILED", lease=None, reasonCode=code(event["reasonCode"], "failure code"))

    elif name == "REJECT":
        require(s == "READY_FOR_QA", "only a submitted image can be rejected")
        guard_lease(im, event, at, owner=False)
        one_of(actor, REVIEWERS, "independent rejection reviewer")
        require(actor != im["lastWorker"], "producer cannot issue director QA rejection")
        guard_image_digest(im, event["expectedImageDigest"])
        im.update(state="REJECTED", lease=None, reasonCode=code(event["reasonCode"], "rejection code"))

    elif name == "EXPIRE":
        require(s in ACTIVE, "only active leases can expire")
        one_of(actor, AUTHORIZERS, "lease recovery operator")
        guard_lease(im, event, at, owner=False, expired=True)
        im.update(state="FAILED", lease=None, reasonCode="LEASE_EXPIRED")

    elif name == "RETRY":
        require(s in ("FAILED", "REJECTED"), "only failed or rejected images may retry")
        one_of(actor, AUTHORIZERS, "retry operator")
        for b in im["buildings"]:
            b["review"] = None
            if s == "REJECTED" and b["checkpoint"] is not None:
                require(b["checkpoint"]["candidateRevision"] < MAX_REVISION, "candidate revision limit")
                b["minCandidateRevision"] = max(b["minCandidateRevision"], b["checkpoint"]["candidateRevision"] + 1)
        im.update(state="QUEUED", lease=None, reasonCode=None)

    if noop:
        return new, guard_summary("NO_CHANGE", ledger, im)
    new["revision"] = expected + 1
    new["updatedAt"] = event["at"]
    new["events"][event_id] = signal
    new["production"]["state"] = "ACTIVE" if any(img["state"] in ACTIVE for img in new["images"]) else "READY"
    validate_ledger(new)
    return new, guard_summary("PREVIEW_ONLY", new, im)


def project_status(ledger):
    """Reconstruct public report; no arbitrary metadata, path, time, ID or diagnostic gets copied."""
    ledger = validate_ledger(ledger)
    state, gates = ledger["production"]["state"], ledger["production"]["gates"]
    qa = "NOT_STARTED"
    visible = ledger["images"] if gates["directorSheet"] else []
    if any(im["state"] in ("FAILED", "REJECTED") for im in visible):
        qa = "HOLD"
    elif any(im["state"] == "READY_FOR_QA" for im in visible):
        qa = "PENDING"
    elif visible and all(im["state"] == "VERIFIED" for im in visible):
        qa = "PASS"
    verified_renders = set()
    ordinary = [im for im in visible if im["kind"] == "BUILDINGS"]
    spec_known = gates["directorSheet"]
    spec = {
        "images": len(ordinary) if spec_known else None,
        "buildings": sum(len(im["buildings"]) for im in ordinary) if spec_known else None,
        "rooms": sum(len(b["roomIds"]) for im in ordinary for b in im["buildings"]) if spec_known else None,
    }
    counts = {"images": 0, "buildings": 0, "rooms": 0, "renders": 0}
    master_count = 0
    queue, failures, owners = [], [], {}
    for im in sorted(visible, key=lambda x: (x["kind"] != "MASTER_LANDMARK", x["priority"], x["id"])):
        s = im["state"]
        qa_state = {"QUEUED":"NOT_STARTED", "IN_PROGRESS":"NOT_STARTED", "READY_FOR_QA":"PENDING",
                    "VERIFIED":"PASS", "FAILED":"FAILED", "REJECTED":"REJECTED"}[s]
        row = {"id": im["id"], "kind": im["kind"], "title": im["title"], "state": s, "qaState": qa_state,
               "buildings": [{"id": b["id"], "name": b["name"], "state": s} for b in im["buildings"]]}
        if "verificationLink" in im:
            row["verificationLink"] = verify_public_link(im["verificationLink"])
        queue.append(row)
        if im["reasonCode"] is not None:
            failures.append({"imageId": im["id"],
                             "code": im["reasonCode"] if im["reasonCode"] in PUBLIC_CODES else "OTHER_BLOCKER"})
        if im["lease"] is not None:
            owners[im["lease"]["worker"]] = (im["id"], s, "QA" if s == "READY_FOR_QA"
                                             else ("BUILD" if any(b["checkpoint"] for b in im["buildings"]) else "CLAIMED"))
        if s == "VERIFIED":
            if im["kind"] == "MASTER_LANDMARK":
                master_count += 1
            else:
                counts["images"] += 1
                counts["buildings"] += len(im["buildings"])
                counts["rooms"] += sum(len(b["roomIds"]) for b in im["buildings"])
            for b in im["buildings"]:
                verified_renders.update(b["checkpoint"]["renderSha256"])
    counts["renders"] = len(verified_renders)
    slots = []
    for slot in SLOTS:
        i, status, phase = owners.get(slot, (None, "NOT_STARTED" if state == "HOLD" else "IDLE", "UNASSIGNED"))
        slots.append({"id": slot, "state": status, "imageId": i, "stage": phase})
    note = {"HOLD": "Awaiting the Director’s Building Sheet. Preparation continues in the existing Alise workspace.", "READY": "Approved ledger is ready",
            "ACTIVE": "Approved image work is recorded"}[state]
    out = {
        "schemaVersion": SCHEMA, "project": PROJECT, "updatedAt": ledger["updatedAt"],
        "production": {"state": state, "note": note,
                       "gates": {"directorSheet": gates["directorSheet"], "workspace": gates["workspace"],
                                 "directorRelease": gates["directorRelease"]}},
        "counts": {"assetSheet": spec, "verified": counts, "separateMasterLandmarks": {"intended": 7, "verified": master_count}},
        "slots": slots, "queue": queue, "qa": {"state": qa, "flags": []},
        "storage": {"state": "NOT_CHECKED", "freeBytes": None, "targetFreeBytes": None}, "failures": failures,
    }
    return validate_status(out)


def verify_file(path, expected):
    """Opt-in byte hashing of one explicit operator path, not a remote archive probe."""
    try:
        expected = digest(expected, "expected artifact SHA-256")
        path = Path(path)
        require(path.is_file(), "the explicitly selected artifact is not an ordinary file")
        with path.open("rb") as file:
            before = os.fstat(file.fileno())
            h = hashlib.file_digest(file, "sha256").hexdigest()
            after = os.fstat(file.fileno())
            named = path.stat()
        identity = lambda x: (x.st_ino, x.st_dev, x.st_mtime_ns, x.st_size)
        require(identity(before) == identity(after) == identity(named), "artifact changed while reading")
        require(before.st_size > 0, "artifact is empty")
        require(h == expected, "artifact digest mismatch")
        return {"sha256": h, "bytes": before.st_size, "sha256Verified": True}
    except OSError:
        fail("could not read the explicitly selected local artifact")


def private_hold():
    return {"schemaVersion": SCHEMA, "project": PROJECT, "revision": 0, "updatedAt": None,
            "production": {"state": "HOLD", "gates": {"directorSheet": False, "workspace": False, "directorRelease": False}},
            "images": [], "events": {}}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    cmd = p.add_subparsers(required=True, dest="command")
    st = cmd.add_parser("validate-status", help="validate the public Pages JSON without changing it")
    st.add_argument("status")
    v = cmd.add_parser("validate-ledger", help="validate metadata-only private state")
    v.add_argument("ledger")
    proj = cmd.add_parser("project-status", help="emit an allowlisted public dry-run preview without writing a file")
    proj.add_argument("ledger")
    sim = cmd.add_parser("simulate", help="preview one guarded event in memory")
    sim.add_argument("ledger")
    sim.add_argument("event")
    sim.add_argument("--project-status", action="store_true", help="also preview the new allowlisted public state")
    f = cmd.add_parser("verify-file", help="read one explicit local artifact and verify SHA-256")
    f.add_argument("artifact")
    f.add_argument("--sha256", required=True)
    cmd.add_parser("hold-preview", help="emit the empty, not-started public contract; no work IDs")
    args = p.parse_args(argv)
    try:
        if args.command == "validate-status":
            data = validate_status(load_json(args.status))
            out = {"valid": True, "schemaVersion": data["schemaVersion"], "productionState": data["production"]["state"]}
        elif args.command == "validate-ledger":
            ledger = validate_ledger(load_json(args.ledger))
            out = {"valid": True, "revision": ledger["revision"], "productionState": ledger["production"]["state"]}
        elif args.command == "project-status":
            out = project_status(load_json(args.ledger))
        elif args.command == "simulate":
            updated, result = apply_event(load_json(args.ledger), load_json(args.event))
            out = {"preview": result, "status": project_status(updated)} if args.project_status else result
        elif args.command == "verify-file":
            out = verify_file(args.artifact, args.sha256)
        else:
            out = project_status(private_hold())
        print(json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True))
        return 0
    except QueueError as exc:
        print(f"queue guard: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
