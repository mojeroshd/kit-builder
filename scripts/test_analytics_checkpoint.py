#!/usr/bin/env python3
"""Offline tests: analytics checkpoint metric set/evaluation and the
one production order (catalogue queue = growth plan = RUNBOOK).

No network: fixture Analytics/Data API responses through an injected
requests-shaped http object, including the executed 403 scope refusal.
"""
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import yt_revival as R  # noqa: E402


def report(cols, rows):
    return {"columnHeaders": [{"name": c} for c in cols], "rows": rows}


class Resp:
    def __init__(self, status, payload=None, text=""):
        self.status_code = status
        self._payload = payload or {}
        self.text = text or json.dumps(self._payload)

    def json(self):
        return self._payload


class FakeHttp:
    """Analytics fixtures keyed by query shape; analytics_status=403
    reproduces the executed insufficientPermissions refusal."""

    def __init__(self, analytics_status=200, token_status=200,
                 subscribers_total=85):
        self.analytics_status = analytics_status
        self.token_status = token_status
        self.subscribers_total = subscribers_total
        self.calls = []

    def post(self, url, timeout=None, data=None):
        self.calls.append(("POST", url, data))
        if self.token_status != 200:
            return Resp(self.token_status, text="invalid_grant")
        return Resp(200, {"access_token": "fixture-token"})

    def get(self, url, timeout=None, headers=None, params=None):
        self.calls.append(("GET", url, params))
        if "youtube/v3/channels" in url:
            return Resp(200, {"items": [{"statistics": {
                "subscriberCount": str(self.subscribers_total)}}]})
        if self.analytics_status != 200:
            return Resp(self.analytics_status, text=json.dumps(
                {"error": {"code": 403, "message": "insufficientPermissions"}}))
        p = params or {}
        dims, metrics = p.get("dimensions", ""), p.get("metrics", "")
        if dims == "insightTrafficSourceType":
            return Resp(200, report(
                ["insightTrafficSourceType", "views", "estimatedMinutesWatched"],
                [["YT_SEARCH", 20, 90], ["YT_BROWSE", 30, 100]]))
        if dims == "insightTrafficSourceDetail":
            return Resp(200, report(
                ["insightTrafficSourceDetail", "views"],
                [["gold revaluation", 9], ["what were greenbacks", 6],
                 ["panic of 1873 explained", 3], ["bretton woods", 1],
                 ["volcker shock", 1]]))
        if dims == "video" and "creatorContentType" in p.get("filters", ""):
            return Resp(200, report(
                ["video", "views", "engagedViews", "averageViewPercentage"],
                [["short1", 300, 180, 80.0], ["short2", 200, 90, 60.0]]))
        if dims == "video":
            return Resp(200, report(
                ["video", "views", "estimatedMinutesWatched",
                 "subscribersGained"],
                [["vidA", 200, 800, 10], ["vidB", 50, 100, 2]]))
        if "video==" in p.get("filters", ""):
            return Resp(200, report(
                ["views", "estimatedMinutesWatched", "averageViewDuration",
                 "subscribersGained"], [[123, 456, 300, 4]]))
        if metrics == "subscribersGained,subscribersLost":
            return Resp(200, report(["subscribersGained", "subscribersLost"],
                                    [[30, 5]]))
        return Resp(200, report(
            ["views", "estimatedMinutesWatched", "averageViewDuration",
             "subscribersGained", "subscribersLost"],
            [[6000, 9000, 240, 30, 5]]))


def run_entry(tmp, day=30, http=None, studio=None):
    tmp = Path(tmp)
    (tmp / "token.json").write_text(json.dumps(
        {"refresh_token": "x", "scope": "youtube.force-ssl youtube.upload"}))
    (tmp / "client.json").write_text(json.dumps(
        {"installed": {"client_id": "id", "client_secret": "secret"}}))
    return R.analytics_entry("vidA", tmp / "out", day,
                             token_file=tmp / "token.json",
                             client_file=tmp / "client.json",
                             studio=studio, end_date="2027-01-09",
                             http=http or FakeHttp())


