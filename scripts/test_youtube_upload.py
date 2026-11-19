import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "youtube_upload",
    Path(__file__).resolve().parents[1] / "TOOLCHAIN" / "SYSTEM" / "scripts" / "python" / "youtube_upload.py",
)
up = importlib.util.module_from_spec(spec)
spec.loader.exec_module(up)

PACKAGE = """# Episode — Publication Package

## 1. Title options

1. **★ Recommended — "The Only Time America Paid Off Its Entire National Debt"**
   Angle: the impossible zero.
2. **"America Had a $17.9 Million Surplus. Then the Banks Broke."**
   Angle: the surplus.
3. **"When the Government Demanded Gold — and Paper Money Collapsed"**
   Angle: gold.

---

## 2. Thumbnail concepts

### Thumbnail 1
- **On-image text:** `DEBT: ZERO`

---

## 3. Video description (ready to paste)

In January 1835 the United States paid off its interest-bearing national debt.

**Chapters**
0:00 The day America paid off its debt
1:01 What "paid off" really meant

**Sources**
- Treasury: https://example.org/source

**Suggested tags:** Panic of 1837 · national debt · Andrew Jackson

**Suggested pinned comment:** Which explanation convinces you?

---

## 4. Package notes
"""


class PackageTests(unittest.TestCase):
    def test_recommended_title_is_default(self):
        meta = up.parse_publication_package(PACKAGE)
        self.assertEqual(meta["title"], "The Only Time America Paid Off Its Entire National Debt")

    def test_title_override(self):
        meta = up.parse_publication_package(PACKAGE, title_number=3)
        self.assertEqual(meta["title"], "When the Government Demanded Gold — and Paper Money Collapsed")

    def test_unknown_title_number_rejected(self):
        with self.assertRaisesRegex(up.UploadError, "title number"):
            up.parse_publication_package(PACKAGE, title_number=9)

    def test_description_excludes_tags_and_notes(self):
        meta = up.parse_publication_package(PACKAGE)
        self.assertIn("Chapters", meta["description"])
        self.assertIn("0:00 The day America paid off its debt", meta["description"])
        self.assertNotIn("Suggested tags", meta["description"])
        self.assertNotIn("Package notes", meta["description"])

    def test_tags_parsed(self):
        meta = up.parse_publication_package(PACKAGE)
        self.assertEqual(meta["tags"], ["Panic of 1837", "national debt", "Andrew Jackson"])

    def test_missing_titles_rejected(self):
        with self.assertRaisesRegex(up.UploadError, "no title"):
            up.parse_publication_package("## 3. Video description\n\ntext\n")


class PrivacyGuardTests(unittest.TestCase):
    def setUp(self):
        self.meta = up.parse_publication_package(PACKAGE)

    def test_body_is_always_private(self):
        body = up.build_video_body(self.meta)
        self.assertEqual(body["status"]["privacyStatus"], "private")
        self.assertEqual(body["snippet"]["categoryId"], "27")

    def test_tampered_body_refused(self):
        body = up.build_video_body(self.meta)
        body["status"]["privacyStatus"] = "public"
        with self.assertRaisesRegex(up.UploadError, "refusing"):
            up.assert_private(body)

    def test_upload_refuses_tampered_body_before_any_request(self):
        body = up.build_video_body(self.meta)
        body["status"]["privacyStatus"] = "unlisted"

        def forbidden(*a, **k):  # pragma: no cover - must never run
            raise AssertionError("http called despite the privacy guard")

        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            video.write_bytes(b"x" * 10)
            with self.assertRaisesRegex(up.UploadError, "refusing"):
                up.resumable_upload("token", body, video, http=forbidden)


class OAuthHelperTests(unittest.TestCase):
    def test_extract_code_from_url(self):
        url = "http://127.0.0.1:8765/?code=4/0AbCdEf&scope=https://www.googleapis.com/auth/youtube.upload"
        self.assertEqual(up.extract_code(url), "4/0AbCdEf")

    def test_extract_bare_code(self):
        self.assertEqual(up.extract_code(" 4/0AbCdEf "), "4/0AbCdEf")

    def test_auth_url_requests_offline_consent_and_both_scopes(self):
        url = up.build_auth_url({"client_id": "cid", "client_secret": "sec"})
        self.assertIn("access_type=offline", url)
        self.assertIn("prompt=consent", url)
        self.assertIn("youtube.upload", url)
        self.assertIn("youtube.force-ssl", url)


class ResumableTests(unittest.TestCase):
    def test_range_offset(self):
        self.assertEqual(up.parse_range_offset("bytes=0-99"), 100)
        self.assertEqual(up.parse_range_offset(None), 0)
        with self.assertRaisesRegex(up.UploadError, "Range"):
            up.parse_range_offset("items=0-9")

    def test_full_flow_with_resume(self):
        calls = []
        state = {"received": 0}

        def fake_http(method, url, headers=None, body=None):
            calls.append((method, url, headers or {}, body))
            if url.endswith("part=snippet,status"):
                return 200, {"location": "https://upload.example/session"}, b""
            content_range = (headers or {}).get("Content-Range", "")
            if content_range.startswith("bytes */"):
                if state["received"] == 0:
                    return 308, {}, b""
                return 308, {"range": f"bytes=0-{state['received'] - 1}"}, b""
            if content_range.startswith("bytes 0-"):
                # server kept only the first 4 bytes of the chunk
                state["received"] = 4
                return 308, {"range": "bytes=0-3"}, b""
            return 200, {}, json.dumps({"id": "VID123"}).encode()

        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v.mp4"
            video.write_bytes(b"0123456789")
            body = up.build_video_body(up.parse_publication_package(PACKAGE))
            video_id = up.resumable_upload("token", body, video, http=fake_http)
        self.assertEqual(video_id, "VID123")
        sent = json.loads(calls[0][3])
        self.assertEqual(sent["status"]["privacyStatus"], "private")
        ranges = [c[2].get("Content-Range", "") for c in calls]
        self.assertIn("bytes 4-9/10", ranges)


class CaptionTests(unittest.TestCase):
    def test_multipart_contains_metadata_and_srt(self):
        boundary, body = up.build_caption_multipart("VID123", b"1\n00:00:00,000 --> 00:00:01,000\nHi\n")
        self.assertIn(b'"videoId": "VID123"', body)
        self.assertIn(b'"isDraft": false', body)
        self.assertIn(b"Hi", body)
        self.assertTrue(body.endswith(f"--{boundary}--\r\n".encode()))


if __name__ == "__main__":
    unittest.main()
