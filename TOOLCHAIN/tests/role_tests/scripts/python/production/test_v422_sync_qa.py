"""v4.2.2: narration sync gate, data-front camera gate, stills QA stage and the aligner."""
import json
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE / "tools"))
import check as C  # noqa: E402
import parse as P  # noqa: E402
import align_timing as A  # noqa: E402

SPANS = [
    {"shot_id": "1.1", "narration": "Ships wait outside the port.", "route": "SCENE", "composition_key": "Shot_1_1"},
    {"shot_id": "1.2", "narration": "The queue reached 40 percent of the fleet.", "route": "HOLD", "composition_key": "Shot_1_1"},
    {"shot_id": "1.3", "narration": "Then 12 cranes stopped.", "route": "SCENE", "composition_key": "Shot_1_3"},
]


class Fixture(unittest.TestCase):
    def build(self, shot_1_1, shot_1_3="export const Shot_1_3 = () => null;\n", camera="orbit"):
        root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        (root / "src" / "data").mkdir(parents=True)
        (root / "src" / "scenes").mkdir(parents=True)
        (root / "src" / "data" / "spans.json").write_text(json.dumps({"spans": SPANS}))
        (root / "src" / "scenes" / "Shot_1_1.tsx").write_text(shot_1_1)
        (root / "src" / "scenes" / "Shot_1_3.tsx").write_text(shot_1_3)
        sheet = {"windows": {"Shot_1_1": {"camera": camera}, "Shot_1_3": {"camera": "push-in"}}}
        return root, sheet

    def sync(self, shot):
        root, _ = self.build(shot)
        report = C.Report()
        C.check_sync(str(root), report)
        return report


class SyncGate(Fixture):
    def test_anchored_number_on_its_span_passes(self):
        r = self.sync("<KineticNumber value=\"40\" unit=\"%\" start={sync.at('1.2')} />")
        self.assertEqual(r.errors, [])

    def test_unanchored_number_is_blocked(self):
        r = self.sync('<KineticNumber value="40" unit="%" start={12} />')
        self.assertIn("without a span anchor", "\n".join(r.errors))
        r = self.sync("<TitleSlam start={12}>40</TitleSlam>")
        self.assertIn("without a span anchor", "\n".join(r.errors))
        r = self.sync("<KineticNumber value={40} start={12} />")
        self.assertIn("without a span anchor", "\n".join(r.errors))

    def test_number_anchored_before_it_is_said_is_blocked(self):
        r = self.sync("<KineticNumber value=\"40\" start={sync.at('1.1')} />")
        self.assertIn("before span 1.2 says it", "\n".join(r.errors))

    def test_anchor_to_another_window_is_blocked(self):
        r = self.sync("<TitleSlam text=\"12 CRANES\" start={sync.at('1.3')} />")
        self.assertIn("not in window Shot_1_1", "\n".join(r.errors))

    def test_negative_delay_is_blocked(self):
        r = self.sync("<KineticNumber value=\"40\" start={sync.at('1.2', -0.5)} />")
        self.assertIn("negative delay", "\n".join(r.errors))

    def test_text_without_digits_is_ignored_and_unsaid_number_warns(self):
        r = self.sync("<>\n<TitleSlam text=\"THE QUEUE\" start={8} />\n"
                      "<AnchorLabel cam={cam} at={[0, 1, 0]} text=\"Berth 7\" start={sync.at('1.1')} />\n</>")
        self.assertEqual(r.errors, [])
        self.assertIn("'7'", "\n".join(r.warnings))

    def test_data_primitive_needs_an_anchor(self):
        r = self.sync("<Column value={40} scaleMax={100} grow={ease.outCubic(clamp01(f / 30))} />")
        self.assertIn("<Column> shows a number/data mark without a span anchor", "\n".join(r.errors))
        r = self.sync("<Column value={40} scaleMax={100} grow={ease.outCubic(sync.progress('1.2', 1.2))} />")
        self.assertEqual(r.errors, [])

    def test_arrow_functions_inside_props_do_not_end_the_element(self):
        r = self.sync("<KineticNumber caption={(() => 'x')()} value=\"40\" start={sync.at('1.2')} />")
        self.assertEqual(r.errors, [])


class DataCamera(Fixture):
    def run_gate(self, shot, camera):
        root, sheet = self.build(shot, camera=camera)
        report = C.Report()
        C.check_data_camera(str(root), ["Shot_1_1", "Shot_1_3"], sheet, report)
        return report

    def test_columns_need_data_front(self):
        text = "\n".join(self.run_gate("camera={orbit({})}\n<Column value={4} scaleMax={10} />", "orbit").errors)
        self.assertIn("without the dataFront() camera", text)
        self.assertIn("cinema.json camera is 'orbit'", text)

    def test_data_front_passes(self):
        r = self.run_gate("camera={dataFront({ target: [0, 1.5, 0] })}\n<Column value={4} scaleMax={10} />", "data-front")
        self.assertEqual(r.errors, [])


class Limits(unittest.TestCase):
    def test_qa_limits_ship(self):
        self.assertEqual(P.limits()["qa"]["stills_per_window"], 2)


