"""Synthetic unit tests; they don't touch a real queue, GitHub, OneDrive, or network."""
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "coordination/building-queue/queue_guard.py"
spec = importlib.util.spec_from_file_location("queue_guard", SCRIPT)
Q = importlib.util.module_from_spec(spec)
spec.loader.exec_module(Q)
SHA1 = "a" * 64
SHA2 = "b" * 64
RENDER1 = "c" * 64
PROBE = "PRIVATE_SENTINEL_https://host.example/secret-access?token=never"


def build(id, rooms=(), kind="BUILDING"):
    return {"id": id, "name": "Fixture building", "kind": kind, "roomIds": list(rooms),
            "minCandidateRevision": 1, "checkpoint": None, "review": None,
            "privateMeta": {"assetPath": "/private/never.blend", "credential": PROBE}}


def im(id, buildings, rank=0, typ="BUILDINGS"):
    return {"id": id, "kind": typ, "title": "Fixture image", "priority": rank, "state": "QUEUED",
            "buildings": buildings, "lease": None, "lastWorker": None, "reasonCode": None,
            "privateMeta": {"browserSource": PROBE}}


def ready():
    l = Q.private_hold()
    l["production"] = {"state": "READY", "gates": {"directorSheet": True, "workspace": True, "directorRelease": True}}
    l["images"] = [
        im("TEST-IMAGE-A", [build("TEST-A-HALL", ("TEST-A-R01", "TEST-A-R02")),
                            build("TEST-A-SMALL", (), "SMALL_LANDMARK")], rank=10),
        im("TEST-IMAGE-B", [build("TEST-B-HALL", ("TEST-B-R01",))], rank=20),
        im("TEST-MSTR-01", [build("TEST-MSTR-BLD-01", ("TEST-MSTR-R01",), "MASTER_LANDMARK")],
           rank=10, typ="MASTER_LANDMARK"),
    ]
    l["privateMeta"] = {"source": PROBE, "localWorkspace": "/home/nonpublic", "signedDownload": PROBE}
    return l


def event(ledger, typ, actor="SLOT-01", image="TEST-IMAGE-A", *, eid=None, at=None, **data):
    revision = ledger["revision"]
    return {"type": typ, "eventId": eid or f"unit-event-{revision:05d}-{typ.replace('_','-')}",
            "expectedRevision": revision, "at": at or f"2026-12-16T11:00:{revision:02d}Z",
            "actor": actor, "imageId": image, **data}


def call(ledger, typ, **data):
    return Q.apply_event(ledger, event(ledger, typ, **data))[0]


def grab(ledger=None):
    l = ready() if ledger is None else ledger
    return call(l, "CLAIM", leaseId="synthetic-lease-0001", expiresAt="2026-12-16T12:00:00Z")


def checkpoint(l, ident="TEST-A-HALL", rooms=("TEST-A-R01", "TEST-A-R02"), **kw):
    fields = dict(leaseId="synthetic-lease-0001", buildingId=ident, candidateRevision=1,
                  expectedPreviousSha256=None, sha256=SHA1, readbackSha256=SHA1, bytes=76,
                  opened=True, roomIds=list(rooms), renderSha256=[RENDER1])
    fields.update(kw)
    return call(l, "CHECKPOINT", **fields)


def submitted():
    l = checkpoint(grab())
    l = checkpoint(l, "TEST-A-SMALL", (), sha256=SHA2, readbackSha256=SHA2)
    return call(l, "SUBMIT", leaseId="synthetic-lease-0001", expectedImageDigest=Q.image_digest(l["images"][0]))


def reviewed(l, ident="TEST-A-HALL", *, actor="QA", art=True, enterable=True, rooms=("TEST-A-R01", "TEST-A-R02"), digest=SHA1):
    return call(l, "REVIEW_BUILDING", actor=actor, buildingId=ident, candidateRevision=1,
                expectedDigest=digest, art=art, enterable=enterable, roomIds=list(rooms))


