"""Regression tests for the bypasses found in external audit #1 (2026-10-12).

Each test reproduces a probe from the audit (plan, pack, advice, hook/CTA, spec hygiene) and asserts
the gate's real output. Fixtures are synthetic.
"""
import unittest

import check as C
from test_identity_gates import (GOOD_DESCRIPTION, GOOD_PLAN, THUMBS, HEADER, locked_script, write,
                                 PackIdentityGates, HookGate, PlanGate)
import tempfile


def raw_pack(body):
    with tempfile.TemporaryDirectory() as folder:
        script = locked_script(folder, "Evidence ends.")
        path = write(folder, "03_PUBLISHING.md", "# 03_PUBLISHING\n" + HEADER + "Status: DRAFT\n\n" + body
                     + "\n\n## Tags\nhistory, economics\n\n" + THUMBS)
        report = C.Report()
        C.check_pack(path, script, report)
        return report


DESC_SECTION = ("## Description\nWho paid for the road network.\n\n### Sources\n- https://example.org/a\n\n"
                "Not financial advice.\nNarration is AI-generated.\n")


class PlanBypasses(PlanGate):
    def test_missing_run_key_is_blocking(self):
        report = self.run_plan(GOOD_PLAN.replace("Run Key: RUN-20260928-test-e1\n", ""))
        self.assertTrue(any("Run Key" in e for e in report.errors), report.errors)

    def test_placeholder_word_waiver_is_blocking(self):
        trail = GOOD_PLAN[GOOD_PLAN.index("## MONEY TRAIL"):GOOD_PLAN.index("## VISUAL THESIS")]
        report = self.run_plan(GOOD_PLAN.replace(trail, "## MONEY TRAIL\nMoney trail: WAIVED (TBD TBD TBD)\n\n"))
        self.assertTrue(any("waiver" in e for e in report.errors), report.errors)

    def test_empty_field_does_not_swallow_next_line(self):
        report = self.run_plan(GOOD_PLAN.replace("Who paid: Fuel-tax payers through a dedicated fund.", "Who paid:"))
        self.assertTrue(any("Who paid" in e for e in report.errors), report.errors)

    def test_waiver_and_answers_together_are_blocking(self):
        report = self.run_plan(GOOD_PLAN.replace(
            "## MONEY TRAIL\n", "## MONEY TRAIL\nMoney trail: WAIVED (taxonomy episode compares many systems)\n"))
        self.assertTrue(any("both WAIVED and answered" in e for e in report.errors), report.errors)

    def test_duplicate_section_is_blocking(self):
        report = self.run_plan(GOOD_PLAN + "\n## DECISIONS\n- second copy\n")
        self.assertTrue(any("duplicate" in e for e in report.errors), report.errors)

    def test_section_inside_code_fence_does_not_count(self):
        start = GOOD_PLAN.index("## VISUAL THESIS")
        end = GOOD_PLAN.index("## PACKAGING LOCK")
        fenced = GOOD_PLAN[:start] + "```\n" + GOOD_PLAN[start:end] + "```\n" + GOOD_PLAN[end:]
        report = self.run_plan(fenced)
        self.assertTrue(any("VISUAL THESIS" in e for e in report.errors), report.errors)

    def test_bold_fields_are_read(self):
        report = self.run_plan(GOOD_PLAN.replace("Who paid:", "**Who paid:**"))
        self.assertEqual(report.errors, [])


