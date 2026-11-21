#!/usr/bin/env python3
"""FROZEN FORMAT v1 — shot-list schema validator. Runs BEFORE any render
and fails closed: exit 1 with every violation listed.

Checks (docs/FROZEN_FORMAT_V1.md):
  * every shot names a known template; shot ids unique
  * narration coverage: the shots reference cue ids from the episode's
    ASR cue timings — every cue is covered exactly once; a cue may be
    split across consecutive shots only when they tile its span exactly
    (the EndCard split); shots tile the timeline with no gaps or overlaps
  * complexity budgets (limits.complexity, diagram-design layout-budget
    adapted): per-shot element / text-element / focal-text caps
  * static-first contract: every shot has an instant where all its text
    is fully revealed together (the frame is complete with motion removed)
  * assets: templates that need an image have one; the asset exists in
    the pool manifest with an identity verdict of PASS and its file
    exists on disk; no image asset is used by more than one shot
  * text limits from src/limits.json (chars / words), window sanity and
    the D6 hold rule (hold >= max(1.2 s, words / 2.5))
  * DocPage band geometry inside the image; KineticStatement groups
    concatenate to the statement text; at most one EndCard, last

Usage:
  python3 tools/validate_shotlist.py --shotlist S.json --pool P.json \
      --cues cue-timings.json [--assets-dir DIR] [--limits src/limits.json]
"""
import argparse
import json
import sys
from pathlib import Path

ASSET_REQUIRED = {"PhotoFull", "PhotoCard", "DocPage", "MapShot"}
ASSET_OPTIONAL = {"NumberCard", "QuoteCard", "KineticStatement", "EndCard"}


def words(text: str) -> int:
    # a "word" for reading time contains a letter or digit (a standalone
    # dash is punctuation) — same definition as layout.mjs wordCount
    return sum(1 for t in text.split() if any(c.isalnum() for c in t))


class Violations:
    def __init__(self):
        self.items = []

    def add(self, msg):
        self.items.append(msg)

    def __bool__(self):
        return bool(self.items)


