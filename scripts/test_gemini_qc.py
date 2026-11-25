"""Unit tests for gemini_qc. All HTTP is replayed through a fake send();
no test touches the network or spends Gemini quota."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "gemini_qc",
    Path(__file__).resolve().parents[1] / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python" / "gemini_qc.py",
)
qc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qc)

FAKE_KEY = "TEST-KEY-DO-NOT-LEAK"


def model_reply(obj):
    """A generateContent response carrying obj as JSON text."""
    return 200, {}, json.dumps({
        "candidates": [{"content": {"parts": [{"text": json.dumps(obj)}]}}]
    }).encode()


class FakeSend:
    """Routes by URL substring; records every call."""

    def __init__(self, routes):
        self.routes = routes  # list of (url_substring, callable(FakeSend, method, url, headers, body) -> (status, headers, body))
        self.calls = []

    def __call__(self, method, url, headers=None, body=None, timeout=None):
        self.calls.append((method, url))
        for needle, handler in self.routes:
            if needle in url:
                return handler(self, method, url, headers, body)
        raise AssertionError(f"unexpected URL: {url}")

    def count(self, needle):
        return sum(1 for _m, u in self.calls if needle in u)


def upload_routes(generate_handler):
    def start(_s, _m, _u, _h, _b):
        return 200, {"X-Goog-Upload-URL": "https://upload.example/session-1"}, b"{}"

    def transfer(_s, _m, _u, _h, _b):
        return 200, {}, json.dumps({"file": {
            "name": "files/abc", "uri": "https://files.example/abc",
            "mimeType": "video/mp4", "state": "ACTIVE"}}).encode()

    return [("upload/v1beta/files", start), ("upload.example", transfer),
            (":generateContent", generate_handler)]


class PlanTests(unittest.TestCase):
    def _args(self, **over):
        base = dict(episode="E-test", video="", audio="", script="", sources=[],
                    stills=[], thumbnails=[], passes="", model_video=qc.MODEL_QUALITY,
                    model_routine=qc.MODEL_ROUTINE, budget=5)
        base.update(over)
        return type("Args", (), base)()

    def test_full_plan_is_four_requests_within_budget(self):
        with tempfile.TemporaryDirectory() as td:
            still = Path(td, "s1.jpg"); still.write_bytes(b"\xff\xd8")
            plan = qc.build_plan(self._args(
                video="ep.mp4", script="script.md", sources=["a.md", "b.md"], stills=[str(still)]))
        self.assertEqual([p["name"] for p in plan], ["video", "audio", "stills", "text"])
        self.assertEqual(sum(p["requests"] for p in plan), 4)
        self.assertLessEqual(sum(p["requests"] for p in plan), 5)

    def test_plan_filter(self):
        plan = qc.build_plan(self._args(video="ep.mp4", script="s.md", passes="video"))
        self.assertEqual([p["name"] for p in plan], ["video"])

    def test_plan_cli_makes_no_requests(self):
        send = FakeSend([])
        code = qc.main(["plan", "--video", "ep.mp4", "--script", "s.md"], send=send)
        self.assertEqual(code, 0)
        self.assertEqual(send.calls, [])


class DiffTests(unittest.TestCase):
    def test_clean_transcript_has_no_findings(self):
        text = "On October 16th two speculators lost a fortune in copper."
        self.assertEqual(qc.diff_transcript(text, text), [])

    def test_substitution_and_drop_are_flagged(self):
        script = "On October 16th two speculators lost a fortune trying to corner United Copper."
        heard = "On October 16th two speculators lost a fortune trying to corner United Steel."
        findings = qc.diff_transcript(script, heard)
        self.assertIn("substituted_words", {f["type"] for f in findings})
        self.assertTrue(all(f["severity"] in ("major", "minor") for f in findings))

    def test_insertion_is_flagged(self):
        script = "He held no public office. The banks closed on Monday."
        heard = "He held no public office. The banks suddenly closed on Monday."
        findings = qc.diff_transcript(script, heard)
        self.assertIn("added_words", {f["type"] for f in findings})

    def test_dropped_phrase_is_major(self):
        script = "He held no public office and answered to no voter in the land."
        heard = "He held no public office."
        findings = qc.diff_transcript(script, heard)
        self.assertTrue(any(f["type"] == "dropped_words" and f["severity"] == "major" for f in findings))

    # v2.9 (harvest-7 fix round 2, item 16) — the audit-4 F3/F4
    # false majors on CORRECT transcripts, and the audit-3 #8
    # erasures.
    def test_decimal_and_comma_group_are_not_false_majors(self):
        script = "The rate hit 22.6 percent on 1,200 contracts."
        heard = "The rate hit twenty-two point six percent on one thousand two hundred contracts."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_scale_word_after_decimal_is_not_a_false_major(self):
        script = "The loan was $2.4 billion in total."
        heard = "The loan was two point four billion dollars in total."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_irregular_contractions_are_not_false_majors(self):
        script = "He can't pay and won't pay."
        heard = "He cannot pay and will not pay."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_currency_swap_trips_a_major(self):
        script = "He paid five dollars for the note."
        heard = "He paid five pounds for the note."
        findings = qc.diff_transcript(script, heard)
        self.assertTrue(any(f["type"] == "currency_mismatch"
                            and f["severity"] == "major"
                            for f in findings))

    def test_year_style_number_change_trips_a_major(self):
        script = "In nineteen seventy-one the window closed."
        heard = "In nineteen seventy-two the window closed."
        findings = qc.diff_transcript(script, heard)
        self.assertTrue(any(f["type"] == "number_mismatch"
                            and f["severity"] == "major"
                            for f in findings))

    def test_year_style_number_unchanged_is_clean(self):
        text = "In nineteen seventy-one the window closed."
        self.assertEqual(qc.diff_transcript(text, text), [])

    # v2.10 (harvest-8 F2/F3) — the next false-major shapes on
    # CORRECT transcripts: a digit decimal heard in its spoken
    # "point" form, and the subject+'s contraction family.
    def test_digit_decimal_heard_as_point_is_not_a_false_major(self):
        script = "Rates rose 3.5 percent."
        heard = "Rates rose 3 point 5 percent."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_digit_decimal_multi_digit_fraction(self):
        script = "The close was 10.80 dollars."
        heard = "The close was 10 point eight zero dollars."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_digit_decimal_with_scale_heard_as_point(self):
        script = "It reached $3.5 million in a week."
        heard = "It reached 3 point 5 million dollars in a week."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_wrong_decimal_digit_still_trips_a_major(self):
        script = "Rates rose 3.5 percent."
        heard = "Rates rose 3 point 6 percent."
        findings = qc.diff_transcript(script, heard)
        self.assertTrue(any(f["type"] == "number_mismatch"
                            and f["severity"] == "major"
                            for f in findings))

    def test_subject_s_contractions_are_not_false_majors(self):
        script = "It's clear that there's a ledger, and what's written holds."
        heard = "It is clear that there is a ledger, and what is written holds."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_more_s_contractions_are_not_false_majors(self):
        script = "He's late, she's ready, and let's begin."
        heard = "He is late, she is ready, and let us begin."
        self.assertEqual(qc.diff_transcript(script, heard), [])

    def test_possessive_s_is_not_expanded(self):
        script = "The order on the desk was Nixon's."
        heard = "The order on the desk was Nixon is."
        findings = qc.diff_transcript(script, heard)
        self.assertTrue(any(f["type"] == "substituted_words"
                            for f in findings))


class ParseTests(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(qc.parse_model_json('{"findings": []}'), {"findings": []})

    def test_fenced_json(self):
        self.assertEqual(qc.parse_model_json('```json\n{"findings": []}\n```'), {"findings": []})

    def test_garbage_raises(self):
        with self.assertRaises(qc.QCError):
            qc.parse_model_json("not json at all")


class WindowTests(unittest.TestCase):
    """Harvest-7 N3/N4 (ML.ai probes, coordinator-verified):
    parse_windows accepted a trillion-second window and a
    sub-microsecond window; _shift_timestamp left a bare
    seconds stamp unshifted."""

    def test_windows_parse_unchanged(self):
        self.assertEqual(qc.parse_windows("12.5-40, 90-120"),
                         [(12.5, 40.0), (90.0, 120.0)])
        self.assertEqual(qc.parse_windows(""), [])

    def test_window_rejects_trillion_second_end(self):
        with self.assertRaises(qc.QCError):
            qc.parse_windows("0-1e12")

    def test_window_rejects_non_finite(self):
        for spec in ("0-inf", "0-1e999", "nan-10"):
            with self.assertRaises(qc.QCError, msg=spec):
                qc.parse_windows(spec)

    def test_window_rejects_sub_minimum_span(self):
        with self.assertRaises(qc.QCError):
            qc.parse_windows("0-0.0000001")
        with self.assertRaises(qc.QCError):
            qc.parse_windows("10-11.9")

    def test_shift_bare_seconds(self):
        self.assertEqual(qc._shift_timestamp("59", 30), "1:29")

    def test_shift_mm_ss_unchanged(self):
        self.assertEqual(qc._shift_timestamp("1:23", 30), "1:53")
        self.assertEqual(qc._shift_timestamp("45s", 30), "75s")
        self.assertEqual(qc._shift_timestamp("", 30), "")


class FilesFlowTests(unittest.TestCase):
    def test_upload_and_wait(self):
        send = FakeSend(upload_routes(lambda *_a: model_reply({"findings": []})))
        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as fh:
            fh.write(b"\x00" * 64)
            name = fh.name
        info = qc.files_upload(send, FAKE_KEY, name)
        self.assertEqual(info["uri"], "https://files.example/abc")
        active = qc.files_wait_active(send, FAKE_KEY, info, sleep=lambda _s: None)
        self.assertEqual(active["state"], "ACTIVE")
        self.assertEqual(send.count(":generateContent"), 0)  # uploads spend no generate requests


class RunTests(unittest.TestCase):
    def _key_file(self, td):
        key = Path(td, "key.txt"); key.write_text(FAKE_KEY)
        return str(key)

    def test_stills_run_end_to_end_and_key_never_leaks(self):
        def gen(_s, _m, _u, _h, body):
            payload = json.loads(body)
            parts = payload["contents"][0]["parts"]
            self.assertTrue(any("IMAGE 1:" in p.get("text", "") for p in parts))
            self.assertTrue(any("inlineData" in p for p in parts))
            return model_reply({"findings": [{
                "type": "text_clipped", "severity": "blocker", "timestamp": "",
                "location": "still:a.jpg", "description": "label cut at right edge",
                "evidence": "'TWO SPECULATOR'"}], "summary": "one defect"})

        send = FakeSend([(":generateContent", gen)])
        with tempfile.TemporaryDirectory() as td:
            still = Path(td, "a.jpg"); still.write_bytes(b"\xff\xd8\xff")
            out = Path(td, "report.json")
            code = qc.main(["run", "--episode", "E-test", "--stills", str(still),
                            "--key-file", self._key_file(td), "--out", str(out)], send=send)
            report = json.loads(out.read_text())
        self.assertEqual(code, qc.EXIT_FAIL)  # blocker finding -> FAIL verdict
        self.assertEqual(report["verdict"], "FAIL")
        self.assertEqual(report["budget"]["used_requests"], 1)
        self.assertNotIn(FAKE_KEY, json.dumps(report))

    def test_rate_limit_is_a_hard_stop(self):
        calls = []

        def gen(_s, _m, _u, _h, _b):
            calls.append(1)
            return 429, {}, b'{"error": {"status": "RESOURCE_EXHAUSTED"}}'

        send = FakeSend([(":generateContent", gen)])
        with tempfile.TemporaryDirectory() as td:
            still = Path(td, "a.jpg"); still.write_bytes(b"\xff\xd8\xff")
            out = Path(td, "report.json")
            code = qc.main(["run", "--stills", str(still),
                            "--key-file", self._key_file(td), "--out", str(out)], send=send)
            report = json.loads(out.read_text())
        self.assertEqual(code, qc.EXIT_INCOMPLETE)
        self.assertEqual(report["passes"][0]["status"], "rate_limited")
        self.assertEqual(len(calls), 1)  # exactly one attempt: no retry after 429

    def test_budget_guard_refuses_before_any_request(self):
        send = FakeSend(upload_routes(lambda *_a: model_reply({"findings": []})))
        with tempfile.TemporaryDirectory() as td:
            still = Path(td, "a.jpg"); still.write_bytes(b"\xff\xd8\xff")
            code = qc.main(["run", "--video", "ep.mp4", "--script", "s.md",
                            "--sources", "x.md", "--stills", str(still), "--budget", "2",
                            "--key-file", self._key_file(td)], send=send)
        self.assertEqual(code, qc.EXIT_USAGE)
        self.assertEqual(send.calls, [])

    def test_audio_pass_diffs_against_script(self):
        def gen(_s, _m, _u, _h, _b):
            return model_reply({"transcript": "He held no public office and answered to no voter."})

        send = FakeSend(upload_routes(gen))
        with tempfile.TemporaryDirectory() as td:
            audio = Path(td, "narr.mp3"); audio.write_bytes(b"\x00" * 32)
            script = Path(td, "script.md")
            script.write_text("He held no public office and answered to no voter.")
            out = Path(td, "report.json")
            code = qc.main(["run", "--audio", str(audio), "--script", str(script),
                            "--key-file", self._key_file(td), "--out", str(out)], send=send)
            report = json.loads(out.read_text())
        self.assertEqual(code, qc.EXIT_OK)
        self.assertEqual(report["passes"][0]["findings"], [])
        self.assertEqual(report["verdict"], "PASS")


class TransportTests(unittest.TestCase):
    def test_remote_disconnect_becomes_qc_error_not_traceback(self):
        import http.client
        from unittest import mock

        with mock.patch("urllib.request.urlopen",
                        side_effect=http.client.RemoteDisconnected("Remote end closed connection")):
            with self.assertRaises(qc.QCError):
                qc.http_send("POST", "https://generativelanguage.googleapis.com/v1beta/files", {}, b"{}")


class MediaResolutionTests(unittest.TestCase):
    def test_default_resolution_omits_the_field(self):
        seen = {}

        def gen(_s, _m, _u, _h, body):
            seen["parts"] = json.loads(body)["contents"][0]["parts"]
            return model_reply({"findings": [], "summary": "clean"})

        send = FakeSend(upload_routes(gen))
        with tempfile.TemporaryDirectory() as td:
            video = Path(td, "ep.mp4"); video.write_bytes(b"\x00" * 16)
            key = Path(td, "key.txt"); key.write_text(FAKE_KEY)
            out = Path(td, "report.json")
            code = qc.main(["run", "--video", str(video), "--script", "s.md", "--passes", "video",
                            "--media-resolution", "default",
                            "--key-file", str(key), "--out", str(out)], send=send)
        self.assertEqual(code, qc.EXIT_OK)
        media_parts = [p for p in seen["parts"] if "fileData" in p]
        self.assertEqual(len(media_parts), 1)
        self.assertNotIn("mediaResolution", media_parts[0])
        self.assertEqual(media_parts[0].get("videoMetadata"), {"fps": 1})


class VerdictTests(unittest.TestCase):
    def _rec(self, status="ok", severities=()):
        return {"name": "x", "model": "m", "status": status, "requests": 1,
                "findings": [{"severity": s} for s in severities], "summary": ""}

    def test_verdict_mapping(self):
        self.assertEqual(qc.verdict_for([self._rec()]), "PASS")
        self.assertEqual(qc.verdict_for([self._rec(severities=["minor"])]), "REVIEW")
        self.assertEqual(qc.verdict_for([self._rec(severities=["major"])]), "FAIL")
        self.assertEqual(qc.verdict_for([self._rec(status="error")]), "INCOMPLETE")
        self.assertEqual(qc.verdict_for([self._rec(status="rate_limited")]), "INCOMPLETE")

    def test_windowed_clean_run_is_partial_not_pass(self):
        # v2.9 (audit-2 F6): a sliced run must not read as a
        # full-film PASS.
        rec = self._rec()
        rec["window"] = {"start_s": 0, "end_s": 60}
        self.assertEqual(qc.verdict_for([rec]), "PARTIAL")
        self.assertEqual(qc.verdict_for([self._rec(), rec]), "PARTIAL")


class FindingsPassTests(unittest.TestCase):
    """v2.9 (audit-5 G1/G2/G3): the findings pass fails closed."""

    def test_missing_findings_key_is_qcerror(self):
        orig = qc.generate_json
        try:
            qc.generate_json = lambda *a, **kw: ({"summary": "ok"}, "")
            with self.assertRaises(qc.QCError):
                qc._findings_pass(None, None, "m", [], [0], "t")
        finally:
            qc.generate_json = orig

    def test_null_findings_is_qcerror_not_typeerror(self):
        orig = qc.generate_json
        try:
            qc.generate_json = lambda *a, **kw: ({"findings": None}, "")
            with self.assertRaises(qc.QCError):
                qc._findings_pass(None, None, "m", [], [0], "t")
        finally:
            qc.generate_json = orig

    def test_unknown_severity_is_qcerror(self):
        orig = qc.generate_json
        try:
            qc.generate_json = lambda *a, **kw: (
                {"findings": [{"severity": "critical"}]}, "")
            with self.assertRaises(qc.QCError):
                qc._findings_pass(None, None, "m", [], [0], "t")
        finally:
            qc.generate_json = orig

    def test_capitalized_severity_is_normalized(self):
        orig = qc.generate_json
        try:
            qc.generate_json = lambda *a, **kw: (
                {"findings": [{"severity": "Major", "type": "x"}]}, "")
            findings, _summary = qc._findings_pass(
                None, None, "m", [], [0], "t")
            self.assertEqual(findings[0]["severity"], "major")
        finally:
            qc.generate_json = orig


if __name__ == "__main__":
    unittest.main()
