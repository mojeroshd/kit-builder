#!/usr/bin/env python3
"""Offline tests for the standalone revival entries (scripts/yt_revival.py).

No network, no quota: quota-cost registration, autocomplete/trends
parsing, outlier math, and the transcript manifest shape the comparison
seal accepts (episode_state._typed_transcript_problems run for real).
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "TOOLCHAIN/SYSTEM/scripts/python"))
import yt_revival as R  # noqa: E402


class QuotaRegistration(unittest.TestCase):
    def test_comment_threads_cost_registered(self):
        from yt_outlier.config import load_config
        from yt_outlier.quota import endpoint_bucket, endpoint_cost

        cfg = load_config(R.CONFIG_EXAMPLE)
        self.assertEqual(endpoint_cost(cfg, "commentThreads.list"), 1)
        self.assertEqual(endpoint_cost(cfg, "comments.list"), 1)
        self.assertEqual(endpoint_bucket("commentThreads.list"), "general")
        # explicit in the shipped config, not only auto-injected defaults
        text = R.CONFIG_EXAMPLE.read_text(encoding="utf-8")
        self.assertIn("commentThreads.list: 1", text)

    def test_api_has_comment_threads_method(self):
        from yt_outlier.api import YouTubeAPI

        self.assertTrue(callable(getattr(YouTubeAPI, "comment_threads", None)))


class Parsing(unittest.TestCase):
    def test_autocomplete_youtube_wrap(self):
        raw = 'window.google.ac.h(["greenback",[["greenbacks",0,[512]],["greenback party",0,[]]],[],{}])'
        self.assertEqual(R.parse_autocomplete(raw), ["greenbacks", "greenback party"])

    def test_autocomplete_firefox_bare(self):
        self.assertEqual(R.parse_autocomplete('["q",["a","b"]]'), ["a", "b"])

    def test_trends_direction(self):
        self.assertEqual(R.trends_direction([10] * 12 + [30] * 12)["direction"], "rising")
        self.assertEqual(R.trends_direction([30] * 12 + [10] * 12)["direction"], "falling")
        self.assertEqual(R.trends_direction([10] * 24)["direction"], "flat")
        self.assertEqual(R.trends_direction([0] * 24)["direction"], "no_measurable_interest")
        self.assertEqual(R.trends_direction([1, 2])["direction"], "insufficient_data")

    def test_outlier_score(self):
        s = R.outlier_score(414_599, 862, 100)
        self.assertTrue(s["small_channel"])
        self.assertGreater(s["views_per_subscriber"], 400)
        self.assertIsNone(R.outlier_score(100, None, 10)["views_per_subscriber"])


class TranscriptManifest(unittest.TestCase):
    def test_owner_supply_manifest_passes_comparison_seal(self):
        import episode_state

        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp) / "packet"
            owner = Path(tmp) / "supplied.txt"
            owner.write_text("spoken words here\n", encoding="utf-8")
            # Hermetic: both fetched routes fail offline, so the
            # owner-supply fallback is what is actually exercised
            # (unmocked, this test could reach the network).
            with mock.patch.object(R, "_via_ytdlp", return_value=None), \
                    mock.patch.object(R, "_via_innertube", return_value=None):
                doc = R.transcript_entry("AAAAAAAAAAA", packet, owner_file=owner)
            item = doc["item"]
            self.assertEqual(item["origin"], "owner_supplied")
            raw = (packet / "transcripts" / item["file"]).read_bytes()
            self.assertEqual(item["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(episode_state._typed_transcript_problems(packet), [])
            manifest = json.loads((packet / "transcripts/manifest.json").read_text())
            self.assertEqual(manifest["items"][0]["type"], "transcript")

    def test_bad_video_id_refused(self):
        with self.assertRaises(ValueError):
            R.transcript_entry("nope", Path("/tmp"))
        with self.assertRaises(ValueError):
            R.comments_entry("nope", Path("/tmp"))


FAKE_VTT = """WEBVTT
Kind: captions
Language: en

00:00:00.000 --> 00:00:02.000
the <c>silver</c> corner

00:00:02.000 --> 00:00:04.000
the silver corner

