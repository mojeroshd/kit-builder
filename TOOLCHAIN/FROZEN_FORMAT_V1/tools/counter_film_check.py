#!/usr/bin/env python3
"""Counter/reveal animation proven on rendered film frames
(owner 2026-12-15: prior fixes checked code/shotlist, not
the film, and a held 0 jumping to final shipped repeatedly;
correction round 2 extends the proof to reveal counters).

Judged on the FILM (OCR of extracted frames inside the
manifest value bbox when present, else the centre crop):

  * Anchored count leg (real-to-real): sampled at five
    points across the leg plus both anchor landings. Every
    sample must OCR a value tracking the renderer's
    smoothstep count within 12% of the range, move
    monotonically (2% noise forgiven), show an intermediate
    value, and never jump more than STEP_CEILING_FRAC of
    the range between samples — held-then-jump, two-step
    jumps and wrong-endpoint counts fail (all three passed
    the old intermediate+60%-step test, 2026-12-15 plants).
  * Reveal counter (value.reveal, no anchors): 0.15 s
    before the reveal onset the final value must NOT be on
    screen and no zero-ish value may sit in its place
    (sampled even for onsets under 0.4 s, at the shot's
    first frame — the old code skipped the before frame
    there and an early/zero plant passed); by onset+0.4 s
    the final value MUST be on screen (opacity lands in
    5 frames; the old +0.75 s let a 0.6 s-late reveal
    pass) and must still be there at a persistence sample
    (a final shown only around the after instant fails).
  * Compare item: same discipline at the item's `at`,
    after sample past its 0.8 s count-up.
  * Absence is never a pass: a value element with no
    reveal and no two distinct anchors, a missing manifest
    value/compare bbox (the old centre-crop OCR fallback
    accepted a 0-then-final plant), an empty shotlist, or
    zero film checks all FAIL.

Exit 1 on any failure, including OCR finding nothing where
a number must be. Usage:
  counter_film_check.py FILM SHOTLIST [MANIFEST]
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

STEP_CEILING_FRAC = 0.45
BEFORE_OFFSET_S = 0.15
AFTER_OFFSET_S = 0.4
COMPARE_AFTER_OFFSET_S = 0.95
TRACK_TOL_FRAC = 0.12


def _parse_ocr_numbers(text):
    """Numbers as whole tokens: a thousands group is ONE
    number ('32,500,000' -> 32500000, never a bare 0 from its
    last group — the E21_51 background-document false zero,
    round 3). Letter-o is not a digit here: the bbox OCR
    whitelist below makes tesseract read the glyph as 9/8/0
    itself ('$95B', '800M'); mapping o->0 turned '$o5B' into
    a held 5 and 'SSooM' into 0 (E21_17/52)."""
    nums = []
    for tok in re.findall(
            r"[0-9]+(?:,[0-9]{3})*(?:\.[0-9]+)?", text):
        try:
            nums.append(float(tok.replace(",", "")))
        except ValueError:
            pass
    return nums


def ocr_numbers(film, t, tmp, bbox=None):
    """OCR one frame. With a manifest bbox the crop is the
    number plate region ONLY and tesseract reads it as the
    single display line it is (psm 7 + digit whitelist):
    background document/photo texture inside the plate area
    is multi-line small print, which psm 7 does not read as
    a held number, while the plate's own large display line
    reads exactly (measured on the E21 round-2 film:
    $2.90/$11.65/$95B/800M correct, before-reveal frames
    empty; psm 11 sparse text read the background and
    garbled the display). Without a bbox (legacy manifest)
    the centre crop keeps psm 11 — absence of the plate
    record is not silently upgraded."""
    png = Path(tmp) / "f.png"
    if bbox:
        crop = (f"crop={int(bbox['w'])}:{int(bbox['h'])}:"
                f"{int(bbox['x'])}:{int(bbox['y'])},scale=960:-1")
        # Two single-line modes, unioned: psm 7 reads
        # $95B where psm 8 reads $05B; psm 8 reads $800M
        # where psm 7 drops a zero at some crop offsets
        # (both measured on the round-2 film). Before-reveal
        # background reads empty under both.
        ocr = [["tesseract", str(png), "stdout", "--psm", m,
                "-c", "tessedit_char_whitelist="
                      "0123456789.,$MB%-"]
               for m in ("7", "8")]
    else:
        crop = "crop=iw*0.6:ih*0.5:iw*0.2:ih*0.25,scale=1152:-1"
        ocr = [["tesseract", str(png), "stdout",
                "--psm", "11"]]
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss",
                    f"{max(0.0, t):.3f}", "-i", str(film),
                    "-frames:v", "1", "-vf", crop, str(png)],
                   check=True, capture_output=True)
    nums = []
    for cmd in ocr:
        try:
            r = subprocess.run(cmd, capture_output=True,
                               text=True)
        except OSError as exc:
            raise RuntimeError(
                f"tesseract unavailable: {exc}") from exc
        nums += _parse_ocr_numbers(r.stdout)
    return nums


def _display_core(text, value=None):
    """The number as displayed ('$11.65' -> 11.65, '6M' -> 6,
    '$2-3B' -> 3): OCR reads display cores, not base values."""
    if isinstance(text, str):
        m = re.search(r"([\d,]+(?:\.\d+)?)\s*$",
                      text.strip().rstrip("%MkKBxX"))
        if m:
            return float(m.group(1).replace(",", ""))
        m = re.search(r"([\d,]+(?:\.\d+)?)", text)
        if m:
            return float(m.group(1).replace(",", ""))
    if isinstance(value, (int, float)):
        return float(value)
    return None


def _near(nums, target, tol):
    return any(abs(n - target) <= tol for n in nums)


def _judge_reveal(film, tmp, sid, what, shot_start, onset_rel,
                  final_core, bbox, fails, checked,
                  after_offset=AFTER_OFFSET_S, hold_until=None):
    """Before/after/persistence OCR discipline for one reveal."""
    if final_core is None:
        fails.append(f"{sid}: {what} has no readable final "
                     f"value — cannot prove on film")
        return checked
    if not bbox:
        fails.append(f"{sid}: {what} has no manifest value "
                     f"bbox — number unproven on film "
                     f"(absence is never a pass)")
        return checked + 1
    tol = max(0.051, abs(final_core) * 0.01)
    onset = shot_start + onset_rel
    checked += 1
    before_t = onset - BEFORE_OFFSET_S
    if before_t < shot_start:
        before_t = shot_start
    if onset_rel >= 0.1:
        before = ocr_numbers(film, before_t, tmp, bbox)
        if _near(before, final_core, tol) \
                and abs(final_core) > tol:
            fails.append(
                f"{sid}: {what} final value {final_core:g} "
                f"already on film before its reveal onset "
                f"{onset_rel:.2f}s (OCR {before} at "
                f"{before_t - shot_start:.2f}s) — early reveal")
        elif any(abs(n) <= 0.51 for n in before) \
                and abs(final_core) > 0.51:
            fails.append(
                f"{sid}: {what} shows a zero-ish value "
                f"before its reveal onset {onset_rel:.2f}s "
                f"(OCR {before}) — fabricated zero held, "
                f"then jump")
    checked += 1
    after = ocr_numbers(film, onset + after_offset, tmp,
                        bbox)
    if not _near(after, final_core, tol):
        fails.append(
            f"{sid}: {what} final value {final_core:g} not "
            f"on film by onset+{after_offset}s "
            f"(OCR {after}) — reveal never lands / late")
        return checked
    if hold_until is not None:
        persist_t = min(hold_until - 0.2, onset + 2.0)
        if persist_t > onset + after_offset + 0.3:
            checked += 1
            persist = ocr_numbers(film, persist_t, tmp, bbox)
            if not _near(persist, final_core, tol):
                fails.append(
                    f"{sid}: {what} final value "
                    f"{final_core:g} gone by "
                    f"{persist_t - shot_start:.2f}s "
                    f"(OCR {persist}) — shown only around "
                    f"the landing instant, not held")
    return checked


def _judge_leg(film, tmp, sid, shot_start, a0, a1, bbox,
               fails, checked):
    if not bbox:
        fails.append(f"{sid}: counter "
                     f"{a0['value']}->{a1['value']} has no "
                     f"manifest value bbox — count unproven "
                     f"on film (absence is never a pass)")
        return checked + 1
    lo, hi = sorted((a0["value"], a1["value"]))
    span = a1["at"] - a0["at"]
    if span <= 0:
        fails.append(f"{sid}: counter leg "
                     f"{a0['value']}->{a1['value']} has "
                     f"non-positive span {span:.2f}s")
        return checked
    checked += 1
    samples = []
    for f in (0.15, 0.35, 0.55, 0.75, 0.95):
        t = shot_start + a0["at"] + span * f
        nums = ocr_numbers(film, t, tmp, bbox)
        # Renderer counts by smoothstep between anchors
        # (templates.tsx anchored count); a linear count is
        # within the tracking tolerance of it.
        e = f * f * (3 - 2 * f)
        expected = a0["value"] + (a1["value"] - a0["value"]) * e
        cands = [n for n in nums
                 if lo - 0.05 * (hi - lo) <= n
                 <= hi + 0.05 * (hi - lo)]
        pick = min(cands, key=lambda n: abs(n - expected)) \
            if cands else None
        samples.append(pick)
    if any(n is None for n in samples):
        fails.append(
            f"{sid}: counter {a0['value']}->{a1['value']} "
            f"unreadable at a leg sample (samples {samples})"
            f" — absence is never a pass")
        return checked
    rng = hi - lo
    for f, n in zip((0.15, 0.35, 0.55, 0.75, 0.95), samples):
        e = f * f * (3 - 2 * f)
        expected = a0["value"] + (a1["value"] - a0["value"]) * e
        if abs(n - expected) > TRACK_TOL_FRAC * rng:
            fails.append(
                f"{sid}: counter {a0['value']}->"
                f"{a1['value']} off the count at leg "
                f"fraction {f}: film shows {n:g}, count "
                f"expects {expected:.2f} (samples {samples})"
                f" — held/stepped/wrong-endpoint count")
            return checked
    # Anchor landings: start value at the first anchor,
    # final value just past the last.
    for at_rel, want in ((a0["at"], a0["value"]),
                         (a1["at"] + 0.15, a1["value"])):
        nums = ocr_numbers(film, shot_start + at_rel, tmp,
                           bbox)
        if not _near(nums, want,
                     max(0.051, abs(want) * 0.01,
                         0.02 * rng)):
            fails.append(
                f"{sid}: counter anchor value {want:g} not "
                f"on film at {at_rel:.2f}s (OCR {nums})")
            return checked
    seen = [n for n in samples if n is not None]
    between = [n for n in seen
               if lo + 0.02 * (hi - lo) < n
               < hi - 0.02 * (hi - lo)]
    if not between:
        fails.append(
            f"{sid}: counter {a0['value']}->{a1['value']} "
            f"shows no intermediate value on film "
            f"(samples {samples}) — held then jumps")
        return checked
    direction = 1 if a1["value"] > a0["value"] else -1
    noise = 0.02 * (hi - lo)
    for x, y in zip(samples, samples[1:]):
        if x is None or y is None:
            continue
        if direction * (y - x) < -noise:
            fails.append(
                f"{sid}: counter {a0['value']}->"
                f"{a1['value']} is not monotonic on film "
                f"(samples {samples})")
            return checked
        if abs(y - x) > STEP_CEILING_FRAC * (hi - lo):
            fails.append(
                f"{sid}: counter {a0['value']}->"
                f"{a1['value']} jumps {x:g}->{y:g} between "
                f"samples (step ceiling "
                f"{STEP_CEILING_FRAC:.0%} of range; samples "
                f"{samples}) — held-jump, not a smooth count")
            return checked
    print(f"OK {sid} {a0['value']}->{a1['value']} "
          f"samples {samples}")
    return checked


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) < 2:
        print("usage: counter_film_check.py FILM SHOTLIST "
              "[MANIFEST]", file=sys.stderr)
        return 2
    film = argv[0]
    shotlist = json.loads(Path(argv[1]).read_text())
    manifest = json.loads(Path(argv[2]).read_text()) \
        if len(argv) > 2 else {"shots": []}
    bboxes = {}
    compare_bboxes = {}
    for ms in manifest.get("shots", []):
        for e in ms.get("elements", []):
            eid = str(e.get("id", ""))
            if eid.endswith(":value"):
                bboxes[ms["shot_id"]] = e.get("bbox")
            m = re.search(r":compare-value-(\d+)$", eid)
            if m:
                # A compare item is judged inside its OWN
                # value box, never the centre crop (round 3:
                # the centre crop read both bars, labels and
                # delta as a held 0 and missed $2.90/$11.65
                # entirely on E21_06).
                compare_bboxes[(ms["shot_id"],
                                int(m.group(1)))] = \
                    e.get("bbox")
    fails, checked = [], 0
    if not shotlist.get("shots"):
        print("counter_film_check: 0 film checks, 1 failed")
        print("FAIL shotlist carries no shots — number "
              "reveals/counts unproven on film")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        for s in shotlist["shots"]:
            props = s.get("props") or {}
            v = props.get("value") or {}
            bbox = bboxes.get(s["shot_id"])
            anchors = v.get("anchors") or []
            distinct = {a.get("value") for a in anchors
                        if isinstance(a, dict)}
            if v and not v.get("reveal") and len(distinct) < 2:
                checked += 1
                fails.append(
                    f"{s['shot_id']}: value "
                    f"{v.get('text')!r} carries no reveal "
                    f"and no two distinct anchors — number "
                    f"unproven on film (absence is never "
                    f"a pass)")
            if anchors:
                for i in range(1, len(anchors)):
                    a0, a1 = anchors[i - 1], anchors[i]
                    if a0["value"] == a1["value"]:
                        continue
                    checked = _judge_leg(
                        film, tmp, s["shot_id"], s["start"],
                        a0, a1, bbox, fails, checked)
            elif v.get("reveal"):
                hold = s["start"] + float(
                    v.get("out") or s.get("duration_s")
                    or (float(v["reveal"][0]) + 2.0))
                checked = _judge_reveal(
                    film, tmp, s["shot_id"], "value reveal",
                    s["start"], float(v["reveal"][0]),
                    _display_core(v.get("text"),
                                  v.get("value")),
                    bbox, fails, checked, hold_until=hold)
            compare = props.get("compare") or {}
            for i, item in enumerate(
                    compare.get("items") or []):
                checked = _judge_reveal(
                    film, tmp, s["shot_id"],
                    f"compare item {i} "
                    f"({item.get('label')!r})",
                    s["start"], float(item.get("at") or 0),
                    _display_core(item.get("text"),
                                  item.get("value")),
                    compare_bboxes.get((s["shot_id"], i)),
                    fails, checked,
                    after_offset=COMPARE_AFTER_OFFSET_S,
                    hold_until=s["start"] + float(
                        compare.get("out")
                        or s.get("duration_s") or 0))
    if checked == 0 and not fails:
        fails.append("no counter/reveal/compare checks ran "
                     "— numbers unproven on film (absence "
                     "is never a pass)")
    print(f"counter_film_check: {checked} film checks, "
          f"{len(fails)} failed")
    for f in fails:
        print("FAIL", f)
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
