#!/usr/bin/env python3
"""E29 narration r3 audio fix: up to 3 takes per part (closest-pair
selection), stop hard on 429. Charon, gemini-3.8-flash-tts, style as
speech_metadata only. Takes land in runtime/e29/voice/candidates-r3/."""
import hashlib, json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path.home() / "workspace/studio-work/kit-wt-e29"
sys.path.insert(0, str(ROOT / "TOOLCHAIN/SYSTEM/scripts/python"))
from audioflow import providers
for line in (pathlib.Path.home() / "workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
V = ROOT / "runtime/e29/voice"
spec = json.load(open(V / "spec.json"))
cfg = {"provider": "gemini_interactions_tts", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "style": "Investigative, conversational",
       "api_key_env": "GEMINI_API_KEY", "max_characters_per_request": 16000}
journal = ROOT / "docs/ledger/task/e29-bonus-army/build/tts-journal.jsonl"
TAKES = ["r3a", "r3b", "r3c"]
for part in spec["parts"]:
    for attempt, take in enumerate(TAKES, 1):
        out = V / "candidates-r3" / f"P{part['part']}-{take}.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists():
            print(out.name, "exists, skip"); continue
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "part": part["part"],
               "take": take, "attempt": attempt, "status": "DISPATCH",
               "chars": len(part["delivery"]), "words": part["words"],
               "model": cfg["model"], "voice": "Charon", "style": cfg["style"]}
        with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
        try:
            data = providers.gemini_tts(part["delivery"], cfg, os.environ["GEMINI_API_KEY"])
        except Exception as e:
            rec.update(status="FAIL", error=str(e)[:300])
            with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
            print("FAIL", part["part"], take, str(e)[:250])
            raise SystemExit(3 if "429" in str(e) else 1)
        out.write_bytes(data)
        dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                    "format=duration", "-of", "csv=p=0", str(out)]))
        rec.update(status="OK", bytes=len(data), duration_s=dur,
                   sha256=hashlib.sha256(data).hexdigest())
        with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
        print(out.name, dur, rec["sha256"][:12], flush=True)
