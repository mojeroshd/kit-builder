#!/usr/bin/env python3
"""E28 fix2 master + alignment + captions + shotlist retime.
P2 gained +0.67dB to match P1 loudness (-18.63 vs -19.30 LUFS),
1.62s seam silence (music bridge in mix). Cue starts by ASR word
alignment (E27 build_cues method)."""
import difflib, hashlib, json, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
V = ROOT / "runtime/e28/voice"
SEAM = 1.62

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "csv=p=0", str(p)]))
p1 = V / "candidates/P1-fix2.wav"; p2 = V / "candidates/P2-fix2.wav"
d1, d2 = dur(p1), dur(p2)
master_wav = V / "narration-master.wav"; master_mp3 = V / "narration-master.mp3"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(p1), "-i", str(p2),
                "-filter_complex",
                f"[0:a]aresample=48000[a];[1:a]aresample=48000,volume=0.67dB,"
                f"adelay={int((d1+SEAM)*1000)}:all=1[b];"
                f"[a][b]amix=inputs=2:duration=longest:normalize=0[out]",
                "-map", "[out]", "-ac", "1", "-ar", "48000",
                "-c:a", "pcm_s16le", str(master_wav)], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
                "-b:a", "192k", str(master_mp3)], check=True)
total = dur(master_mp3)
sha = hashlib.sha256(master_mp3.read_bytes()).hexdigest()
print("master", round(total, 2), sha, "p1", d1, "p2", d2, "seam at", d1, "-", d1 + SEAM)

# cues: old alignment texts with fix2 wording
old = json.loads((PKT / "narration-alignment.json").read_text())
cues = old["cues"]
for c in cues:
    c["text"] = c["text"].replace(
        "But the exemption never returned to three thousand dollars, and the tax never went away.",
        "But the exemption never returned to three thousand dollars in real terms after the war, and the tax never went away.")
    c["text"] = c["text"].replace(
        "On the ninth of June, nineteen forty-three, Congress passed the Current Tax Payment Act.",
        "On the ninth of June, nineteen forty-three, President Franklin Roosevelt signed the Current Tax Payment Act into law.")
words = []
for part, off in ((1, 0.0), (2, d1 + SEAM)):
    d = json.loads((V / f"asr-P{part}-fix2.json").read_text())
    for w in d["words"]:
        words.append({"word": w["word"], "start": w["start"] + off, "end": w["end"] + off})
(V / "asr-words.json").write_text(json.dumps({"words": words}, indent=1) + "\n")

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
locked = []
for si, c in enumerate(cues):
    for t in c["text"].split():
        if norm(t): locked.append((norm(t), si))
asr = []
for w in words:
    for part in w["word"].split():
        if norm(part): asr.append((norm(part), w["start"]))
sm = difflib.SequenceMatcher(a=[t for t, _ in locked], b=[t for t, _ in asr], autojunk=False)
start = {}
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag in ("equal", "replace"):
        for k in range(min(i2 - i1, j2 - j1)):
            si = locked[i1 + k][1]
            if si not in start: start[si] = asr[j1 + k][1]
print("matched", len(start), "/", len(cues), "ratio", round(sm.ratio(), 3))
prev = 0.0
for si in range(len(cues)):
    st = start.get(si)
    if st is None or st <= prev:
        # anchor on first distinctive tokens after prev
        toks = [norm(t) for t in cues[si]["text"].split() if norm(t)][:4]
        found = None
        for j in range(len(asr) - len(toks) + 1):
            if asr[j][1] <= prev: continue
            if sum(1 for k, t in enumerate(toks) if asr[j + k][0] == t) >= max(2, len(toks) - 1):
                found = asr[j][1]; break
        if found is not None:
            start[si] = found; st = found
    if st is not None and st > prev: prev = st
print("matched after repair", len(start))
last = 0.0
for i, c in enumerate(cues):
    st = start.get(i, last); last = st
    c["start"] = round(st, 2)
cues[0]["start"] = 0.0
for i, c in enumerate(cues):
    c["end"] = round(cues[i + 1]["start"] if i + 1 < len(cues) else total, 2)
align = {"episode": "E28", "master_duration_s": round(total, 2),
         "master_sha256": sha, "cues": cues}
(PKT / "narration-alignment.json").write_text(json.dumps(align, indent=1) + "\n")

def srt_t(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
(PKT / "build/captions.srt").write_text("\n".join(
    f"{i+1}\n{srt_t(c['start'])} --> {srt_t(c['end'])}\n{c['text']}\n"
    for i, c in enumerate(cues)))

# shotlist retime from cue starts
shot_doc = json.loads((PKT / "shotlist.json").read_text())
by_id = {c["cue_id"]: c for c in cues}
shots = shot_doc["shots"]
for sh in shots:
    ids = sh["narration"].get("cue_ids") or []
    if ids:
        sh["start"] = by_id[ids[0]]["start"]
shots[0]["start"] = 0.0
for i, sh in enumerate(shots):
    if sh["template"] == "EndCard":
        sh["start"] = round(total, 2); sh["end"] = round(total + 5.0, 2)
    else:
        sh["end"] = shots[i + 1]["start"] if i + 1 < len(shots) and shots[i + 1]["template"] != "EndCard" else round(total, 2)
    sh["duration_s"] = round(sh["end"] - sh["start"], 2)
    card = sh["props"].get("card")
    if card: card["out"] = sh["duration_s"]
shot_doc["timing_status"] = f"from narration-alignment.json master {total:.2f}s (mp3 sha256 {sha[:8]}) fix2 P1-fix2+P2-fix2"
(PKT / "shotlist.json").write_text(json.dumps(shot_doc, indent=1) + "\n")
# scenes cues.json for preflight (E27 shape)
scenes = ROOT / "runtime/e28/scenes"; scenes.mkdir(parents=True, exist_ok=True)
spans = [{"id": c["cue_id"], "text": c["text"], "span_start": c["start"],
          "span_end": c["end"]} for c in cues]
(scenes / "cues.json").write_text(json.dumps({"spans": spans}, indent=1) + "\n")
print("cues", len(cues), "shots", len(shots), "end", shots[-1]["end"])
for c in cues[::25]: print(c["cue_id"], c["start"], c["text"][:60])
