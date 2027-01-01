#!/usr/bin/env python3
"""E38 narration: ONE attempt per part, stop hard on 429. Charon,
ONE locked decoding seed 777 (seed-search: 38038/20270101/111/777 pairs all seam-FAIL; 424242 P2 hit 429 quota 10/day, retry ~18h) for BOTH parts (vo-seam gate),
gemini-3.8-flash-tts, style as speech_metadata only.
Takes land in runtime/e38/voice/candidates/."""
import hashlib, json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path.home() / "workspace/studio-work/kit-wt-e38"
sys.path.insert(0, str(ROOT / "TOOLCHAIN/SYSTEM/scripts/python"))
from audioflow import providers
for line in (pathlib.Path.home() / "workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
V = ROOT / "runtime/e38/voice"
spec = json.load(open(V / "spec.json"))
cfg = {"provider": "gemini_interactions_tts", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "style": "Investigative, conversational",
       "api_key_env": "GEMINI_API_KEY", "max_characters_per_request": 16000,
       "seed": int(os.environ.get("E38_SEED", "777"))}
journal = ROOT / "docs/ledger/task/e38-ftx/build/tts-journal.jsonl"
for part in spec["parts"]:
    out = V / "candidates" / f"P{part['part']}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        print(out.name, "exists, skip"); continue
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "part": part["part"],
           "attempt": 4, "status": "DISPATCH", "seed": cfg["seed"],
           "chars": len(part["delivery"]), "words": part["words"],
           "model": cfg["model"], "voice": "Charon", "style": cfg["style"]}
    with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
    try:
        data = providers.gemini_tts(part["delivery"], cfg, os.environ["GEMINI_API_KEY"])
    except Exception as e:
        rec.update(status="FAIL", error=str(e)[:300])
        with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
        print("FAIL", part["part"], str(e)[:250])
        raise SystemExit(3 if "429" in str(e) else 1)
    out.write_bytes(data)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                "format=duration", "-of", "csv=p=0", str(out)]))
    rec.update(status="OK", bytes=len(data), duration_s=dur,
               sha256=hashlib.sha256(data).hexdigest())
    with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
    print(out.name, dur, rec["sha256"][:12], flush=True)
