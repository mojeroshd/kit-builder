"""Audit-8 (v9 re-audit) regression tests: a JSX opening tag whose end cannot be found must fail closed, and the
tag-boundary / comment scanners share one lexical model (escaped quotes, regex literals, templates, comments)."""
import tempfile
import unittest

import check as C
from test_audit2_gates import skeleton

OVERRIDE = "const override: {reveal?: number} = JSON.parse('{\"reveal\":1}');"
ANCHOR = "reveal={sync.progress('1.1', 1)}"


class FailClosed(unittest.TestCase):
    def scene(self, element, declare=OVERRIDE):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = skeleton(tmp.name)
        scene = root / "src" / "scenes" / "Shot_1_1.tsx"
        text = scene.read_text()
        if declare:
            text = text.replace("const sync = useSync(props);", "const sync = useSync(props);\n  " + declare)
        line = next(l for l in text.splitlines() if "<CoinStack" in l)
        scene.write_text(text.replace(line, element))
        return root

    def sync_errors(self, element):
        report = C.Report()
        C.check_sync(str(self.scene(element)), report)
        return [e for e in report.errors if "<CoinStack>" in e or "cannot be parsed" in e]

    def test_auditor_inputs_are_rejected(self):
        for attr in ('data-note={"\\""}', "data-note={'\\''}", 'data-proof={/\'/.test("")}'):
            with self.subTest(attr=attr):
                one = self.sync_errors(f"<CoinStack count={{2}} {ANCHOR}\n  {attr} {{...override}} />")
                multi = self.sync_errors(f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  {attr}\n  {{...override}}\n/>")
                self.assertTrue(any("JSX spread" in e for e in one), one)
                self.assertTrue(any("JSX spread" in e for e in multi), multi)

    def test_more_lexical_forms_are_rejected(self):
        for attr in ("data-note={`a${'}'}b`}", 'data-note={"a\\\\"}', "data-note={'\\\\'}", "data-note={a / b}",
                     "data-re={/[/']/.test('')}", "data-n={/* don't */ 1}"):
            with self.subTest(attr=attr):
                errors = self.sync_errors(f"<CoinStack count={{2}} {ANCHOR} {attr} {{...override}} />")
                self.assertTrue(any("JSX spread" in e for e in errors), errors)

    def test_unparseable_tag_fails_closed_never_open(self):
        for attr in ("data-note={'unterminated}", "data-note={/unterminated}", 'data-note={"x}'):
            with self.subTest(attr=attr):
                errors = self.sync_errors(f"<CoinStack count={{2}} {ANCHOR}\n  {attr}\n  {{...override}}\n/>\n")
                self.assertTrue(any("cannot be parsed" in e for e in errors), errors)

    def test_real_gate_rejects_the_auditor_input(self):
        root = self.scene(f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  data-note={{\"\\\"\"}}\n  {{...override}}\n/>")
        report = C.Report()
        C.check_remotion(str(root), None, report, final=False)
        self.assertTrue(any("JSX spread" in e for e in report.errors), report.errors)

    def test_clean_elements_with_the_same_lexical_forms_pass(self):
        for attr in ('data-note={"\\""}', "data-note={'\\''}", 'data-proof={/\'/.test("")}', "data-note={a / b}",
                     "data-note={`a${'}'}b`}", 'data-p="a\\"', 'data-u="https://example.org"',
                     "data-c={/* don't */ 1}"):
            with self.subTest(attr=attr):
                self.assertEqual(self.sync_errors(f"<CoinStack count={{2}} {ANCHOR} {attr} />"), [])

    def test_spread_in_a_real_comment_after_an_escaped_quote_passes(self):
        element = f"<CoinStack count={{2}} {ANCHOR} data-note={{\"\\\"\"}} /* {{...override}} */ />"
        self.assertEqual(self.sync_errors(element), [])


if __name__ == "__main__":
    unittest.main()
