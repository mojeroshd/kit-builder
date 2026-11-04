"""Audit-5 (v6 re-audit) regression tests: anchor unit per prop, lowercase copy outside Visible text."""
import os
import tempfile
import unittest

import check as C
from test_audit2_gates import has, pack_report, skeleton, write
from test_audit3_gates import thumb
from test_identity_gates import locked_script, pack, HEADER


class AnchorUnit(unittest.TestCase):
    def errors(self, element, tag):
        with tempfile.TemporaryDirectory() as tmp:
            root = skeleton(tmp)
            scene = root / "src" / "scenes" / "Shot_1_1.tsx"
            text = scene.read_text()
            line = next(l for l in text.splitlines() if "<CoinStack" in l)
            scene.write_text(text.replace(line, "      " + element))
            report = C.Report()
            C.check_sync(str(root), report)
            return [e for e in report.errors if f"<{tag}>" in e]

    def test_frame_anchor_on_ratio_prop_fails(self):
        for element in ("<CoinStack count={2} reveal={sync.at('1.1')} />",
                        "<CoinStack count={2} reveal={ease.outCubic(sync.at('1.1'))} />"):
            with self.subTest(element=element):
                self.assertTrue(any("right unit" in e for e in self.errors(element, "CoinStack")), element)

    def test_ratio_anchor_on_frame_prop_fails(self):
        for element in ("<KineticNumber value=\"2\" start={sync.progress('1.1', 1)} />",
                        "<KineticNumber value=\"2\" start={ease.outCubic(sync.progress('1.1', 1))} />"):
            with self.subTest(element=element):
                self.assertTrue(any("right unit" in e for e in self.errors(element, "KineticNumber")), element)

    def test_matching_units_pass(self):
        self.assertFalse([e for e in self.errors("<KineticNumber value=\"2\" start={sync.at('1.1')} />",
                                                 "KineticNumber") if "anchor" in e])
        self.assertFalse([e for e in self.errors(
            "<CoinStack count={2} reveal={ease.outCubic(sync.progress('1.1', 1.6))} />", "CoinStack") if "anchor" in e])


LOWER = ("Thumbnail Spec: A ledger. Visible text: Paid?; the words who profited from this contract across the page.",
         "Thumbnail Spec: A ledger. Visible text: Paid?; the text who paid for the roads spans the image.")


class LowercaseHiddenCopy(unittest.TestCase):
    def test_pack_fails(self):
        for spec in LOWER:
            with self.subTest(spec=spec):
                self.assertTrue(has(pack_report(thumbs=thumb(spec)).errors, "outside the 'visible text:'"), spec)

    def test_cue_check_fails_without_quotes(self):
        for spec in LOWER:
            with self.subTest(spec=spec):
                outside = C.VISIBLE_TEXT_FIELD.sub(" ", spec)
                self.assertTrue(C.TEXT_CUE.search(C.TEXT_FREE.sub(" ", C.strip_negated(outside))), spec)

    def test_ordinary_wording_still_passes(self):
        for spec in ("Thumbnail Spec: A printed bond certificate beside a ledger. Visible text: Paid?",
                     "Thumbnail Spec: A ledger where the text on the coins stays blank. Visible text: Paid?",
                     "Thumbnail Spec: A text-free coin stack. Visible text: Paid?"):
            with self.subTest(spec=spec):
                self.assertEqual(pack_report(thumbs=thumb(spec)).errors, [], spec)