class Aligner(unittest.TestCase):
    def words(self, text, t0=0.5, step=0.4, gap_after=None):
        out, t = [], t0
        for i, w in enumerate(text.split()):
            out.append({"word": " " + w, "start": round(t, 3), "end": round(t + step * 0.8, 3)})
            t += step + (1.0 if gap_after == i else 0)
        return out

    def test_spans_tile_and_start_on_first_word(self):
        spans = [{"shot_id": s["shot_id"], "narration": s["narration"]} for s in SPANS]
        heard = " ".join(s["narration"] for s in SPANS).replace("40 percent", "40%")
        timed, report = A.align(spans, self.words(heard, gap_after=4), 9.0)
        self.assertEqual(report["problems"], [])
        self.assertEqual(timed[0]["start_seconds"], 0.5)
        for a, b in zip(timed, timed[1:]):
            self.assertEqual(a["end_seconds"], b["start_seconds"])
        self.assertEqual(timed[-1]["end_seconds"], 9.0)
        self.assertEqual([t["narration"] for t in timed], [s["narration"] for s in SPANS])

    def test_unplaceable_last_span_is_reported(self):
        spans = [{"shot_id": "1.1", "narration": "alpha beta"}, {"shot_id": "1.2", "narration": "gamma delta"}]
        _, report = A.align(spans, self.words("alpha beta"), 3.0)
        self.assertIn("refusing to invent a timestamp", "\n".join(report["problems"]))

    def test_aligner_uses_canonical_tokens_with_spoken_symbol_normalization(self):
        self.assertEqual(A.tokens("Supply—demand"), P.tokens("Supply demand"))
        self.assertEqual(A.tokens("40%"), P.tokens("40 percent"))

    def test_counting_uses_one_tokenizer_and_sentence_split_handles_abbreviations(self):
        self.assertEqual(P.count_words("Supply—demand broke."), len(P.tokens("Supply—demand broke.")))
        self.assertEqual(len(P.sentences("Apple Inc. Then it shipped.")), 2)
        self.assertEqual(len(P.sentences("It hit the U.S. Then it stopped.")), 2)
        self.assertEqual(len(P.sentences("He stopped... Nobody moved.")), 2)

    def test_alignment_uses_verified_stitch_report_gap_and_audio_hash(self):
        with tempfile.TemporaryDirectory() as folder:
            audio = Path(folder) / "narration.wav"
            audio.write_bytes(b"audio bytes")
            report = Path(folder) / "TTS_STITCH_REPORT.json"
            report.write_text(json.dumps({
                "out": str(audio), "gap_ms": 200,
                "master_sha256": hashlib.sha256(audio.read_bytes()).hexdigest(),
            }))
            self.assertEqual(A.stitch_gap_ms(str(audio), str(report), None), 200)
            with self.assertRaisesRegex(ValueError, "disagrees"):
                A.stitch_gap_ms(str(audio), str(report), 120)
            audio.write_bytes(b"changed audio")
            with self.assertRaisesRegex(ValueError, "hash"):
                A.stitch_gap_ms(str(audio), str(report), None)


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg not installed")
class Stills(Fixture):
    @unittest.skipUnless(shutil.which("ffprobe"), "ffprobe not installed")
    def test_invalid_video_writes_machine_readable_gate(self):
        root, _ = self.build("x")
        (root / "src" / "data" / "timing.estimated.json").write_text(json.dumps({
            "estimated": True, "audio": {"duration_seconds": 3},
            "spans": [
                {"shot_id": "1.1", "start_seconds": 0, "end_seconds": 1},
                {"shot_id": "1.2", "start_seconds": 1, "end_seconds": 2},
                {"shot_id": "1.3", "start_seconds": 2, "end_seconds": 3},
            ],
        }))
        video = root / "empty.mp4"
        video.write_bytes(b"")
        reports = root / "reports"
        result = subprocess.run(
            [sys.executable, str(HERE / "check.py"), "stills", str(root), str(video),
             "--report-dir", str(reports)],
            capture_output=True, text=True,
        )
        payload = json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertTrue(payload["fatal"])
        self.assertTrue((reports / "GATE_STILLS.json").is_file())
        self.assertNotIn("Traceback", result.stderr)

    def test_static_window_warns_and_sheets_are_built(self):
        root, _ = self.build("x")
        data = root / "src" / "data"
        (data / "timing.json").write_text('{"estimated": true}')
        (data / "timing.estimated.json").write_text(json.dumps({
            "estimated": True, "audio": {"duration_seconds": 10},
            "spans": [{"shot_id": "1.1", "start_seconds": 0, "end_seconds": 3},
                      {"shot_id": "1.2", "start_seconds": 3, "end_seconds": 5},
                      {"shot_id": "1.3", "start_seconds": 5, "end_seconds": 10}]}))
        video = str(root / "v.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=0x101418:s=320x180:d=5,noise=alls=8:allf=t",
                        "-f", "lavfi", "-i", "testsrc2=s=320x180:d=5", "-filter_complex", "[0:v][1:v]concat=n=2:v=1[o]",
                        "-map", "[o]", "-r", "30", video], check=True)
        report = C.Report()
        C.check_stills(str(root), video, str(root / "qa"), report)
        self.assertEqual(report.errors, [])
        runs = report.checks["stills"]["static_runs"]
        self.assertEqual([r["window"] for r in runs], ["Shot_1_1"])
        self.assertTrue((root / "qa" / "sheet_01.jpg").is_file())
        self.assertTrue((root / "qa" / "CONTACT_SHEETS.md").is_file())


if __name__ == "__main__":
    unittest.main()
