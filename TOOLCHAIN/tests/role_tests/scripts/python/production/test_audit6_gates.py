"""Audit-6 (v7 re-audit) regression tests: JSX spread / duplicate timing prop in sync components,
and the stop-word bypass in hidden-copy detection (lowercase copy outside 'Visible text:')."""
import json
import tempfile
import unittest

import check as C
from test_audit2_gates import pack_report, skeleton
from test_audit3_gates import thumb
import test_autonomous_workflow as W

NAMES = W.NAMES

OVERRIDE = "const override: {reveal?: number} = JSON.parse('{\"reveal\":1}');"
ANCHOR = "reveal={ease.outCubic(sync.progress('1.1', 1.6))}"


class SpreadOverride(unittest.TestCase):
    def errors(self, element, tag="CoinStack", declare=None):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            if declare:
                text = text.replace("const sync = useSync(props);", "const sync = useSync(props);\n  " + declare)
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            scene.write_text(text.replace(line, "      " + element))
            report = C.Report()
            C.check_sync(str(root), report)
            return [e for e in report.errors if f"<{tag}>" in e or "cannot be parsed" in e]

    def test_spread_and_duplicate_fail(self):
        cases = {
            "spread after the anchor": (f"<CoinStack count={{2}} {ANCHOR} {{...override}} />", "CoinStack", OVERRIDE, "spread"),
            "spread before the anchor": (f"<CoinStack {{...override}} count={{2}} {ANCHOR} />", "CoinStack", OVERRIDE, "spread"),
            "spread with spaces": (f"<CoinStack count={{2}} {ANCHOR} {{ ...override }} />", "CoinStack", OVERRIDE, "spread"),
            "KineticNumber with rest": ("<KineticNumber value={5} start={sync.at('1.1')} {...rest} />", "KineticNumber", None, "spread"),
            "duplicate reveal": (f"<CoinStack count={{2}} {ANCHOR} reveal={{1}} />", "CoinStack", None, "2 times"),
        }
        for name, (element, tag, declare, needle) in cases.items():
            with self.subTest(case=name):
                errors = self.errors(element, tag, declare)
                self.assertTrue(any(needle in e for e in errors), errors)

    def test_clean_element_and_commented_spread_pass(self):
        for name, element in (("no spread", f"<CoinStack count={{2}} {ANCHOR} />"),
                              ("spread in a comment", f"<CoinStack count={{2}} {ANCHOR} /* {{...override}} */ />")):
            with self.subTest(case=name):
                self.assertEqual(self.errors(element), [])


class StopWordCopy(unittest.TestCase):
    def errors(self, spec):
        return pack_report(thumbs=thumb("Thumbnail Spec: " + spec)).errors

    def test_hidden_copy_after_stop_words_fails(self):
        for spec in ("A ledger page. Visible text: Paid?; the words for sale to the highest bidder across the page.",
                     "A ledger page. Visible text: Paid?; the text in debt we trust across the page.",
                     "A ledger page. Visible text: Paid?; the words FOR SALE TO THE HIGHEST BIDDER across the page.",
                     "A ledger page. Visible text: Paid?; the text on the coins stays blank and the words for sale across the page."):
            with self.subTest(spec=spec):
                self.assertTrue(any("outside the 'Visible text:'" in e for e in self.errors(spec)), spec)

    def test_absence_and_text_free_wording_passes(self):
        for spec in ("A ledger page. Visible text: Paid?; the text on the coins stays blank.",
                     "A ledger page; the text on the coins stays blank. Visible text: Paid?",
                     "A ledger page. Visible text: Paid?; the label of the old jar is illegible.",
                     "A printed bond certificate beside a ledger. Visible text: Paid?",
                     "A text-free coin stack. Visible text: Paid?"):
            with self.subTest(spec=spec):
                self.assertEqual(self.errors(spec), [], spec)


class FullChain(unittest.TestCase):
    """Real check.py text (stamped) then check.py all, on the AutonomousWorkflowTests fixture (reused, not inherited,
    so its own tests are not collected twice)."""
    setUp = W.AutonomousWorkflowTests.setUp
    gate = W.AutonomousWorkflowTests.gate
    edit = W.AutonomousWorkflowTests.edit
    FIRST = 'A sealed folder beside a balance scale with the word "Evidence" above.'

    def chain(self, spec, code):
        self.edit(NAMES[2], self.FIRST, spec)
        self.gate("text", stamp=True)
        return self.gate("all", code)

    def test_lowercase_copy_outside_visible_text_exits_1(self):
        for spec in ("A sealed folder beside a balance scale. Visible text: Evidence; the words for sale to the highest bidder across the page.",
                     "A sealed folder beside a balance scale. Visible text: Evidence; the text in debt we trust across the page."):
            with self.subTest(spec=spec):
                self.setUp()
                result = self.chain(spec, 1)
                self.assertTrue(any("outside the 'Visible text:'" in e for e in result["errors"]), result["errors"])

    def test_blank_coins_spec_exits_0(self):
        result = self.chain("A sealed folder beside a balance scale. Visible text: Evidence; the text on the coins stays blank.", 0)
        self.assertEqual(result["errors"], [])


if __name__ == "__main__":
    unittest.main()