def check_window(v: Violations, shot_id: str, label: str, prop, duration: float, limits_g):
    if prop is None:
        return
    text = prop.get("text", "")
    reveal = prop.get("reveal") or []
    out = prop.get("out")
    if len(reveal) != 2 or out is None:
        v.add(f"{shot_id}: {label} missing reveal/out window")
        return
    rs, re_ = reveal
    if not (0 <= rs < re_ <= out <= duration + 1e-6):
        v.add(f"{shot_id}: {label} window reveal={reveal} out={out} outside shot duration {duration}")
        return
    need = max(limits_g["min_hold_s"], words(text) / limits_g["hold_words_per_second"])
    if out - re_ < need - 1e-6:
        v.add(f"{shot_id}: {label} hold {out - re_:.2f}s < required {need:.2f}s (D6)")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--cues", required=True)
    ap.add_argument("--assets-dir")
    ap.add_argument("--limits", default=str(Path(__file__).resolve().parent.parent / "src" / "limits.json"))
    args = ap.parse_args()

    shotlist = json.loads(Path(args.shotlist).read_text())
    pool = json.loads(Path(args.pool).read_text())
    cues_doc = json.loads(Path(args.cues).read_text())
    limits = json.loads(Path(args.limits).read_text())
    lim_t = limits["templates"]
    lim_g = limits["global"]
    cues = {s["id"]: s for s in cues_doc["spans"]}
    shots = shotlist.get("shots", [])
    v = Violations()

    ids = [s.get("shot_id") for s in shots]
    if len(ids) != len(set(ids)):
        v.add("duplicate shot_id in shot list")

    # ---- narration coverage + tiling ----
    # A cue is covered exactly once; consecutive shots sharing a cue_id
    # must tile the cue's span exactly (no overlap, no gap) — that is how
    # the final cue carries its EndCard split.
    cue_segments = {}
    group_covered = set()
    prev_end = None
    cue_order = list(cues.keys())
    for s in shots:
        nar = s.get("narration") or {}
        cue_ids = nar.get("cue_ids") or ([nar["cue_id"]] if nar.get("cue_id") else [])
        if not cue_ids or any(c not in cues for c in cue_ids):
            v.add(f"{s.get('shot_id')}: unknown cue_id(s) {cue_ids}")
            continue
        if len(cue_ids) > 1:
            # a merged shot: must span exactly from the first cue's start
            # to the last cue's end, over consecutive cues
            idxs = [cue_order.index(c) for c in cue_ids]
            if idxs != list(range(idxs[0], idxs[0] + len(idxs))):
                v.add(f"{s['shot_id']}: cue_ids {cue_ids} are not consecutive")
            if abs(s["start"] - cues[cue_ids[0]]["span_start"]) > 0.02 or \
                    abs(s["end"] - cues[cue_ids[-1]]["span_end"]) > 0.02:
                v.add(f"{s['shot_id']}: merged shot does not span its cues exactly")
            group_covered.update(cue_ids)
        else:
            cue = cues[cue_ids[0]]
            if s["start"] < cue["span_start"] - 0.02 or s["end"] > cue["span_end"] + 0.02:
                v.add(f"{s['shot_id']}: shot [{s['start']}, {s['end']}) lies outside cue span "
                      f"[{cue['span_start']}, {cue['span_end']})")
            cue_segments.setdefault(cue_ids[0], []).append((s["start"], s["end"]))
        if prev_end is not None and abs(s["start"] - prev_end) > 0.02:
            v.add(f"{s['shot_id']}: timeline gap/overlap — starts {s['start']} after previous end {prev_end}")
        prev_end = s["end"]
        if abs(s["duration_s"] - (s["end"] - s["start"])) > 0.02:
            v.add(f"{s['shot_id']}: duration_s != end-start")
    for cue_id, cue in cues.items():
        if cue_id in group_covered:
            continue
        segs = sorted(cue_segments.get(cue_id, []))
        if not segs:
            v.add(f"narration coverage broken: cue {cue_id} is not covered by any shot")
            continue
        tiles = (abs(segs[0][0] - cue["span_start"]) <= 0.02
                 and abs(segs[-1][1] - cue["span_end"]) <= 0.02
                 and all(abs(segs[i][1] - segs[i + 1][0]) <= 0.02 for i in range(len(segs) - 1)))
        if not tiles:
            v.add(f"narration coverage broken: cue {cue_id} segments {segs} do not tile "
                  f"[{cue['span_start']}, {cue['span_end']}) exactly")

    # ---- per-shot template / asset / text checks ----
    used_assets = {}
    endcards = 0
    for idx, s in enumerate(shots):
        sid = s.get("shot_id")
        tpl = s.get("template")
        if tpl not in lim_t:
            v.add(f"{sid}: unknown template {tpl}")
            continue
        dur = s["duration_s"]
        props = s.get("props") or {}
        asset_id = s.get("asset_id")
        if tpl in ASSET_REQUIRED and not asset_id:
            v.add(f"{sid}: {tpl} requires an asset")
        if asset_id:
            if asset_id in used_assets:
                v.add(f"{sid}: asset {asset_id} already used by {used_assets[asset_id]} (no-repeat rule)")
            used_assets[asset_id] = sid
            entry = pool.get("assets", {}).get(asset_id)
            if entry is None:
                v.add(f"{sid}: asset {asset_id} not in pool manifest")
            else:
                if entry.get("verdict") != "PASS":
                    v.add(f"{sid}: asset {asset_id} verdict is {entry.get('verdict')}, not PASS")
                if args.assets_dir:
                    f = Path(args.assets_dir) / entry.get("file", "")
                    if not f.exists():
                        v.add(f"{sid}: asset file missing on disk: {f}")
        L = lim_t[tpl]
        if tpl == "PhotoFull":
            cap = props.get("caption")
            if cap:
                if len(cap["text"]) > L["caption_max_chars"]:
                    v.add(f"{sid}: caption over {L['caption_max_chars']} chars")
                check_window(v, sid, "caption", cap, dur, lim_g)
        elif tpl == "PhotoCard":
            card = props.get("card") or {}
            if len(card.get("title", "")) > L["title_max_chars"]:
                v.add(f"{sid}: card title over {L['title_max_chars']} chars")
            if len(card.get("subline", "")) > L["subline_max_chars"]:
                v.add(f"{sid}: card subline over {L['subline_max_chars']} chars")
            check_window(v, sid, "card", {"text": card.get("title", ""), "reveal": card.get("reveal"), "out": card.get("out")}, dur, lim_g)
        elif tpl == "DocPage":
            cap = props.get("caption")
            if cap:
                if len(cap["text"]) > L["caption_max_chars"]:
                    v.add(f"{sid}: doc caption over {L['caption_max_chars']} chars")
                check_window(v, sid, "caption", cap, dur, lim_g)
            band = props.get("band")
            if band:
                if not (0 <= band["x0"] < band["x1"] <= 1 and 0 <= band["y0"] < band["y1"] <= 1):
                    v.add(f"{sid}: band geometry outside image or degenerate")
        elif tpl == "MapShot":
            label = props.get("label")
            if label:
                if len(label.get("text", "")) > L["label_max_chars"]:
                    v.add(f"{sid}: map label over {L['label_max_chars']} chars")
                check_window(v, sid, "label", label, dur, lim_g)
        elif tpl == "NumberCard":
            val = props.get("value") or {}
            if len(val.get("text", "")) > L["value_max_chars"]:
                v.add(f"{sid}: value over {L['value_max_chars']} chars")
            check_window(v, sid, "value", val, dur, lim_g)
            lab = props.get("label")
            if lab:
                if len(lab["text"]) > L["label_max_chars"]:
                    v.add(f"{sid}: value label over {L['label_max_chars']} chars")
                check_window(v, sid, "value-label", lab, dur, lim_g)
        elif tpl == "QuoteCard":
            q = props.get("quote") or {}
            if len(q.get("text", "")) > L["quote_max_chars"]:
                v.add(f"{sid}: quote over {L['quote_max_chars']} chars")
            check_window(v, sid, "quote", q, dur, lim_g)
            a = props.get("attribution")
            if a and len(a.get("text", "")) > L["attribution_max_chars"]:
                v.add(f"{sid}: attribution over {L['attribution_max_chars']} chars")
        elif tpl == "KineticStatement":
            st = props.get("statement") or {}
            if words(st.get("text", "")) > L["statement_max_words"]:
                v.add(f"{sid}: statement over {L['statement_max_words']} words")
            if len(st.get("text", "")) > L["statement_max_chars"]:
                v.add(f"{sid}: statement over {L['statement_max_chars']} chars")
            check_window(v, sid, "statement", st, dur, lim_g)
            groups = st.get("groups")
            if groups:
                joined = " ".join(g["text"] for g in groups)
                if joined != st["text"]:
                    v.add(f"{sid}: kinetic groups do not concatenate to the statement text")
                ats = [g["at"] for g in groups]
                if ats != sorted(ats):
                    v.add(f"{sid}: kinetic group times not increasing")
        elif tpl == "EndCard":
            endcards += 1
            if idx != len(shots) - 1:
                v.add(f"{sid}: EndCard is not the last shot")
            card = props.get("card") or {}
            if len(card.get("title", "")) > L["title_max_chars"]:
                v.add(f"{sid}: endcard title over {L['title_max_chars']} chars")
            if len(card.get("subline", "")) > L["subline_max_chars"]:
                v.add(f"{sid}: endcard subline over {L['subline_max_chars']} chars")
            check_window(v, sid, "endcard", {"text": card.get("title", ""), "reveal": card.get("reveal"), "out": card.get("out")}, dur, lim_g)

        # ---- complexity budgets + static-first contract ----
        cx = limits.get("complexity") or {}
        if cx:
            has_credit = 1 if s.get("credit") else 0
            texts = 0
            plates = 0
            extras = 0
            windows = []

            def _w(prop, reveal_end=None):
                if prop and prop.get("reveal") and prop.get("out") is not None:
                    windows.append((reveal_end if reveal_end is not None else prop["reveal"][1], prop["out"]))

            if tpl == "PhotoFull":
                if props.get("caption"):
                    texts += 1; plates += 1; _w(props["caption"])
            elif tpl == "PhotoCard":
                card = props.get("card") or {}
                texts += 1 + (1 if card.get("subline") else 0); plates += 1
                _w({"reveal": card.get("reveal"), "out": card.get("out")})
            elif tpl == "DocPage":
                if props.get("caption"):
                    texts += 1; plates += 1; _w(props["caption"])
                if props.get("band"):
                    extras += 1
            elif tpl == "MapShot":
                if props.get("label"):
                    texts += 1; plates += 1; _w(props["label"])
                if props.get("path"):
                    extras += 1
            elif tpl == "NumberCard":
                texts += 1; _w(props.get("value"))
                if props.get("label"):
                    texts += 1; _w(props["label"])
            elif tpl == "QuoteCard":
                texts += 1 + (1 if props.get("attribution") else 0)
                if asset_id:
                    plates += 1
                _w(props.get("quote"))
            elif tpl == "KineticStatement":
                st = props.get("statement") or {}
                texts += 1
                if asset_id:
                    plates += 1
                if st.get("groups"):
                    _w(st, reveal_end=max(g["at"] for g in st["groups"]) + 0.3)
                else:
                    _w(st)
            elif tpl == "EndCard":
                card = props.get("card") or {}
                texts += 2 + (1 if card.get("subline") else 0)
                _w({"reveal": card.get("reveal"), "out": card.get("out")})
            total = 1 + plates + texts + extras + has_credit
            text_total = texts + has_credit
            focal = texts - (1 if tpl == "EndCard" else 0)  # the fixed NEXT kicker is not focal content
            if total > cx["max_elements_per_shot"]:
                v.add(f"{sid}: complexity — {total} elements over budget {cx['max_elements_per_shot']} (split, don't cram)")
            if text_total > cx["max_text_elements_per_shot"]:
                v.add(f"{sid}: complexity — {text_total} text elements over budget {cx['max_text_elements_per_shot']}")
            if focal > cx["max_focal_text_per_shot"]:
                v.add(f"{sid}: complexity — {focal} focal text elements over budget {cx['max_focal_text_per_shot']}")
            if windows:
                complete_at = max(w[0] for w in windows)
                gone_at = min(w[1] for w in windows)
                if complete_at > gone_at - cx["static_first_min_complete_s"]:
                    v.add(f"{sid}: static-first — no instant where all text is fully revealed together "
                          f"(complete at {complete_at:.2f}s, first exit {gone_at:.2f}s)")
    if endcards > 1:
        v.add("more than one EndCard")

    if v:
        print(f"VALIDATOR FAIL ({len(v.items)} violations):")
        for item in v.items:
            print(f"  - {item}")
        return 1
    print(f"VALIDATOR PASS: {len(shots)} shots, {len(cues)} cues covered exactly once, "
          f"{len(used_assets)} unique assets, all text within limits, all holds satisfy D6")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
