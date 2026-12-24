#!/usr/bin/env python3
"""Preflight round-1 class fixes (2026-12-24), episode content only:
- claim-ledger C33 unquoted comma broke CSV columns.
- pool licence 'Own work (Time And Ledger)' -> 'generated in-house'
  (allowlist exact identifier; provenance unchanged).
- KineticStatement: add groups[{text,at}] at ASR onset of the
  statement's first spoken word (wordTimes/window-gates), E26 shape.
- NumberCard2: claim id + sync{cue,word} + reveal at word onset.
- E27_84 statement out clamped before next shot's first word.
- focal -> largest detected face eye-centre (face-records from the
  preflight run), camera scale capped by face height, tx/ty kept
  small; shots with no detected face keep focal, scale <=1.08.
- ASR word stamps made monotonic (12 regressions <=0.36s) in
  runtime asr-words.json; alignment rebuilt by caller."""
import csv
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"

# --- claim ledger C33 quoting ---
rows = list(csv.reader(io.StringIO(
    (PACKET / "claim-ledger.csv").read_text())))
fixed = []
for r in rows:
    if r and r[0] == "C33" and len(r) > 5:
        r = [r[0], ",".join(r[1:-3])] + r[-3:]
    fixed.append(r)
buf = io.StringIO()
csv.writer(buf, lineterminator="\n").writerows(fixed)
(PACKET / "claim-ledger.csv").write_text(buf.getvalue())

# --- pool licence label ---
pool = json.loads((PACKET / "pool.json").read_text())
for e in pool["assets"].values():
    if e["license"] == "Own work (Time And Ledger)":
        e["license"] = "generated in-house"
(PACKET / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")

# --- ASR monotonic stamps ---
asr_path = ROOT / "runtime/e27/voice/asr-words.json"
asr = json.loads(asr_path.read_text())
prev = 0.0
nfix = 0
for w in asr["words"]:
    if w["start"] < prev:
        w["start"] = round(prev, 3)
        nfix += 1
    if w["end"] <= w["start"]:
        w["end"] = round(w["start"] + 0.04, 3)
    prev = w["start"]
asr_path.write_text(json.dumps(asr, indent=1) + "\n")
print("asr stamps clamped:", nfix)
words = asr["words"]
cues = {c["id"]: c for c in json.loads(
    (ROOT / "runtime/e27/scenes/cues.json").read_text())["spans"]}


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def onset(cue_id, token):
    c = cues[cue_id]
    cand = [w for w in words
            if c["span_start"] - 0.3 <= w["start"] < c["span_end"] + 0.3]
    for w in cand:
        if norm(token) in [norm(t) for t in w["word"].split()]:
            return w["start"]
    return c["span_start"]


CLAIMS = {  # NumberCard shot -> (claim, sync cue, sync word)
    "E27_12": ("C06", "E27_017", "fifty-eight"),
    "E27_21": ("C10", "E27_028", "three"),
    "E27_24": ("C12", "E27_032", "ten"),
    "E27_27": ("C13", "E27_038", "eight"),
    "E27_45": ("C21", "E27_062", "twelve"),
    "E27_54": ("C24", "E27_073", "hundred"),
    "E27_63": ("C28", "E27_085", "million"),
}
faces = {}
fr = Path("/tmp/e27-preflight-work/face-records.json")
if fr.exists():
    faces = json.loads(fr.read_text())["records"]

doc = json.loads((PACKET / "shotlist.json").read_text())
for i, sh in enumerate(doc["shots"]):
    dur = sh["duration_s"]
    cue_id = sh["narration"].get("cue_id") or \
        sh["narration"]["cue_ids"][0]
    if sh["template"] == "KineticStatement":
        st = sh["props"]["statement"]
        first = st["text"].split()[0]
        at = round(max(0.05, onset(cue_id, first) - sh["start"]), 3)
        st["groups"] = [{"text": st["text"], "at": at}]
        st.pop("headline", None)
        if sh["shot_id"] == "E27_84":
            st["out"] = round(590.68 - sh["start"], 3)
    if sh["shot_id"] in CLAIMS:
        claim, scue, sword = CLAIMS[sh["shot_id"]]
        at = round(max(0.4, onset(scue, sword) - sh["start"]), 3)
        v = sh["props"]["value"]
        v["claim"] = claim
        v["sync"] = {"cue": scue, "word": sword}
        v["reveal"] = [at, round(at + 0.45, 3)]
        sh["props"]["label"]["reveal"] = [at, round(at + 0.45, 3)]
    if sh["template"] == "EndCard":
        sh.pop("credit", None)
        continue
    # focal/camera from detected faces
    rec = faces.get(sh["asset"]["file"], {})
    fl = rec.get("faces") or []
    cam = sh["props"].setdefault("camera", {})
    if fl:
        f = max(fl, key=lambda x: (x["x1"] - x["x0"]) *
                (x["y1"] - x["y0"]))
        fh = f["y1"] - f["y0"]
        sh["props"]["focal"] = {
            "x": round((f["x0"] + f["x1"]) / 2, 3),
            "y": round(f["y0"] + 0.38 * fh, 3)}
        cap = max(1.0, min(1.1, 0.55 / max(fh * 1.35, 0.01)))
    else:
        cap = 1.08
    s0, s1 = cam.get("scaleFrom", 1.0), cam.get("scaleTo", 1.0)
    cam["scaleFrom"] = round(min(s0, cap), 3)
    cam["scaleTo"] = round(min(s1, cap), 3)
    if cam["scaleFrom"] == cam["scaleTo"]:
        cam["scaleTo"] = round(min(cap, cam["scaleFrom"] + 0.04), 3)
    cam["txFrom"] = max(-4, min(4, cam.get("txFrom", 0)))
    cam["txTo"] = max(-4, min(4, cam.get("txTo", 0)))
    cam["tyFrom"] = 0.0
    cam["tyTo"] = 0.0

(PACKET / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
print("shotlist/pool/ledger fixed")
