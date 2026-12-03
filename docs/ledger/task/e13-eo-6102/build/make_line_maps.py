import json, sys
from PIL import Image, ImageDraw
from pathlib import Path
S = Path(__file__).resolve().parent.parent
for aid in sys.argv[1:]:
    tb = json.loads((S / "textblocks" / f"{aid}.json").read_text())
    im = Image.open(S / "assets" / f"{aid}.jpg").convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    for i, b in enumerate(tb["line_boxes"]):
        x0, y0, x1, y1 = b
        d.rectangle([x0*w, y0*h, x1*w, y1*h], outline=(255, 0, 0), width=3)
        d.text((x0*w + 2, y0*h - 2), str(i), fill=(255, 0, 0))
    im.thumbnail((1000, 1450))
    im.save(f"/tmp/lines-{aid}.png")
    print(aid, "boxes:", len(tb["line_boxes"]))
