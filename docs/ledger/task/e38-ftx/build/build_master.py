#!/usr/bin/env python3
"""E38 master + cues + captions. Seam 1.42s silence (music bridge in mix).
Cue starts by ASR word alignment (E28 method). Final cue padded +2.2s
silence so silent EndCard starts >=0.8s after last spoken word even
when the ASR last-word end runs past the part file end (r2: pad was
0.685s, preflight narration_coverage_tiling flagged it)."""
import difflib, hashlib, json, re, subprocess
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e38-ftx"
V = ROOT / "runtime/e38/voice"
SEAM = 1.42

def dur(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                 "format=duration", "-of", "csv=p=0", str(p)]))
def lufs(p):
    out = subprocess.run(["ffmpeg", "-i", str(p), "-af", "loudnorm=print_format=json",
                          "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', out)
    return float(m.group(1)) if m else None
p1 = V / "candidates/P1.wav"; p2 = V / "candidates/P2.wav"
d1, d2 = dur(p1), dur(p2)
l1, l2 = lufs(p1), lufs(p2)
# P2 gain matches the SEAM windows' loudness (voice_hygiene seam
# record), not whole-part LUFS -- the join itself must not jump.
seam = json.loads((PKT / "build/vo-seam.json").read_text())
import os
if seam["verdict"] != "PASS" and not os.environ.get("E38_ALLOW_SEAM_FAIL"):
    raise SystemExit("vo-seam FAIL: " + "; ".join(seam["problems"]))
gain = round(seam["part2_gain_db"], 2)
print("parts", d1, d2, "LUFS", l1, l2, "P2 seam gain dB", gain)
master_wav = V / "narration-master.wav"; master_mp3 = V / "narration-master.mp3"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(p1), "-i", str(p2),
                "-filter_complex",
                f"[0:a]aresample=48000[a];[1:a]aresample=48000,volume={gain}dB,"
                f"adelay={int((d1+SEAM)*1000)}:all=1,apad=pad_dur=2.2[b];"
                f"[a][b]amix=inputs=2:duration=longest:normalize=0[out]",
                "-map", "[out]", "-ac", "1", "-ar", "48000",
                "-c:a", "pcm_s16le", str(master_wav)], check=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(master_wav),
                "-b:a", "192k", str(master_mp3)], check=True)
total = dur(master_mp3)
sha = hashlib.sha256(master_mp3.read_bytes()).hexdigest()
print("master", round(total, 2), sha, "seam", d1, "-", d1 + SEAM)

text = (PKT / "narration.md").read_text()
part_texts = [text.split("## PART 1", 1)[1].split("## SEAM", 1)[0],
              text.split("## PART 2", 1)[1]]
cues = []
for pi, pt in enumerate(part_texts, 1):
    for para in pt.split("\n\n"):
        s = " ".join(l for l in para.splitlines()
                     if not l.startswith("#") and not l.startswith("[")).strip()
        if s:
            cues.append({"cue_id": f"E38_{len(cues)+1:03d}", "text": s, "part": pi})
assert len(cues) == 96, len(cues)
print("cues", len(cues), "words", sum(len(c["text"].split()) for c in cues))

words = []
for part, off in ((1, 0.0), (2, d1 + SEAM)):
    d = json.loads((V / f"asr-P{part}.json").read_text())
    for w in d["words"]:
        words.append({"word": w["word"], "start": round(w["start"] + off, 3),
                      "end": round(w["end"] + off, 3)})
# Groq stamps occasionally regress (r3: 7 atoms up to 0.42s); clamp
# monotonic for the word-sync layer, as in the r1 package.
prev = 0.0
for w in words:
    w["start"] = max(w["start"], prev); prev = w["start"]
    w["end"] = max(w["end"], w["start"])
# ASR ends also overrun the next word (r3: "overseas." ends 0.6s into
# the next cue, read as a straddler by word-sync); clamp to next start.
for a, b in zip(words, words[1:]):
    a["end"] = min(a["end"], b["start"]) if b["start"] > a["start"] else a["end"]
(V / "asr-words.json").write_text(json.dumps({"words": words}, indent=1) + "\n")
last_word_end = max(w["end"] for w in words)
print("last spoken word end", last_word_end, "master", total, "pad", round(total - last_word_end, 2))

def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())
EXPAND = {"401k": ["401k"], "2001": ["2001"], "2000": ["2000"]}
locked = []
for si, c in enumerate(cues):
    for t in c["text"].split():
        if norm(t) in EXPAND:
            locked += [(w, si) for w in EXPAND[norm(t)]]
        elif norm(t): locked.append((norm(t), si))
asr = []
for w in words:
    for part in w["word"].split():
        if norm(part) in EXPAND:
            asr += [(x, w["start"]) for x in EXPAND[norm(part)]]
        elif norm(part): asr.append((norm(part), w["start"]))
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
align_cues = {"episode": "E38", "master_duration_s": round(total, 2),
              "master_sha256": sha,
              "narration_wav_sha256": hashlib.sha256(
                  master_wav.read_bytes()).hexdigest(), "last_word_end_s": round(last_word_end, 2),
              "seam_s": [round(d1, 2), round(d1 + SEAM, 2)], "cues": cues}
(PKT / "build/alignment-cues.json").write_text(json.dumps(align_cues, indent=1) + "\n")

def srt_t(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")
(PKT / "build/captions.srt").write_text("\n".join(
    f"{i+1}\n{srt_t(c['start'])} --> {srt_t(c['end'])}\n{c['text']}\n"
    for i, c in enumerate(cues)))
scenes = ROOT / "runtime/e38/scenes"; scenes.mkdir(parents=True, exist_ok=True)
spans = [{"id": c["cue_id"], "text": c["text"], "span_start": c["start"],
          "span_end": c["end"]} for c in cues]
(scenes / "cues.json").write_text(json.dumps({"spans": spans}, indent=1) + "\n")
print("done cues", len(cues))

# Sealed narration-alignment/1 via toolchain generator (same route
# as archive/e34-sealed): narration.md bytes + asr-words.json.
subprocess.run(["python3",
                str(ROOT / "TOOLCHAIN/FROZEN_FORMAT_V1/tools/"
                    "narration_alignment.py"),
                "build", "--narration", str(PKT / "narration.md"),
                "--asr", str(V / "asr-words.json"),
                "--out", str(PKT / "narration-alignment.json")],
               check=True)
print("narration-alignment.json written")
