"""Regression tests for the v4.1–v4.2 gate hardening (AUD-007, 042-047, 061, 065, 066-068)."""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path

import check as C
import parse as P
import tts as T

ROOT = Path(__file__).resolve().parent

BOARD = """# 02_STORYBOARD
Pipeline Version: Pipeline v4.2
Run Key: RUN-20261008-test-e1
Revision: 1
Status: DRAFT

### SHOT 1.1 [OBJECT]
Visual Route: SCENE
Narration Span: The port opens at dawn. <short pause> Ships queue offshore.
Continuity Link: New Composition
Spec: A Lucide Ship icon rests on a lane.

### SHOTS 1.2-1.3 [DIAGRAM]
Visual Route: SCENE
1.2: Cranes lift 2 million dollars of cargo.
1.3: Then the gate closes.
Continuity Link: New Composition
Spec: A flow of boxes passes a gate.

### SHOT 1.4 [OBJECT]
Visual Route: HOLD
Narration Span: Nothing moves.
Continuity Link: Hold Composition 1.2

### SHOT 1.5 [OBJECT]
Visual Route: BUILD
Narration Span: One box turns accent.
Continuity Link: Builds on Composition 1.2
Spec: Using the previous composition, change only one box. Keep every other subject, object, relationship and placement unchanged.
"""


def run_check(*args, cwd):
    run = subprocess.run([sys.executable, str(ROOT / "check.py"), *args, "--report-dir", str(cwd)],
                         cwd=cwd, capture_output=True, text=True, timeout=60)
    return run.returncode, json.loads(run.stdout)


