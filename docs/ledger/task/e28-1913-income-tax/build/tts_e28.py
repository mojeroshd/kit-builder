#!/usr/bin/env python3
"""E28 narration both parts. Style as speech_metadata only (providers.gemini_tts)."""
import hashlib, json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path.home() / "workspace/studio-work/kit-wt-e28"
sys.path.insert(0, str(ROOT / "TOOLCHAIN/SYSTEM/scripts/python"))
from audioflow import providers
for line in (pathlib.Path.home() / "workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
V = ROOT / "runtime/e28/voice"; V.mkdir(parents=True, exist_ok=True); (V/"candidates").mkdir(exist_ok=True)
spec = json.load(open(V / "spec.json"))
cfg = {"provider": "gemini_interactions_tts", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "style": "Investigative, conversational",
       "api_key_env": "GEMINI_API_KEY", "max_characters_per_request": 16000}
journal = ROOT / "docs/ledger/task/e28-1913-income-tax/build/tts-journal.jsonl"
for part in spec["parts"]:
    out = V / "candidates" / f"P{part['part']}-main.wav"
    if out.exists(): print(out.name, "exists, skip"); continue
    for attempt in range(1, 11):
        rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "part": part["part"],
               "take": "main", "attempt": attempt, "status": "DISPATCH",
               "chars": len(part["delivery"]), "words": part["words"],
               "model": cfg["model"], "voice": "Charon", "style": cfg["style"]}
        with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
        try:
            data = providers.gemini_tts(part["delivery"], cfg, os.environ["GEMINI_API_KEY"])
            out.write_bytes(data)
            dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", str(out)]))
            rec.update(status="OK", bytes=len(data), duration_s=dur, sha256=hashlib.sha256(data).hexdigest())
            with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
            print(out.name, dur, rec["sha256"][:12]); break
        except Exception as e:
            rec.update(status="FAIL", error=str(e)[:300])
            with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
            print("FAIL", part["part"], attempt, str(e)[:200]); time.sleep(20)
    else:
        raise SystemExit(f"part {part['part']} failed 10 attempts")