class QueueUnit(unittest.TestCase):
    def test_hold_has_six_placeholders_and_no_fictional_ids(self):
        w = Q.project_status(Q.private_hold())
        self.assertEqual(w["production"]["state"], "HOLD")
        self.assertEqual(w["queue"], [])
        self.assertEqual(w["counts"]["assetSheet"], {"images": None, "buildings": None, "rooms": None})
        self.assertEqual(sum(w["counts"]["verified"].values()), 0)
        self.assertEqual(w["counts"]["separateMasterLandmarks"], {"intended": 7, "verified": 0})
        self.assertEqual(len(w["slots"]), 6)
        self.assertTrue(all(s["imageId"] is None and s["state"] == "NOT_STARTED" for s in w["slots"]))
        l = ready()
        l["production"]["state"] = "HOLD"
        with self.assertRaisesRegex(Q.QueueError, "HOLD"):
            grab(l)

    def test_start_cannot_create_ids_and_all_three_gates_required(self):
        l = ready()
        with self.assertRaisesRegex(Q.QueueError, "not present"):
            call(l, "CLAIM", image="TEST-UNKNOWN-IMAGE", leaseId="synthetic-lease-x", expiresAt="2026-12-16T12:00:00Z")
        l["production"]["gates"]["workspace"] = False
        with self.assertRaisesRegex(Q.QueueError, "three ready gates"):
            grab(l)

    def test_director_release_required_even_after_sheet_and_workspace(self):
        l = ready()
        l["production"]["gates"]["directorRelease"] = False
        with self.assertRaisesRegex(Q.QueueError, "three ready gates"):
            grab(l)
        l["production"]["state"] = "HOLD"
        with self.assertRaisesRegex(Q.QueueError, "explicit Director release"):
            grab(l)
        status = Q.project_status(l)
        self.assertFalse(status["production"]["gates"]["directorRelease"])
        status["production"]["state"] = "ACTIVE"
        with self.assertRaisesRegex(Q.QueueError, "three ready gates"):
            Q.validate_status(status)
        del status["production"]["gates"]["directorRelease"]
        with self.assertRaisesRegex(Q.QueueError, "missing required"):
            Q.validate_status(status)

    def test_priority_one_image_and_master_separate(self):
        l = ready()
        with self.assertRaisesRegex(Q.QueueError, "higher priority"):
            call(l, "CLAIM", image="TEST-IMAGE-B", leaseId="synthetic-lease-0002", expiresAt="2026-12-16T12:00:00Z")
        l = grab(l)
        with self.assertRaisesRegex(Q.QueueError, "already owns"):
            call(l, "CLAIM", image="TEST-IMAGE-B", leaseId="synthetic-lease-0002", expiresAt="2026-12-16T12:00:00Z")
        with self.assertRaisesRegex(Q.QueueError, "separate lane"):
            call(l, "CLAIM", actor="SLOT-02", image="TEST-MSTR-01",
                 leaseId="synthetic-lease-0003", expiresAt="2026-12-16T12:00:00Z")
        l = call(l, "CLAIM", actor="MASTER", image="TEST-MSTR-01",
                 leaseId="synthetic-master-lease", expiresAt="2026-12-16T12:00:00Z")
        l = call(l, "CLAIM", actor="SLOT-02", image="TEST-IMAGE-B",
                 leaseId="synthetic-lease-0002", expiresAt="2026-12-16T12:00:00Z")
        self.assertEqual([i["lease"]["worker"] for i in l["images"]], ["SLOT-01", "SLOT-02", "MASTER"])
        self.assertEqual([slot["imageId"] for slot in Q.project_status(l)["slots"][:2]], ["TEST-IMAGE-A", "TEST-IMAGE-B"])

    def test_duplicate_event_dedup_and_revision_conflict(self):
        l = ready()
        first = event(l, "CLAIM", leaseId="synthetic-lease-0001", expiresAt="2026-12-16T12:00:00Z")
        new, s = Q.apply_event(l, first)
        self.assertEqual(s["result"], "PREVIEW_ONLY")
        self.assertTrue(s["dryRun"])
        self.assertEqual(l["revision"], 0)
        self.assertEqual(new["revision"], 1)
        repeated, s = Q.apply_event(new, first)
        self.assertEqual(s["result"], "DUPLICATE")
        self.assertEqual(new, repeated)
        changed = dict(first, expiresAt="2026-12-16T13:00:00Z")
        with self.assertRaisesRegex(Q.QueueError, "different content"):
            Q.apply_event(new, changed)
        with self.assertRaisesRegex(Q.QueueError, "ledger revision conflict"):
            Q.apply_event(new, dict(first, eventId="another-event-id"))

    def test_wrong_lease_actor_recover_and_retry(self):
        l = grab()
        with self.assertRaisesRegex(Q.QueueError, "stale"):
            checkpoint(l, leaseId="different-stale-lease")
        with self.assertRaisesRegex(Q.QueueError, "does not own"):
            checkpoint(l, actor="SLOT-02")
        with self.assertRaisesRegex(Q.QueueError, "expired"):
            checkpoint(l, at="2026-12-16T12:00:01Z")
        with self.assertRaisesRegex(Q.QueueError, "not expired"):
            call(l, "EXPIRE", actor="CORE", leaseId="synthetic-lease-0001", at="2026-12-16T11:08:00Z")
        recovered = call(l, "EXPIRE", actor="CORE", leaseId="synthetic-lease-0001", at="2026-12-16T12:00:00Z")
        self.assertEqual(recovered["images"][0]["state"], "FAILED")
        self.assertIsNone(recovered["images"][0]["lease"])
        self.assertEqual(recovered["images"][0]["reasonCode"], "LEASE_EXPIRED")
        retried = call(recovered, "RETRY", actor="DIRECTOR", at="2026-12-16T12:00:01Z")
        self.assertEqual(retried["images"][0]["state"], "QUEUED")
        self.assertEqual(l["images"][0]["state"], "IN_PROGRESS")

    def test_readback_digest_reopen_and_checkpoint_conflict(self):
        l = grab()
        with self.assertRaisesRegex(Q.QueueError, "digests differ"):
            checkpoint(l, readbackSha256=SHA2)
        with self.assertRaisesRegex(Q.QueueError, "reopened"):
            checkpoint(l, opened=False)
        l = checkpoint(l)
        with self.assertRaisesRegex(Q.QueueError, "previous digest"):
            checkpoint(l, expectedPreviousSha256=SHA2)
        with self.assertRaisesRegex(Q.QueueError, "cannot represent changed"):
            checkpoint(l, expectedPreviousSha256=SHA1, sha256=SHA2, readbackSha256=SHA2)
        same = event(l, "CHECKPOINT", leaseId="synthetic-lease-0001", buildingId="TEST-A-HALL", candidateRevision=1,
                     expectedPreviousSha256=SHA1, sha256=SHA1, readbackSha256=SHA1, bytes=76, opened=True,
                     roomIds=["TEST-A-R02", "TEST-A-R01"], renderSha256=[RENDER1])
        unchanged, s = Q.apply_event(l, same)
        self.assertEqual(unchanged, l)
        self.assertEqual(s["result"], "NO_CHANGE")

    def test_submit_requires_every_building_and_room(self):
        l = checkpoint(grab())
        with self.assertRaisesRegex(Q.QueueError, "every building checkpoint"):
            Q.image_digest(l["images"][0])
        l = checkpoint(grab(), rooms=("TEST-A-R01",))
        l = checkpoint(l, "TEST-A-SMALL", ())
        with self.assertRaisesRegex(Q.QueueError, "all planned rooms"):
            call(l, "SUBMIT", leaseId="synthetic-lease-0001", expectedImageDigest=Q.image_digest(l["images"][0]))

    def test_verification_needs_shared_current_digest_and_all_independent_evidence(self):
        l = submitted()
        with self.assertRaisesRegex(Q.QueueError, "digest conflict"):
            call(l, "COMPLETE_IMAGE", actor="QA", expectedImageDigest=SHA1)
        with self.assertRaisesRegex(Q.QueueError, "does not bind"):
            reviewed(l, digest=SHA2)
        with self.assertRaisesRegex(Q.QueueError, "independent reviewer"):
            reviewed(l, actor="SLOT-01")
        part = reviewed(l)
        with self.assertRaisesRegex(Q.QueueError, "every building"):
            call(part, "COMPLETE_IMAGE", actor="QA", expectedImageDigest=Q.image_digest(part["images"][0]))
        wrongly_enterable = reviewed(l, enterable=False)
        wrongly_enterable = reviewed(wrongly_enterable, "TEST-A-SMALL", rooms=(), digest=SHA2)
        with self.assertRaisesRegex(Q.QueueError, "enterable"):
            call(wrongly_enterable, "COMPLETE_IMAGE", actor="QA",
                 expectedImageDigest=Q.image_digest(wrongly_enterable["images"][0]))
        partial_rooms = reviewed(l, rooms=("TEST-A-R01",))
        partial_rooms = reviewed(partial_rooms, "TEST-A-SMALL", rooms=(), digest=SHA2)
        with self.assertRaisesRegex(Q.QueueError, "enterable rooms"):
            call(partial_rooms, "COMPLETE_IMAGE", actor="QA",
                 expectedImageDigest=Q.image_digest(partial_rooms["images"][0]))
        passed = reviewed(part, "TEST-A-SMALL", rooms=(), digest=SHA2)
        passed = call(passed, "COMPLETE_IMAGE", actor="CORE", expectedImageDigest=Q.image_digest(passed["images"][0]))
        public = Q.project_status(passed)
        self.assertEqual(public["counts"]["verified"], {"images": 1, "buildings": 2, "rooms": 2, "renders": 1})
        self.assertEqual(public["counts"]["separateMasterLandmarks"]["verified"], 0)
        self.assertEqual(public["queue"][1]["buildings"][1]["state"], "VERIFIED")

    def test_art_rejection_requires_a_revised_candidate(self):
        l = submitted()
        rejected = call(l, "REJECT", actor="QA", reasonCode="ART_REJECTED",
                        expectedImageDigest=Q.image_digest(l["images"][0]))
        retried = call(rejected, "RETRY", actor="CORE")
        retried = grab(retried)
        with self.assertRaisesRegex(Q.QueueError, "newer revision"):
            checkpoint(retried, expectedPreviousSha256=SHA1)
        revised = checkpoint(retried, expectedPreviousSha256=SHA1, candidateRevision=2, sha256=SHA2, readbackSha256=SHA2)
        self.assertEqual(revised["images"][0]["buildings"][0]["checkpoint"]["candidateRevision"], 2)

    def test_master_cannot_self_review_and_never_inflates_ordinary_counts(self):
        l = call(ready(), "CLAIM", actor="MASTER", image="TEST-MSTR-01", leaseId="synthetic-master-lease",
                 expiresAt="2026-12-16T12:00:00Z")
        l = call(l, "CHECKPOINT", actor="MASTER", image="TEST-MSTR-01", leaseId="synthetic-master-lease",
                 buildingId="TEST-MSTR-BLD-01", candidateRevision=1, expectedPreviousSha256=None,
                 sha256=SHA2, readbackSha256=SHA2, bytes=88, opened=True, roomIds=["TEST-MSTR-R01"], renderSha256=[])
        current_digest = Q.image_digest(l["images"][2])
        l = call(l, "SUBMIT", actor="MASTER", image="TEST-MSTR-01", leaseId="synthetic-master-lease",
                 expectedImageDigest=current_digest)
        fields = dict(image="TEST-MSTR-01", buildingId="TEST-MSTR-BLD-01", candidateRevision=1,
                      expectedDigest=SHA2, art=True, enterable=True, roomIds=["TEST-MSTR-R01"])
        with self.assertRaisesRegex(Q.QueueError, "their own"):
            call(l, "REVIEW_BUILDING", actor="MASTER", **fields)
        l = call(l, "REVIEW_BUILDING", actor="CORE", **fields)
        l = call(l, "COMPLETE_IMAGE", actor="CORE", image="TEST-MSTR-01", expectedImageDigest=current_digest)
        public = Q.project_status(l)
        self.assertEqual(public["counts"]["separateMasterLandmarks"]["verified"], 1)
        self.assertEqual(sum(public["counts"]["verified"].values()), 0)

    def test_projection_excludes_private_metadata_tokens_paths_and_hashes(self):
        l = checkpoint(grab())
        public = Q.project_status(l)
        raw = json.dumps(public)
        for s in ("privateMeta", "credential", PROBE, "/private", "/home", SHA1, "synthetic-lease",
                  "renderSha256", "readbackSha256", "expectedRevision", "TEST-A-R01", "unit-event", "signedDownload"):
            self.assertNotIn(s, raw)
        bad = copy.deepcopy(public)
        bad["privateMeta"] = l["privateMeta"]
        with self.assertRaisesRegex(Q.QueueError, "unexpected"):
            Q.validate_status(bad)
        bad = copy.deepcopy(public)
        bad["queue"][1]["title"] = PROBE
        with self.assertRaisesRegex(Q.QueueError, "path, URL"):
            Q.validate_status(bad)

    def test_hold_free_text_failures_and_impossible_counts_do_not_leak(self):
        raw = Q.project_status(grab())
        raw["production"]["state"] = "HOLD"
        with self.assertRaisesRegex(Q.QueueError, "behind a hold"):
            Q.validate_status(raw)
        l = ready()
        l["production"] = {"state": "HOLD", "gates": {"directorSheet": False, "workspace": False,
                                                         "directorRelease": False}}
        self.assertEqual(Q.project_status(l)["queue"], [])
        forged = Q.project_status(Q.private_hold())
        forged["counts"]["verified"]["renders"] = 1
        with self.assertRaisesRegex(Q.QueueError, "renders without a verified image"):
            Q.validate_status(forged)
        forged["counts"]["verified"]["renders"] = 0
        forged["counts"]["verified"]["rooms"] = 1
        with self.assertRaisesRegex(Q.QueueError, "rooms without verified"):
            Q.validate_status(forged)
        # Only known public failure enums pass; an over-permissive private code never escapes.
        l = call(grab(), "FAIL", leaseId="synthetic-lease-0001", reasonCode="PRIVATE_TOKEN_SENTINEL")
        status = Q.project_status(l)
        self.assertEqual(status["failures"][0]["code"], "OTHER_BLOCKER")
        self.assertNotIn("PRIVATE_TOKEN_SENTINEL", json.dumps(status))
        status["failures"][0]["code"] = "PRIVATE_TOKEN_SENTINEL"
        with self.assertRaisesRegex(Q.QueueError, "not recognized"):
            Q.validate_status(status)

    def test_public_links_only_relative_approved_paths_and_only_on_verified(self):
        l = submitted()
        l = reviewed(l)
        l = reviewed(l, "TEST-A-SMALL", rooms=(), digest=SHA2)
        l = call(l, "COMPLETE_IMAGE", actor="CORE", expectedImageDigest=Q.image_digest(l["images"][0]))
        with self.assertRaisesRegex(Q.QueueError, "verification link"):
            Q.project_status({**l, "images": [{**l["images"][0], "verificationLink": PROBE}, *l["images"][1:]]})
        l["images"][0]["verificationLink"] = "building-queue/evidence/Test_Hall.webp"
        self.assertEqual(Q.project_status(l)["queue"][1]["verificationLink"], "building-queue/evidence/Test_Hall.webp")
        l["images"][1]["verificationLink"] = "renders/Test.webp"
        with self.assertRaisesRegex(Q.QueueError, "requires verified image"):
            Q.project_status(l)

    def test_duplicate_asset_ids_and_unverified_fake_totals_rejected(self):
        l = ready()
        l["images"][1]["buildings"][0]["id"] = l["images"][0]["buildings"][0]["id"]
        with self.assertRaisesRegex(Q.QueueError, "duplicate"):
            Q.validate_ledger(l)
        status = Q.project_status(Q.private_hold())
        status["counts"]["verified"]["buildings"] = 42
        with self.assertRaisesRegex(Q.QueueError, "do not match"):
            Q.validate_status(status)

    def test_byte_verification_only_does_not_reopen_or_serialize_path(self):
        with tempfile.TemporaryDirectory() as folder:
            t = Path(folder) / "private-file-name-do-not-print.blend"
            t.write_bytes(b"not Blender data but valid fixture bytes")
            expectation = hashlib.sha256(t.read_bytes()).hexdigest()
            out = Q.verify_file(t, expectation)
            self.assertEqual(out, {"bytes": t.stat().st_size, "sha256": expectation, "sha256Verified": True})
            self.assertNotIn("opened", out)
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), "verify-file", str(t), "--sha256", expectation],
                                    text=True, capture_output=True, check=True)
            self.assertNotIn(str(t), result.stdout + result.stderr)
            self.assertEqual(json.loads(result.stdout), out)
            with self.assertRaisesRegex(Q.QueueError, "digest mismatch"):
                Q.verify_file(t, SHA1)

    def test_entrypoint_status_roundtrip_and_json_rejects_partial_inputs(self):
        actual = subprocess.run([sys.executable, "-B", str(SCRIPT), "hold-preview"], text=True, capture_output=True, check=True)
        with tempfile.TemporaryDirectory() as folder:
            f = Path(folder) / "status.json"
            f.write_text(actual.stdout, encoding="utf-8")
            check = subprocess.run([sys.executable, "-B", str(SCRIPT), "validate-status", str(f)],
                                   text=True, capture_output=True, check=True)
            self.assertEqual(json.loads(check.stdout), {"valid": True, "schemaVersion": 1, "productionState": "HOLD"})
            old = f.read_bytes()
            self.assertEqual(f.read_bytes(), old)
            f.write_text('{"project": "Skykeeper", "project": "evil"}', encoding="utf-8")
            with self.assertRaisesRegex(Q.QueueError, "duplicate JSON field"):
                Q.load_json(f)
            f.write_text('{"bad": NaN}', encoding="utf-8")
            with self.assertRaisesRegex(Q.QueueError, "non-finite"):
                Q.load_json(f)

    def test_entrypoint_dry_run_no_service_or_folder_mutation(self):
        with tempfile.TemporaryDirectory() as folder:
            w = Path(folder)
            l = ready()
            event1 = event(l, "CLAIM", leaseId="synthetic-lease-0001", expiresAt="2026-12-16T12:00:00Z")
            p, e = w/"private.json", w/"event.json"
            p.write_text(json.dumps(l), encoding="utf-8")
            e.write_text(json.dumps(event1), encoding="utf-8")
            old = {f.name: f.read_bytes() for f in w.iterdir()}
            env = dict(os.environ, HTTP_PROXY="http://127.0.0.1:1", HTTPS_PROXY="http://127.0.0.1:1")
            result = subprocess.run([sys.executable, "-B", str(SCRIPT), "simulate", str(p), str(e), "--project-status"],
                                    env=env, cwd=w, text=True, capture_output=True, check=True)
            payload = json.loads(result.stdout)
            self.assertTrue(payload["preview"]["dryRun"])
            self.assertEqual(payload["status"]["slots"][0]["imageId"], "TEST-IMAGE-A")
            self.assertNotIn(PROBE, result.stdout + result.stderr)
            self.assertEqual(old, {f.name: f.read_bytes() for f in w.iterdir()})


if __name__ == "__main__":
    unittest.main()
