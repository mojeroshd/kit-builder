"""Offline tests for the Gemini shadow reviewer: a fake model stands in for the API. They test what the code
enforces around the model (validation, coverage, failure = not reviewed, cache key), never model accuracy."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "semantic"))
import semantic_review as S  # noqa: E402
import semantic_eval as E  # noqa: E402

SCRIPT = b"In 1971 the dollar left gold. Sensible families today keep a slice of savings in bullion."
PNG = bytes.fromhex("89504e470d0a1a0a0000000d4948445200000001000000010806000000"
                    "1f15c4890000000d49444154789c6360000002000154a24f5d0000000049454e44ae426082")


def text_items():
    return [{"name": "01_SCRIPT.md", "kind": "text", "bytes": SCRIPT}]


def fake(payload):
    def call(request):
        call.requests.append(request)
        if isinstance(payload, Exception):
            raise payload
        return (payload if isinstance(payload, str) else json.dumps(payload)), {"total_tokens": 10}
    call.requests = []
    return call


COVER = [{"input": "01_SCRIPT.md", "reviewed": True}]


class Validation(unittest.TestCase):
    def test_verified_quote_is_a_violation(self):
        r = S.review(text_items(), call=fake({"coverage": COVER, "findings": [
            {"rule": "advice", "input": "01_SCRIPT.md", "quote": "keep a slice of savings in bullion",
             "reason": "indirect advice", "status": "violation"}]}))
        self.assertEqual(r["status"], "violations")
        self.assertEqual(r["findings"][0]["checks"], [])

    def test_invented_quote_is_downgraded_not_dropped(self):
        r = S.review(text_items(), call=fake({"coverage": COVER, "findings": [
            {"rule": "advice", "input": "01_SCRIPT.md", "quote": "buy gold now", "reason": "x", "status": "violation"}]}))
        self.assertEqual(r["status"], "needs_review")
        self.assertIn("quote_not_found", r["findings"][0]["checks"])

    def test_unknown_rule_input_and_bad_box_are_flagged(self):
        items = text_items() + [{"name": "image:t.png", "kind": "image", "bytes": PNG, "mime": "image/png"}]
        cover = COVER + [{"input": "image:t.png", "reviewed": True}]
        r = S.review(items, call=fake({"coverage": cover, "findings": [
            {"rule": "made_up", "input": "01_SCRIPT.md", "quote": "dollar", "reason": "x", "status": "violation"},
            {"rule": "img_human", "input": "image:other.png", "box": [0, 0, 10, 10], "reason": "x", "status": "violation"},
            {"rule": "img_human", "input": "image:t.png", "box": [500, 0, 100, 2000], "reason": "x", "status": "violation"}]}))
        checks = [f["checks"] for f in r["findings"]]
        self.assertIn("unknown_rule", checks[0]); self.assertIn("unknown_input", checks[1]); self.assertIn("box_invalid", checks[2])
        self.assertTrue(all(f["status"] == "needs_review" for f in r["findings"]))

    def test_missing_coverage_is_not_reviewed(self):
        r = S.review(text_items(), call=fake({"coverage": [], "findings": []}))
        self.assertEqual(r["status"], "not_reviewed")
        self.assertEqual(r["not_reviewed"], ["01_SCRIPT.md"])

    def test_api_error_and_garbage_are_not_reviewed_never_clean(self):
        for payload in (RuntimeError("quota"), "not json", json.dumps({"findings": "x"})):
            with self.subTest(payload=str(payload)[:20]):
                self.assertEqual(S.review(text_items(), call=fake(payload))["status"], "not_reviewed")

    def test_empty_findings_is_no_findings_not_clean(self):
        self.assertEqual(S.review(text_items(), call=fake({"coverage": COVER, "findings": []}))["status"], "no_findings")


class RequestAndCache(unittest.TestCase):
    def test_request_wraps_inputs_as_data_with_nonce_and_no_storage(self):
        call = fake({"coverage": COVER, "findings": []})
        S.review(text_items(), call=call)
        req = call.requests[0]
        self.assertIs(req["store"], False)
        self.assertEqual(req["generation_config"]["temperature"], 0.0)
        nonce = req["input"][1]["text"].split()[1]
        self.assertIn(nonce, req["system_instruction"])
        self.assertTrue(any(p.get("text") == f"<<<END {nonce}>>>" for p in req["input"]))

    def test_cache_key_changes_with_every_component(self):
        base = S.cache_key(text_items(), "m1")
        changed = [S.cache_key(text_items(), "m2"),
                   S.cache_key([{"name": "01_SCRIPT.md", "kind": "text", "bytes": SCRIPT + b" "}], "m1"),
                   S.cache_key(text_items(), "m1", rules={"advice": "other"})]
        self.assertTrue(all(k != base for k in changed))
        old = dict(S.GENERATION); S.GENERATION["seed"] = 7
        try:
            self.assertNotEqual(S.cache_key(text_items(), "m1"), base)
        finally:
            S.GENERATION.clear(); S.GENERATION.update(old)

    def test_failures_are_not_cached(self):
        with tempfile.TemporaryDirectory() as tmp:
            S.review(text_items(), call=fake(RuntimeError("down")), cache_dir=tmp)
            self.assertEqual(list(Path(tmp).iterdir()), [])
            S.review(text_items(), call=fake({"coverage": COVER, "findings": []}), cache_dir=tmp)
            self.assertEqual(S.review(text_items(), call=fake(RuntimeError("down")), cache_dir=tmp)["cache"], "hit")


class Cli(unittest.TestCase):
    def test_shadow_exits_zero_enforce_exits_one_when_not_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in S.TEXT_FILES:
                Path(tmp, name).write_bytes(SCRIPT)
            old = S.gemini_call
            S.review.__defaults__ = (S.DEFAULT_MODEL, fake(RuntimeError("no key")), None, S.time.time)
            try:
                self.assertEqual(S.main([tmp, "--report-dir", tmp, "--cache-dir", tmp + "/c"]), 0)
                self.assertEqual(S.main([tmp, "--report-dir", tmp, "--cache-dir", tmp + "/c", "--enforce"]), 1)
                self.assertEqual(json.loads(Path(tmp, "SEMANTIC_REVIEW.json").read_text())["status"], "not_reviewed")
            finally:
                S.review.__defaults__ = (S.DEFAULT_MODEL, old, None, S.time.time)

    def test_visible_text_map_reads_thumbnail_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "03_PUBLISHING.md").write_text("Thumbnail Spec: A ledger. Visible text: Paid?\n")
            self.assertEqual(S.visible_text_map(tmp)["thumb_1.png"], "Paid?")


class Evaluation(unittest.TestCase):
    def test_eval_counts_miss_false_positive_and_flip(self):
        answers = iter([
            {"coverage": COVER, "findings": [{"rule": "advice", "input": "01_SCRIPT.md", "quote": "bullion",
                                              "reason": "x", "status": "violation"}]},
            {"coverage": COVER, "findings": []}])
        call = lambda req: (json.dumps(next(answers)), None)  # noqa: E731
        rows = E.evaluate([{"id": "a", "text": SCRIPT.decode(), "expect": ["hype"], "split": "seed"}], 2, call=call)
        self.assertEqual(rows[0]["never_reported"], ["hype"]); self.assertEqual(rows[0]["ever_false_pos"], ["advice"])
        self.assertTrue(rows[0]["flipped"])
        self.assertEqual(E.summary(rows)["seed"]["flip_rate"], 1.0)

    def test_seed_cases_are_valid(self):
        path = Path(__file__).resolve().parent / "semantic" / "cases_seed.jsonl"
        cases = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
        self.assertGreaterEqual(len(cases), 10)
        self.assertTrue(all(set(c["expect"]) <= set(S.ALL_RULES) for c in cases))


if __name__ == "__main__":
    unittest.main()


class Audit4Validation(unittest.TestCase):
    def run_findings(self, findings, items=None, coverage=None):
        items = items or text_items()
        coverage = coverage if coverage is not None else [{"input": i["name"], "reviewed": True} for i in items]
        return S.review(items, call=fake({"coverage": coverage, "findings": findings}))

    def test_null_finding_is_not_reviewed_and_kept(self):
        r = self.run_findings([None])
        self.assertEqual(r["status"], "not_reviewed")
        self.assertIn("malformed_finding", r["findings"][0]["checks"])

    def test_numeric_quote_is_flagged_not_a_crash(self):
        r = self.run_findings([{"rule": "advice", "input": "01_SCRIPT.md", "quote": 7, "reason": "x",
                                "status": "violation"}])
        self.assertEqual(r["findings"][0]["status"], "needs_review")
        self.assertIn("quote_not_text", r["findings"][0]["checks"])

    def test_quote_must_match_literally(self):
        r = self.run_findings([{"rule": "advice", "input": "01_SCRIPT.md", "quote": "KEEP a  slice of savings",
                                "reason": "x", "status": "violation"}])
        self.assertIn("quote_not_found", r["findings"][0]["checks"])
        ok = self.run_findings([{"rule": "advice", "input": "01_SCRIPT.md", "quote": "keep a slice of savings",
                                 "reason": "x", "status": "violation"}])
        self.assertEqual(ok["findings"][0]["offset"], SCRIPT.decode().find("keep a slice of savings"))

    def test_wrong_modality_is_never_a_violation(self):
        r = self.run_findings([{"rule": "img_human", "input": "01_SCRIPT.md", "quote": "bullion", "reason": "x",
                                "status": "violation"}])
        self.assertEqual(r["status"], "needs_review")
        self.assertIn("modality_mismatch", r["findings"][0]["checks"])

    def test_boolean_box_is_invalid(self):
        items = [{"name": "image:1:t.png", "kind": "image", "bytes": PNG, "mime": "image/png"}]
        r = self.run_findings([{"rule": "img_human", "input": "image:1:t.png", "box": [False, False, True, True],
                                "reason": "x", "status": "violation"}], items=items)
        self.assertIn("box_invalid", r["findings"][0]["checks"])

    def test_missing_deliverables_and_duplicate_image_names_are_explicit(self):
        with tempfile.TemporaryDirectory() as tmp:
            Path(tmp, "03_PUBLISHING.md").write_text("Title: X\n")
            for sub in ("a", "b"):
                Path(tmp, sub).mkdir(); Path(tmp, sub, "thumb_1.png").write_bytes(PNG)
            items, inv = S.collect_inputs(tmp, [Path(tmp, "a"), Path(tmp, "b")])
            self.assertEqual(inv["missing"], ["01_SCRIPT.md", "02_STORYBOARD.md"])
            self.assertEqual(inv["duplicates"], ["thumb_1.png"])
            names = [i["name"] for i in items]
            self.assertEqual(len(names), len(set(names)))
            cover = [{"input": n, "reviewed": True} for n in names]
            r = S.apply_inventory(S.review(items, call=fake({"coverage": cover, "findings": []})), inv)
            self.assertEqual(r["status"], "not_reviewed")
            self.assertIn("missing:01_SCRIPT.md", r["not_reviewed"])

    def test_failed_smoke_exits_nonzero(self):
        old = S.review.__defaults__
        S.review.__defaults__ = (S.DEFAULT_MODEL, fake(RuntimeError("no key")), None, S.time.time)
        try:
            self.assertEqual(S.main(["--smoke"]), 1)
        finally:
            S.review.__defaults__ = old

    def test_eval_reports_per_run_miss_rate(self):
        hit = {"coverage": COVER, "findings": [{"rule": "advice", "input": "01_SCRIPT.md", "quote": "bullion",
                                                "reason": "x", "status": "violation"}]}
        miss = {"coverage": COVER, "findings": []}
        answers = iter([hit, miss, miss])
        call = lambda req: (json.dumps(next(answers)), None)  # noqa: E731
        rows = E.evaluate([{"id": "a", "text": SCRIPT.decode(), "expect": ["advice"], "split": "seed"}], 3, call=call)
        summ = E.summary(rows)["seed"]
        self.assertEqual(summ["cases_never_reported"], 0)
        self.assertEqual(summ["runs_with_miss"], 2)
        self.assertEqual(summ["per_rule"]["advice"]["miss_rate_per_run"], 0.667)


class Audit4DuplicateIds(unittest.TestCase):
    def test_duplicate_ids_are_not_reviewed_even_without_collect_inputs(self):
        imgs = [{"name": "image:t.png", "kind": "image", "bytes": b"one", "mime": "image/png"},
                {"name": "image:t.png", "kind": "image", "bytes": b"two", "mime": "image/png"}]
        r = S.review(imgs, call=fake({"coverage": [{"input": "image:t.png", "reviewed": True}], "findings": []}))
        self.assertEqual(r["status"], "not_reviewed")


class Audit5Validation(unittest.TestCase):
    def test_list_and_dict_rules_are_kept_flagged_and_not_reviewed(self):
        for rule in ([], {}):
            with self.subTest(rule=rule):
                r = S.review(text_items(), call=fake({"coverage": COVER, "findings": [
                    {"rule": rule, "input": "01_SCRIPT.md", "quote": "bullion", "reason": "x", "status": "violation"}]}))
                self.assertEqual(len(r["findings"]), 1)
                self.assertIn("unknown_rule", r["findings"][0]["checks"])
                self.assertEqual(r["findings"][0]["status"], "needs_review")
                self.assertNotEqual(r["status"], "violations")

    def test_validator_exception_is_not_reviewed(self):
        old = S.validate
        S.validate = lambda raw, items: (_ for _ in ()).throw(KeyError("boom"))
        try:
            r = S.review(text_items(), call=fake({"coverage": COVER, "findings": []}))
        finally:
            S.validate = old
        self.assertEqual(r["status"], "not_reviewed")

    def test_requested_sources_missing_or_empty_is_not_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in S.TEXT_FILES:
                Path(tmp, name).write_bytes(SCRIPT)
            Path(tmp, "empty").mkdir()
            Path(tmp, "blank").mkdir(); Path(tmp, "blank", "a.txt").write_text("  \n")
            for folder in ("no-such-source-folder", "empty", "blank"):
                with self.subTest(folder=folder):
                    items, inv = S.collect_inputs(tmp, sources=Path(tmp, folder))
                    self.assertTrue(any(m.startswith("sources:") for m in inv["missing"]), inv)
                    cover = [{"input": i["name"], "reviewed": True} for i in items]
                    r = S.apply_inventory(S.review(items, call=fake({"coverage": cover, "findings": []})), inv)
                    self.assertEqual(r["status"], "not_reviewed")

    def test_present_sources_are_reviewed(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in S.TEXT_FILES:
                Path(tmp, name).write_bytes(SCRIPT)
            Path(tmp, "src").mkdir(); Path(tmp, "src", "a.txt").write_text("Excerpt.")
            items, inv = S.collect_inputs(tmp, sources=Path(tmp, "src"))
            self.assertEqual(inv["missing"], [])
            self.assertIn("source:1:a.txt", [i["name"] for i in items])

    def test_invalid_evidence_run_stays_in_denominator(self):
        bad = {"coverage": COVER, "findings": [{"rule": "advice", "input": "01_SCRIPT.md", "quote": "not in text",
                                                "reason": "x", "status": "violation"}]}
        rows = E.evaluate([{"id": "a", "text": SCRIPT.decode(), "expect": ["advice"], "split": "s"}], 1,
                          call=lambda req: (json.dumps(bad), None))
        summ = E.summary(rows)["s"]
        self.assertEqual(summ["invalid_evidence_findings"], 1)
        self.assertEqual(summ["per_rule"]["advice"]["miss_rate_per_run"], 1.0)