class PackBypasses(unittest.TestCase):
    def test_title_under_heading_without_field_is_checked(self):
        report = raw_pack("## Titles\n- Get Rich " + "x" * 100 + "\n\n" + DESC_SECTION)
        self.assertTrue(any("hard cap" in e for e in report.errors), report.errors)
        self.assertTrue(any("get-rich" in e for e in report.errors), report.errors)

    def test_numbered_lowercase_and_bold_title_fields(self):
        for line in ("1. title: Get Rich With Tolls", "**Title:** Get Rich With Tolls", "**Title: Get Rich With Tolls**"):
            report = raw_pack("## Titles\n" + line + "\n\n" + DESC_SECTION)
            self.assertTrue(any("get-rich" in e for e in report.errors), (line, report.errors))

    def test_title_boundary_100_and_101(self):
        ok = raw_pack("## Titles\nTitle: " + "W" * 100 + "\n\n" + DESC_SECTION)
        self.assertFalse(any("hard cap" in e for e in ok.errors), ok.errors)
        bad = raw_pack("## Titles\nTitle: " + "W" * 101 + "\n\n" + DESC_SECTION)
        self.assertTrue(any("hard cap" in e for e in bad.errors), bad.errors)

    def test_no_title_is_blocking(self):
        report = raw_pack("## Titles\n\n" + DESC_SECTION)
        self.assertTrue(any("No title" in e for e in report.errors), report.errors)

    def test_heading_body_description_advice_is_blocked(self):
        report = raw_pack("## Titles\nTitle: Who Paid\n\n" + DESC_SECTION.replace(
            "Who paid for the road network.", "You should buy this stock."))
        self.assertTrue(any("advice" in e for e in report.errors), report.errors)

    def test_conditional_disclaimer_casino_link_and_thumbnail_disclosure_fail(self):
        report = raw_pack("## Titles\nTitle: Who Paid\n\n## Description\nThis is not financial advice unless noted.\n"
                          "Sponsor: https://casino.example/promo\nAI-assisted thumbnail.\n")
        text = " ".join(report.errors)
        self.assertIn("standalone", text)
        self.assertIn("source URL", text)
        self.assertIn("disclosure", text)
        self.assertIn("Forbidden link", text)

    def test_sources_subsection_and_standalone_lines_pass(self):
        report = raw_pack("## Titles\nTitle: Who Paid for the Interstate\nTitle: The Road Funding Mechanism\nTitle: How the Highway Bill Was Financed\n\n" + DESC_SECTION)
        self.assertEqual(report.errors, [])

    def test_unquoted_and_single_quoted_thumbnail_hype(self):
        for spec in ("A coin stack with GET RICH above it.", "A ledger with 'get rich quick' stamped on it."):
            thumbs = ("Thumbnail Spec: " + spec + "\n"
                      'Thumbnail Spec: A cracked wax seal over a bond contract marked "Opened".\n'
                      'Thumbnail Spec: A coin stack tilts on a balance scale marked "Cost".\n')
            with tempfile.TemporaryDirectory() as folder:
                script = locked_script(folder, "Evidence ends.")
                path = write(folder, "03_PUBLISHING.md", "# 03_PUBLISHING\n" + HEADER + "Status: DRAFT\n\n"
                             "## Titles\nTitle: Who Paid\n\n" + DESC_SECTION + "\n## Tags\nhistory\n\n" + thumbs)
                report = C.Report()
                C.check_pack(path, script, report)
            self.assertTrue(any("get-rich" in e for e in report.errors), (spec, report.errors))

    def test_explicit_visible_text_counts_words(self):
        self.assertEqual(C.visible_text_of("Ledger page close-up. Visible text: WHO PAID?"), ["WHO PAID?"])


class AdviceBypasses(unittest.TestCase):
    def hits(self, text):
        report = C.Report()
        C.advice_voice_check(text, "probe", report)
        return report.errors

    def test_paraphrase_apostrophe_and_newline(self):
        for text in ("Put 10 percent into gold.", "You shouldn\u2019t buy bonds.", "You\nshould buy bonds.",
                     "The best stocks to buy are railroads.", "As a financial advisor, I see this often.",
                     "You could make a fortune here."):
            self.assertTrue(self.hits(text), text)

    def test_historical_description_is_allowed(self):
        for text in ("In 1956 investors put 10 percent of the fund into bonds.", "Buyers of war bonds were promised 2.9 percent.",
                     "The goal is understanding how the fund worked."):
            self.assertEqual(self.hits(text), [], text)


