#!/usr/bin/env python3
"""E12 cue builder — locked narration sentences -> final-master ASR spans.

Sentence list: derived mechanically from the packet's locked
narration.md. E12 has no narration-map.csv (E11's cue builder read
one); the eight story sections under their `## ` headings are the
spoken body — the title/status block and the word-count table are
not spoken. Section word counts are asserted against the locked
table in narration.md (91/71/169/385/147/221/422/184 = 1690).

SENTENCE COUNT — 89, not the voice spec's 91. spec.json's per-section
sentence counts came from a punctuation regex ([.!?](?=\\s|$)) that
also fires on the periods inside the initials "J.P." (The Question)
and "B.C." (The Echo), inflating those sections by one each
(6 vs 5, 9 vs 8). The locked text has 89 true sentences; a cue
boundary inside a man's initials would split a name across two
cues, so the splitter protects pure-initials tokens
(^([A-Z]\\.)+$) and the per-section counts asserted here are the
true ones: 4/5/9/15/11/13/24/8 = 89.

Timings: difflib token alignment against the voice stage's
final-master asr-words.json (runtime/e12/voice). Windows tile
[0, TOTAL_END]. Cue schema matches E11's cues.json spans.
"""
import difflib
import json
import re
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work"
PACKET = ROOT / "kit-wt-e12/docs/ledger/task/e12-jekyll-island"
ASR = ROOT / "runtime/e12/voice/asr-words.json"
OUT = ROOT / "runtime/e12/scenes"
TOTAL_END = 591.12

SECTION_ORDER = ["The Exhibit", "The Question", "The Rules", "The Machine",
                 "The Warning", "The Break", "The Ledger", "The Echo"]
EXPECT_WORDS = {"The Exhibit": 91, "The Question": 71, "The Rules": 169,
                "The Machine": 385, "The Warning": 147, "The Break": 221,
                "The Ledger": 422, "The Echo": 184}
EXPECT_SENTENCES = {"The Exhibit": 4, "The Question": 5, "The Rules": 9,
                    "The Machine": 15, "The Warning": 11, "The Break": 13,
                    "The Ledger": 24, "The Echo": 8}

# --- locked body: the eight story sections, in order -----------------
raw = (PACKET / "narration.md").read_text()
sections = {}
current = None
for line in raw.splitlines():
    if line.startswith("## "):
        name = line[3:].strip()
        current = name if name in SECTION_ORDER else None
        if current:
            sections[current] = []
        continue
    if current is not None:
        sections[current].append(line)
assert list(sections) == SECTION_ORDER, list(sections)
section_text = {}
for name in SECTION_ORDER:
    text = re.sub(r"\s+", " ", " ".join(sections[name])).strip()
    section_text[name] = text
    got = len(text.split())
    assert got == EXPECT_WORDS[name], (name, got, EXPECT_WORDS[name])
print("section word counts OK; total",
      sum(len(t.split()) for t in section_text.values()))

# --- sentence split: terminal [.!?] except pure-initials tokens -----
INITIALS = re.compile(r"^([A-Z]\.)+$")


def split_sentences(text):
    out, cur = [], []
    for tok in text.split():
        cur.append(tok)
        if tok[-1] in ".!?" and not INITIALS.match(tok):
            out.append(" ".join(cur))
            cur = []
    assert not cur, cur  # every section must end on a sentence boundary
    return out


sentences = []  # (id, para, beat, locked_text)
n = 0
for name in SECTION_ORDER:
    ss = split_sentences(section_text[name])
    assert len(ss) == EXPECT_SENTENCES[name], (name, len(ss))
    for s in ss:
        n += 1
        sentences.append((f"E12_{n:03d}", name, name, s))
print("locked sentences recovered:", len(sentences))
assert len(sentences) == 89

# --- timing alignment (E11 make_cues.py logic, unchanged) ------------
def norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


words = json.loads(ASR.read_text())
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
    # Boundary = this sentence's first MATCHED atom. The earlier
    # index-midpoint rule pushed an unmatched atom (a compressed
    # digit atom like 'at $10.80.', whose norm matches no locked
    # token) into the NEXT sentence whenever the gap was odd,
    # pulling that sentence's span start up to 1.5 s early and
    # poisoning the next shot's word-sync window with the previous
    # sentence's spoken tail. Unmatched atoms between sentences
    # are the previous sentence's spoken tail and stay in its span.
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
