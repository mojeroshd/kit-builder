#!/usr/bin/env python3
"""E16 check-fix: upload the corrected film as a PRIVATE viewing draft on
Time And Ledger, then delete the superseded private upload.

Fresh driver written for this fix; it imports the frozen toolchain
library (TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py) for its
transport pieces — OAuth refresh, channel verification, the
privacy-forced body builder and the resumable upload — exactly the
pieces the Gate 5 viewing upload used. No captions, no thumbnail,
no visibility change: privacy is forced private by the library.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

KIT = Path.home() / "workspace/studio-work/kit-wt-e16"
sys.path.insert(0, str(KIT / "TOOLCHAIN/SYSTEM/scripts/python"))

import youtube_upload as yt  # noqa: E402

SECRETS = Path.home() / "workspace/user/files"
OLD_VIDEO_ID = "jOTqKB00wLY"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True)
    ap.add_argument("--expected-sha", required=True)
    ap.add_argument("--title", required=True)
    ap.add_argument("--record-out", required=True)
    args = ap.parse_args()

    video = Path(args.video)
    client = yt.load_client(SECRETS / "YouTube-OAuth-Client.json")
    token = yt.access_token(client, SECRETS / "YouTube-OAuth-Token.json")

    channel = yt.verify_channel(token)
    print("channel verified:", channel)

    uploads = yt._channel_uploads(token)
    print("channel uploads:", len(uploads))
    same_title = [u for u in uploads if u["title"] == args.title]
    unexpected = [u for u in same_title if u["video_id"] != OLD_VIDEO_ID]
    if unexpected:
        raise SystemExit(f"refusing: same-title upload(s) already present: {unexpected}")
    old_present = any(u["video_id"] == OLD_VIDEO_ID for u in uploads)
    print("superseded upload present:", old_present)

    digest = sha256_file(video)
    print("film sha256 immediately before upload:", digest)
    if digest != args.expected_sha:
        raise SystemExit("refusing: film sha does not equal the checked corrected film")

    body = yt.build_video_body({"title": args.title, "description": "", "tags": []})
    new_id = yt.resumable_upload(token, body, video)
    print("uploaded:", new_id)

    data = yt._api_get(token, f"/videos?part=snippet,status&id={new_id}", yt.http_request)
    items = data.get("items", [])
    if len(items) != 1:
        raise SystemExit("read-back failed: new video not found")
    readback = {
        "privacyStatus": items[0]["status"]["privacyStatus"],
        "title": items[0]["snippet"]["title"],
        "uploadStatus": items[0]["status"].get("uploadStatus"),
    }
    print("read-back:", readback)
    if readback["privacyStatus"] != "private":
        raise SystemExit("read-back privacy is not private — stopping before delete")

    record = {
        "channel_id": channel,
        "channel_verified_before_upload": True,
        "channel_uploads_checked": len(uploads),
        "film_sha256_verified_immediately_before_upload": digest,
        "title_at_upload": args.title,
        "video_id": new_id,
        "url": f"https://www.youtube.com/watch?v={new_id}",
        "readback": readback,
        "not_set": "thumbnails, captions, Test & compare, scheduling — the publication package follows the owner's viewing",
        "superseded_video_id": OLD_VIDEO_ID,
        "superseded_present_before_delete": old_present,
    }

    # Delete the superseded private upload and verify it is gone.
    status, _, resp = yt.http_request(
        "DELETE", f"{yt.API_BASE}/videos?id={OLD_VIDEO_ID}",
        {"Authorization": f"Bearer {token}"})
    print("delete status:", status, resp[:200] if resp else "")
    if status not in (200, 204, 404):
        raise SystemExit(f"delete of superseded upload failed: HTTP {status}")
    data = yt._api_get(token, f"/videos?part=id&id={OLD_VIDEO_ID}", yt.http_request)
    gone = not data.get("items")
    print("superseded verified gone:", gone)
    if not gone:
        raise SystemExit("superseded upload still visible after delete")
    record["superseded_deleted"] = True
    record["superseded_verified_gone"] = gone

    Path(args.record_out).write_text(json.dumps(record, indent=1) + "\n")
    print("record written:", args.record_out)
    print("NEW_VIDEO_ID:", new_id)


if __name__ == "__main__":
    main()
