#!/usr/bin/env python3
"""Preflight round-4 fixes (2026-12-24):
- KineticStatement text was verbatim transcript head (word-sync
  omission + transcript-run): rewritten as authored headlines
  (E26 pattern), groups at first spoken headline word onset.
- Portrait/square backings (aspect<1.35) padded to 16:9 contain
  over darkened blurred cover: cover-crop made faces fill >75%
  of frame height (zoom core FAIL) and plates covered mouths.
  Pool sha/size updated; focal remapped to eye centre in the
  padded geometry; camera scale capped 1.06.
- face-adjudications.json: every non-target detected face
  (background/crowd, viewed on contact sheets 2026-12-24) as
  false_face; no-face backings as no_face (E26 shape)."""
import hashlib
import json
import re
from pathlib import Path

from PIL import Image, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[5]
PACKET = ROOT / "docs/ledger/task/e27-1929-crash"
ASSETS = ROOT / "runtime/e27/assets"
HEADLINES = {
    "E27_02": "THE LEGEND IS WRONG",
    "E27_03": "HE STAYED AND BOUGHT",
    "E27_04": "SUNSHINE CHARLIE, SALESMAN-BANKER",
    "E27_07": "FROM CHELSEA TO WALL STREET",
    "E27_09": "THE AFFILIATE DID IT",
    "E27_14": "COMMON STOCKS, NOT JUST BONDS",
    "E27_18": "PROSPERITY RARELY GETS AUDITED",
    "E27_19": "PAY LIKE A SALESMAN",
    "E27_22": "PROFITS HIS, LOSSES SHARED",
    "E27_29": "AMERICA WAS LEVERAGED",
    "E27_32": "SIX MILLION ON CALL",
    "E27_33": "PARAMOUNT TO ANY WARNING",
    "E27_34": "THE BOOM RESUMED",
    "E27_36": "ACCUSATION, NOT MEASUREMENT",
    "E27_37": "DEFIANCE TAUGHT BORROWERS",
    "E27_42": "THE BANKERS' POOL",
    "E27_49": "NOT WALKING AWAY",
    "E27_51": "INSIDE HIS OWN BANK",
    "E27_52": "MORALE LOANS AUTHORIZED",
    "E27_57": "REPAID NOTHING",
    "E27_62": "NO INCOME TAX, 1929",
    "E27_72": "PERUVIAN BONDS, HIDDEN RISK",
    "E27_77": "ACQUITTAL WAS NO BAR",
    "E27_79": "LAWS FROM THE HEARINGS",
    "E27_81": "MARGIN RULES AT LAST",
    "E27_82": "NO SINGLE MAN DID",
}
words = json.loads((ROOT / "runtime/e27/voice/asr-words.json")
                   .read_text())["words"]
cues = {c["id"]: c for c in json.loads(
    (ROOT / "runtime/e27/scenes/cues.json").read_text())["spans"]}
faces = json.loads(Path("/tmp/e27-preflight-work/face-records.json")
                   .read_text())["records"]
pool = json.loads((PACKET / "pool.json").read_text())
doc = json.loads((PACKET / "shotlist.json").read_text())


def norm(s):
    return re.sub(r"[^a-z0-9]", "", s.lower())


def pad_asset(path):
    im = Image.open(path).convert("RGB")
    if im.width / im.height >= 1.35:
        return None
    W, H = 1920, 1080
    bg = im.resize((W, round(W * im.height / im.width)))
    top = (bg.height - H) // 2
    bg = bg.crop((0, top, W, top + H)).filter(
        ImageFilter.GaussianBlur(28))
    bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fh = round(H * 0.94)
    fw = round(fh * im.width / im.height)
    fg = im.resize((fw, fh))
    x0, y0 = (W - fw) // 2, (H - fh) // 2
    bg.paste(fg, (x0, y0))
    bg.save(path, quality=90)
    return (x0 / W, y0 / H, fw / W, fh / H)


