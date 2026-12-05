"""Programme item (f): the design-time pre-check.

design_precheck.py runs the frozen validator's OWN per-shot
check functions on the DRAFT cue->shot mapping, so the five
classes that failed E13's first build (validator-run1.txt:
25 violations — statement caps, tail rests, the NumberCard
character cap, focal/face audits, asset binding) are named
when a shot is designed, in small batches, instead of in one
late pass after the whole design is written.

The E13 fixture below is reconstructed from the RECORDED
run-1 evidence (docs/ledger/task/e13-eo-6102/build/
validator-run1.txt on episode/e13): the quoted audited line
and narration for the binding case, the recorded focal
(0.30, 0.30) and face box (0.21, 0.18)-(0.26, 0.25) for the
proximity case, the recorded face centre (0.49, 0.20) for
the leaves-frame case, and run-1's exact hold numbers
(1.08 s / 1.92 s against the 2.40 s requirement, the 0.76 s
count span). The run-1 shotlist itself was never committed
(the redesign replaced it), so the fixture rebuilds the
defects from the record — the sealed E13 cue texts are used
verbatim where run-1 quotes them.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "FROZEN_FORMAT_V1" / "tools"
sys.path.insert(0, str(TOOLS))
import design_precheck as dp  # noqa: E402

LIMITS = json.loads(
    (ROOT / "FROZEN_FORMAT_V1" / "src" / "limits.json")
    .read_text())

LONG_PASSAGE = (
    "Its rules were precise. Hoarding meant the withdrawal "
    "and withholding of gold from the recognized and "
    "customary channels of trade. Industry, professions and "
    "art kept what they legitimately used. And there is a "
    "fact about his case that the retellings miss: Campbell "
    "was never charged under Executive Order 6102. His "
    "indictment rested on the order that replaced it, "
    "number 6260.")
SHORT_STMT = ("The document still exists, and it is short "
              "enough to read whole.")
FORT_KNOX_LINE = (
    "Much of the gold went to Fort Knox. The United States "
    "Bullion Depository there was finished in December 1936, "
    "and through the first half of 1937 the shipments "
    "arrived from Philadelphia and New York — by the United "
    "States mail.")
ESCORT_LINE = "A Treasury escort guards the gold shipment."


def _words(text, start=0.3, step=0.22):
    toks = text.split()
    return [{"text": t, "at": round(start + i * step, 3)}
            for i, t in enumerate(toks)]


def _ks(sid, cue, text, out_pad=0.6, start=0.0):
    w = _words(text)
    out = round(w[-1]["at"] + 0.25 + out_pad, 3)
    dur = out
    return {"shot_id": sid, "start": start, "end": start + dur,
            "duration_s": dur, "template": "KineticStatement",
            "narration": {"cue_id": cue},
            "props": {"statement": {"text": text, "words": w,
                                    "out": out}}}


def _nc(sid, cue, value, label, dur, start=0.0):
    return {"shot_id": sid, "start": start, "end": start + dur,
            "duration_s": dur, "template": "NumberCard",
            "narration": {"cue_id": cue},
            "props": {"value": value, "label": label}}


def _photocard(sid, cue, asset, focal, start=0.0):
    return {"shot_id": sid, "start": start, "end": start + 6.0,
            "duration_s": 6.0, "template": "PhotoCard",
            "narration": {"cue_id": cue}, "asset_id": asset,
            "props": {"focal": focal,
                      "card": {"title": "THE GOLD ESCORT",
                               "reveal": [0.3, 1.2],
                               "out": 6.0}}}


def _cues(*pairs):
    spans = []
    t = 0.0
    for cid, text in pairs:
        spans.append({"id": cid, "text": text,
                      "span_start": t, "span_end": t + 10.0})
        t += 10.0
    return {"spans": spans}


def _align_cue_spans(cues, shots):
    """The fidelity audit maps a shot's window onto its
    cue's word range by timing — a fixture's cue span must
    be the window its shot actually covers (as in real
    packets, where shots tile their cues)."""
    by_id = {s["shot_id"]: s for s in shots}
    span_of = {}
    for s in shots:
        nar = s.get("narration") or {}
        for cid in nar.get("cue_ids") or (
                [nar["cue_id"]] if nar.get("cue_id") else []):
            span_of.setdefault(cid, (s["start"], s["end"]))
    for span in cues["spans"]:
        if span["id"] in span_of:
            span["span_start"], span["span_end"] = \
                span_of[span["id"]]
    return cues


def _pool(assets):
    return {"assets": assets}


def _photo_entry(file, face, line=ESCORT_LINE):
    return {"file": file, "verdict": "PASS",
            "content_class": "photograph",
            "identity_as_read": "Portrait of a Treasury "
                                "escort officer",
            "audit_verdict": "PASS",
            "narration_line": line, "credit": "Library of "
            "Congress", "face": face}


class _Fixture:
    """The E13 run-1 reconstruction (defects planted) and its
    corrected twin (the same shots with the defects fixed)."""

    def __init__(self, tmp, fixed=False):
        assets_dir = Path(tmp) / "assets"
        assets_dir.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (1200, 900)).save(
            assets_dir / "face-prox.jpg")
        Image.new("RGB", (1000, 1600)).save(
            assets_dir / "face-frame.jpg")
        self.assets_dir = str(assets_dir)
        cues = _cues(("C_LONG", LONG_PASSAGE),
                     ("C_SHORT", SHORT_STMT),
                     ("C_KNOX", "Much of the gold went to "
                                 "Fort Knox."),
                     ("C_ESCORT", ESCORT_LINE),
                     ("C_PLAIN", "Gold moved by rail under "
                                 "guard."))
        shots = []
        # 1 — statement caps (run-1 E13_09/12/26/36/55 class)
        if fixed:
            txt = ("Hoarding meant the withdrawal and "
                   "withholding of gold from the recognized "
                   "and customary channels of trade.")
            shots.append(_ks("E13_09", "C_LONG", txt))
            shots[-1]["props"]["statement"]["text"] = txt
            shots[-1]["narration"] = {"cue_id": "C_LONG"}
            cues["spans"][0]["text"] = txt
        else:
            shots.append(_ks("E13_09", "C_LONG", LONG_PASSAGE))
        # 2 — tail rests (run-1 E13_05)
        shots.append(_ks("E13_05", "C_SHORT", SHORT_STMT,
                         out_pad=0.6 if fixed else 0.10,
                         start=20.0))
        # 3 — NumberCard cap + final-value/label holds
        # (run-1 E13_30: holds 1.08 s / 1.92 s vs 2.40 s)
        if fixed:
            val = {"text": "$100,000,000",
                   "anchors": [{"at": 7.5, "value": 0},
                               {"at": 9.0,
                                "value": 100000000}],
                   "out": 12.0}
            lab = {"text": "GOLD COVER OF THE NOTE ISSUE",
                   "reveal": [7.5, 8.16], "out": 12.0}
            shots.append(_nc("E13_30", "C_PLAIN", val, lab,
                             12.0, start=40.0))
        else:
            val = {"text": "$100,000,000.00",
                   "anchors": [{"at": 7.5, "value": 0},
                               {"at": 9.0,
                                "value": 100000000}],
                   "out": 10.08}
            lab = {"text": "GOLD COVER OF THE NOTE ISSUE",
                   "reveal": [7.5, 8.16], "out": 10.08}
            shots.append(_nc("E13_30", "C_PLAIN", val, lab,
                             10.08, start=40.0))
        # 4 — anchored count span (run-1 E13_39: 0.76 s)
        span = 1.5 if fixed else 0.76
        val = {"text": "$58,633,295",
               "anchors": [{"at": 2.0, "value": 0},
                           {"at": 2.0 + span,
                            "value": 58633295}],
               "out": 8.0}
        lab = {"text": "REDEEMED", "reveal": [2.0, 2.5],
               "out": 8.0}
        shots.append(_nc("E13_39", "C_PLAIN", val, lab, 8.0,
                         start=60.0))
        # 5 — focal/face proximity (run-1 E13_16, exact
        # recorded numbers)
        focal = {"x": 0.235, "y": 0.215} if fixed else \
            {"x": 0.30, "y": 0.30}
        shots.append(_photocard(
            "E13_16", "C_ESCORT", "escort", focal,
            start=80.0))
        # 6 — face leaves the frame (run-1 E13_14, recorded
        # face centre 0.49, 0.20)
        focal = {"x": 0.49, "y": 0.20} if fixed else \
            {"x": 0.5, "y": 0.5}
        shots.append(_photocard(
            "E13_14", "C_ESCORT", "cert", focal,
            start=100.0))
        # 7 — asset binding (run-1 E13_48, quoted verbatim)
        line = ("Much of the gold went to Fort Knox."
                if fixed else FORT_KNOX_LINE)
        shots.append({
            "shot_id": "E13_48", "start": 120.0, "end": 124.84,
            "duration_s": 4.84, "template": "DocPage",
            "narration": {"cue_id": "C_KNOX"},
            "asset_id": "fortknox",
            "props": {"band_none": "document shown as "
                                   "texture"}})
        # 8 — endcard subline cap (run-1 E13_56)
        sub = ("The gold stock, counted." if fixed else
               "The depository at Fort Knox was finished in "
               "December of 1936, and the shipments followed.")
        shots.append({
            "shot_id": "E13_56", "start": 140.0, "end": 148.0,
            "duration_s": 8.0, "template": "EndCard",
            "narration": {"cue_id": "C_PLAIN"},
            "props": {"card": {"title": "THE BANK HOLIDAY, "
                                        "1933",
                               "subline": sub,
                               "reveal": [0.3, 1.0],
                               "out": 8.0}}})
        pool = _pool({
            "escort": _photo_entry(
                "face-prox.jpg",
                {"x0": 0.21, "y0": 0.18, "x1": 0.26,
                 "y1": 0.25}),
            "cert": _photo_entry(
                "face-frame.jpg",
                {"x0": 0.39, "y0": 0.10, "x1": 0.59,
                 "y1": 0.30}),
            "fortknox": {"file": "doc.jpg", "verdict": "PASS",
                         "content_class": "document",
                         "narration_line": line,
                         "credit": "National Archives"},
        })
        self.shots, self.pool = shots, pool
        self.cues = _align_cue_spans(cues, shots)

    def run(self, **kw):
        return dp.check_design(self.shots, self.pool,
                               self.cues, LIMITS,
                               assets_dir=self.assets_dir,
                               **kw)


def _messages(v):
    return list(v.items)


class E13Run1Reconstruction(unittest.TestCase):
    def test_five_classes_reproduced(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = _Fixture(tmp).run()
        msgs = _messages(v)
        joined = "\n".join(msgs)
        # statement caps
        self.assertIn("E13_09: statement over 40 words",
                      joined)
        self.assertIn("E13_09: statement over 220 chars",
                      joined)
        # tail rests (both run-1 E13_05 lines)
        self.assertIn("E13_05: completed statement rests < "
                      "static-first minimum (word-by-word "
                      "tail rule)", joined)
        self.assertIn("E13_05: static-first — no instant "
                      "where all text is fully revealed "
                      "together", joined)
        # NumberCard character cap + holds (run-1 E13_30/39)
        self.assertIn("E13_30: value over 12 chars", joined)
        self.assertIn("E13_30: final value holds 1.08s to "
                      "shot end < required 2.40s", joined)
        self.assertIn("E13_30: value-label hold 1.92s < "
                      "required 2.40s (D6)", joined)
        self.assertIn("E13_39: anchored count span 0.76s < "
                      "1.2s minimum (counter flicker rule)",
                      joined)
        # focal/face audits (run-1 E13_16 verbatim; E13_14
        # class + recorded face centre)
        self.assertIn(
            "E13_16: props.focal (0.30, 0.30) lies outside "
            "the recorded face box (0.21, 0.18)-(0.26, "
            "0.25) expanded by 0.25 of its size", joined)
        self.assertIn(
            "E13_14: the audited face (centre 0.49, 0.20 "
            "of the image) leaves the frame under the "
            "cover crop + camera", joined)
        # asset binding (run-1 E13_48, quoted line)
        self.assertIn(
            "E13_48: asset was audited for the line 'Much "
            "of the gold went to Fort Knox. The United "
            "States Bullion Depository", joined)
        self.assertIn("share 0 content word(s)", joined)
        # endcard subline cap (run-1 E13_56)
        self.assertIn("E13_56: endcard subline over 64 "
                      "chars", joined)
        self.assertFalse(v.incomplete, msgs)

    def test_corrected_twin_passes_clean(self):
        with tempfile.TemporaryDirectory() as tmp:
            v = _Fixture(tmp, fixed=True).run()
        self.assertEqual(_messages(v), [])
        self.assertFalse(v.incomplete)


class SyntheticBatch(unittest.TestCase):
    """One planted violation per class in a fresh draft:
    the precheck names all of them in ONE run."""

    def _draft(self):
        cues = _cues(("D1", "Gold left the Treasury by "
                            "rail."),
                     ("D2", "The banks closed on Monday "
                            "morning."),
                     ("D3", "Gold left the Treasury by "
                            "rail."))
        shots = [
            # statement caps only (41 short words)
            _ks("X_01", "D1", " ".join(["gold"] * 41)),
            # tail rest only
            _ks("X_02", "D2",
                "The banks closed on Monday morning.",
                out_pad=0.05, start=20.0),
            # NumberCard cap only
            _nc("X_03", "D1",
                {"text": "$1,000,000,000",
                 "anchors": [{"at": 1.0, "value": 0},
                             {"at": 3.0,
                              "value": 1000000000}],
                 "out": 9.0},
                {"text": "ISSUED", "reveal": [1.0, 1.6],
                 "out": 9.0}, 9.0, start=40.0),
            # focal only
            _photocard("X_04", "D3", "escort",
                       {"x": 0.30, "y": 0.30}, start=60.0),
            # binding only
            {"shot_id": "X_05", "start": 80.0, "end": 84.0,
             "duration_s": 4.0, "template": "DocPage",
             "narration": {"cue_id": "D2"},
             "asset_id": "fortknox",
             "props": {"band_none": "document shown as "
                                    "texture"}},
        ]
        # X_01's statement must be faithful to its cue for
        # the caps to be the ONLY statement-class finding:
        # point its cue at a span carrying the same text.
        cues["spans"][0]["text"] = " ".join(["gold"] * 41)
        cues = _align_cue_spans(cues, shots)
        pool = _pool({
            "escort": _photo_entry(
                "face-prox.jpg",
                {"x0": 0.21, "y0": 0.18, "x1": 0.26,
                 "y1": 0.25}, line="Gold left the Treasury "
                                   "by rail."),
            "fortknox": {"file": "doc.jpg", "verdict": "PASS",
                         "content_class": "document",
                         "narration_line": FORT_KNOX_LINE,
                         "credit": "National Archives"},
        })
        return shots, pool, cues

    def test_all_classes_named_at_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / "assets"
            assets.mkdir()
            Image.new("RGB", (1200, 900)).save(
                assets / "face-prox.jpg")
            shots, pool, cues = self._draft()
            v = dp.check_design(shots, pool, cues, LIMITS,
                                assets_dir=str(assets))
        msgs = _messages(v)
        sigs = ["statement over 40 words",
                "completed statement rests < static-first "
                "minimum",
                "value over 12 chars",
                "lies outside the recorded face box",
                "asset was audited for the line"]
        for sig in sigs:
            self.assertTrue(
                any(sig in m for m in msgs),
                f"missing {sig!r} in {msgs}")
        # nothing outside the planted classes (the tail
        # shot's static-first companion belongs to the tail
        # class — it fired on run-1's E13_05 too)
        allowed = sigs + ["static-first — no instant"]
        for m in msgs:
            self.assertTrue(
                any(a in m for a in allowed),
                f"unexpected violation: {m}")

    def test_batch_mode_scopes_and_names_unknown_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / "assets"
            assets.mkdir()
            Image.new("RGB", (1200, 900)).save(
                assets / "face-prox.jpg")
            shots, pool, cues = self._draft()
            v = dp.check_design(
                shots, pool, cues, LIMITS,
                assets_dir=str(assets), only=["X_03"])
            msgs = _messages(v)
            self.assertTrue(
                any("value over 12 chars" in m for m in msgs))
            self.assertFalse(
                any("statement over" in m for m in msgs))
            v2 = dp.check_design(
                shots, pool, cues, LIMITS,
                assets_dir=str(assets), only=["X_99"])
            self.assertTrue(any(
                "named in --shots but not present" in m
                for m in _messages(v2)))


class PoolSrcShape(unittest.TestCase):
    def test_list_shaped_pool_binds_the_same(self):
        shots, pool, cues = SyntheticBatch()._draft()
        lst = {"assets": [dict(e, asset_id=k)
                          for k, e in pool["assets"].items()]}
        for e in lst["assets"]:
            if e["asset_id"] == "escort":
                e["src"] = "/nowhere/face-prox.jpg"
                del e["file"]
        with tempfile.TemporaryDirectory() as tmp:
            assets = Path(tmp) / "assets"
            assets.mkdir()
            Image.new("RGB", (1200, 900)).save(
                assets / "face-prox.jpg")
            v = dp.check_design(shots, lst, cues, LIMITS,
                                assets_dir=str(assets))
        self.assertTrue(any(
            "asset was audited for the line" in m
            for m in _messages(v)))


class CliEndToEnd(unittest.TestCase):
    def test_cli_fail_then_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            fx = _Fixture(tmp)
            root = Path(tmp)
            (root / "shotlist.json").write_text(json.dumps(
                {"episode": "e13-eo-6102",
                 "shots": fx.shots}))
            (root / "pool.json").write_text(
                json.dumps(fx.pool))
            (root / "cues.json").write_text(
                json.dumps(fx.cues))
            cmd = [sys.executable, "-B",
                   str(TOOLS / "design_precheck.py"),
                   "--shotlist", str(root / "shotlist.json"),
                   "--pool", str(root / "pool.json"),
                   "--cues", str(root / "cues.json"),
                   "--assets-dir", fx.assets_dir]
            r = subprocess.run(cmd, capture_output=True,
                               text=True)
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("DESIGN PRECHECK FAIL", r.stdout)
            self.assertIn("statement over 40 words",
                          r.stdout)
            fx2 = _Fixture(tmp, fixed=True)
            (root / "shotlist.json").write_text(json.dumps(
                {"episode": "e13-eo-6102",
                 "shots": fx2.shots}))
            (root / "pool.json").write_text(
                json.dumps(fx2.pool))
            (root / "cues.json").write_text(
                json.dumps(fx2.cues))
            r2 = subprocess.run(cmd, capture_output=True,
                                text=True)
            self.assertEqual(r2.returncode, 0, r2.stdout)
            self.assertIn("DESIGN PRECHECK PASS", r2.stdout)


if __name__ == "__main__":
    unittest.main()
