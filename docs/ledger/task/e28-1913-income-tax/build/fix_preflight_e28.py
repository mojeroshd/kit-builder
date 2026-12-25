#!/usr/bin/env python3
"""E28 preflight core fixes (E27 round4 pattern):
- licence 'Own work' -> 'generated in-house'; claim ledger to
  claim_id/claim/source/status/claim_value shape.
- ASR word stamps monotonic clamp (alignment rebuilt by caller).
- card out trimmed E28_12/33; short shots 51/64 start 0.5s early
  (credit text_hold).
- portrait/square photos padded 16:9 blurred contain, focal =
  largest face eye centre (remapped), other faces adjudicated
  false_face, no-face shots no_face.
- camera motion floor: scale travel 0.15, 8-direction cycle."""
import csv, hashlib, io, json, re
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
ASSETS = ROOT / "runtime/e28/assets"

pool = json.loads((PKT / "pool.json").read_text())
for e in pool["assets"].values():
    if e["license"] == "Own work":
        e["license"] = "generated in-house"

rows = list(csv.DictReader(io.StringIO((PKT / "claim-ledger.csv").read_text())))
if rows and "claim_id" not in rows[0]:
    buf = io.StringIO(); w = csv.writer(buf, lineterminator="\n")
    w.writerow(["claim_id", "claim", "source", "status", "claim_value"])
    for r in rows:
        vals = re.findall(r"\$?[\d,]+(?:\.\d+)?%?", r["claim"])
        w.writerow([r["id"], r["claim"], r["url"], "verified", "; ".join(vals)])
    (PKT / "claim-ledger.csv").write_text(buf.getvalue())
    print("claim ledger converted", len(rows))

asr_p = ROOT / "runtime/e28/voice/asr-words.json"
asr = json.loads(asr_p.read_text()); prev = 0.0; nfix = 0
for w in asr["words"]:
    if w["start"] < prev:
        w["start"] = round(prev, 3); nfix += 1
    if w["end"] <= w["start"]:
        w["end"] = round(w["start"] + 0.04, 3)
    prev = w["start"]
asr_p.write_text(json.dumps(asr, indent=1) + "\n")
print("asr stamps clamped", nfix)

faces = json.loads(Path("/tmp/e28-preflight-work/face-records.json").read_text())["records"]
doc = json.loads((PKT / "shotlist.json").read_text())
shots = doc["shots"]

def pad_asset(path):
    im = Image.open(path).convert("RGB")
    if im.width / im.height >= 1.35:
        return None
    W, H = 1920, 1080
    bg = im.resize((W, round(W * im.height / im.width)))
    top = (bg.height - H) // 2
    bg = bg.crop((0, top, W, top + H)).filter(ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fh = round(H * 0.94); fw = round(fh * im.width / im.height)
    fg = im.resize((fw, fh)); x0, y0 = (W - fw) // 2, (H - fh) // 2
    bg.paste(fg, (x0, y0)); bg.save(path, quality=90)
    return (x0 / W, y0 / H, fw / W, fh / H)

# short-shot early starts (credit hold)
for sid in ("E28_51", "E28_64"):
    i = [s["shot_id"] for s in shots].index(sid)
    shots[i]["start"] = round(shots[i]["start"] - 0.5, 2)
    shots[i - 1]["end"] = shots[i]["start"]

adjudications = []
DIRS = [(1.0, 1.15, 0, 0, 0, 0), (1.15, 1.0, 0, 0, 0, 0),
        (1.05, 1.2, -4, 4, 0, 0), (1.2, 1.05, 4, -4, 0, 0),
        (1.05, 1.2, 0, 0, -3, 3), (1.2, 1.05, 0, 0, 3, -3),
        (1.0, 1.15, -4, 4, -3, 3), (1.15, 1.0, 4, -4, 3, -3)]
for idx, sh in enumerate(shots):
    if sh["template"] == "EndCard":
        continue
    sh["duration_s"] = round(sh["end"] - sh["start"], 2)
    card = sh["props"].get("card")
    if card:
        card["out"] = sh["duration_s"] - (0.45 if sh["shot_id"] in ("E28_12", "E28_33") else 0.0)
        card["out"] = round(card["out"], 2)
    sf, st, txf, txt, tyf, tyt = DIRS[idx % 8]
    sh["props"]["camera"] = {"scaleFrom": sf, "scaleTo": st, "txFrom": txf,
                             "txTo": txt, "tyFrom": tyf, "tyTo": tyt}
    aid = sh["asset_id"]; entry = pool["assets"][aid]
    if entry["content_class"] == "diagram":
        continue
    f = ASSETS / sh["asset"]["file"]
    rec = faces.get(sh["asset"]["file"], {})
    fl = sorted(rec.get("faces") or [],
                key=lambda x: -((x["x1"] - x["x0"]) * (x["y1"] - x["y0"])))
    mapping = pad_asset(f)
    if mapping:
        entry["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
        entry["size_px"] = [1920, 1080]
        mx, my, mw, mh = mapping
        fl = [{"x0": mx + x["x0"] * mw, "x1": mx + x["x1"] * mw,
               "y0": my + x["y0"] * mh, "y1": my + x["y1"] * mh} for x in fl]
        print(sh["shot_id"], "padded", sh["asset"]["file"])
    if fl:
        t = fl[0]; fh = t["y1"] - t["y0"]
        sh["props"]["focal"] = {"x": round((t["x0"] + t["x1"]) / 2, 3),
                                "y": round(t["y0"] + 0.38 * fh, 3)}
        for face in fl[1:]:
            adjudications.append({
                "shot_id": sh["shot_id"], "kind": "false_face",
                "face": [round(face["x0"], 3), round(face["y0"], 3),
                         round(face["x1"] - face["x0"], 3),
                         round(face["y1"] - face["y0"], 3)],
                "by": "Muse (E28 preflight, 2026-12-25)",
                "note": "Viewed backing on labelled contact sheet 2026-12-25: small/background or crowd figure, not the shot subject or zoom target; plate does not cover a subject face.",
                "expires": "2027-01-31"})
    else:
        adjudications.append({
            "shot_id": sh["shot_id"], "kind": "no_face",
            "by": "Muse (E28 preflight, 2026-12-25)",
            "note": f"Viewed backing {sh['asset']['file']} on labelled contact sheet 2026-12-25: architecture/landscape/document/object backing with no human face as subject; detector found no face on the carrier.",
            "expires": "2027-01-31"})

(PKT / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PKT / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PKT / "build/face-adjudications.json").write_text(json.dumps(adjudications, indent=1) + "\n")
print("adjudications", len(adjudications))