class ExportAndTiming(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        (self.dir / "sb.md").write_text(BOARD, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def export(self):
        code, out = run_check("export-storyboard", "sb.md", "--out", "data", cwd=self.dir)
        self.assertEqual(code, 0, out)
        spans = json.loads((self.dir / "data" / "spans.json").read_text())
        timing = json.loads((self.dir / "data" / "timing.estimated.json").read_text())
        return spans, timing

    def test_shot_model_contains_group_members_and_real_routes(self):
        shots, errors = C.shot_model(BOARD)
        self.assertEqual(errors, [])
        self.assertEqual([s["shot_id"] for s in shots], ["1.1", "1.2", "1.3", "1.4", "1.5"])
        self.assertEqual([s["route"] for s in shots], ["SCENE", "SCENE", "SCENE", "HOLD", "BUILD"])

    def test_export_keeps_every_span_route_and_composition_owner(self):
        spans, timing = self.export()
        self.assertEqual([s["shot_id"] for s in spans["spans"]], ["1.1", "1.2", "1.3", "1.4", "1.5"])
        self.assertEqual([s["route"] for s in spans["spans"]], ["SCENE", "SCENE", "SCENE", "HOLD", "BUILD"])
        keys = {s["shot_id"]: s["composition_key"] for s in spans["spans"]}
        self.assertEqual(keys["1.3"], "Shot_1_2")      # group member shares the group image
        self.assertEqual(keys["1.4"], "Shot_1_2")      # HOLD points at its owner
        self.assertEqual(keys["1.5"], "Shot_1_2")      # BUILD continues the base composition
        self.assertEqual(timing["spans"][-1]["end_seconds"], timing["audio"]["duration_seconds"])

    def test_estimate_prices_pause_tags_and_uses_meta_fps(self):
        spans, timing = self.export()
        first = timing["spans"][0]
        plain = P.count_words(first["narration"]) * 60.0 / C.BRD["speech_words_per_minute"]
        self.assertGreater(first["end_seconds"] - first["start_seconds"], plain)
        (self.dir / "data" / "meta.json").write_text(json.dumps({"fps": 60}))
        spans2, _ = self.export()
        self.assertEqual(spans2["fps"], 60)

    def measured(self, mutate=None):
        _, timing = self.export()
        timing["estimated"] = False
        # stitched chunks carry 0.12 s of silence between spans
        t = 0.0
        for span in timing["spans"]:
            span["start_seconds"], span["end_seconds"] = round(t, 3), round(t + 1.5, 3)
            t += 1.62
        timing["audio"]["duration_seconds"] = timing["spans"][-1]["end_seconds"]
        if mutate:
            mutate(timing)
        path = self.dir / "timing.json"
        path.write_text(json.dumps(timing), encoding="utf-8")
        return run_check("timing", "timing.json", "sb.md", cwd=self.dir)

    def test_timing_accepts_stitch_gaps(self):
        code, out = self.measured()
        self.assertEqual((code, out["errors"], out["warnings"]), (0, [], []))

    def test_timing_rejects_wrong_run_missing_shot_and_duration(self):
        code, out = self.measured(lambda t: t.update(run_key="RUN-20261008-other-e1"))
        self.assertEqual(code, 1)
        self.assertTrue(any("run_key" in e for e in out["errors"]))
        code, out = self.measured(lambda t: t["spans"].pop(2))
        self.assertTrue(any("shot ids do not match" in e and "1.3" in e for e in out["errors"]))
        code, out = self.measured(lambda t: t["audio"].update(duration_seconds=99))
        self.assertTrue(any("last span end" in e for e in out["errors"]))

    def test_timing_rejects_nan_infinity_and_negative_times(self):
        code, out = self.measured(lambda t: t["spans"][0].update(start_seconds=float("nan")))
        self.assertEqual(code, 1)
        self.assertTrue(any("non-standard JSON numeric" in e for e in out["errors"]))
        code, out = self.measured(lambda t: t["spans"][-1].update(end_seconds=float("inf")))
        self.assertEqual(code, 1)
        self.assertTrue(any("non-standard JSON numeric" in e for e in out["errors"]))
        code, out = self.measured(lambda t: t["spans"][0].update(start_seconds=-0.5))
        self.assertEqual(code, 1)
        self.assertTrue(any("non-negative" in e for e in out["errors"]))


class StitchOrder(unittest.TestCase):
    def test_numeric_order_for_ten_or_more_chunks_and_beats(self):
        with tempfile.TemporaryDirectory() as folder:
            names = [f"B{b}_C{c}.wav" for b in (1, 2, 10) for c in (1, 2, 10)]
            for name in names:
                Path(folder, name).write_bytes(b"")
            Path(folder, "B1_C1_take2.wav").write_bytes(b"")
            paths, keys, ignored = T.ordered_wavs(folder)
            self.assertEqual(keys, [(1, 1), (1, 2), (1, 10), (2, 1), (2, 2), (2, 10),
                                    (10, 1), (10, 2), (10, 10)])
            self.assertEqual(ignored, ["B1_C1_take2.wav"])

    def test_concat_entry_escapes_single_quotes(self):
        self.assertIn("'\\''", T._concat_quote("/tmp/it's/a.wav"))

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg not installed")
    def test_stitch_reencodes_mixed_formats_in_a_quoted_folder(self):
        with tempfile.TemporaryDirectory() as base:
            folder = os.path.join(base, "it's tts")
            os.makedirs(folder)
            for name, rate in (("B1_C1.wav", 24000), ("B1_C2.wav", 16000), ("B1_C10.wav", 24000)):
                md = os.path.splitext(name)[0] + ".md"
                Path(folder, md).write_text("approved transcript\n", encoding="utf-8")
                with wave.open(os.path.join(folder, name), "wb") as w:
                    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate)
                    w.writeframes(struct.pack("<h", 1000) * (rate // 2))   # 0.5 s
            Path(folder, "TTS_INDEX.md").write_text(
                "Spoken SHA-256: " + "a" * 64 + "\n", encoding="utf-8")
            out = os.path.join(base, "audio", "narration.wav")
            result = T.stitch_chunks(folder, out, gap_ms=120)
            self.assertEqual(result["wavs"], ["B1_C1.wav", "B1_C2.wav", "B1_C10.wav"])
            self.assertEqual(result["sample_rate"], 24000)
            with wave.open(out) as w:
                seconds = w.getnframes() / w.getframerate()
            self.assertAlmostEqual(seconds, 0.5 * 3 + 0.12 * 2, delta=0.05)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg not installed")
    def test_missing_trailing_chunk_fails_against_transcript_manifest(self):
        with tempfile.TemporaryDirectory() as folder:
            for name in ("B1_C1.md", "B1_C2.md"):
                Path(folder, name).write_text("approved transcript\n", encoding="utf-8")
            Path(folder, "TTS_INDEX.md").write_text("Spoken SHA-256: " + "a" * 64 + "\n")
            with wave.open(os.path.join(folder, "B1_C1.wav"), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
                w.writeframes(struct.pack("<h", 0) * 2400)
            with self.assertRaises(SystemExit) as caught, redirect_stdout(StringIO()):
                T.stitch_chunks(folder, os.path.join(folder, "out.wav"))
            self.assertEqual(caught.exception.code, 2)

    def test_stitch_does_not_import_check(self):
        run = subprocess.run([sys.executable, "-c", "import sys, tts; print('check' in sys.modules)"],
                             cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(run.stdout.strip(), "False")


class TextRules(unittest.TestCase):
    def script_errors(self, transcript):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "01_SCRIPT.md")
            Path(path).write_text(
                "# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: RUN-20261008-test-e1\n"
                "Revision: 1\nSpoken SHA-256: PENDING\nStatus: DRAFT\n\n## BEAT 1 - Test\n"
                f"### CHUNK 1\n#### TRANSCRIPT\n{transcript}\n", encoding="utf-8")
            report = C.Report()
            C.check_text(path, report)
            return report

    def test_advice_voice_is_blocking_including_quoted_speech(self):
        bad = self.script_errors("Regulators say the rule applies. You should sell the shares now.")
        self.assertTrue(any("advice" in e for e in bad.errors))
        quoted = self.script_errors('The minister said "you should never panic" in the speech.')
        self.assertTrue(any("advice" in e for e in quoted.errors))
        self.assertTrue(C.ADVICE_VOICE.search("I suggest you hold"))
        for text in (
            "If you're facing higher prices,",
            "What this means for your wallet is still unclear.",
            "Here is how to protect yourself.",
        ):
            report = self.script_errors(text)
            self.assertTrue(any("advice" in e for e in report.errors), text)

    def test_digit_quantities_are_not_spelled_out(self):
        ok = self.script_errors("The deal was worth 2 million dollars and 5 thousand miles of track.")
        self.assertFalse(any("Spelled-out" in e for e in ok.errors))
        bad = self.script_errors("The deal was worth two million dollars.")
        self.assertTrue(any("Spelled-out" in e for e in bad.errors))

    def test_prompt_false_positives_removed_but_real_violations_kept(self):
        fine = ("A conveyor in the port moves boxes; dispute resolution stalls at a 1:1 ratio "
                "under soft studio lighting.")
        self.assertEqual(C.prompt_hygiene_errors(fine), [])
        self.assertIsNone(C.FORBIDDEN_IN_PROMPT.search(fine))
        for bad in ("Aspect ratio 16:9.", "render in 4K", "resolution: 1080p", "a photorealistic port",
                    "a slideshow of stills", "a crowd of viewers"):
            self.assertTrue(C.FORBIDDEN_IN_PROMPT.search(bad) or C.prompt_hygiene_errors(bad), bad)
        self.assertEqual(C.prompt_hygiene_errors("Macro shot on the valve; rack focus to the gauge."), [])
        self.assertTrue(C.prompt_hygiene_errors("Product photos of the chip."))
        self.assertTrue(C.prompt_hygiene_errors("Dockworkers load containers."))
        self.assertIsNone(C.FORBIDDEN_IN_PROMPT.search("$4K per container"))
        self.assertIsNone(C.FORBIDDEN_IN_PROMPT.search("40 x 120 cm pallet"))

    def test_run_key_requires_real_date_and_rejects_future_date(self):
        report = C.Report()
        C.validate_run_key("RUN-20260230-topic-e1", "test", report)
        self.assertTrue(any("real calendar date" in error for error in report.errors), report.errors)
        future = C.dt.datetime.now(C.dt.timezone.utc).date() + C.dt.timedelta(days=2)
        run_key = f"RUN-{future:%Y%m%d}-topic-e1"
        report = C.Report()
        C.validate_run_key(run_key, "test", report)
        self.assertTrue(any("in the future" in error for error in report.errors), report.errors)


class ParseHardening(unittest.TestCase):
    def read(self, body):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "s.md")
            Path(path).write_text(
                "# 01_SCRIPT\nPipeline Version: Pipeline v4.2\nRun Key: RUN-20261008-test-e1\n"
                "Revision: 1\nSpoken SHA-256: PENDING\nStatus: DRAFT\n\n" + body, encoding="utf-8")
            return P.read_script(path)

    def test_fingerprint_covers_chunk_and_beat_structure(self):
        one = self.read("## BEAT 1 - A\n### CHUNK 1\n#### TRANSCRIPT\nOne. Two.\n")
        split = self.read("## BEAT 1 - A\n### CHUNK 1\n#### TRANSCRIPT\nOne.\n### CHUNK 2\n#### TRANSCRIPT\nTwo.\n")
        self.assertNotEqual(P.spoken_fingerprint(one), P.spoken_fingerprint(split))

    def test_initials_and_number_sign_do_not_split_sentences(self):
        self.assertEqual(len(P.sentences("J. P. Morgan led the deal. Then it ended.")), 2)
        self.assertEqual(len(P.sentences("It ranked No. 5 overall. Then it fell.")), 2)

    def test_hash_inside_a_transcript_is_text_but_headings_still_fail(self):
        ok = self.read("## BEAT 1 - A\n### CHUNK 1\n#### TRANSCRIPT\nIt was #1 in sales.\n")
        self.assertEqual(ok.errors, [])
        bad = self.read("## BEAT 1 - A\n### CHUNK 1\n#### TRANSCRIPT\nWords here.\n## Extra heading\n")
        self.assertTrue(bad.errors)

    def test_report_dir_defaults_to_cwd(self):
        old = os.environ.pop("SP_REPORT_DIR", None)
        try:
            self.assertEqual(P.report_dir(), os.getcwd())
        finally:
            if old is not None:
                os.environ["SP_REPORT_DIR"] = old


class RemotionGate(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "04_REMOTION_EPISODE"
        shutil.copytree(ROOT / "EPISODE_SKELETON", self.root,
                        ignore=shutil.ignore_patterns("node_modules"))
        self.board = Path(self.tmp.name) / "sb.md"
        self.board.write_text(BOARD, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def gate(self, *extra):
        return run_check("remotion", str(self.root), str(self.board), *extra, cwd=Path(self.tmp.name))

    def test_untouched_skeleton_is_not_deliverable(self):
        code, out = self.gate()
        self.assertEqual(code, 1)
        text = "\n".join(out["errors"])
        for needle in ("run_key is a placeholder", "src/dev/", "placeholder / fixture text"):
            self.assertIn(needle, text)

    def test_filled_delivery_passes_and_final_requires_measured_timing(self):
        shutil.rmtree(self.root / "src" / "dev")
        pkg = json.loads((self.root / "package.json").read_text())
        pkg["scripts"].pop("dev:style")
        (self.root / "package.json").write_text(json.dumps(pkg))
        shots, _ = C.shot_model(BOARD)
        data = self.root / "src" / "data"
        meta = json.loads((data / "meta.json").read_text())
        meta["run_key"] = "RUN-20261008-test-e1"
        (data / "meta.json").write_text(json.dumps(meta))
        shot_rows, _ = C.shot_model(BOARD)
        owners = C.composition_owners(shot_rows)
        ts_rows = []
        for shot in shot_rows:
            link_field = ""
            if shot["route"] == "BUILD" and shot.get("link_target"):
                link_field = f", buildsOn: '{shot['link_target']}'"
            elif shot["route"] == "HOLD" and shot.get("link_target"):
                link_field = f", holdsFrom: '{shot['link_target']}'"
            ts_rows.append(
                f"{{ id: '{shot['shot_id']}', route: '{shot['route']}', "
                f"compositionKey: '{owners[shot['shot_id']]}'{link_field} }},")
        (data / "storyboard.ts").write_text(
            "export const shots = [\n" + "\n".join(ts_rows) + "\n];\n")
        template = (self.root / "src" / "scenes" / "Shot_1_1.tsx").read_text()
        filled = template.replace("TEMPLATE ONLY", "Directed shot").replace('kicker="Template"', 'kicker="Opening"')
        (self.root / "src" / "scenes" / "Shot_1_1.tsx").write_text(filled)
        (self.root / "src" / "scenes" / "Shot_1_2.tsx").write_text(
            filled.replace("Shot_1_1", "Shot_1_2").replace("WHO PAID FOR IT?", "THE SECOND CONTRACT").replace("'1.1'", "'1.2'"))
        thumb = self.root / "src" / "scenes" / "ThumbnailStill.tsx"
        thumb.write_text(thumb.read_text().replace("TEMPLATE ONLY", "Episode hero"))
        (data / "cinema.json").write_text(json.dumps({
            "schema_version": "cinema-1.0", "grade": "commercial", "sfx": {"enabled": True, "volume": 0.2},
            "windows": {
                "Shot_1_1": {"shot": "hero-reveal", "camera": "reveal-rise", "layout": "center-slam",
                             "transition_in": "cut", "props": ["LedgerBook", "Document", "CoinStack"]},
                "Shot_1_2": {"shot": "macro-detail", "camera": "macro-slide", "layout": "anchored",
                             "transition_in": "whip-left", "props": ["Document"]}}}))
        code, out = run_check("export-storyboard", str(self.board), "--out", str(data), cwd=Path(self.tmp.name))
        self.assertEqual(code, 0, out)
        shutil.copy(data / "timing.estimated.json", data / "timing.json")
        code, out = self.gate()
        self.assertEqual(out["errors"], [])
        code, out = self.gate("--final")
        self.assertEqual(code, 1)
        self.assertTrue(any("still estimated" in e for e in out["errors"]))

    def test_final_gate_requires_narration_file_matching_measured_duration(self):
        root = self.root
        data = root / "src" / "data"
        measured = {
            "estimated": False,
            "fps": 30,
            "run_key": "RUN-20261008-test-e1",
            "audio": {"file": "audio/narration.wav", "duration_seconds": 1.0},
            "spans": [{"shot_id": "1.1", "narration": "A measured line.", "start_seconds": 0.0,
                       "end_seconds": 1.0}],
        }
        (data / "timing.json").write_text(json.dumps(measured))
        rep = C.Report()
        C.check_remotion(str(root), None, rep, final=True)
        self.assertTrue(any("narration audio is missing" in error for error in rep.errors), rep.errors)
        audio = root / "public" / "audio" / "narration.wav"
        audio.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(audio), "wb") as wav:
            wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(24000)
            wav.writeframes(struct.pack("<h", 0) * 1200)
        rep = C.Report()
        C.check_remotion(str(root), None, rep, final=True)
        self.assertTrue(any("does not match timing" in error for error in rep.errors), rep.errors)

    def test_non_object_cinema_input_writes_fatal_json_instead_of_traceback(self):
        shutil.rmtree(self.root / "src" / "dev")
        pkg = json.loads((self.root / "package.json").read_text())
        pkg["scripts"].pop("dev:style")
        (self.root / "package.json").write_text(json.dumps(pkg))
        (self.root / "src" / "data" / "cinema.json").write_text("[]")
        code, out = self.gate()
        self.assertEqual(code, 2)
        self.assertTrue(out["fatal"])
        self.assertTrue((Path(self.tmp.name) / "GATE_REMOTION.json").is_file())

    def test_invalid_export_does_not_write_partial_output(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "sb.md").write_text(BOARD.replace("Visual Route: SCENE", "Visual Route: UNKNOWN", 1))
            target = root / "must-not-exist"
            code, out = run_check("export-storyboard", "sb.md", "--out", str(target), cwd=root)
            self.assertEqual(code, 1)
            self.assertFalse(target.exists())

    def test_export_rejects_two_output_argument_forms(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "sb.md").write_text(BOARD)
            code, out = run_check("export-storyboard", "sb.md", "one", "--out", "two", cwd=Path(folder))
            self.assertEqual(code, 2)
            self.assertIn("either the positional", out["fatal"])


class DocsMatchCode(unittest.TestCase):
    def test_pipeline_command_list_covers_every_stage(self):
        import re

        text = (ROOT / "PIPELINE.md").read_text(encoding="utf-8")
        section = text[text.index("## 8. Gate commands"):text.index("## 9.")]
        documented = set(re.findall(r"(?m)^\s{4}python check\.py\s+([a-z-]+)\b", section))
        self.assertEqual(documented, set(C.EXPECTED_ARGS))
        self.assertIn("tts.py stitch", section)

    def test_package_has_one_version_string(self):
        for name in ("INSTRUCTION.md", "PIPELINE.md", "AUDIO_SYNC.md"):
            self.assertIn(P.VERSION, (ROOT / name).read_text(encoding="utf-8"), name)
        meta = json.loads((ROOT / "EPISODE_SKELETON/src/data/meta.json").read_text())
        self.assertEqual(meta["pipeline_version"], P.VERSION)


if __name__ == "__main__":
    unittest.main()
