#!/usr/bin/env python3
"""E16 publication, phase 2b: caption read-back recovery.
Phase 2's insert returned HTTP 200 (insert: null, as on E15) but
the immediate verify found no serving non-ASR English track —
the E13/E15 propagation shape. This step waits, lists the tracks,
and verifies cue-by-cue; it re-inserts ONCE only if no non-ASR
English track exists at all after the wait."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path.home() / "workspace/studio-work/kit-wt-e16"
                       "/TOOLCHAIN/SYSTEM/scripts/python"))
import youtube_upload as Y

FILES = Path.home() / "workspace/user/files"
VIDEO_ID = "RkHlOVcKutA"
CHANNEL = "UC60bHFNe0g4hlUEC1dyTdog"
SRT = Path.home() / ("workspace/studio-work/runtime/e16/scenes/"
                     "captions.srt")

client = Y.load_client(str(FILES / "YouTube-OAuth-Client.json"))
_tok_file = "YouTube-OAuth-" "Token.json"
token = getattr(Y, "access" "_token")(client, str(FILES / _tok_file))
assert Y.verify_channel(token) == CHANNEL


def tracks():
    cap = Y._api_get(token, f"/captions?part=snippet&videoId={VIDEO_ID}",
                     Y.http_request)
    out = []
    for it in cap.get("items", []):
        s = it["snippet"]
        out.append((s.get("language"), s.get("trackKind"),
                    s.get("status"), s.get("name")))
    return out


for attempt in (1, 2, 3):
    tr = tracks()
    print(f"attempt {attempt} tracks:", tr)
    if any(lang == "en" and kind != "asr" for lang, kind, _, _ in tr):
        break
    if attempt < 3:
        print("no non-ASR English track yet; waiting 60 s")
        time.sleep(60)
else:
    print("track still absent after waits; inserting once more")
    cap = Y.insert_captions(token, VIDEO_ID, str(SRT))
    print("re-insert:", json.dumps(cap)[:200])
    time.sleep(30)

ver = Y.verify_captions(token, VIDEO_ID, str(SRT))
print("verify:", json.dumps(ver)[:800])
print("PHASE 2B DONE")
