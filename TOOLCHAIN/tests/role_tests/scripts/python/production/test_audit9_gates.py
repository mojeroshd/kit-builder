"""Audit-9 (v10 re-audit) regression tests: the sync gate reads scene TSX with a real parser (vendored TypeScript,
tools/jsx-sync-scan.cjs), so valid-but-awkward JS (regex after return/void/=>/typeof, escaped braces in regex,
templates, division) cannot move a tag boundary; any parse failure or scan failure is an error (fail closed)."""
import subprocess
import tempfile
import unittest
from unittest import mock

import check as C
from test_audit2_gates import skeleton

OVERRIDE = "const override: {reveal?: number} = JSON.parse('{\"reveal\":1}');"
ANCHOR = "reveal={sync.progress('1.1', 1)}"


class AstGate(unittest.TestCase):
    def root(self, element, declare=OVERRIDE, extra=""):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = skeleton(tmp.name)
        scene = root / "src" / "scenes" / "Shot_1_1.tsx"
        text = scene.read_text()
        if declare:
            text = text.replace("const sync = useSync(props);", "const sync = useSync(props);\n  " + declare)
        if extra:
            text = text.replace("const sync = useSync(props);", "const sync = useSync(props);\n  " + extra)
        line = next(l for l in text.splitlines() if "<CoinStack" in l)
        scene.write_text(text.replace(line, element))
        return root

    def errors(self, element, **kw):
        report = C.Report()
        C.check_sync(str(self.root(element, **kw)), report)
        return [e for e in report.errors if "<CoinStack>" in e or "cannot be parsed" in e or "sync:" in e]

    def test_auditor_inputs_are_rejected(self):
        for attr in ('data-proof={(() => { return /\\}\\}>/.test(""); })()}', "data-proof={void /\\}>/}"):
            with self.subTest(attr=attr):
                for element in (f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  {attr}\n  {{...override}}\n/>",
                                f"<CoinStack count={{2}} {ANCHOR} {attr} {{...override}} />"):
                    self.assertTrue(any("JSX spread" in e for e in self.errors(element)), element)

    def test_other_regex_positions_are_rejected(self):
        for attr in ("data-p={typeof /\\}>/}", "data-p={() => /\\}>/}", "data-p={[/\\}>/]}",
                     "data-p={(x) ? /\\}>/ : 0}", "data-p={(() => { if (x) /\\}>/.test(''); return 1; })()}",
                     "data-p={x ? 1 : />/}", "data-p={`${/\\}>/.source}`}", "data-p={{a: /\\}>/}}",
                     "data-p={(() => { switch (1) { case 1: return /\\}>/; } })()}", "data-p={void/>/}"):
            with self.subTest(attr=attr):
                errors = self.errors(f"<CoinStack count={{2}} {ANCHOR} {attr} {{...override}} />", extra="const x = 1;")
                self.assertTrue(any("JSX spread" in e for e in errors), errors)

    def test_clean_elements_with_awkward_but_valid_js_pass(self):
        for attr in ("data-p={void /\\}>/}", "data-p={(() => { return /\\}\\}>/.test(''); })()}", "data-p={(1 + 2) / 3}",
                     "data-p={'//'}", 'data-p={"\\""}', "data-p={`a${'}'}b`}", "data-p={/* don't */ 1}",
                     "data-p={x ? /\\}>/ : 0}"):
            with self.subTest(attr=attr):
                self.assertEqual(self.errors(f"<CoinStack count={{2}} {ANCHOR} {attr} />", extra="const x = 1;"), [])

    def test_spread_in_a_real_comment_passes_and_commented_out_jsx_is_ignored(self):
        self.assertEqual(self.errors(f"<CoinStack count={{2}} {ANCHOR} /* {{...override}} */ />"), [])
        self.assertEqual(self.errors(f"<CoinStack count={{2}} {ANCHOR} />\n      {{/* <CoinStack {{...override}} /> */}}"), [])
        self.assertEqual(self.errors(f"<CoinStack count={{2}} {ANCHOR} />\n      {{/* x */}}", extra="const s = '<CoinStack {...o} />';"), [])

    def test_syntax_error_is_an_error(self):
        for element in (f"<CoinStack count={{2}} {ANCHOR} data-note={{'x}} {{...override}} />", f"<CoinStack count={{2}} {ANCHOR}"):
            with self.subTest(element=element):
                self.assertTrue(any("cannot be parsed" in e for e in self.errors(element)))

    def test_duplicate_and_spread_checks_survive_the_ast_path(self):
        self.assertTrue(any("2 times" in e for e in self.errors(f"<CoinStack count={{2}} {ANCHOR} reveal={{1}} />")))
        self.assertTrue(any("2 times" in e for e in self.errors(f"<CoinStack count={{2}} {ANCHOR} reveal=\"1\" />")))
        self.assertTrue(any("JSX spread" in e for e in self.errors(f"<CoinStack {{...override}} count={{2}} {ANCHOR} />")))

    def test_offsets_survive_non_bmp_characters(self):
        element = f"<CoinStack count={{2}} {ANCHOR} />"
        errors = self.errors(element, extra="const note = '😀😀😀 🇮🇷';")
        self.assertEqual(errors, [])
        errors = self.errors(f"<CoinStack count={{2}} {ANCHOR} data-n=\"😀\" {{...override}} />", extra="const note = '😀😀';")
        self.assertTrue(any("JSX spread" in e for e in errors), errors)

    def test_scan_failures_fail_closed(self):
        root = self.root(f"<CoinStack count={{2}} {ANCHOR} />")
        for failure in (OSError("no node"), subprocess.TimeoutExpired("node", 1)):
            with self.subTest(failure=type(failure).__name__), mock.patch.object(C.subprocess, "run", side_effect=failure):
                report = C.Report()
                C.check_sync(str(root), report)
                self.assertTrue(any("refusing to skip the sync checks" in e for e in report.errors), report.errors)
        with mock.patch.object(C.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "boom")):
            report = C.Report()
            C.check_sync(str(root), report)
            self.assertTrue(any("scan failed" in e for e in report.errors), report.errors)
        with mock.patch.object(C.subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "not json", "")):
            report = C.Report()
            C.check_sync(str(root), report)
            self.assertTrue(any("unreadable" in e for e in report.errors), report.errors)

    def test_real_gate_rejects_the_auditor_input(self):
        root = self.root(f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  data-proof={{void /\\}}>/}}\n  {{...override}}\n/>")
        report = C.Report()
        C.check_remotion(str(root), None, report, final=False)
        self.assertTrue(any("JSX spread" in e for e in report.errors), report.errors)


if __name__ == "__main__":
    unittest.main()
