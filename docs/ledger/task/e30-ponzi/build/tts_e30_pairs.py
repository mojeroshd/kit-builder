#!/usr/bin/env python3
"""E30 fix-round narration pairs: generate P2A + P1B + P2B (P1A exists).
ONE attempt each, sequential, abort hard on first failure (429 = stop,
no retry loop). Charon, gemini-3.8-flash-tts, style as metadata only.
Delivery text/respellings from runtime/e30/voice/spec.json
(make_voice_spec.py over locked narration.md)."""
import hashlib, json, os, pathlib, subprocess, sys, time
ROOT = pathlib.Path.home() / "workspace/studio-work/kit-wt-e30"
sys.path.insert(0, str(ROOT / "TOOLCHAIN/SYSTEM/scripts/python"))
from audioflow import providers
for line in (pathlib.Path.home() / "workspace/studio-work/.kit-builder-secrets/api-keys.env").read_text().splitlines():
    if "=" in line:
        k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
V = ROOT / "runtime/e30/voice"
spec = json.load(open(V / "spec.json"))
cfg = {"provider": "gemini_interactions_tts", "model": "gemini-3.8-flash-tts",
       "voice": "Charon", "style": "Investigative, conversational",
       "api_key_env": "GEMINI_API_KEY", "max_characters_per_request": 16000}
journal = ROOT / "docs/ledger/task/e30-ponzi/build/tts-journal.jsonl"
for pair, part_n in (("A", 2), ("B", 1), ("B", 2)):
    part = spec["parts"][part_n - 1]
    out = V / "candidates" / f"P{part_n}{pair}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        print(out.name, "exists, skip", flush=True); continue
    rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "part": part_n,
           "pair": pair, "attempt": 1, "status": "DISPATCH",
           "chars": len(part["delivery"]), "words": part["words"],
           "model": cfg["model"], "voice": "Charon", "style": cfg["style"],
           "fix_round": "pre-render reviewers, quota-reset resume"}
    with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
    try:
        data = providers.gemini_tts(part["delivery"], cfg, os.environ["GEMINI_API_KEY"])
    except Exception as e:
        rec.update(status="FAIL", error=str(e)[:500])
        with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
        print("FAIL", out.name, str(e)[:400], flush=True)
        raise SystemExit(3 if "429" in str(e) else 1)
    out.write_bytes(data)
    dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                "format=duration", "-of", "csv=p=0", str(out)]))
    rec.update(status="OK", bytes=len(data), duration_s=dur,
               sha256=hashlib.sha256(data).hexdigest())
    with open(journal, "a") as f: f.write(json.dumps(rec) + "\n")
    print(out.name, dur, rec["sha256"], flush=True)
print("pairs done")
