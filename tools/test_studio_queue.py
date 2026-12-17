import unittest

from studio_queue import hub_snapshot, publish_status, receipt

ORDER = [{"key": "ST-01", "kind": "signature", "items": [{"id": "L4"}, {"id": "L6"}]}]
BODY = ("Sheet: ST-01\nWorker: Theo\n- [x] Worker acknowledged this sheet\n"
        "- [x] L4 Lighthouse\n- [x] L6 Dock\n- [x] Cloud receipt verified\n"
        "- [x] Scratch cleared after readback\n- [x] Sheet QA reviewed\n"
        "Renders delivered: 2\nAPI calls: 34\nReported cost USD: 0.13\nCloud free GB: 16.500\n"
        "Storage check UTC: 2026-12-16T11:00:00Z\n")


def report(body=BODY, number=600, actor="OWNER"):
    return {"number": number, "body": body, "author_association": actor}


class StudioQueueTests(unittest.TestCase):
    def test_handoff_requires_both_rows_and_verification(self):
        for text, state in (
            (BODY, "Handed off"),
            (BODY.replace("[x] Scratch", "[ ] Scratch"), "Cloud verified"),
            (BODY.replace("[x] Cloud", "[ ] Cloud"), "In progress"),
            (BODY.replace("[x] L6", "[ ] L6"), "In progress"),
            (BODY.replace("[x] Worker", "[ ] Worker"), "Ready"),
            (BODY.replace("[x] Sheet QA", "[ ] Sheet QA"), "In progress"),
            (BODY.replace("Renders delivered: 2", "Renders delivered: 1"), "In progress"),
        ):
            result = publish_status(ORDER, [report(text)], False)
            self.assertEqual(result["orders"]["ST-01"]["state"], state)
            self.assertEqual(result["mastersDone"], state == "Handed off")

    def test_untrusted_or_duplicate_reports(self):
        self.assertEqual(publish_status(ORDER, [report(actor="NONE")], False)["orders"], {})
        bot = dict(report(actor="NONE"), user={"login":"github-actions[bot]","type":"Bot"})
        self.assertEqual(publish_status(ORDER, [bot], False)["orders"]["ST-01"]["issue"], 600)
        result = publish_status(ORDER, [report(), report(number=601)], True)
        self.assertTrue(result["held"])
        self.assertEqual(result["orders"]["ST-01"]["issues"], [600, 601])
        self.assertFalse(result["mastersDone"])

    def test_shared_hub_snapshot_uses_existing_issue_records(self):
        issue = {
            "number": 600, "author_association": "OWNER",
            "labels": [{"name": "studio-sheet"}],
            "body": BODY.replace("- [x] L6 Dock\n", ""),
        }
        desk = {"number":9,"labels":[{"name":"production-hold"}]}
        out = hub_snapshot([issue, desk])
        self.assertTrue(out["held"])
        self.assertEqual(out["orders"]["ST-01"]["issue"], 600)
        self.assertEqual(len(out["register"]["orders"]), 44)
        self.assertEqual(len(out["register"]["portfolio"]), 9)
        rework = out["artRework"]
        self.assertEqual(rework["total"], 65)
        self.assertEqual(rework["pending"], sum(r["status"] != "Art approved" for r in rework["rows"]))
        self.assertEqual(len({r["id"] for r in rework["rows"]}), 65)
        self.assertNotIn("L-01", {r["id"] for r in rework["rows"]})
        self.assertNotIn("B-01", {r["id"] for r in rework["rows"]})

    def test_usage_observed_for_live_orders_and_separate_costs(self):
        body = BODY.replace("[x] Cloud", "[ ] Cloud").replace("API calls: 34", "API calls: 0") + (
            "API responses: 0\nAPI errors: Unknown\nInput tokens: 600000\n"
            "Output tokens: 200000\nAgent working seconds: 180\n"
            "Work started UTC: 2026-12-16T12:00:00Z\nReported through UTC: 2026-12-16T12:05:00Z\n"
            "Cached input tokens: 100000\nInput USD per million: 3\n"
            "Cached input USD per million: 0.5\nOutput USD per million: 9\n"
            "API rate source: https://example.com/pricing\nArt review: Revisit later\n"
        )
        out = publish_status(ORDER, [report(body)], False)
        data = out["orders"]["ST-01"]
        self.assertEqual(data["art"], "Revisit later")
        self.assertEqual(data["telemetry"]["elapsedSeconds"], 300)
        self.assertEqual(data["telemetry"]["agentSeconds"], 180)
        self.assertIsNone(data["telemetry"]["apiErrors"])
        totals = out["usage"]
        self.assertEqual(totals["handedOff"], 0)
        self.assertEqual(totals["apiCalls"], 0)
        self.assertEqual(totals["coverage"]["apiCalls"], 1)
        self.assertEqual(totals["coverage"]["apiErrors"], 0)
        self.assertEqual(totals["estimatedUSD"], "3.35")
        self.assertEqual(totals["costUSD"], "0.13")

    def test_explicit_production_hold_is_not_counted_as_elapsed(self):
        body = ("Work started UTC: 2026-12-17T01:00:00Z\n"
                "Reported through UTC: 2026-12-17T02:00:00Z\n")
        self.assertEqual(receipt(body)["elapsedSeconds"], 3600)
        self.assertEqual(receipt(body + "Paused production seconds: 1800\n")["elapsedSeconds"], 1800)
        self.assertIsNone(receipt(body + "Paused production seconds: 3601\n")["elapsedSeconds"])
        self.assertIsNone(receipt(body + "Paused production seconds: Unknown\n")["elapsedSeconds"])

    def test_incomplete_rates_and_invalid_timestamp_are_unknown(self):
        s = receipt("Input tokens: 100\nOutput tokens: 30\n"
                    "Input USD per million: 3\nReported through UTC: 2026-02-30T12:00:00Z\n"
                    "Work started UTC: 2026-02-01T12:00:00Z\n")
        self.assertIsNone(s["estimatedUSD"])
        self.assertIsNone(s["elapsedSeconds"])
        self.assertIsNone(s["agentSeconds"])


class StudioDispatchTests(unittest.TestCase):
    def test_only_available_lanes_refill_and_master_goes_first(self):
        from datetime import datetime, timezone
        from studio_dispatch import next_claims
        now = datetime(2026, 12, 16, 11, 15, tzinfo=timezone.utc)
        queue = {"maxParallel": 2, "orders": [
            *ORDER, {"key": "ST-02", "kind":"signature"}, {"key":"ST-03","kind":"building"}]}
        status = publish_status(ORDER, [report()], False)
        status["mastersDone"] = False
        self.assertEqual([(o["key"], owner) for o, owner in next_claims(queue, status, now)],
                         [("ST-02", "Theo")])
        status["mastersDone"] = True
        self.assertEqual([(o["key"], owner) for o, owner in next_claims(queue, status, now)],
                         [("ST-03", "Theo")])
        status["held"]=True
        self.assertEqual(next_claims(queue,status,now),[])

    def test_low_or_stale_storage_does_not_allocate(self):
        from datetime import datetime, timezone
        from studio_dispatch import next_claims
        queue={"maxParallel":6,"orders":[*ORDER,{"key":"ST-02","kind":"building"}]}
        for body, hour in ((BODY.replace("16.500", "13.700"),11),(BODY,12)):
            status=publish_status(ORDER,[report(body)],False)
            now=datetime(2026,12,16,hour,15,tzinfo=timezone.utc)
            self.assertEqual(next_claims(queue,status,now),[])
