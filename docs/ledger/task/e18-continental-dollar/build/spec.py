# Episode 18 — The Continental Dollar: shot spec (Gate 4).
# Pattern copied from E17's spec.py. Owner lessons designed in:
#  (1) Every NumberCard2 counts with anchors bound to the spoken
#      figure words; hero counts DOWN 200,000,000 -> 5,000,000;
#      no card backing is a portrait (plates clear of faces).
#  (2) Every portrait focal is the measured eye line from
#      build/focals.json; every portrait carries a PhotoCard
#      name label.
import json
from pathlib import Path

import build_shotlist as _bs  # noqa: F401

_HERE = Path(__file__).resolve().parent
_FOCALS = json.loads((_HERE / "focals.json").read_text()) \
    if (_HERE / "focals.json").exists() else {}
PAGE_FOCAL = {"x": 0.50, "y": 0.40}


def focal_for(asset):
    return _FOCALS.get(asset, PAGE_FOCAL)


def build_spec(H):
    A, W_at, W_end = H.anchors_for, H.W_at, H.W_end

    def KSW(asset, cues, zone="center"):
        def f(s, e):
            r = H.ks_words2(cues, asset, s, e, zone=zone)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def KSEG(asset, slices, zone="center"):
        def f(s, e):
            r = H.ks_words_seg(slices, asset, s, e, zone=zone)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def KSG(asset, groups, text=None):
        def f(s, e):
            cue = groups[0][1]
            r = H.ks_groups(text or H.cue_text(cue), groups,
                            asset, s, e)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def NC2(asset, value, decimals, label, claim, anchor_spec,
            prefix="", unit="", label_at_final=False):
        def f(s, e):
            anchors = []
            for spec in anchor_spec:
                cue, tok, kind, val = spec[:4]
                after = spec[4] if len(spec) > 4 else -1
                at = (W_at(cue, tok, s, after) if kind == "at"
                      else W_end(cue, tok, s, after))
                anchors.append({"at": at, "value": val})
            r = H.nc(asset, value, decimals, label, anchors, s, e,
                     template="NumberCard2")
            r["props"]["value"]["claim"] = claim
            r["props"]["focal"] = focal_for(asset)
            if prefix:
                r["props"]["value"]["prefix"] = prefix
            if unit:
                r["props"]["value"]["unit"] = unit
            if label_at_final:
                fa = anchors[-1]["at"]
                r["props"]["label"]["reveal"] = [
                    round(fa, 3), round(min(fa + 0.7, e - s), 3)]
            return r
        return f

    def PC(asset, title, subline):
        def f(s, e):
            r = H.pc(asset, title, subline, s, e)
            r["props"]["focal"] = focal_for(asset)
            return r
        return f

    def QC(cue, first_word, text, attribution, att_off=(0.85, 1.45)):
        def f(s, e):
            dur = e - s
            q = W_at(cue, first_word, s)
            qr = [max(0.05, q - 1.75), max(0.35, q - 1.15)]
            ar = [min(q + att_off[0], dur - 0.7),
                  min(q + att_off[1], dur - 0.1)]
            return {"template": "QuoteCard", "asset": None,
                    "props": {
                        "quote": {"text": text, "reveal": qr,
                                  "out": round(dur, 3)},
                        "attribution": {"text": attribution,
                                        "reveal": ar,
                                        "out": round(dur, 3)}}}
        return f

    def DP(asset, caption, zoom=1.7):
        def f(s, e):
            dur = e - s
            hold = max(2.4, len(caption.split()) / 2.5) + 0.3
            half = round(1 / (2 * zoom), 4)
            return {"template": "DocPage", "asset": asset,
                    "props": {
                        "camera_move": "push-in",
                        "caption": {"text": caption,
                                    "reveal": [round(dur - hold - 0.8, 3),
                                               round(dur - hold, 3)],
                                    "out": round(dur, 3)},
                        "focus": {"x0": round(0.5 - half, 4),
                                  "y0": round(0.5 - half, 4),
                                  "x1": round(0.5 + half, 4),
                                  "y1": round(0.5 + half, 4)}}}
        return f

    def CHART(s, e):
        dur = e - s
        props = {"chart": {
            "reveal": [0.4, 20.0], "out": round(dur, 3),
            "unit": "paper $",
            "points": [
                {"x": 1777.0, "label": "JAN 1777", "value": 1.25,
                 "valueText": "1.25", "claim": "C06"},
                {"x": 1778.0, "label": "JAN 1778", "value": 4,
                 "valueText": "4", "claim": "C06"},
                {"x": 1779.0, "label": "JAN 1779", "value": 8,
                 "valueText": "8", "claim": "C06"},
                {"x": 1779.75, "label": "OCT 1779", "value": 30,
                 "valueText": "30", "claim": "C06"},
                {"x": 1780.0, "label": "JAN 1780", "value": 42.5,
                 "valueText": "42.5", "claim": "C06"}]}}
        return H.chart("AnimatedLineChart", "photo-gold-coins",
                       props,
                       "ONE SILVER DOLLAR — THE PHILADELPHIA PRICE",
                       "BEZANSON · PHILADELPHIA SERIES",
                       s, e)

    return {
        # filled below
    }


def _c(n):
    return (f"E18_{n:03d}", None, None)


def _t(n, idx):
    return (f"E18_{n:03d}", "tok", idx)


DESIGN = []
