"""Audit-7 (v8 re-audit) regression tests: a '//' or '/*' inside a string must not be read as a comment, so it
cannot hide a real JSX spread or a duplicate timing prop. Comment stripping is lexical and string-aware."""
import tempfile
import unittest

import check as C
from test_audit2_gates import skeleton

OVERRIDE = "const override: {reveal?: number} = JSON.parse('{\"reveal\":1}');"
ANCHOR = "reveal={sync.progress('1.1', 1)}"


class StringAwareComments(unittest.TestCase):
    def errors(self, element, declare=OVERRIDE):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            if declare:
                text = text.replace("const sync = useSync(props);", "const sync = useSync(props);\n  " + declare)
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            scene.write_text(text.replace(line, element))
            report = C.Report()
            C.check_sync(str(root), report)
            return [e for e in report.errors if "<CoinStack>" in e or "cannot be parsed" in e]

    def assert_spread(self, element):
        self.assertTrue(any("JSX spread" in e for e in self.errors(element)), element)

    def test_spread_after_comment_marker_in_a_string_fails(self):
        for attr in ('data-url="https://example.org"', 'data-note="//"', "data-note='//'", 'data-note="/*"',
                     "data-note={'//'}", "data-note={`//`}", 'data-note={"a" + "//"}'):
            with self.subTest(attr=attr):
                self.assert_spread(f"<CoinStack count={{2}} {ANCHOR} {attr} {{...override}} />")
                self.assert_spread(f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  {attr} {{...override}}\n/>")

    def test_real_spread_with_comment_between_brace_and_dots_fails(self):
        for opener in ("{/* c */ ...override}", "{ /* c */ /* d */ ...override }", "{\n// c\n...override}"):
            with self.subTest(opener=opener):
                self.assert_spread(f"<CoinStack count={{2}} {ANCHOR} {opener} />")

    def test_duplicate_timing_prop_after_comment_marker_in_a_string_fails(self):
        element = f"<CoinStack count={{2}} {ANCHOR} data-note=\"//\" reveal={{1}} />"
        self.assertTrue(any("2 times" in e for e in self.errors(element, None)), element)

    def test_same_url_without_spread_passes(self):
        for attr in ('data-url="https://example.org"', 'data-note="//"'):
            with self.subTest(attr=attr):
                self.assertEqual(self.errors(f"<CoinStack count={{2}} {ANCHOR} {attr} />"), [])

    def test_spread_inside_a_real_comment_passes(self):
        for comment in ("/* x */ /* {...override} */", "/* {...override} */", "// {...override}\n  "):
            with self.subTest(comment=comment):
                self.assertEqual(self.errors(f"<CoinStack\n  count={{2}}\n  {ANCHOR}\n  {comment}\n/>"), [])


if __name__ == "__main__":
    unittest.main()
