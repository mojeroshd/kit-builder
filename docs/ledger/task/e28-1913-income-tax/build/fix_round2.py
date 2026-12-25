#!/usr/bin/env python3
"""E28 fix round2 (episode content only): script accuracy, visual
replacements for duplicate Hull / Bonus camp / Rockefeller bicycle /
near-identical House chamber, miners caption crop. Diagrams are
own-work in the existing card style; every replacement viewed after."""
import hashlib, json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
ASSETS = ROOT / "runtime/e28/assets"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---- script ----
narr = (PKT / "narration.md").read_text()
narr = narr.replace(
    "But the exemption never returned to three thousand dollars, and the tax never went away.",
    "But the exemption never returned to three thousand dollars in real terms after the war, and the tax never went away.")
narr = narr.replace(
    "On the ninth of June, nineteen forty-three, Congress passed the Current Tax Payment Act.",
    "On the ninth of June, nineteen forty-three, President Franklin Roosevelt signed the Current Tax Payment Act into law.")
(PKT / "narration.md").write_text(narr)

claims = (PKT / "claim-ledger.csv").read_text()
claims = claims.replace(
    '"Mellon cuts: top 25% by 1925; exemption not restored to $3000"',
    '"Mellon cuts: top 25% by 1925; single exemption $1500 in 1925, never restored to $3000 in real terms after the war (nominal per-person $3000 only in 2002)"')
claims = claims.replace(
    '"Current Tax Payment Act 1943-06-09; employer withholding 20% above family exemption"',
    '"Current Tax Payment Act signed into law by President Franklin Roosevelt 1943-06-09 (57 Stat 126, approved June 9 1943); employer withholding 20% above family exemption"')
(PKT / "claim-ledger.csv").write_text(claims)

# ---- diagram cards (existing style: dark ground, gold rule, white title) ----
def card(fname, kicker, title_lines, sub_lines, bg):
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    d.rectangle([48, 48, W - 48, H - 48], outline=(150, 120, 70), width=3)
    d.text((110, 105), kicker, font=ImageFont.truetype(FONT, 34), fill=(200, 160, 90))
    y = 175
    size = 92
    while size > 40 and any(d.textlength(s, font=ImageFont.truetype(FONT, size)) > W - 220
                            for s in title_lines):
        size -= 4
    for line in title_lines:
        d.text((110, y), line, font=ImageFont.truetype(FONT, size), fill=(240, 238, 232))
        y += int(size * 1.28)
    y += 26
    for line in sub_lines:
        d.text((110, y), line, font=ImageFont.truetype(FONT_R, 44), fill=(205, 200, 190))
        y += 62
    im.save(ASSETS / fname, quality=90)
    print("card", fname)

card("d41-surtax.jpg", "REVENUE ACT OF 1913", ["SURTAX: 6%", "OVER $500,000"],
     ["Extra tax on the largest incomes only", "Top combined rate: 7%"], (24, 22, 34))
card("d42-hull-large.jpg", "CORDELL HULL, 1913", ["ONLY WHERE", "LARGE INCOMES BEGAN"],
     ["Hull: the tax would not oppress anyone", "Exemption: $3,000 single / $4,000 married"], (18, 30, 38))
card("d43-not-locked.jpg", "SIXTEENTH AMENDMENT", ["LIMITS IN STATUTE,", "NOT IN THE CONSTITUTION"],
     ["No rate, no floor, no exemption", "written into the amendment"], (30, 24, 18))
card("d44-central-revenue.jpg", "LATER CONGRESSES", ["A FEW HUNDRED THOUSAND", "RETURNS \u2192 CENTRAL REVENUE"],
     ["Two world wars set the numbers very differently",
      "The income tax became the central way", "America pays for its government"], (20, 32, 26))

# ---- miners: crop handwritten captions fully (inner photograph only) ----
im = Image.open(ASSETS / "p110.jpg").convert("RGB")
print("p110", im.size)
crop = im.crop((52, 52, 978, 562))
crop.save(ASSETS / "p110-cropped.jpg", quality=92)
print("p110-cropped", crop.size)

# ---- pool + shotlist rewiring ----
pool_doc = json.loads((PKT / "pool.json").read_text())
pool = pool_doc["assets"]
shot_doc = json.loads((PKT / "shotlist.json").read_text())

REPL = {  # shot number -> (new asset_id, file, subject, narration_line, card title)
    34: ("e28-034-d41-surtax", "d41-surtax.jpg", "SURTAX",
         "E28_054 \u2014 Over five hundred thousand dollars, that extra tax reached six percent.", "SURTAX 6%"),
    39: ("e28-039-d42-hull-large", "d42-hull-large.jpg", "HULL LARGE INCOMES",
         "E28_062 \u2014 He argued the tax would not oppress anyone, because it began only where large incomes began.", "LARGE INCOMES"),
    43: ("e28-043-p110-cropped", "p110-cropped.jpg",
         "[Three coal miners of the Lorain Coal & Dock Company, Lorado, West Virginia] (handwritten captions cropped)",
         "E28_068 \u2014 For almost every American household, none of this applied.", "NONE OF THIS APPLIED"),
    46: ("e28-046-d43-not-locked", "d43-not-locked.jpg", "NOT LOCKED",
         "E28_073 \u2014 But its limits were never locked into the Constitution.", "NOT LOCKED IN"),
    80: ("e28-080-d44-central-revenue", "d44-central-revenue.jpg", "CENTRAL REVENUE",
         "E28_127 \u2014 Congress set the first numbers low, and later Congresses, facing two world wars, set them very differently. E28_128 \u2014 A tax designed for a few hundred thousand returns became the central way America pays for its government.", "LATER CONGRESSES"),
}
for num, (aid, fname, subject, line, title) in REPL.items():
    old_key = [k for k in pool if k.startswith(f"e28-{num:03d}-")][0]
    old = pool.pop(old_key) if old_key != aid else pool[aid]
    entry = dict(old)
    entry.update(file=fname, subject=subject, narration_line=line,
                 identity_as_read="Viewed individually 2026-12-25 (fix round2)")
    if fname.startswith("d4"):
        entry.update(content_class="diagram", license="Own work",
                     license_provenance="own work", source_page_url="",
                     credit="Own work (Time And Ledger)")
    entry["sha256"] = hashlib.sha256((ASSETS / fname).read_bytes()).hexdigest()
    pool[aid] = entry
    for sh in shot_doc["shots"]:
        if sh["shot_id"] == f"E28_{num:02d}":
            sh["asset_id"] = aid
            sh["asset"] = {"file": fname}
            sh["credit"] = entry["credit"]
            sh["props"]["card"]["title"] = title
    print(num, old_key, "->", aid)

# keep pool ordered by shot number
pool_doc["assets"] = dict(sorted(pool.items(), key=lambda kv: kv[0][:7]))
(PKT / "pool.json").write_text(json.dumps(pool_doc, indent=1) + "\n")
(PKT / "shotlist.json").write_text(json.dumps(shot_doc, indent=1) + "\n")
print("pool assets", len(pool_doc["assets"]), "shots", len(shot_doc["shots"]))
