"""Programme item (n): the per-episode build path, promoted.

The episode build scripts (make_cues, make_corrected_asr,
gen_pool_src, build_shotlist, measure_faces, face_check_shots)
lived as per-episode copies under each packet's build/ —
re-authored every episode, outside every gate and test suite.
They now live once in TOOLCHAIN/SYSTEM/scripts/python,
parameterised by the packet: the episode's constants and pool
data are DATA in the packet (build/build-spec.json,
build/pool-build.json, spec.py), never a forked copy.

This suite drives a synthetic minimal packet end-to-end
through the toolchain CLIs — cues -> corrected ASR -> face
measurement -> pool-src -> shotlist — and pins the shotlist's
bytes, so a toolchain edit that breaks packet-driving fails
here. The E14 reproduction proof (the real packet driven
through the same CLIs, byte-identical to its sealed outputs)
is recorded in docs/DECISIONS.md under programme item (n).
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "SYSTEM/scripts/python"
PY = sys.executable

SECTIONS = [
    ("Exhibit", "Gold left the treasury vault."),
    ("Question", "Why did the gold vanish?"),
    ("Rules", "The rules bound every bank."),
    ("Machine", "The machine drained the reserve."),
    ("Warning", "A warning reached the president."),
    ("Break", "The chain broke in spring."),
    ("Ledger", "The ledger recorded the loss."),
    ("Echo", "The echo faded at last."),
]
WORDS = sum(len(s.split()) for _, s in SECTIONS)  # 40
TOTAL_END = WORDS * 0.5  # one atom per token, 0.5 s apart

SPEC_PY = '''
def build_spec(H):
    S = {}
    S["S1"] = lambda s, e: H.ks_words("TST_001", "photo-alpha", s, e)
    S["S2"] = lambda s, e: H.pc("doc-beta", "A TITLE", None, s, e)
    S["S3"] = lambda s, e: {"template": "EndCard", "asset": None,
                            "props": {}}
    return S


DESIGN = [("S1", [("TST_001", None, None)]),
          ("S2", [("TST_002", None, None)]),
          ("S3", [])]
'''


def _run(*args):
    r = subprocess.run([PY, "-B", *map(str, args)],
                       capture_output=True, text=True)
    assert r.returncode == 0, (args, r.stdout, r.stderr)
    return r


class EpisodeBuildPath(unittest.TestCase):
    def setUp(self):
        self.td = Path(tempfile.mkdtemp(prefix="episode-build-fixture-"))
        self.packet = self.td / "packet"
        self.scenes = self.td / "scenes"
        self.voice = self.td / "voice"
        for d in (self.packet / "build", self.scenes / "assets", self.voice):
            d.mkdir(parents=True)
        narration = "# Fixture episode\n\n" + "\n\n".join(
            f"## {name}\n\n{text}" for name, text in SECTIONS) + "\n"
        (self.packet / "narration.md").write_text(narration)
        atoms = []
        t = 0.0
        for _, text in SECTIONS:
            for tok in text.split():
                atoms.append({"word": tok, "start": t, "end": t + 0.4})
                t += 0.5
        asr = json.dumps(atoms)
        (self.voice / "asr-words.json").write_text(asr)
        (self.packet / "narration-alignment.json").write_text(json.dumps({
            "asr_sha256": hashlib.sha256(asr.encode()).hexdigest(),
            "narration_sha256": hashlib.sha256(
                narration.encode()).hexdigest()}))
        (self.packet / "build" / "build-spec.json").write_text(json.dumps({
            "episode": "e99-fixture", "id_prefix": "TST", "fps": 30,
            "total_end": TOTAL_END, "endcard_hold": 2.0,
            "master_sha256": "0" * 64,
            "expect_words": WORDS, "expect_sentences": len(SECTIONS)}))
        (self.packet / "build" / "spec.py").write_text(SPEC_PY)
        frag = [
            {"asset_id": "photo-alpha", "status": "OK",
             "identity_as_read": "A viewed photograph of a vault.",
             "credit": "Fixture Archive", "license": "Public domain"},
            {"asset_id": "doc-beta", "status": "OK",
             "identity_as_read": "A viewed document page.",
             "credit": "Fixture Library", "license": "Public domain"},
        ]
        (self.scenes / "sourcing-A.json").write_text(json.dumps(frag))
        (self.packet / "build" / "pool-build.json").write_text(json.dumps({
            "id_prefix": "TST", "fragments": ["sourcing-A.json"],
            "asset_cues": {"photo-alpha": [1], "doc-beta": [2]},
            "face_none": {"checked_by": "fixture audit",
                          "checked_on": "2026-12-05"}}))
        # a real (blank) photo asset for the face measurer
        from PIL import Image
        Image.new("RGB", (320, 240), (24, 24, 24)).save(
            self.scenes / "assets" / "photo-alpha.jpg")

    def _drive(self):
        _run(TOOLS / "build_cues.py", "--packet", self.packet,
             "--scenes", self.scenes, "--voice", self.voice)
        _run(TOOLS / "build_corrected_asr.py", "--packet", self.packet,
             "--scenes", self.scenes, "--voice", self.voice)
        _run(TOOLS / "measure_faces.py", "--scenes", self.scenes,
             "--tmp-dir", self.td / "face-tmp")
        _run(TOOLS / "build_pool_src.py", "--scenes", self.scenes,
             "--pool-spec", self.packet / "build" / "pool-build.json")
        _run(TOOLS / "build_shotlist.py", "--packet", self.packet,
             "--scenes", self.scenes,
             "--spec", self.packet / "build" / "spec.py")

    def test_end_to_end_fixture_packet(self):
        self._drive()
        cues = json.loads((self.scenes / "cues.json").read_text())["spans"]
        self.assertEqual(len(cues), len(SECTIONS))
        self.assertEqual(cues[0]["span_start"], 0.0)
        self.assertEqual(cues[-1]["span_end"], TOTAL_END)
        for p, q in zip(cues, cues[1:]):
            self.assertEqual(p["span_end"], q["span_start"])
        faces = json.loads(
            (self.scenes / "face-measurements.json").read_text())
        self.assertEqual(faces["photo-alpha.jpg"]["n"], 0)
        pool_src = json.loads((self.scenes / "pool-src.json").read_text())
        by_id = {e["asset_id"]: e for e in pool_src["assets"]}
        self.assertIn("face_none", by_id["photo-alpha"])
        self.assertNotIn("face_none", by_id["doc-beta"])
        self.assertTrue(by_id["photo-alpha"]["narration_line"]
                        .startswith("TST_001 — "))
        shotlist = json.loads((self.packet / "shotlist.json").read_text())
        self.assertEqual([s["shot_id"] for s in shotlist["shots"]],
                         ["TST_01", "TST_02", "TST_03"])
        self.assertEqual([s["template"] for s in shotlist["shots"]],
                         ["KineticStatement", "PhotoCard", "EndCard"])
        self.assertEqual(shotlist["shots"][2]["narration"],
                         {"cue_ids": []})
        pool = json.loads((self.packet / "pool.json").read_text())
        self.assertEqual(sorted(pool["assets"]),
                         ["doc-beta", "photo-alpha"])
        digest = hashlib.sha256(
            (self.packet / "shotlist.json").read_bytes()).hexdigest()
        self.assertEqual(digest, GOLDEN_SHOTLIST_SHA256)

    def test_corrected_asr_boundary_atom_cannot_steal_a_cue(self):
        # E15_064 (2026-12-05): build_cues rounds span
        # starts to whole milliseconds, so the NEXT cue's
        # opening atom can start a fraction of a millisecond
        # before this cue's span end and be bucketed here by
        # its start. Difflib anchored the cue's opening unit
        # to that stray atom; the cue's own timed tokens went
        # unmatched and collapsed onto the next cue's
        # boundary — the cue came out wordless. The atoms
        # below are E15's real 063-065 stamps, shrunk to a
        # three-cue packet.
        # Round 8 (re-attack 4, J-NEW): the partition now
        # follows the SEALED TEXT — one alignment of the
        # whole unit stream against the whole form stream —
        # so the stray atom is consumed by its OWN cue: the
        # opening tokens below carry their atoms' own stamps
        # (285.8869 / 288.9669, a tenth of a millisecond
        # before the rounded span starts) instead of the
        # old mechanism's interpolations, and the boundary
        # matches are logged as out-of-span CHECKS, not
        # dropped forms.
        packet = self.td / "packet2"
        scenes = self.td / "scenes2"
        voice = self.td / "voice2"
        for d in (packet, scenes, voice):
            d.mkdir(parents=True)
        spans = [
            {"id": "TST_063", "para": "Machine", "beat": "Machine",
             "text": "In 1930, more than thirteen hundred "
                     "banks suspended.",
             "span_start": 282.147, "span_end": 285.887},
            {"id": "TST_064", "para": "Machine", "beat": "Machine",
             "text": "In 1931, nearly twenty-three hundred.",
             "span_start": 285.887, "span_end": 288.967},
            {"id": "TST_065", "para": "Machine", "beat": "Machine",
             "text": "In 1932, nearly fifteen hundred more.",
             "span_start": 288.967, "span_end": 292.367},
        ]
        (scenes / "cues.json").write_text(
            json.dumps({"spans": spans}, indent=1))
        atoms = [
            ("1930,", 282.2269, 283.1469), ("more", 283.1469, 283.2269),
            ("than", 283.2269, 283.4069), ("1,300", 283.4069, 284.2069),
            ("banks", 284.2069, 284.7869),
            ("suspended.", 284.7869, 285.7069),
            ("In", 285.8869, 285.9869),
            ("1931,", 285.9869, 287.2469), ("nearly", 287.2469, 287.4069),
            ("2,300.", 287.4069, 287.9269),
            ("In", 288.96692, 289.1069),
            ("1932,", 289.1069, 290.1469), ("nearly", 290.1469, 290.2869),
            ("1,500", 290.2869, 290.9469), ("more.", 290.9469, 291.3869),
        ]
        asr = json.dumps([{"word": w, "start": s, "end": e}
                          for w, s, e in atoms])
        (voice / "asr-words.json").write_text(asr)
        (packet / "narration-alignment.json").write_text(json.dumps({
            "asr_sha256": hashlib.sha256(asr.encode()).hexdigest()}))
        _run(TOOLS / "build_corrected_asr.py", "--packet", packet,
             "--scenes", scenes, "--voice", voice)
        corrected = json.loads(
            (scenes / "asr-corrected.json").read_text())
        self.assertEqual(len(corrected), 19)
        cue64 = corrected[8:13]
        self.assertEqual([e["word"] for e in cue64],
                         ["In", "1931,", "nearly", "twenty-three",
                          "hundred."])
        # every token of the cue carries a stamp at its own
        # atoms (the defect piled all five at 289.0169,
        # inside the NEXT cue): the opener sits a tenth of
        # a millisecond before the rounded span start — its
        # own atom — and the rest are inside the span
        self.assertEqual(cue64[0]["start"], 285.8869)
        for e in cue64[1:]:
            self.assertGreaterEqual(e["start"], 285.887)
            self.assertLess(e["start"], 288.967)
        starts = [e["start"] for e in cue64]
        self.assertEqual(starts, sorted(starts))
        self.assertEqual(len(set(starts)), 5)
        # the cue's own timed atoms drive the stamps:
        # 'nearly' matched at its atom's start, 'hundred.'
        # ends at the digit atom's end
        self.assertEqual(cue64[2]["start"], 287.2469)
        self.assertEqual(cue64[4]["end"], 287.9269)
        # the next cue's opening word carries its own
        # atom's stamp — not an interpolation at the span
        # start, not dragged up to the pile
        self.assertEqual(corrected[13]["word"], "In")
        self.assertEqual(corrected[13]["start"], 288.9669)
        # the boundary atoms are CHECKED, not dropped:
        # both are logged as out-of-span matches of their
        # own cues, and neither appears as a dropped form
        log = json.loads(
            (scenes / "asr-corrected-log.json").read_text())
        self.assertIn({"cue": "TST_064", "form": "in",
                       "at": 285.887},
                      log["out_of_span_matches"])
        self.assertIn({"cue": "TST_065", "form": "in",
                       "at": 288.967},
                      log["out_of_span_matches"])
        self.assertNotIn({"cue": "TST_064", "form": "in",
                          "at": 288.967},
                         log["dropped_forms"])

    def test_corrected_asr_early_opener_keeps_its_words(self):
        # Round 8 (re-attack 4, J-NEW): the old
        # BOUNDARY_EPS carve-out closed only the exact
        # rounding quantum — a next-cue opener stamped
        # 0.6 ms, 2 ms or 10 ms early was bucketed into
        # the previous cue by its start and its own cue
        # went wordless (opener interpolated at the span
        # start). Under the text-first partition every
        # opener keeps its own atom's stamp.
        for early_ms in (0.6, 2.0, 10.0):
            packet = self.td / f"packet-{early_ms}"
            scenes = self.td / f"scenes-{early_ms}"
            voice = self.td / f"voice-{early_ms}"
            for d in (packet, scenes, voice):
                d.mkdir(parents=True)
            spans = [
                {"id": "TST_A", "para": "M", "beat": "M",
                 "text": "the gold reserve held firm",
                 "span_start": 10.0, "span_end": 12.0},
                {"id": "TST_B", "para": "M", "beat": "M",
                 "text": "in the vault below town",
                 "span_start": 12.0, "span_end": 14.0},
            ]
            (scenes / "cues.json").write_text(
                json.dumps({"spans": spans}, indent=1))
            opener = 12.0 - early_ms / 1000.0
            atoms = [
                ("the", 10.0, 10.3), ("gold", 10.3, 10.6),
                ("reserve", 10.6, 11.0), ("held", 11.0, 11.4),
                ("firm", 11.4, 11.9),
                ("in", opener, opener + 0.25),
                ("the", 12.3, 12.6), ("vault", 12.6, 13.0),
                ("below", 13.0, 13.4), ("town", 13.4, 13.9),
            ]
            asr = json.dumps([{"word": w, "start": s, "end": e}
                              for w, s, e in atoms])
            (voice / "asr-words.json").write_text(asr)
            (packet / "narration-alignment.json").write_text(
                json.dumps({"asr_sha256": hashlib.sha256(
                    asr.encode()).hexdigest()}))
            _run(TOOLS / "build_corrected_asr.py",
                 "--packet", packet, "--scenes", scenes,
                 "--voice", voice)
            corrected = json.loads(
                (scenes / "asr-corrected.json").read_text())
            log = json.loads(
                (scenes / "asr-corrected-log.json").read_text())
            self.assertEqual(corrected[5]["word"], "in")
            self.assertEqual(corrected[5]["start"],
                             round(opener, 4),
                             f"early={early_ms}ms")
            self.assertEqual(log["matched_tokens"],
                             log["tokens"],
                             f"early={early_ms}ms")

    def test_missing_build_spec_refused(self):
        (self.packet / "build" / "build-spec.json").unlink()
        r = subprocess.run(
            [PY, "-B", str(TOOLS / "build_cues.py"),
             "--packet", str(self.packet), "--scenes", str(self.scenes),
             "--voice", str(self.voice)],
            capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("build spec not found", r.stderr + r.stdout)

    def test_pool_data_lives_in_the_spec_not_the_code(self):
        # a credit carried only by the packet's pool-build.json
        # data must land in pool-src.json unchanged — the
        # toolchain code holds no episode values.
        spec = json.loads(
            (self.packet / "build" / "pool-build.json").read_text())
        spec["credit_fix"] = {"photo-alpha": "Data-Carried Credit"}
        (self.packet / "build" / "pool-build.json").write_text(
            json.dumps(spec))
        _run(TOOLS / "build_cues.py", "--packet", self.packet,
             "--scenes", self.scenes, "--voice", self.voice)
        _run(TOOLS / "measure_faces.py", "--scenes", self.scenes,
             "--tmp-dir", self.td / "face-tmp")
        _run(TOOLS / "build_pool_src.py", "--scenes", self.scenes,
             "--pool-spec", self.packet / "build" / "pool-build.json")
        pool_src = json.loads((self.scenes / "pool-src.json").read_text())
        by_id = {e["asset_id"]: e for e in pool_src["assets"]}
        self.assertEqual(by_id["photo-alpha"]["credit"],
                         "Data-Carried Credit")


GOLDEN_SHOTLIST_SHA256 = \
    "7b2115e7eebfe911ff159ab527da0518ed677f3478f7168fdb3a97487fa105e5"

if __name__ == "__main__":
    unittest.main()
