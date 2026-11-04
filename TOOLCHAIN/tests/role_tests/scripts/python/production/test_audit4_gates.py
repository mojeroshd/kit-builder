"""Audit-4 (v5 re-audit) regression tests: B1-B4 gate bypasses and R1 false positive, with the auditor's inputs."""
import tempfile
import unittest

import check as C
import parse as P
from test_audit2_gates import has, pack_report, plan_report, script_report, skeleton
from test_audit3_gates import thumb
from test_identity_gates import GOOD_DESCRIPTION, GOOD_PLAN


def hook_errors(text):
    return [e for e in script_report(text).errors if e.startswith("Hook:")]


class B1MixedIndent(unittest.TestCase):
    def test_space_then_tab_is_code_not_header(self):
        for lead in (" \t", "  \t", "   \t", "\t"):
            with self.subTest(lead=repr(lead)):
                text = GOOD_PLAN.replace("Run Key: RUN-20260928-test-e1\n", lead + "Run Key: RUN-20260928-test-e1\n")
                self.assertTrue(has(plan_report(text).errors, "Run Key header is required"))

    def test_up_to_three_spaces_is_still_a_header(self):
        self.assertEqual(P.header_fields("   Run Key: X\n"), {"Run Key": "X"})


class B2EncodedHost(unittest.TestCase):
    def test_percent_encoded_and_full_width_hosts_fail(self):
        for url in ("https://%63asino.example.com/bonus", "https://%62inance.com/trade", "https://\uff43asino.com/x"):
            with self.subTest(url=url):
                desc = GOOD_DESCRIPTION.replace("https://example.org/primary-report", url)
                self.assertTrue(has(pack_report(description=desc).errors, "forbidden link"), url)

    def test_percent_in_path_of_a_public_source_is_fine(self):
        self.assertIsNone(C.link_verdict("https://www.loc.gov/item/2017%20report"))


class B3FirstPersonAttribution(unittest.TestCase):
    def test_first_person_and_according_to_me_fail(self):
        for line in ('I quietly said, "Hello, everyone." The ledger opens.',
                     'According to me, "Hello, everyone." The ledger opens.',
                     'We said, "Hello, everyone." The ledger opens.',
                     '"Hello, everyone," you said. The ledger opens.'):
            with self.subTest(line=line):
                self.assertTrue(hook_errors(line), line)

    def test_third_party_attribution_passes(self):
        for line in ('Then Eisenhower calmly said, "Hello, everyone." The ledger opens.',
                     '"Hello, everyone," said the mayor in 1956. The ledger opens.',
                     'According to the Times, "Welcome to the new road." The ledger opens.'):
            with self.subTest(line=line):
                self.assertEqual(hook_errors(line), [], line)


class B4EntryAnchor(unittest.TestCase):
    def sync_errors(self, element, tag):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            scene.write_text(text.replace(line, "      " + element))
            report = C.Report()
            C.check_sync(str(root), report)
            return [e for e in report.errors if f"<{tag}>" in e]

    def test_colour_only_anchor_does_not_time_the_value(self):
        errors = self.sync_errors("<CoinStack count={2} reveal={1} activeFrom={0} accentOn={f >= sync.at('1.1')} />",
                                  "CoinStack")
        self.assertTrue(any("without a span anchor" in e for e in errors), errors)

    def test_neutralised_anchor_expression_fails(self):
        for expr in ("0 * sync.at('1.1')", "sync.at('1.1') * 0", "Math.min(0, sync.at('1.1'))"):
            with self.subTest(expr=expr):
                errors = self.sync_errors(f"<KineticNumber value=\"2\" start={{{expr}}} />", "KineticNumber")
                self.assertTrue(errors, expr)

    def test_reveal_anchor_passes(self):
        element = ("<CoinStack count={2} reveal={ease.outCubic(sync.progress('1.1', 1.6))} activeFrom={0} "
                   "accentOn={sync.at('1.1', 0.5) <= f} />")
        self.assertFalse([e for e in self.sync_errors(element, "CoinStack") if "anchor" in e])


class R1TextFree(unittest.TestCase):
    def test_no_text_instructions_pass(self):
        for spec in ("Thumbnail Spec: A text-free coin stack. Visible text: Paid?",
                     "Thumbnail Spec: A coin stack with no lettering on the coins. Visible text: Paid?",
                     "Thumbnail Spec: A printed bond certificate beside a ledger. Visible text: Paid?"):
            with self.subTest(spec=spec):
                self.assertEqual(pack_report(thumbs=thumb(spec)).errors, [], spec)

    def test_positive_text_instructions_still_fail(self):
        for spec in ("Thumbnail Spec: A coin labelled 1956. Visible text: Paid?",
                     "Thumbnail Spec: A ledger. Visible text: Paid?; a sign saying Closed.",
                     "Thumbnail Spec: A ledger. Visible text: Paid?; the word Bankrupt across it."):
            with self.subTest(spec=spec):
                self.assertTrue(has(pack_report(thumbs=thumb(spec)).errors, "outside the 'visible text:'"), spec)


if __name__ == "__main__":
    unittest.main()
