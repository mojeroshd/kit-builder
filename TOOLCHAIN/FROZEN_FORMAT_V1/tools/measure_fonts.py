#!/usr/bin/env python3
"""Measure per-character advance widths for the channel fonts and bake them
into src/font-metrics.json, consumed by src/layout.mjs (the single layout
engine used by the templates AND the manifest builder).

Deterministic text measurement is what lets the layout engine auto-fit text
and prove box geometry without a browser. Widths are stored per 1000 units
of font size. A safety factor is applied in layout.mjs, not here.

Run:  python3 tools/measure_fonts.py <path-to-font-dir>
The font dir must hold the TTFs used by the channel projects
(Playfair700.ttf, Playfair900.ttf, EBGaramond700.ttf, EBGaramond400i.ttf —
copies live in the episode runtime dirs; the canonical webfonts are the
@fontsource packages the projects import).
"""
import json
import sys
from pathlib import Path

from PIL import ImageFont

FONTS = {
    # layout key -> (ttf filename, css family, weight, style)
    "playfair700": ("Playfair700.ttf", "Playfair Display", 700, "normal"),
    "playfair900": ("Playfair900.ttf", "Playfair Display", 900, "normal"),
    # EB Garamond regular has no TTF copy in the runtime dirs; the italic
    # cut's advance widths are measured and used for both 400 cuts, with the
    # layout safety factor covering the small regular/italic deltas.
    "garamond400": ("EBGaramond400i.ttf", "EB Garamond", 400, "normal"),
    "garamond400i": ("EBGaramond400i.ttf", "EB Garamond", 400, "italic"),
    "garamond700": ("EBGaramond700.ttf", "EB Garamond", 700, "normal"),
}

SIZE = 1000


def main() -> int:
    font_dir = Path(sys.argv[1])
    out = {}
    for key, (fname, family, weight, style) in FONTS.items():
        path = font_dir / fname
        if not path.exists():
            print(f"MISSING FONT: {path}", file=sys.stderr)
            return 1
        font = ImageFont.truetype(str(path), SIZE)
        widths = {}
        chars = ([chr(c) for c in range(32, 127)] + list("·—–‘’“”…×§©°")
                 + [chr(c) for c in range(0xA0, 0x100)] + [chr(c) for c in range(0x100, 0x180)]
                 + [chr(c) for c in range(0x370, 0x400)] + [chr(c) for c in range(0x400, 0x500)])
        for ch in chars:
            widths[ch] = round(font.getlength(ch) / SIZE * 1000, 2)
        ascent, descent = font.getmetrics()
        out[key] = {
            "family": family,
            "weight": weight,
            "style": style,
            "source_ttf": fname,
            "units_per_em": SIZE,
            "line_height": round((ascent + descent) / SIZE, 4),
            "widths": widths,
        }
        print(f"{key}: line_height={out[key]['line_height']} space={widths[' ']}")
    dest = Path(__file__).resolve().parent.parent / "src" / "font-metrics.json"
    dest.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(f"wrote {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