00:00:04.000 --> 00:00:06.000
broke on friday
"""


class YtDlpTranscriptPath(unittest.TestCase):
    """Offline proof of the yt-dlp transcript route (verifier item,
    2026-12-10): wrapper invocation, SHA manifest, and the
    failure -> owner-supply fallback labelling. No network: a fake
    yt-dlp executable (via $YT_DLP) or a mocked subprocess."""

    def test_wrapper_invocation_and_sha_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            fake = tmp / "yt-dlp"
            fake.write_text(
                "#!/usr/bin/env python3\n"
                "import sys\n"
                "args = sys.argv[1:]\n"
                "out = args[args.index('-o') + 1]\n"
                "vid = args[-1].rsplit('=', 1)[-1]\n"
                f"open(out.replace('%(id)s', vid) + '.en.vtt', 'w')"
                f".write({FAKE_VTT!r})\n",
                encoding="utf-8")
            fake.chmod(0o755)
            packet = tmp / "packet"
            env = dict(os.environ, YT_DLP=str(fake))
            r = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/transcript_fetch.py"),
                 "--video-id", "AAAAAAAAAAA", "--packet", str(packet)],
                capture_output=True, text=True, timeout=60, env=env)
            self.assertEqual(r.returncode, 0, r.stderr)
            doc = json.loads(r.stdout)
            item = doc["item"]
            self.assertEqual(item["origin"], "agent_fetched")
            self.assertEqual(item["method"], "yt-dlp captions")
            raw = (packet / "transcripts" / item["file"]).read_bytes()
            # VTT cleaned: tags stripped, duplicate cue dropped.
            self.assertEqual(raw.decode(),
                             "the silver corner\nbroke on friday\n")
            self.assertEqual(item["sha256"],
                             hashlib.sha256(raw).hexdigest())
            self.assertEqual(item["bytes"], len(raw))
            manifest = json.loads(
                (packet / "transcripts/manifest.json").read_text())
            self.assertEqual(manifest["items"], [item])

    def test_ytdlp_failure_falls_back_to_owner_supply_labelled(self):
        calls = []

        def failing_run(cmd, **kw):
            calls.append(cmd)
            return SimpleNamespace(returncode=1, stdout="",
                                   stderr="ERROR: no captions")

        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp) / "packet"
            owner = Path(tmp) / "supplied.txt"
            owner.write_text("owner words\n", encoding="utf-8")
            with mock.patch.dict(os.environ, {"YT_DLP": "/fake/yt-dlp"}), \
                    mock.patch.object(R.subprocess, "run", failing_run), \
                    mock.patch.object(R, "_via_innertube", return_value=None):
                doc = R.transcript_entry("AAAAAAAAAAA", packet,
                                         owner_file=owner)
            # The wrapper really invoked yt-dlp for captions first.
            (cmd,) = calls
            self.assertEqual(cmd[0], "/fake/yt-dlp")
            for flag in ("--skip-download", "--write-auto-subs",
                         "--write-subs", "--sub-format", "vtt"):
                self.assertIn(flag, cmd)
            self.assertTrue(cmd[-1].endswith("watch?v=AAAAAAAAAAA"))
            # ...and the fallback is labelled owner-supplied, never
            # dressed up as fetched.
            item = doc["item"]
            self.assertEqual(item["origin"], "owner_supplied")
            self.assertEqual(item["method"], "owner-supplied file")
            raw = (packet / "transcripts" / item["file"]).read_bytes()
            self.assertEqual(item["sha256"],
                             hashlib.sha256(raw).hexdigest())

    def test_all_routes_fail_without_owner_file_refuses(self):
        with tempfile.TemporaryDirectory() as tmp:
            packet = Path(tmp) / "packet"
            with mock.patch.object(R, "_via_ytdlp", return_value=None), \
                    mock.patch.object(R, "_via_innertube", return_value=None):
                with self.assertRaises(RuntimeError) as cm:
                    R.transcript_entry("AAAAAAAAAAA", packet)
            self.assertIn("--owner-file", str(cm.exception))
            self.assertFalse(
                (packet / "transcripts/manifest.json").exists())


if __name__ == "__main__":
    unittest.main()
