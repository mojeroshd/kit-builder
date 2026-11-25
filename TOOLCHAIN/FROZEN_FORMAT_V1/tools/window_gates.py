#!/usr/bin/env python3
"""FROZEN FORMAT — the limits.json WINDOW GATES, computed from
shotlist + manifest DATA (no pixels). Post-E8 fix build
(R5-#15/#16 + the shora addendum's corrected plate-lead logic).

The window gates exist in src/limits.json (gates.plate_max_lead_s,
gates.count_min_window_s, gates.first_reveal_max_offset_s,
gates.docpage_band_min_draw_s, and the D6 reading-time rule built
from global.hold_words_per_second / global.min_hold_s) but, before
this build, the only place any of them ran was check_render.py on
rendered pixels — and its plate-lead section paired each plate
with the MINIMUM onset of its backed elements, so E8_09's plate
passed (0.13 s lead vs its label) while leading its NUMBER by
3.77 s. This module is the shared data-level contract:
still_preflight.py embeds its output in the preflight record as
a layer, and the build's acceptance test runs this CLI directly
against a sealed manifest.

Gates (all times shot-relative seconds):

  plate_lead — PER ELEMENT, never by minimum onset. For every
    plate element (kind "plate", the chart scaffold's data panel
    excluded by id, as in check_render) and EVERY element it
    backs, lead = backed_onset - plate_full_opacity_time must be
    <= gates.plate_max_lead_s. A plate's backed elements are the
    union of the text elements geometrically contained in it and
    the text elements paired with it by id (X:value-plate backs
    X:value and X:value-*; X:statement-plate-0 backs
    X:statement-0). A plate backing nothing is an orphan-plate
    violation (check_render's early-detection rule, at data
    level). A statement element's onset is its first wordTime,
    not its frame start (layout derives the frame from it, but
    the wordTime is the record of when the words land).

    FULL-OPACITY CONVENTION (the E8_58 boundary case settles
    it): templates.tsx renders every plate through elOpacity
    with the default fadeIn of 5 frames, so a plate reaches full
    opacity at frames.from + 5, at the manifest env's fps.
    plate_full_opacity_time = (frames.from + 5) / fps.
    Evidence on E8's sealed manifest: E8_58's value lands at
    frame 15 against a plate from frame 5 — a RAW lead of
    0.33 s, over the 0.30 s limit, which would false-fail a
    plate the owner shipped; measured from full opacity the
    lead is 0.17 s and it passes. E8_09's value lands at frame
    118 against a plate from frame 5 — raw lead 3.77 s, lead
    from full opacity 3.60 s — a failure under either reading;
    both figures are reported per pair (lead_s is the gated
    figure, raw_lead_s the onset-minus-plate-start figure the
    addendum quotes).

  text_hold — the D6 reading-time rule for the text elements
    layout applies it to: an element whose shotlist prop carries
    a {reveal, out} window (layout's textWindow class) must hold
    out - reveal_end >= max(global.min_hold_s, words /
    global.hold_words_per_second). Words/groups-mode statement
    elements are NOT in that class by design (layout exempts
    them: the reading happens with the voice); their completed
    statement is instead checked against the tail rule layout
    enforces — it must rest fully visible for at least
    complexity.static_first_min_complete_s after the last word
    (+0.25 s reveal settle, layout's own formula). Anchored
    NumberCard values are judged by count_window, not here.
    Elements with no recorded window are listed as skipped,
    never silently passed. The gate reports the minimum margin
    over the D6-class elements. WINDOW BINDING (v2.6, red-team
    A3): an element binds to its window by prop identity (the
    role/id names layout derives from the prop), never by text
    string alone; duplicate text on two props binds each element
    to its own prop's window, and when identity cannot be
    established the element is judged against the STRICTEST
    (shortest-hold) matching window — the v2.5 first-text-match
    binding credited a short-hold element with another prop's
    long window and passed a real D6 violation.

  band_draw — every DocPage highlight band (manifest element
    kind "band", its recorded draw {from, to}; a shotlist
    bandWindow is used when a shot carries one but the manifest
    records no band element for it): the draw window must be
    >= gates.docpage_band_min_draw_s and the draw end must not
    pass the band's out time.

  count_window — every count (shotlist props.value with
    anchors, or with count=true and a reveal window; manifest
    anchors are the fallback): the animation window (last
    anchor - first anchor, or reveal_end - reveal_start) must
    be >= gates.count_min_window_s, and the final value's hold
    — from the count's end to the earlier of the value's out
    and the shot end — must be >= its reading time, computed
    exactly as layout computes it: max(global.min_hold_s,
    value words, label words) / hold rate.

  first_reveal — a shot with no real-image element (kind
    photo / doc / map) must show its first text within
    gates.first_reveal_max_offset_s of its start.

Usage:
  python3 tools/window_gates.py --shotlist S --manifest M \
      [--limits L] [--out O]
Writes {"window_gates": {...}} (to --out, else stdout) and
exits 1 when any gate fails.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LIMITS = HERE.parent / "src" / "limits.json"

PLATE_FADE_FRAMES = 5  # templates.tsx elOpacity default fadeIn
EPS = 1e-6
REAL_IMAGE_KINDS = {"photo", "doc", "map"}
# Shotlist prop keys whose string value is a textWindow-class
# text carried by a {reveal, out} prop dict (layout builds the
# window from the container for card/endcard props).
TEXT_KEYS = ("text", "title", "subline", "quote", "attribution",
             "caption", "label")


def word_count(text):
    # The documented definition (docs/FROZEN_FORMAT_V1.md, D6):
    # a "word" is a token containing a letter or digit — a
    # standalone dash is punctuation, not a word. Identical to
    # validate_shotlist.words() and layout.mjs wordCount. Before
    # v2.6 (red-team G5) this counted whitespace tokens, so a
    # label like "WALL STREET — THE BROKERS' GROUND" needed
    # 2.40 s for its documented 2.00 s — a false FAIL that
    # manufactured violations (E9_50's recorded text_hold
    # violation was this bug's artifact).
    return sum(1 for t in (text or "").split()
               if any(c.isalnum() for c in t))


def _walk_props(o, path=()):
    if isinstance(o, dict):
        yield path, o
        for k, v in o.items():
            yield from _walk_props(v, path + (k,))
    elif isinstance(o, list):
        for v in o:
            yield from _walk_props(v, path)


def _window_claims(path, key):
    """The manifest element names (roles / id suffixes) a shotlist
    prop window may own, derived from where layout builds the
    element from the prop (src/layout.mjs textWindow call sites):
    a text-holder prop (props.caption {text,...}) yields the
    holder's own role, with the chart forms for title/caption and
    the NumberCard form for label; a container prop (props.card
    {title, subline, reveal, out}) yields <container>-<key>, plus
    the bare container for the title (the card/endcard window)."""
    holder = path[-1] if path else ""
    if key == "text":
        claims = {holder}
        if holder == "title":
            claims.add("chart-title")
        elif holder == "caption":
            claims.add("chart-caption")
        elif holder == "label":
            claims.add("value-label")
        return claims
    claims = {f"{holder}-{key}"}
    if key == "title":
        claims.add(holder)
    return claims


def _prop_windows(shot):
    """[{texts, entries, reveal, out}] from shotlist props.

    entries: [(key, text, claims)] — one per text the window
    carries, with the element names that text's prop may own
    (v2.6 red-team A3: gate_text_hold binds manifest elements to
    windows by this identity, never by text string alone)."""
    out = []
    for path, d in _walk_props(shot.get("props") or {}):
        rev = d.get("reveal")
        if (isinstance(rev, list) and len(rev) == 2
                and isinstance(d.get("out"), (int, float))):
            entries = [(k, d[k], _window_claims(path, k))
                       for k in TEXT_KEYS
                       if isinstance(d.get(k), str) and d[k].strip()]
            if entries:
                out.append({"texts": [t for _k, t, _c in entries],
                            "entries": entries, "reveal": rev,
                            "out": float(d["out"])})
    return out


def _bind_window(windows, element):
    """The shotlist window a manifest text element is judged
    against (v2.6 red-team A3).

    Candidates are the windows carrying the element's text. One
    candidate binds directly. With several (duplicate text in one
    shot — a repeated year, figure or short label on two props),
    the element binds by IDENTITY: the window whose prop claims
    the element's role / id suffix. When identity cannot be
    established, the element is judged against the STRICTEST
    (shortest-hold) candidate — the v2.5 form took the FIRST
    text match, so a short-hold element was silently credited
    with a longer window's hold and its D6 violation never
    evaluated."""
    text = element.get("text")
    cands = [w for w in windows if text in w["texts"]]
    if not cands:
        return None
    if len(cands) == 1:
        return cands[0]
    names = {element.get("role"),
             (element.get("id") or "").split(":", 1)[-1]}
    names.discard(None)
    claimed = [w for w in cands
               if any(text == t and claims & names
                      for _k, t, claims in w["entries"])]
    if len(claimed) == 1:
        return claimed[0]
    return min(cands, key=lambda w: w["out"] - w["reveal"][1])


def _shot_duration(shotlist_shot, manifest_shot, fps):
    if shotlist_shot and shotlist_shot.get("duration_s"):
        return float(shotlist_shot["duration_s"])
    if shotlist_shot and "end" in shotlist_shot and "start" in shotlist_shot:
        return float(shotlist_shot["end"]) - float(shotlist_shot["start"])
    frames = [e["frames"]["to"] for e in manifest_shot["elements"]]
    return (max(frames) + 1) / fps if frames else 0.0


def gate_plate_lead(mshots, limits_gates, fps):
    max_lead = float(limits_gates.get("plate_max_lead_s", 0.3))
    violations = []
    worst = None
    checked = 0
    for shot in mshots:
        els = shot["elements"]
        texts = [e for e in els if e["kind"] == "text"]
        for plate in (e for e in els if e["kind"] == "plate"):
            if plate["id"].endswith(":chart-plate"):
                continue
            pb = plate["bbox"]
            kids = {}
            for t in texts:
                tb = t["bbox"]
                if (tb["x"] >= pb["x"] - 1 and tb["y"] >= pb["y"] - 1
                        and tb["x"] + tb["w"] <= pb["x"] + pb["w"] + 1
                        and tb["y"] + tb["h"] <= pb["y"] + pb["h"] + 1):
                    kids[t["id"]] = t
            base = plate["id"].replace("-plate", "", 1) \
                if "-plate" in plate["id"] else plate["id"]
            for t in texts:
                if t["id"] == base or t["id"].startswith(base + "-"):
                    kids[t["id"]] = t
            if not kids:
                violations.append({
                    "shot_id": shot["shot_id"], "plate": plate["id"],
                    "backed": None, "kind": "orphan_plate",
                    "lead_s": None, "raw_lead_s": None,
                    "limit_s": max_lead,
                    "detail": "plate carries no identifiable content — "
                              "no text element is contained in it or "
                              "paired with it by id"})
                continue
            full_op = (plate["frames"]["from"] + PLATE_FADE_FRAMES) / fps
            for t in kids.values():
                if t.get("wordTimes"):
                    onset = float(t["wordTimes"][0]["at"])
                else:
                    onset = t["frames"]["from"] / fps
                lead = onset - full_op
                raw = onset - plate["frames"]["from"] / fps
                checked += 1
                entry = {"shot_id": shot["shot_id"],
                         "plate": plate["id"], "backed": t["id"],
                         "lead_s": round(lead, 3),
                         "raw_lead_s": round(raw, 3),
                         "limit_s": max_lead}
                if worst is None or lead > worst["lead_s"]:
                    worst = entry
                if lead > max_lead + EPS:
                    violations.append({**entry, "kind": "plate_lead",
                                       "detail": f"plate reaches full "
                                       f"opacity {lead:.2f}s before "
                                       f"{t['id']} lands (raw lead "
                                       f"{raw:.2f}s)"})
    return {"status": "fail" if violations else "pass",
            "limit_s": max_lead, "checked_pairs": checked,
            "worst": worst, "violations": violations}


def gate_text_hold(mshots, sshots, limits, fps):
    g = limits.get("global") or {}
    wps = float(g.get("hold_words_per_second", 2.5))
    min_hold = float(g.get("min_hold_s", 1.2))
    static_min = float((limits.get("complexity") or {}).get(
        "static_first_min_complete_s", 0.3))
    violations = []
    skipped = []
    checked = 0
    min_margin = None

    def note_margin(margin):
        nonlocal min_margin
        if min_margin is None or margin < min_margin:
            min_margin = margin

    for shot in mshots:
        sid = shot["shot_id"]
        sshot = sshots.get(sid) or {}
        windows = _prop_windows(sshot)
        dur = _shot_duration(sshot, shot, fps)
        stmt_els = []
        for e in shot["elements"]:
            if e["kind"] != "text":
                continue
            if e.get("role") == "statement" or e.get("wordTimes"):
                stmt_els.append(e)
                continue
            if e.get("anchors"):
                skipped.append({"id": e["id"], "reason":
                                "anchored count — judged by count_window"})
                continue
            win = _bind_window(windows, e)
            if win is None:
                skipped.append({"id": e["id"], "reason":
                                "no {reveal, out} window recorded in the "
                                "shotlist props for this text"})
                continue
            checked += 1
            need = max(min_hold, word_count(e.get("text")) / wps)
            hold = win["out"] - win["reveal"][1]
            note_margin(hold - need)
            if hold < need - EPS:
                violations.append({
                    "shot_id": sid, "element": e["id"], "kind": "text_hold",
                    "hold_s": round(hold, 3), "required_s": round(need, 3),
                    "detail": f"text holds {hold:.2f}s after full reveal, "
                              f"needs {need:.2f}s of reading time"})
        if stmt_els:
            # Tail rule (layout, words/groups mode): the completed
            # statement rests fully visible >= static_min after the
            # last word's reveal settles (+0.25 s).
            last_at = max(float(wt["at"]) for e in stmt_els
                          for wt in (e.get("wordTimes") or [])) \
                if any(e.get("wordTimes") for e in stmt_els) else None
            if last_at is not None:
                checked += 1
                out_s = min(e["frames"]["to"] for e in stmt_els) / fps
                rest = out_s - (last_at + 0.25)
                note_margin(rest - static_min)
                if rest < static_min - EPS:
                    violations.append({
                        "shot_id": sid, "element": sid + ":statement",
                        "kind": "statement_tail",
                        "hold_s": round(rest, 3),
                        "required_s": static_min,
                        "detail": f"completed statement rests {rest:.2f}s, "
                                  f"needs {static_min:.2f}s (static-first "
                                  f"tail rule)"})
            else:
                skipped.append({"id": sid + ":statement", "reason":
                                "statement element without wordTimes — no "
                                "reveal record to measure"})
    return {"status": "fail" if violations else "pass",
            "checked": checked,
            "min_margin_s": (round(min_margin, 3)
                             if min_margin is not None else None),
            "skipped": skipped, "violations": violations}


def gate_band_draw(mshots, sshots, limits_gates, fps):
    min_draw = float(limits_gates.get("docpage_band_min_draw_s", 0.6))
    violations = []
    checked = 0
    min_seen = None
    for shot in mshots:
        sid = shot["shot_id"]
        bands = [e for e in shot["elements"] if e["kind"] == "band"]
        seen = False
        for b in bands:
            draw = b.get("draw")
            if not draw:
                violations.append({
                    "shot_id": sid, "element": b["id"], "kind": "band_draw",
                    "detail": "band element records no draw window"})
                continue
            seen = True
            checked += 1
            span = float(draw["to"]) - float(draw["from"])
            min_seen = span if min_seen is None else min(min_seen, span)
            out_s = b["frames"]["to"] / fps
            if span < min_draw - EPS:
                violations.append({
                    "shot_id": sid, "element": b["id"], "kind": "band_draw",
                    "draw_s": round(span, 3), "required_s": min_draw,
                    "detail": f"band draws on in {span:.2f}s, below the "
                              f"{min_draw:.2f}s minimum"})
            if float(draw["to"]) > out_s + EPS:
                violations.append({
                    "shot_id": sid, "element": b["id"],
                    "kind": "band_draw_end",
                    "draw_end_s": round(float(draw["to"]), 3),
                    "out_s": round(out_s, 3),
                    "detail": f"band draw ends at {draw['to']:.2f}s, after "
                              f"the band leaves at {out_s:.2f}s"})
        if not seen:
            bw = ((sshots.get(sid) or {}).get("props") or {}).get(
                "bandWindow")
            if isinstance(bw, dict) and isinstance(bw.get("reveal"), list):
                checked += 1
                span = float(bw["reveal"][1]) - float(bw["reveal"][0])
                min_seen = span if min_seen is None else min(min_seen, span)
                if span < min_draw - EPS:
                    violations.append({
                        "shot_id": sid, "element": sid + ":band",
                        "kind": "band_draw", "draw_s": round(span, 3),
                        "required_s": min_draw,
                        "detail": f"bandWindow draw {span:.2f}s below the "
                                  f"{min_draw:.2f}s minimum (shotlist "
                                  f"record; no manifest band element)"})
                if float(bw["reveal"][1]) > float(bw["out"]) + EPS:
                    violations.append({
                        "shot_id": sid, "element": sid + ":band",
                        "kind": "band_draw_end",
                        "draw_end_s": round(float(bw["reveal"][1]), 3),
                        "out_s": round(float(bw["out"]), 3),
                        "detail": "bandWindow draw ends after the band "
                                  "leaves (shotlist record)"})
    return {"status": "fail" if violations else "pass",
            "checked": checked,
            "min_draw_s": (round(min_seen, 3)
                           if min_seen is not None else None),
            "violations": violations}


def gate_count_window(mshots, sshots, limits, fps):
    gates = limits.get("gates") or {}
    g = limits.get("global") or {}
    min_win = float(gates.get("count_min_window_s", 1.2))
    wps = float(g.get("hold_words_per_second", 2.5))
    min_hold = float(g.get("min_hold_s", 1.2))
    violations = []
    checked = 0
    for shot in mshots:
        sid = shot["shot_id"]
        sshot = sshots.get(sid) or {}
        dur = _shot_duration(sshot, shot, fps)
        value = ((sshot.get("props") or {}).get("value") or {})
        anchors = value.get("anchors")
        window = end = None
        vtext = value.get("text")
        vout = value.get("out")
        if anchors:
            window = float(anchors[-1]["at"]) - float(anchors[0]["at"])
            end = float(anchors[-1]["at"])
        elif value.get("count") and isinstance(value.get("reveal"), list):
            window = float(value["reveal"][1]) - float(value["reveal"][0])
            end = float(value["reveal"][1])
        else:
            mel = next((e for e in shot["elements"]
                        if e.get("role") == "value" and e.get("anchors")),
                       None)
            if mel is not None:
                anchors = mel["anchors"]
                window = float(anchors[-1]["at"]) - float(anchors[0]["at"])
                end = float(anchors[-1]["at"])
                vtext = mel.get("text")
                vout = mel["frames"]["to"] / fps
        if window is None:
            continue
        checked += 1
        if window < min_win - EPS:
            violations.append({
                "shot_id": sid, "element": sid + ":value",
                "kind": "count_window", "window_s": round(window, 3),
                "required_s": min_win,
                "detail": f"count animates over {window:.2f}s, below the "
                          f"{min_win:.2f}s minimum (counter flicker rule)"})
        label_text = ((sshot.get("props") or {}).get("label") or {}).get(
            "text") or ""
        need = max(min_hold, word_count(vtext) / wps,
                   word_count(label_text) / wps if label_text else 0)
        out_s = min(float(vout) if vout is not None else dur, dur)
        hold = out_s - end
        if hold < need - EPS:
            violations.append({
                "shot_id": sid, "element": sid + ":value",
                "kind": "count_hold", "hold_s": round(hold, 3),
                "required_s": round(need, 3),
                "detail": f"final value holds {hold:.2f}s, needs "
                          f"{need:.2f}s of reading time"})
    return {"status": "fail" if violations else "pass",
            "checked": checked, "violations": violations}


def gate_first_reveal(mshots, limits_gates, fps):
    max_off = float(limits_gates.get("first_reveal_max_offset_s", 0.5))
    violations = []
    checked = 0
    worst = None
    for shot in mshots:
        kinds = {e["kind"] for e in shot["elements"]}
        if kinds & REAL_IMAGE_KINDS:
            continue
        texts = [e for e in shot["elements"]
                 if e["kind"] in ("text", "credit")]
        if not texts:
            continue
        checked += 1
        onset = min(
            float(e["wordTimes"][0]["at"]) if e.get("wordTimes")
            else e["frames"]["from"] / fps for e in texts)
        if worst is None or onset > worst:
            worst = onset
        if onset > max_off + EPS:
            violations.append({
                "shot_id": shot["shot_id"], "kind": "first_reveal",
                "first_text_s": round(onset, 3), "limit_s": max_off,
                "detail": f"shot has no real-image element and its first "
                          f"text lands at {onset:.2f}s, past the "
                          f"{max_off:.2f}s offset"})
    return {"status": "fail" if violations else "pass",
            "limit_s": max_off, "checked_shots": checked,
            "worst_offset_s": (round(worst, 3) if worst is not None
                               else None),
            "violations": violations}


def compute(shotlist, manifest, limits):
    """The window-gates record: {"window_gates": {name: {...}}}."""
    fps = float((manifest.get("env") or {}).get("fps") or 30)
    gates = limits.get("gates") or {}
    sshots = {s["shot_id"]: s for s in shotlist.get("shots", [])}
    mshots = manifest.get("shots", [])
    result = {
        "plate_lead": gate_plate_lead(mshots, gates, fps),
        "text_hold": gate_text_hold(mshots, sshots, limits, fps),
        "band_draw": gate_band_draw(mshots, sshots, gates, fps),
        "count_window": gate_count_window(mshots, sshots, limits, fps),
        "first_reveal": gate_first_reveal(mshots, gates, fps),
    }
    return {"window_gates": result}


def all_pass(record):
    return all(g.get("status") == "pass"
               for g in record["window_gates"].values())


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--limits", default=str(DEFAULT_LIMITS))
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    shotlist = json.loads(Path(args.shotlist).read_text(encoding="utf-8"))
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    limits = json.loads(Path(args.limits).read_text(encoding="utf-8"))
    record = compute(shotlist, manifest, limits)
    text = json.dumps(record, indent=1) + "\n"
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    for name, g in record["window_gates"].items():
        print(f"window gate {name}: {g['status'].upper()}"
              + (f" ({len(g['violations'])} violation(s))"
                 if g["violations"] else ""), file=sys.stderr)
        for v in g["violations"]:
            print(f"  - {v.get('shot_id')}: {v.get('detail')}",
                  file=sys.stderr)
    return 0 if all_pass(record) else 1


if __name__ == "__main__":
    raise SystemExit(main())
