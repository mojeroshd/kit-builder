"""Audit-2 regression tests (N1-N10). Standalone: no test classes are inherited, so the collected
count equals the methods in this file. Fixtures are synthetic; they test what the lexical gates can see."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import check as C
from test_identity_gates import GOOD_DESCRIPTION, GOOD_PLAN, HEADER, THUMBS, locked_script, pack, write

ROOT = Path(__file__).resolve().parent


def script_report(transcript):
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "01_SCRIPT.md")
        Path(path).write_text(
            "# 01_SCRIPT\n" + HEADER + "Spoken SHA-256: PENDING\nStatus: DRAFT\n\n## BEAT 1 - Test\n"
            f"### CHUNK 1\n#### TRANSCRIPT\n{transcript}\n", encoding="utf-8")
        report = C.Report()
        C.check_text(path, report)
        return report


def plan_report(text):
    with tempfile.TemporaryDirectory() as folder:
        report = C.Report()
        C.check_plan(write(folder, "00_PLAN.md", text), report)
        return report


def pack_report(text=None, **kwargs):
    with tempfile.TemporaryDirectory() as folder:
        script = locked_script(folder, "Evidence ends.")
        path = write(folder, "03_PUBLISHING.md", text if text is not None else pack(**kwargs))
        report = C.Report()
        C.check_pack(path, script, report)
        return report


def has(errors, *needles):
    blob = "\n".join(errors).lower()
    return all(n.lower() in blob for n in needles)


class N1Negation(unittest.TestCase):
    def test_negation_does_not_hide_a_later_human_request(self):
        for line in ("No dark palette, but show a human presenter at the desk.",
                     "Avoid red; instead use a news anchor reading the ledger.",
                     "Not a map, then cut to a presenter pointing at the chart."):
            with self.subTest(line=line):
                self.assertTrue(C.HUMAN_CHARACTER_TERMS.search(C.strip_negated(line)), C.strip_negated(line))

    def test_true_negations_still_pass(self):
        for line in ("No blood or bodies.", "No human figures, no faces.", "Never show a presenter."):
            with self.subTest(line=line):
                self.assertFalse(C.HUMAN_CHARACTER_TERMS.search(C.strip_negated(line)), C.strip_negated(line))


class N2PlanStructure(unittest.TestCase):
    def test_fenced_run_key_is_not_read(self):
        text = GOOD_PLAN.replace("Run Key: RUN-20260928-test-e1\n", "```\nRun Key: RUN-20260928-test-e1\n```\n")
        self.assertTrue(plan_report(text).errors)

    def test_duplicate_run_key_fails(self):
        text = GOOD_PLAN.replace("Run Key: RUN-20260928-test-e1\n",
                                 "Run Key: RUN-20260928-test-e1\nRun Key: RUN-20260928-test-e2\n")
        self.assertTrue(has(plan_report(text).errors, "duplicate"))

    def test_duplicate_money_field_fails(self):
        text = GOOD_PLAN.replace("Who profited:", "Who paid: Someone else.\nWho profited:")
        self.assertTrue(has(plan_report(text).errors, "who paid"))

    def test_repeated_placeholder_is_missing(self):
        text = GOOD_PLAN.replace("Contractors and suburban landowners.", "TBD TBD")
        self.assertTrue(plan_report(text).errors)

    def test_indented_headings_up_to_three_spaces_pass(self):
        text = GOOD_PLAN.replace("## MONEY TRAIL", "   ## MONEY TRAIL")
        self.assertEqual(plan_report(text).errors, [])

    def test_four_space_heading_is_code_not_a_section(self):
        text = GOOD_PLAN.replace("## MONEY TRAIL", "    ## MONEY TRAIL")
        self.assertTrue(plan_report(text).errors)


class N3Disclosure(unittest.TestCase):
    def test_negative_disclosure_fails(self):
        desc = GOOD_DESCRIPTION.replace("Narration is AI-generated.", "Narration is not AI-generated.")
        self.assertTrue(has(pack_report(description=desc).errors, "disclosure"))

    def test_two_descriptions_fail(self):
        text = pack().replace("## Tags", "## Description\n" + GOOD_DESCRIPTION + "\n\n## Tags")
        self.assertTrue(has(pack_report(text).errors, "description"))


class N7Links(unittest.TestCase):
    def test_public_institution_loan_page_passes(self):
        desc = GOOD_DESCRIPTION.replace("https://example.org/primary-report",
                                        "https://www.federalreserve.gov/monetarypolicy/loans.htm")
        self.assertEqual(pack_report(description=desc).errors, [])

    def test_promo_links_fail(self):
        for url in ("https://best-casino.example.com/bonus", "https://example.com/?ref=ledger"):
            with self.subTest(url=url):
                desc = GOOD_DESCRIPTION.replace("Source: https://example.org/primary-report.",
                                                f"Source: https://example.org/primary-report. Offer: {url}")
                report = pack_report(description=desc)
                self.assertTrue(report.errors or report.warnings, url)


class N8VisibleText(unittest.TestCase):
    def test_visible_text_field_conflicting_with_quoted_copy_fails(self):
        spec = ('Thumbnail Spec: A ledger page with one highlighted row, Visible text: Paid?; '
                'a banner reads "Bankrupt".\n')
        report = pack_report(thumbs=spec + THUMBS.split("\n", 1)[1])
        self.assertTrue(has(report.errors, "visible text"), report.errors)


class N9HookAndCta(unittest.TestCase):
    def test_quoted_greeting_is_still_a_greeting(self):
        for line in ('"Welcome back to the channel." The ledger opens.', '"Hello, everyone." I said that just now.'):
            with self.subTest(line=line):
                self.assertTrue(any(e.startswith("Hook:") for e in script_report(line).errors), line)

    def test_attributed_historical_quote_passes(self):
        report = script_report('In 1956 the president said, "We must build roads for defence." The ledger opens.')
        self.assertFalse(any("hook" in e.lower() or "greeting" in e.lower() for e in report.errors), report.errors)

    def test_welcome_as_a_noun_passes(self):
        report = script_report("Welcome was printed across the toll booth in 1956. The ledger opens.")
        self.assertFalse(any("greeting" in e.lower() or "hook" in e.lower() for e in report.errors), report.errors)

    def test_channel_subscribe_is_a_cta(self):
        for line in ("The ledger opens. Subscribe to Ledger and Time.",
                     'The ledger opens. "Subscribe to Ledger and Time." The page turns.'):
            with self.subTest(line=line):
                self.assertTrue(any(e.startswith("Hook:") for e in script_report(line).errors), line)

    def test_war_loan_subscription_is_history(self):
        report = script_report("The ledger opens. Citizens were urged to subscribe to the war loan in 1917.")
        self.assertFalse(any("subscribe" in e.lower() or "cta" in e.lower() for e in report.errors), report.errors)

    def test_full_width_and_zero_width_hype_is_normalised(self):
        for title in ("ＲＩＳＫ-ＦＲＥＥ Roads of 1956", "Risk-fr\u200bee Roads of 1956"):
            with self.subTest(title=title):
                report = pack_report(title=title)
                self.assertTrue(has(report.errors, "packaging"), (title, report.errors))

    def test_purchase_imperative_is_advice(self):
        self.assertTrue(has(script_report("The ledger opens. Purchase an index ETF before the next budget.").errors,
                            "advice"))


def skeleton(tmp):
    root = Path(tmp) / "04_REMOTION_EPISODE"
    shutil.copytree(ROOT / "EPISODE_SKELETON", root, ignore=shutil.ignore_patterns("node_modules"))
    return root


def remotion_errors(root, final=False):
    report = C.Report()
    C.check_remotion(str(root), None, report, final=final)
    return report.errors


class N5RemotionValues(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = skeleton(self.tmp.name)
        self.data = self.root / "src" / "data"

    def tearDown(self):
        self.tmp.cleanup()

    def edit_json(self, path, change):
        value = json.loads(path.read_text())
        change(value)
        path.write_text(json.dumps(value))

    def test_final_props_with_draft_quality_fail(self):
        self.edit_json(self.root / "props.final.json", lambda v: v.update(quality="draft"))
        self.assertTrue(has(remotion_errors(self.root, final=True), "draft quality"))

    def test_meta_fps_zero_and_negative_width_fail(self):
        self.edit_json(self.data / "meta.json", lambda v: v.update(fps=0, width=-1920))
        errors = remotion_errors(self.root)
        self.assertTrue(has(errors, "fps must be a whole number"), errors)
        self.assertTrue(has(errors, "width must be an even whole number"), errors)

    def test_per_window_grade_outside_vocabulary_fails(self):
        def change(v):
            first = next(iter(v["windows"].values()))
            first["grade"] = "cyber"
            first["letterbox"] = "yes"
        self.edit_json(self.data / "cinema.json", change)
        errors = remotion_errors(self.root)
        self.assertTrue(has(errors, "grade = 'cyber'"), errors)
        self.assertTrue(has(errors, "letterbox must be true or false"), errors)


class N10SyncAnchor(unittest.TestCase):
    def test_anchor_only_in_a_data_attribute_does_not_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            text = text.replace(line, "      <CoinStack position={[0.4, 0, -1.2]} count={20} "
                                      "reveal={P(f, 0, 30)} data-proof={sync.at('1.1')} />")
            scene.write_text(text)
            report = C.Report()
            C.check_sync(str(root), report)
            self.assertTrue(any("CoinStack" in e and "without a span anchor" in e for e in report.errors),
                            report.errors)

    def test_untouched_template_coinstack_is_anchored(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = C.Report()
            C.check_sync(str(skeleton(tmp)), report)
            self.assertFalse(any("CoinStack" in e for e in report.errors), report.errors)


class FinalReportName(unittest.TestCase):
    def test_final_gate_writes_its_own_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            subprocess.run([sys.executable, str(ROOT / "check.py"), "remotion", str(root), "--final",
                            "--report-dir", tmp], cwd=tmp, capture_output=True, text=True, timeout=60)
            self.assertTrue((Path(tmp) / "GATE_REMOTION_FINAL.json").is_file())
            self.assertFalse((Path(tmp) / "GATE_REMOTION.json").is_file())


if __name__ == "__main__":
    unittest.main()
