"""Audit-3 (v4 re-audit) regression tests: the exact bypasses the auditor reproduced on v4, plus the
false positives they found. Standalone: no inherited test classes."""
import tempfile
import unittest
from pathlib import Path

import check as C
import parse as P
from test_audit2_gates import has, pack_report, plan_report, script_report, skeleton
from test_identity_gates import GOOD_DESCRIPTION, GOOD_PLAN, THUMBS


def thumb(first):
    return first + "\n" + THUMBS.split("\n", 1)[1]


def hook_errors(text):
    return [e for e in script_report(text).errors if e.startswith("Hook:")]


class NegationIsBounded(unittest.TestCase):
    def test_v4_bypasses_fail(self):
        for spec in ("Thumbnail Spec: No labels and show a human presenter.",
                     "Thumbnail Spec: Without captions, animate a human presenter.",
                     "Thumbnail Spec: No labels / show bloody corpses."):
            with self.subTest(spec=spec):
                self.assertTrue(pack_report(thumbs=thumb(spec)).errors, spec)

    def test_plain_negations_pass(self):
        for spec in ('Thumbnail Spec: No people, no faces; a ledger page marked "Paid?".',
                     'Thumbnail Spec: Never show a presenter; a ledger page marked "Paid?".'):
            with self.subTest(spec=spec):
                self.assertEqual(pack_report(thumbs=thumb(spec)).errors, [], spec)


class HiddenRunKey(unittest.TestCase):
    def test_indented_and_commented_run_key_is_not_a_header(self):
        for wrapped in ("    Run Key: RUN-20260928-test-e1\n", "<!--\nRun Key: RUN-20260928-test-e1\n-->\n",
                        "\tRun Key: RUN-20260928-test-e1\n"):
            with self.subTest(wrapped=wrapped):
                text = GOOD_PLAN.replace("Run Key: RUN-20260928-test-e1\n", wrapped)
                self.assertTrue(has(plan_report(text).errors, "Run Key header is required"))

    def test_header_parser_ignores_code_and_comments(self):
        self.assertEqual(P.header_fields("<!-- Run Key: X -->\n    Status: DRAFT\nRevision: 1\n"), {"Revision": "1"})


class CanonicalDisclosure(unittest.TestCase):
    def test_paraphrased_denials_fail(self):
        for line in ("Narration predates AI technology.",
                     "Narration is entirely recorded by people; AI only helped with research."):
            with self.subTest(line=line):
                desc = GOOD_DESCRIPTION.replace("Narration is AI-generated.", line)
                self.assertTrue(has(pack_report(description=desc).errors, "disclosure"))

    def test_canonical_forms_pass(self):
        for line in ("Narration is AI-generated, not human.", "AI-generated narration.",
                     "This video uses an AI-generated voice.", "Narrated by an AI voice."):
            with self.subTest(line=line):
                desc = GOOD_DESCRIPTION.replace("Narration is AI-generated.", line)
                self.assertEqual(pack_report(description=desc).errors, [], line)


class UrlHostParsing(unittest.TestCase):
    def test_userinfo_cannot_hide_the_host(self):
        for url in ("https://archive.org:x@casino.example.com/bonus", "https://imf.org:x@binance.com/trade"):
            with self.subTest(url=url):
                self.assertEqual(C.link_verdict(url), "err")
                desc = GOOD_DESCRIPTION.replace("https://example.org/primary-report", url)
                self.assertTrue(has(pack_report(description=desc).errors, "forbidden link"))

    def test_public_source_still_passes(self):
        self.assertIsNone(C.link_verdict("https://www.federalreserve.gov/monetarypolicy/loans.htm"))


class VisibleTextCues(unittest.TestCase):
    def test_unquoted_copy_outside_the_field_fails(self):
        for spec in ("Thumbnail Spec: A ledger page. Visible text: Paid?; a banner reads Bankrupt.",
                     "Thumbnail Spec: A ledger page. Visible text: Paid?; a banner reads Who profited from this contract."):
            with self.subTest(spec=spec):
                self.assertTrue(has(pack_report(thumbs=thumb(spec)).errors, "outside the 'visible text:'"))

    def test_field_alone_passes(self):
        spec = "Thumbnail Spec: A ledger page with one highlighted row. Visible text: Paid?"
        self.assertEqual(pack_report(thumbs=thumb(spec)).errors, [])


class QuotedHook(unittest.TestCase):
    def test_quoted_self_greetings_and_cta_fail(self):
        for line in ('"Hello, everyone." I said that just now.', "'Hello, everyone.' The ledger opens.",
                     '"Welcome back to the channel." The ledger opens.',
                     'The ledger opens. "Subscribe to Ledger and Time." The page turns.'):
            with self.subTest(line=line):
                self.assertTrue(hook_errors(line), line)

    def test_attributed_third_party_quotes_and_lookalikes_pass(self):
        for line in ("'Howdy, partner,' the banker said before opening the ledger.",
                     '"Welcome to the bank," the sign read in 1929.',
                     'In 1956 the president said, "Welcome to the new road." The ledger opens.',
                     "Hi-fi radios sold well in 1956. The ledger opens.",
                     "Greetings cards were taxed in 1956. The ledger opens."):
            with self.subTest(line=line):
                self.assertEqual(hook_errors(line), [], line)


class SyncTimingProps(unittest.TestCase):
    def sync_errors(self, element):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            scene.write_text(text.replace(line, line + "\n      " + element))
            report = C.Report()
            C.check_sync(str(root), report)
            return [e for e in report.errors if "<KineticNumber>" in e and "without a span anchor" in e]

    def test_anchor_in_string_or_text_prop_does_not_count(self):
        for element in ("<KineticNumber value=\"2\" start={0} data-proof=\"sync.at('1.1')\" />",
                        "<KineticNumber value=\"2\" start={0} title=\"sync.at('1.1')\" />",
                        "<KineticNumber value=\"2\" start={0} unit={String(sync.at('1.1'))} />"):
            with self.subTest(element=element):
                self.assertTrue(self.sync_errors(element), element)

    def test_anchor_in_timing_prop_counts(self):
        self.assertEqual(self.sync_errors("<KineticNumber value=\"2\" start={sync.at('1.1')} />"), [])


if __name__ == "__main__":
    unittest.main()
