#!/usr/bin/env python3
"""Lab cue builder — locked narration sentences -> final-master ASR spans.

Adapted from E13's make_cues.py (same timing logic, E12 boundary
rule). Sentence list: derived mechanically from the packet's locked
narration.md — the nine spoken paragraphs S1..S9 (the title block
and the design-lock note are not spoken). Word counts per paragraph
are asserted against the design (51/67/70/57/63/46/62/54/63 = 533).

Timings: difflib token alignment against the voice stage's
final-master asr-words.json (runtime/lab-screen/voice). That
stream's SHA-256 is asserted equal to the sealed narration
alignment's asr_sha256 BEFORE any timing is derived (v2.12 item 9).
Windows tile [0, TOTAL_END]; TOTAL_END is read from the take itself.
"""
import difflib
import hashlib
import json
import re
import wave
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PACKET = ROOT / "kit-wt-labscreen/docs/ledger/task/lab-screen-2026-12"
ASR = ROOT / "runtime/lab-screen/voice/asr-words.json"
MASTER = ROOT / "runtime/lab-screen/voice/narration_master.wav"
OUT = ROOT / "runtime/lab-screen/scenes"

with wave.open(str(MASTER), "rb") as r:
    TOTAL_END = round(r.getnframes() / r.getframerate(), 2)
print("TOTAL_END (from the take):", TOTAL_END)

EXPECT = {"S1": 51, "S2": 67, "S3": 70, "S4": 57, "S5": 63,
          "S6": 46, "S7": 62, "S8": 54, "S9": 63}

# --- item-9 cross-check FIRST -------------------------------------
alignment = json.loads((PACKET / "narration-alignment.json").read_text())
asr_bytes = ASR.read_bytes()
asr_sha = hashlib.sha256(asr_bytes).hexdigest()
assert asr_sha == alignment["asr_sha256"], (
    f"ITEM-9 CROSS-CHECK FAILED: cue ASR stream sha {asr_sha} != "
    f"sealed alignment asr_sha256 {alignment['asr_sha256']}")
nar_sha = hashlib.sha256((PACKET / "narration.md").read_bytes()).hexdigest()
assert nar_sha == alignment["narration_sha256"], (
    f"narration.md sha {nar_sha} != sealed alignment narration_sha256 "
    f"{alignment['narration_sha256']}")
print(f"item-9 cross-check PASS: asr stream sha256 {asr_sha} == sealed "
      f"alignment asr_sha256; narration sha {nar_sha[:12]}… == locked file")

# --- locked body: the nine spoken paragraphs ----------------------
blocks = [b.strip() for b in re.split(r"\n\s*\n",
          (PACKET / "narration.md").read_text()) if b.strip()]
spoken = blocks[-9:]
assert blocks[0].startswith("#"), blocks[0][:60]
assert blocks[1].startswith("Locked by"), blocks[1][:60]

def wc(t):
    return len([x for x in t.split() if re.search(r"[A-Za-z0-9]", x)])

INITIALS = re.compile(r"^([A-Z]\.)+$")

def split_sentences(text):
    out, cur = [], []
    for tok in text.split():
        cur.append(tok)
        if tok[-1] in ".!?" and not INITIALS.match(tok):
            out.append(" ".join(cur))
            cur = []
    assert not cur, cur
    return out

sentences = []  # (id, para, beat, locked_text)
n = 0
for pi, para in enumerate(spoken, 1):
    name = f"S{pi}"
    assert wc(para) == EXPECT[name], (name, wc(para), EXPECT[name])
    ss = split_sentences(re.sub(r"\s+", " ", para))
    print(name, "words:", wc(para), "sentences:", len(ss))
    for s in ss:
        n += 1
        sentences.append((f"LAB_{n:03d}", name, name, s))
print("locked sentences recovered:", len(sentences))
assert len(sentences) == 37, len(sentences)

# --- timing alignment (E11/E12/E13 make_cues.py logic, unchanged) --
def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())

words = json.loads(asr_bytes)
if isinstance(words, dict):
    words = words["words"]

locked_tokens = []
for si, (_, _, _, t) in enumerate(sentences):
    for tok in t.split():
        nn = norm(tok)
        if nn:
            locked_tokens.append((si, nn))
asr_tokens = [norm(w["word"]) for w in words]
print("locked tokens:", len(locked_tokens), "| asr tokens:", len(asr_tokens))

sm = difflib.SequenceMatcher(a=[t for _, t in locked_tokens], b=asr_tokens, autojunk=False)
asr_pos = [None] * len(locked_tokens)
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        for k in range(i2 - i1):
            asr_pos[i1 + k] = j1 + k
matched = sum(1 for x in asr_pos if x is not None)
print(f"matched {matched}/{len(locked_tokens)} = {matched / len(locked_tokens):.1%}")

ranges = []
for si in range(len(sentences)):
    idx = [asr_pos[k] for k, (s2, _) in enumerate(locked_tokens) if s2 == si and asr_pos[k] is not None]
    ranges.append([min(idx), max(idx)] if idx else None)
for si in range(len(ranges)):
    if ranges[si] is None:
        ranges[si] = [ranges[si - 1][1] if si else 0, ranges[si - 1][1] if si else 0]
starts = [0] * len(ranges)
for si in range(1, len(ranges)):
    starts[si] = ranges[si][0]
for si in range(len(ranges)):
    lo = starts[si]
    hi = (starts[si + 1] - 1) if si + 1 < len(ranges) else len(words) - 1
    ranges[si] = [lo, max(lo, hi)]

spans = []
for (sid, para, beat, t), (a_lo, a_hi) in zip(sentences, ranges):
    spans.append({"id": sid, "para": para, "beat": beat, "text": t,
                  "span_start": round(words[a_lo]["start"], 3),
                  "span_end": round(words[a_hi]["end"], 3)})
for p, q in zip(spans, spans[1:]):
    assert q["span_start"] >= p["span_start"] - 0.01, (p["id"], q["id"])
    p["span_end"] = q["span_start"]
spans[0]["span_start"] = 0.0
spans[-1]["span_end"] = TOTAL_END
print("first:", spans[0]["id"], spans[0]["span_start"], "| last:", spans[-1]["id"], spans[-1]["span_end"])
(OUT / "cues.json").write_text(json.dumps({"spans": spans}, indent=1))


def ts(sec):
    h = int(sec // 3600); m = int((sec % 3600) // 60); s = sec % 60
    return f"{h:02d}:{m:02d}:{s:06.3f}".replace(".", ",")


srt = [f"{i}\n{ts(sp['span_start'])} --> {ts(sp['span_end'])}\n{sp['text']}\n" for i, sp in enumerate(spans, 1)]
(OUT / "captions.srt").write_text("\n".join(srt))
print("wrote cues.json + captions.srt")