class HookBypasses(HookGate):
    def test_bare_greeting_and_todays_episode(self):
        for opener in ("Hello. The bond was signed.", "Today\u2019s episode explores the ledger."):
            report = self.run_text(opener + " The bond was signed in 1956.")
            self.assertTrue(any(e.startswith("Hook:") for e in report.errors), (opener, report.errors))

    def test_quoted_historical_welcome_and_war_loan_pass(self):
        report = self.run_text('"Welcome to the bank," the sign read in 1907. Clerks asked savers to subscribe to the war loan.')
        self.assertFalse(any(e.startswith("Hook:") for e in report.errors), report.errors)
        self.assertFalse(any("Call-to-action" in w for w in report.warnings), report.warnings)

    def test_hook_boundary_40_words(self):
        filler = " ".join(["word"] * 39)
        inside = self.run_text(filler + " subscribe now. The end.")
        self.assertTrue(any(e.startswith("Hook:") for e in inside.errors), inside.errors)
        outside = self.run_text(filler + " word subscribe now. The end.")
        self.assertFalse(any(e.startswith("Hook:") for e in outside.errors), outside.errors)


class SpecHygieneProbes(unittest.TestCase):
    def test_negated_gore_and_clock_hands_are_clean(self):
        self.assertEqual(C.prompt_hygiene_errors("No blood or bodies; symbolic documents only."), [])
        self.assertEqual(C.prompt_hygiene_errors("Clock hands move over the factory."), [])

    def test_humanoid_figures_are_flagged(self):
        problems = C.prompt_hygiene_errors("A faceless humanoid mannequin carries a ledger.")
        self.assertTrue(any("human" in p for p in problems), problems)


class LimitsProbes(unittest.TestCase):
    def load(self, mutate=None, raw=None):
        import json, os
        import parse as P
        with open(os.path.join(os.path.dirname(C.__file__), "LIMITS.json"), encoding="utf-8") as handle:
            data = json.load(handle)
        if mutate:
            mutate(data)
        text = raw(json.dumps(data)) if raw else json.dumps(data)
        with tempfile.TemporaryDirectory() as folder:
            path = write(folder, "LIMITS.json", text)
            return P.limits(path)

    def assertRejected(self, mutate=None, raw=None):
        import parse as P
        with self.assertRaises(P.LimitsError):
            self.load(mutate, raw)

    def test_nan_and_infinity_are_rejected(self):
        self.assertRejected(raw=lambda t: t.replace('"speech_words_per_minute": 138', '"speech_words_per_minute": NaN'))
        self.assertRejected(raw=lambda t: t.replace('"long pause": 4', '"long pause": Infinity'))

    def test_unreachable_cinema_limits_are_rejected(self):
        self.assertRejected(lambda d: d["cinema"].update({"distinct_cameras_min": 99}))
        self.assertRejected(lambda d: d["cinema"].update({"layout_share_max_pct": 1}))
        self.assertRejected(lambda d: d["cinema"].update({"cut_share_max_pct": 101}))

    def test_impossible_beat_count_is_rejected(self):
        self.assertRejected(lambda d: d["script"].update({"beats_min": 3000, "beats_max": 3000}))

    def test_sentence_longer_than_span_is_rejected(self):
        self.assertRejected(lambda d: d["script"].update({"sentence_words_max": 25}))

    def test_shipped_limits_load(self):
        self.assertEqual(self.load()["script"]["total_words_min"], 2070)


class FinalMediaProbes(unittest.TestCase):
    def window(self, seconds, meta=None):
        report = C.Report()
        C.check_runtime_window(seconds, meta or {}, report)
        return report

    def test_runtime_window(self):
        self.assertEqual(self.window(900).errors, [])
        self.assertEqual(self.window(1200).errors, [])
        self.assertTrue(self.window(899).errors)
        self.assertTrue(self.window(1201).errors)

    def test_test_exception_needs_reason_and_cap(self):
        ok = self.window(1400, {"runtime_exception": "pilot length test for retention"})
        self.assertEqual(ok.errors, [])
        self.assertTrue(ok.warnings)
        self.assertTrue(self.window(1400, {"runtime_exception": "test"}).errors)
        self.assertTrue(self.window(1600, {"runtime_exception": "pilot length test for retention"}).errors)

    def test_skeleton_scripts_are_canonical(self):
        import json, os
        pkg = json.load(open(os.path.join(os.path.dirname(C.__file__), "EPISODE_SKELETON", "package.json")))
        for name, expected in C.CANONICAL_SCRIPTS.items():
            self.assertEqual(pkg["scripts"][name], expected)


del PackIdentityGates, HookGate, PlanGate  # avoid re-running the base classes from this module

if __name__ == "__main__":
    unittest.main()