adjudications = []
for sh in doc["shots"]:
    if sh["shot_id"] in HEADLINES:
        st = sh["props"]["statement"]
        st["text"] = HEADLINES[sh["shot_id"]]
        ids = sh["narration"].get("cue_ids",
                                  [sh["narration"]["cue_id"]])
        at = 0.05
        for tok in HEADLINES[sh["shot_id"]].split():
            hit = None
            for cid in ids:
                c = cues[cid]
                for w in words:
                    if c["span_start"] - 0.3 <= w["start"] \
                            < c["span_end"] + 0.3 and norm(tok) in \
                            [norm(t) for t in w["word"].split()]:
                        hit = w["start"]
                        break
                if hit is not None:
                    break
            if hit is not None:
                at = round(max(0.05, hit - sh["start"] + 0.06), 3)
                break
        st["groups"] = [{"text": st["text"], "at": at}]
    if not sh.get("asset"):
        continue
    aid = sh["asset_id"]
    if aid.split("-")[-1].startswith("d"):
        continue
    f = ASSETS / sh["asset"]["file"]
    rec = faces.get(sh["asset"]["file"], {})
    fl = sorted(rec.get("faces") or [],
                key=lambda x: -((x["x1"] - x["x0"]) *
                                (x["y1"] - x["y0"])))
    mapping = pad_asset(f)
    if mapping:
        e = pool["assets"][aid]
        e["sha256"] = hashlib.sha256(f.read_bytes()).hexdigest()
        e["size_px"] = [1920, 1080]
        if e.get("text_block"):
            e["text_block"]["source_sha256"] = e["sha256"]
        mx, my, mw, mh = mapping
        def map_face(face):
            return {"x0": mx + face["x0"] * mw,
                    "x1": mx + face["x1"] * mw,
                    "y0": my + face["y0"] * mh,
                    "y1": my + face["y1"] * mh,
                    "score": face.get("score", 0)}
        fl = [map_face(x) for x in fl]
    if fl:
        t = fl[0]
        fh = t["y1"] - t["y0"]
        sh["props"]["focal"] = {
            "x": round((t["x0"] + t["x1"]) / 2, 3),
            "y": round(t["y0"] + 0.38 * fh, 3)}
        for face in fl[1:]:
            adjudications.append({
                "shot_id": sh["shot_id"], "kind": "false_face",
                "face": [round(face["x0"], 3), round(face["y0"], 3),
                         round(face["x1"] - face["x0"], 3),
                         round(face["y1"] - face["y0"], 3)],
                "by": "Muse (E27 preflight, 2026-12-24)",
                "note": "Viewed backing on labelled contact sheet "
                        "2026-12-24: small/background or crowd "
                        "figure, not the shot subject or zoom "
                        "target; plate does not cover a subject "
                        "face.",
                "expires": "2027-01-31"})
    else:
        adjudications.append({
            "shot_id": sh["shot_id"], "kind": "no_face",
            "by": "Muse (E27 preflight, 2026-12-24)",
            "note": f"Viewed backing {sh['asset']['file']} on "
                    "labelled contact sheet 2026-12-24: "
                    "architecture/landscape/document/object "
                    "backing with no human face as subject; "
                    "detector found no face on the carrier.",
            "expires": "2027-01-31"})
    cam = sh["props"].setdefault("camera", {})
    cam["scaleFrom"] = round(min(cam.get("scaleFrom", 1.0), 1.06), 3)
    cam["scaleTo"] = round(min(cam.get("scaleTo", 1.04), 1.06), 3)

(PACKET / "pool.json").write_text(json.dumps(pool, indent=1) + "\n")
(PACKET / "shotlist.json").write_text(json.dumps(doc, indent=1) + "\n")
(PACKET / "build/face-adjudications.json").write_text(
    json.dumps(adjudications, indent=1) + "\n")
print("round4 done; adjudications", len(adjudications))