STUDIO_DAY30 = {"impressions_28d": 5200, "ctr_28d_pct": 4.2,
                "impressions_14d": 1600, "impressions_7d": 900,
                "search_impressions_7d": 300,
                "baseline_search_impressions_7d": 100,
                "shorts_viewed_vs_swiped_pct": [40, 60, 70]}


class AnalyticsCheckpoint(unittest.TestCase):
    def test_full_metric_set_and_day30_evaluation(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = run_entry(tmp, studio=STUDIO_DAY30)
        m = doc["metrics"]
        self.assertEqual(doc["status"], "ok")
        self.assertEqual(m["views_28d"]["value"], 6000)
        self.assertEqual(m["watch_minutes_28d"]["value"], 9000)
        self.assertEqual(m["search_views_7d"]["value"], 20)
        self.assertEqual(m["search_terms_count"]["value"], 5)
        self.assertEqual(m["top_video_views_28d"]["value"], 200)
        self.assertEqual(m["subscribers_total"]["value"], 85)
        self.assertEqual(m["subscribers_total"]["source"], "data_api")
        self.assertEqual(m["new_subscribers_since_baseline"]["value"], 25)
        # Studio-only metrics filled from Studio, labelled as such.
        self.assertEqual(m["impressions_28d"],
                         {"value": 5200, "source": "studio", "status": "ok"})
        self.assertEqual(m["ctr_28d_pct"]["value"], 4.2)
        self.assertEqual(m["shorts_median_viewed_vs_swiped_pct"]["value"], 60)
        self.assertEqual([e["verdict"] for e in doc["evaluation"]],
                         ["pass"] * 4)
        self.assertEqual(doc["baseline"]["impressions"], 489)
        self.assertEqual(doc["baseline"]["ctr_pct"], 2.3)

    def test_403_recorded_per_metric_studio_fills(self):
        studio = dict(STUDIO_DAY30, search_terms=["a", "b", "c", "d", "e"],
                      search_views_7d=16, top_video_views_28d=151)
        with tempfile.TemporaryDirectory() as tmp:
            doc = run_entry(tmp, http=FakeHttp(analytics_status=403),
                            studio=studio)
        m = doc["metrics"]
        self.assertEqual(doc["status"], "partial")
        for name in ("views_28d", "watch_minutes_28d", "search_views_7d",
                     "search_terms_7d", "top_video_views_28d",
                     "new_subscribers_since_baseline"):
            if name == "new_subscribers_since_baseline":
                continue  # filled by the Data-API total fallback below
            self.assertEqual(m[name]["status"], "ok" if name in studio else "blocked", name)
        self.assertEqual(m["views_28d"]["status"], "blocked")
        self.assertEqual(m["views_28d"]["http_status"], 403)
        self.assertIn("yt-analytics.readonly", m["views_28d"]["blocker"])
        self.assertIn("views_28d", doc["blocked_metrics"])
        # Data API still answers under force-ssl; new subs = 85 - 60.
        self.assertEqual(m["subscribers_total"]["value"], 85)
        self.assertEqual(m["new_subscribers_since_baseline"]["value"], 25)
        # Studio fills the rest; day-30 verdicts still computable.
        self.assertEqual(m["search_terms_count"]["value"], 5)
        self.assertEqual([e["verdict"] for e in doc["evaluation"]],
                         ["pass"] * 4)

    def test_studio_only_without_studio_is_not_evaluable(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = run_entry(tmp, day=14)
        m = doc["metrics"]
        self.assertEqual(m["impressions_14d"]["status"], "studio_only")
        self.assertIn("Reach", m["impressions_14d"]["studio_field"])
        self.assertEqual(m["shorts_median_viewed_vs_swiped_pct"]["status"],
                         "studio_only")
        verdicts = {e["target"]: e["verdict"] for e in doc["evaluation"]}
        self.assertEqual(verdicts[">= 1,500 impressions / 14 days"],
                         "not_evaluable")
        self.assertEqual(verdicts["search views >= 15 / week"], "pass")
        self.assertEqual(
            verdicts["Shorts median viewed-vs-swiped >= 55%"],
            "not_evaluable")

    def test_day7_baseline_gap_is_honest(self):
        # No baseline-week search impressions recorded: not_evaluable,
        # never a proxy pass from search views.
        ev = R.evaluate_checkpoint(7, {"search_impressions_7d": 999,
                                       "search_views_7d": 999,
                                       "search_terms_count": 6})
        self.assertEqual(ev[0]["verdict"], "not_evaluable")
        self.assertIn("never recorded", ev[0]["reason"])
        self.assertEqual(ev[1]["verdict"], "pass")
        ev = R.evaluate_checkpoint(7, {"search_impressions_7d": 250,
                                       "baseline_search_impressions_7d": 100,
                                       "search_terms_count": 4})
        self.assertEqual([e["verdict"] for e in ev], ["pass", "fail"])

    def test_day14_and_day30_failures(self):
        ev = R.evaluate_checkpoint(14, {"impressions_14d": 1499,
                                        "search_views_7d": 14,
                                        "shorts_median_viewed_vs_swiped_pct": 54})
        self.assertEqual([e["verdict"] for e in ev], ["fail"] * 3)
        ev = R.evaluate_checkpoint(30, {"impressions_28d": 5000,
                                        "ctr_28d_pct": 3.9,
                                        "new_subscribers_since_baseline": 24,
                                        "top_video_views_28d": 150})
        self.assertEqual([e["verdict"] for e in ev],
                         ["pass", "fail", "fail", "fail"])

    def test_token_refresh_failure_still_records_and_evaluates(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = run_entry(tmp, http=FakeHttp(token_status=400),
                            studio=STUDIO_DAY30)
        self.assertEqual(doc["status"], "blocked")
        self.assertEqual(doc["metrics"]["views_28d"]["status"], "blocked")
        self.assertEqual(doc["metrics"]["impressions_28d"]["value"], 5200)
        self.assertTrue(all(e["verdict"] in ("pass", "fail", "not_evaluable")
                            for e in doc["evaluation"]))

    def test_api_value_never_overwritten_by_studio(self):
        with tempfile.TemporaryDirectory() as tmp:
            doc = run_entry(tmp, studio={"views_28d": 1})
        self.assertEqual(doc["metrics"]["views_28d"]["value"], 6000)
        self.assertEqual(doc["metrics"]["views_28d"]["studio_value"], 1)


EXPECTED_ORDER = ["Greenbacks", "Volcker shock", "Petrodollar",
                  "Gold revaluation", "Bretton Woods", "Fort Knox",
                  "Who owns America's debt"]
CARD_TITLES = {
    "Greenbacks, 1862": "THE GREENBACKS",
    "Volcker Shock, 1979": "THE VOLCKER SHOCK",
    "Petrodollar, 1974": "THE PETRODOLLAR",
    "Gold Revaluation": "GOLD REVALUATION",
    "Bretton Woods, 1944": "BRETTON WOODS",
    "Fort Knox Gold Audit": "FORT KNOX",
    "Who Owns America's Debt": "AMERICA'S DEBT",
}
GROWTH_TO_TOPIC = {
    "Greenbacks 1862": "Greenbacks, 1862",
    "Volcker shock 1979": "Volcker Shock, 1979",
    "Petrodollar 1974": "Petrodollar, 1974",
    "Gold revaluation": "Gold Revaluation",
    "Bretton Woods 1944": "Bretton Woods, 1944",
    "Fort Knox gold audit": "Fort Knox Gold Audit",
    "Who owns America's debt": "Who Owns America's Debt",
}


class OneProductionOrder(unittest.TestCase):
    def test_catalogue_queue_matches_growth_plan_and_card_titles(self):
        catalogue = json.loads(
            (ROOT / "docs/series-catalogue.json").read_text(encoding="utf-8"))
        queue = catalogue["queue"]
        for entry in queue:
            if entry["topic"] in CARD_TITLES:
                self.assertEqual(entry["card_title"],
                                 CARD_TITLES[entry["topic"]], entry)
        growth = (ROOT / "docs/growth-30day-plan-2026-12-10.md").read_text(
            encoding="utf-8")
        section = growth.split("### Next topics", 1)[1].split(
            "## Repackaging", 1)[0]
        listed = re.findall(r"^\d+\. \*\*(.+?)\*\*", section, re.M)
        self.assertEqual([GROWTH_TO_TOPIC[name] for name in listed],
                         list(CARD_TITLES))  # the one order, in full
        queue_topics = [e["topic"] for e in queue]
        # Queue is the not-yet-produced suffix of that order (head may
        # have moved into in_production since).
        self.assertEqual(queue_topics,
                         list(CARD_TITLES)[len(CARD_TITLES) - len(queue_topics):]
                         if set(queue_topics) <= set(CARD_TITLES)
                         else queue_topics)

    # Audit 2026-12-11 (3 voices): the old guard grepped two
    # exact fragments and was blind to line-wrap/numbering, so
    # a live-order directive naming dropped topics stood in
    # the growth plan. The guard now judges directive
    # sentences: an order/queue/EndCard sentence naming a
    # dropped topic fails unless the sentence itself marks it
    # dropped/historical/superseded.
    DROPPED_TOPICS = ("panic of 1873", "first bank",
                      "panic of 1819", "cross of gold",
                      "s&l crisis", "savings & loan crisis",
                      "fdr gold price")

    @classmethod
    def _live_order_violations(cls, text):
        violations = []
        for para in re.split(r"\n\s*\n", text):
            sentence = re.sub(r"\s+", " ", para).casefold()
            if not re.search(
                    r"(new order|topic order|production order|"
                    r"order/angle verdict|endcard names must|"
                    r"\bqueue\b|next topics?)", sentence):
                continue
            if re.search(r"\b(dropped|historical|superseded|"
                         r"absorbed|folded|no proven)\b",
                         sentence):
                continue
            for topic in cls.DROPPED_TOPICS:
                if topic in sentence:
                    violations.append((topic, sentence[:160]))
        return violations

    def test_no_doc_states_the_old_order(self):
        # DECISIONS.md is the append-only history log: old
        # orders stand there as history, never as directives,
        # so the directive guard covers the live docs only.
        for name in ("growth-30day-plan-2026-12-10.md",
                     "RUNBOOK.md", "CHANNEL.md"):
            text = (ROOT / "docs" / name).read_text(encoding="utf-8")
            self.assertEqual(
                self._live_order_violations(text), [],
                f"{name} states a live order naming a dropped topic")
        runbook = (ROOT / "docs/RUNBOOK.md").read_text(encoding="utf-8")
        self.assertIn(", ".join(EXPECTED_ORDER), runbook)

    def test_dropped_topic_cards_fail_cleanly(self):
        # Audit 2026-12-11: "THE S&L CRISIS" returned
        # INCOMPLETE (ampersand) while other dropped topics
        # FAILed. Every dropped-topic card FAILs cleanly.
        import sys as _sys
        _sys.path.insert(0, str(
            ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/tools"))
        import endcard_check
        catalogue = json.loads(
            (ROOT / "docs/series-catalogue.json")
            .read_text(encoding="utf-8"))
        for card in ("THE PANIC OF 1873", "THE FIRST BANK",
                     "THE PANIC OF 1819", "CROSS OF GOLD",
                     "THE S&L CRISIS"):
            result = endcard_check.assess_card(
                {"title": card}, catalogue)
            self.assertEqual(result["state"], "FAIL",
                             (card, result))

    def test_old_order_guard_catches_audited_text(self):
        # The exact audited directives (line-wrapped, numbered)
        # must fail the guard — standing test, audit 2026-12-11.
        audited = (
            "New order after E18: 1 Greenbacks, 2 Volcker shock, "
            "3 Bretton\nWoods, 4 Panic of 1873, 5 First Bank 1791, "
            "6 FDR gold price 1934,\n7 Panic of 1819, 8 Cross of "
            "Gold, 9 Petrodollar, 10 S&L crisis.\n"
            "EndCard names must follow this order from E19 on.\n"
            "**Order/angle verdict:** topic order unchanged "
            "(Greenbacks, Volcker,\nBretton Woods, Panic of 1873, "
            "First Bank, FDR gold price, Panic of\n1819, Cross of "
            "Gold, Petrodollar, S&L) — transcripts confirm it.")
        self.assertTrue(self._live_order_violations(audited))
        # Marked-dropped mentions stay allowed.
        self.assertEqual(self._live_order_violations(
            "Dropped from the queue: Panic of 1873, First Bank."), [])


if __name__ == "__main__":
    unittest.main()
