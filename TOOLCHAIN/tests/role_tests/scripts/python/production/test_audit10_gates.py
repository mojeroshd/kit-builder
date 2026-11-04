"""Audit-10 (v11 re-audit) regression tests: the AST scan hands Python the element text it sliced from its own read of
the file (no offsets applied to a re-read copy), so CRLF / BOM / non-BMP characters cannot shift it; and a scan result
with the wrong structure is an error, never an empty default."""
import copy
import json
import subprocess
import unittest
from unittest import mock

import check as C
from test_v422_sync_qa import Fixture

FILLER = "".join(f"// filler line {n} 😀 ✓ ünï\n" for n in range(30))
EARLY = "<KineticNumber value=\"40\" start={sync.at('1.1')} />\n"      # 40 is first said in span 1.2
RIGHT = "<KineticNumber value=\"40\" start={sync.at('1.2')} />\n"
TITLE_EARLY = "<TitleSlam text=\"40\" start={sync.at('1.1')} />\n"
TITLE_RIGHT = "<TitleSlam text=\"40\" start={sync.at('1.2')} />\n"


class LineEndingsAndBom(Fixture):
    def run_gate(self, body, newline, bom):
        root, _ = self.build("export const Shot_1_1 = () => null;\n")
        text = FILLER + body
        if newline == "crlf":
            text = text.replace("\n", "\r\n")
        data = ("\ufeff" if bom else "") + text
        (root / "src" / "scenes" / "Shot_1_1.tsx").write_bytes(data.encode("utf-8"))
        report = C.Report()
        C.check_sync(str(root), report)
        return report.errors

    def test_early_anchor_is_caught_in_every_encoding(self):
        for body in (EARLY, TITLE_EARLY):
            for newline in ("lf", "crlf"):
                for bom in (False, True):
                    with self.subTest(body=body.split()[0], newline=newline, bom=bom):
                        errors = self.run_gate(body, newline, bom)
                        self.assertTrue(any("before span 1.2 says it" in e for e in errors), errors)

    def test_right_anchor_passes_in_every_encoding(self):
        for body in (RIGHT, TITLE_RIGHT):
            for newline in ("lf", "crlf"):
                for bom in (False, True):
                    with self.subTest(body=body.split()[0], newline=newline, bom=bom):
                        self.assertEqual(self.run_gate(body, newline, bom), [])

    def test_spread_is_caught_with_crlf_bom_and_emoji(self):
        body = "<CoinStack count={2} reveal={sync.progress('1.1', 1)} data-n=\"😀\" {...override} />\n"
        for newline in ("lf", "crlf"):
            with self.subTest(newline=newline):
                errors = self.run_gate(body, newline, True)
                self.assertTrue(any("JSX spread" in e for e in errors), errors)


class ScanResultIsValidated(Fixture):
    def setUp(self):
        self.root, _ = self.build("export const Shot_1_1 = () => null;\n")
        self.paths = [str(self.root / "src" / "scenes" / "Shot_1_1.tsx"), str(self.root / "src" / "scenes" / "Shot_1_3.tsx")]
        element = {"tag": "KineticNumber", "source": "<KineticNumber value={1} />", "opening": "<KineticNumber value={1} />",
                   "selfClosing": True, "spread": False, "attrs": [{"name": "value", "kind": "expr", "text": "1"}]}
        self.good = {p: {"parseErrors": [], "elements": [copy.deepcopy(element)]} for p in self.paths}

    def gate(self, payload):
        report = C.Report()
        done = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        with mock.patch.object(C.subprocess, "run", return_value=done):
            C.check_sync(str(self.root), report)
        return report.errors

    def test_well_formed_result_is_accepted_structurally(self):
        errors = self.gate(self.good)
        self.assertFalse(any("malformed" in e for e in errors), errors)

    def test_malformed_results_fail_closed(self):
        first = self.paths[0]

        def mutate(change):
            data = copy.deepcopy(self.good)
            change(data)
            return data
        cases = {
            "empty object": {},
            "list": [],
            "null": None,
            "missing path": mutate(lambda d: d.pop(first)),
            "file result null": mutate(lambda d: d.update({first: None})),
            "no elements key": mutate(lambda d: d[first].pop("elements")),
            "no parseErrors key": mutate(lambda d: d[first].pop("parseErrors")),
            "elements not a list": mutate(lambda d: d[first].update(elements={})),
            "parse error entry malformed": mutate(lambda d: d[first].update(parseErrors=["x"])),
            "readError not text": {**self.good, first: {"readError": 5}},
            "element without source": mutate(lambda d: d[first]["elements"][0].pop("source")),
            "element not a dict": mutate(lambda d: d[first].update(elements=[1])),
            "unknown tag": mutate(lambda d: d[first]["elements"][0].update(tag="Div")),
            "spread not bool": mutate(lambda d: d[first]["elements"][0].update(spread="no")),
            "selfClosing missing": mutate(lambda d: d[first]["elements"][0].pop("selfClosing")),
            "opening not a prefix": mutate(lambda d: d[first]["elements"][0].update(opening="<Other")),
            "attrs not a list": mutate(lambda d: d[first]["elements"][0].update(attrs=None)),
            "attr kind invalid": mutate(lambda d: d[first]["elements"][0]["attrs"][0].update(kind="weird")),
            "attr text missing": mutate(lambda d: d[first]["elements"][0]["attrs"][0].pop("text")),
        }
        for name, payload in cases.items():
            with self.subTest(case=name):
                errors = self.gate(payload)
                self.assertTrue(any("malformed result" in e and "refusing to skip" in e for e in errors), errors)


if __name__ == "__main__":
    unittest.main()
