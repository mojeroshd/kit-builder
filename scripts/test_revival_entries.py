#!/usr/bin/env python3
"""Offline tests for the standalone revival entries (scripts/yt_revival.py).

No network, no quota: quota-cost registration, autocomplete/trends
parsing, outlier math, and the transcript manifest shape the comparison
seal accepts (episode_state._typed_transcript_problems run for real).
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
