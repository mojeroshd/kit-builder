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
