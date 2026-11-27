#!/usr/bin/env python3
"""flash_check — Guideline-1 flash leg of the
deliverable gate (v2.11 Batch 14 region form;
Batch 16 per-pixel accounting).

WHAT IT JUDGES (deliverable spec, flash group;
owner decision record OQ-11 — Guideline 1 only):

A flash is a pair of opposing luminance (or
saturated-red) transitions where the change is
>= luma_delta (25.5 of 255 linear), the darker
state is < dark_mean_max (204), and the changed
area is >= area_frac (1/4) of the frame. More
than max_flashes_in_window (3) flashes inside
window_s (1 s) fails — counting only flashes
that stand < min_separation_ms (334 ms) from a
neighbour: a flash is EXEMPT only when it stands
>= the separation from BOTH neighbours (an
isolated flash, or a burst at <= 3/s, is within
the guideline; a burst is not laundered by one
wide gap inside it — Batch 13's H6 form).

HISTORY OF THE ACCOUNTING (each form fell to an
executed construction; the ledger tells the
story):

  * Whole-frame means (to Batch 13): counter-
    phase halves cancelled; bright surrounds
    diluted real strobes.
  * Tile-MEAN qualification (Batch 14): a tile
    qualified on its mean's swing, so content
    whose mean never moves — a 0/255 checker-
    board at 60 px cells (every tile holds equal
    black and white in both phases), split
    patches strobing in counter-phase (the union
    area rule never saw either direction reach
    the fraction alone), and ramped strobes
    (no single frame step reaches the delta) —
    passed with zero transitions (re-check E3,
    all reproduced).
  * Batch 16: NO averaging step decides whether
    a pixel counts. Each decoded pixel is tested
    on its own swing (with its own darker state)
    in two legs:
      - the PAIR leg: adjacent-frame swing
        >= delta;
      - the RAMP leg: swing >= delta from the
        pixel's trailing-window baseline (the
        running min/max over the separation
        window) — a transition is a change of
        state, not a single frame's step; a slow
        fade never accumulates delta inside the
        window and never fires, a strobe ramp
        crossing delta inside it always does.
    A tile QUALIFIES for a direction when >= 1/3
    of its pixels swing that way (checkerboard
    cells qualify at 1/2; the fraction is this
    checker's sampling geometry, like the grid
    itself) — qualification decides WHERE pixels
    count, never WHETHER a pixel swung. The
    event area is the UNION of the up-going and
    down-going qualifying pixel sets (counter-
    phase patches sum); a direction's transition
    is emitted when its own area reaches the
    fraction, or when the union does and the
    direction holds >= 1/3 of the union (the
    counter-phase case, with dust suppressed).

THE DECODE (شورا Q1, pinned): the files this
checker judges are BT.709 limited-range, and the
spec's flash group now names the decode —
flash.decode = "bt1886_limited": linear light
L = clamp((Y' - 16)/219, 0, 1) ** 2.4, in
0..255 space. The ruling's worked exhibits pin
the form (a 210<->255 full-frame strobe: darker
state 0.748, delta 0.252 — fires; a pair whose
linear delta is 0.089 does not). A spec naming
any other decode is refused: the decode is a
property of the deliverable format, not a
per-spec negotiation. The gamma-2.2 form this
checker used before Batch 16 is gone.

TIMING IS EXACT: frame timestamps come from the
file's own packet timestamps (presentation
order, microseconds). The separation exemption
and the counting window compare integer
microseconds — no float frame-period arithmetic
anywhere (a 30000/1001 file's 10-frame gap is
333667 us and does NOT reach a 334000 us
separation).

ONE decoded-frame pass at 960x540 RGB serves
both legs. THE DECODE SAMPLES, IT DOES NOT
AVERAGE (Batch 16, Hark re-attack): the scale
uses nearest-neighbour sampling at 960x540, so
every decoded pixel is a verbatim source pixel.
The pre-fix decode (160x90, bilinear) averaged
~144 source pixels into each decoded one — a
12 px checkerboard dither inverted per phase
decoded BYTE-IDENTICAL across phases, and even
the 60 px dither's pixels arrived pre-diluted
below the area fraction: the averaging step the
class forbids had survived inside the decode
itself. At 960x540 sampled, a 12 px cell is 6
verbatim pixels and swings at full amplitude.
Every verdict value comes from the deliverable
spec's flash group — no literals here (the tile
grid and the 1/3 qualification fraction are
this checker's sampling geometry, like the
decode itself).

Usage: python3 tools/flash_check.py <file.mp4>
       [--spec deliverable-spec.json]
Exit 0 = no violation; 1 = violation or the file
could not be measured (fail closed).
"""
import argparse
import subprocess
from pathlib import Path

import numpy as np

W, H = 960, 540
FRAME_BYTES = W * H * 3
# the region grid: 16x9 tiles of 60x60 sampled
# pixels over the 960x540 decode.
GRID_C, GRID_R = 16, 9
TILE_W, TILE_H = W // GRID_C, H // GRID_R
LUMA_W = np.array([0.299, 0.587, 0.114])
# tile qualification: >= 1/3 of a tile's pixels
# swinging in a direction qualifies the tile for
# that direction (checker geometry constant).
TILE_FRAC = 1.0 / 3.0
PINNED_DECODE = "bt1886_limited"


def load_flash_spec(spec_path):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve()
                           .parent))
    import deliverable_spec
    doc = deliverable_spec.load_spec(spec_path)
    return doc["flash"]


def _decode(v255):
    """BT.1886 limited-range decode of a 0..255
    gamma value to 0..255 linear light."""
    return (np.clip((v255 - 16.0) / 219.0, 0.0, 1.0)
            ** 2.4) * 255.0


def frame_fields(frame):
    """Per-pixel fields for one decoded frame:
    (linear luma, linear red channel, gamma red
    ratio) — each (H, W) float64."""
    f = frame.astype(np.float64)
    y = f @ LUMA_W
    lum = _decode(y)
    rlin = _decode(f[:, :, 0])
    s = f.sum(axis=2)
    ratio = np.where(s > 0, f[:, :, 0]
                     / np.maximum(s, 1e-9), 0.0)
    return lum, rlin, ratio


def _tile_qualifies(pix_mask):
    """Boolean (GRID_R, GRID_C): tiles where
    >= TILE_FRAC of the tile's pixels are True."""
    frac = pix_mask.reshape(GRID_R, TILE_H, GRID_C,
                            TILE_W).mean(axis=(1, 3))
    return frac >= TILE_FRAC


def _expand(tile_mask):
    """(GRID_R, GRID_C) bool -> (H, W) bool."""
    return np.repeat(np.repeat(tile_mask, TILE_H,
                               axis=0), TILE_W, axis=1)


def _events(prev, cur, trail_min, trail_max, delta,
            dark_max, area_frac, red_line):
    """Transitions for one frame, as a list of
    (leg, direction). trail_* are the trailing
    window's per-pixel luma min/max (None = the
    window is empty; pair leg only)."""
    pl, prl, prat = prev
    cl, crl, crat = cur
    out = []
    total = float(H * W)

    def emit(leg, up_mask, dn_mask):
        """Area-test a pair of directional pixel
        masks (tile-qualified) and append the
        transitions that fire."""
        qu = _expand(_tile_qualifies(up_mask))
        qd = _expand(_tile_qualifies(dn_mask))
        up = up_mask & qu
        dn = dn_mask & qd
        a_up = float(up.sum()) / total
        a_dn = float(dn.sum()) / total
        union = a_up + a_dn
        if union < area_frac:
            return
        for direction, a in ((1, a_up), (-1, a_dn)):
            if a >= area_frac or (
                    a >= union / 3.0
                    and a >= 1.0 / (GRID_R * GRID_C)):
                out.append((leg, direction))

    # ---- luma: pair leg + ramp leg in one mask
    # (a pixel swinging >= delta from the previous
    # frame OR from its trailing baseline counts
    # once; a same-direction duplicate is inert
    # in the pairing stream).
    d = cl - pl
    darker = np.minimum(pl, cl)
    up = (d >= delta) & (darker < dark_max)
    dn = (-d >= delta) & (darker < dark_max)
    if trail_min is not None:
        up |= (cl - trail_min >= delta) \
            & (trail_min < dark_max)
        dn |= (trail_max - cl >= delta) \
            & (cl < dark_max)
    emit("luma", up, dn)

    # ---- saturated-red leg: the red channel
    # swings >= delta while the pixel's own red
    # dominance crosses the line.
    swing = crl - prl
    cross_up = (prat < red_line) & (crat >= red_line)
    cross_dn = (prat >= red_line) & (crat < red_line)
    emit("red",
         cross_up & (swing >= delta),
         cross_dn & (-swing >= delta))
    return out


def _frame_pts_us(path):
    """Presentation timestamps (microseconds, ints)
    for the video stream's frames, via packet pts
    sorted into presentation order; None when the
    probe cannot supply them."""
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error",
             "-select_streams", "v:0", "-show_entries",
             "packet=pts_time", "-of", "csv=p=0",
             str(path)],
            capture_output=True, text=True, timeout=600)
        vals = sorted(float(x) for x in
                      r.stdout.split() if x.strip())
        if len(vals) < 2:
            return None
        return [int(round(v * 1_000_000)) for v in vals]
    except Exception:
        return None


def check_flash(path, fspec, fps=30.0):
    """Run the check. Returns (ok, detail, stats).
    ok=False with detail set when a violation is
    found OR the measurement failed (fail closed).
    """
    decode = fspec.get("decode")
    if decode != PINNED_DECODE:
        return False, (f"flash: spec decode "
                       f"{decode!r} is not the pinned "
                       f"{PINNED_DECODE!r}; the decode "
                       "is a property of the format, "
                       "failing closed"), {}
    delta = float(fspec["luma_delta"])
    dark_max = float(fspec["dark_mean_max"])
    area_frac = float(fspec["area_frac"])
    red_line = float(fspec["red_ratio"])
    max_in_window = int(fspec["max_flashes_in_window"])
    sep_us = int(round(float(
        fspec["min_separation_ms"]) * 1000.0))
    window_us = int(round(float(fspec["window_s"])
                          * 1_000_000.0))
    # trailing-baseline window: the separation
    # window in frames, from the caller's fps
    # (a frame COUNT only — every timing verdict
    # below uses the probed microsecond stamps).
    trail_n = max(1, int(round(
        float(fspec["min_separation_ms"]) / 1000.0
        * float(fps))))
    pts_us = _frame_pts_us(path)

    cmd = ["ffmpeg", "-v", "error", "-i", str(path),
           "-vf", f"scale={W}:{H}:flags=neighbor",
           "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]
    proc = subprocess.Popen(cmd,
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    transitions = []          # (frame_idx, leg, dir)
    prev = None
    trail = []                # last trail_n luma maps
    idx = -1
    try:
        while True:
            buf = proc.stdout.read(FRAME_BYTES)
            if len(buf) < FRAME_BYTES:
                break
            idx += 1
            cur = np.frombuffer(buf, dtype=np.uint8
                                ).reshape(H, W, 3)
            fields = frame_fields(cur)
            if prev is not None:
                tmin = (np.min(np.stack(trail), axis=0)
                        if trail else None)
                tmax = (np.max(np.stack(trail), axis=0)
                        if trail else None)
                for leg, direction in _events(
                        prev, fields, tmin, tmax, delta,
                        dark_max, area_frac, red_line):
                    transitions.append(
                        (idx, leg, direction))
            trail.append(fields[0])
            if len(trail) > trail_n:
                trail.pop(0)
            prev = fields
    finally:
        proc.stdout.close()
        proc.wait()
    n_frames = idx + 1
    if idx < 1:
        return False, ("flash: no frames decoded; "
                       "measurement unavailable, "
                       "failing closed"), {}
    if proc.returncode != 0:
        return False, ("flash: ffmpeg decode failed; "
                       "measurement unavailable, "
                       "failing closed"), {}

    if pts_us is not None and len(pts_us) >= n_frames \
            and n_frames > 1:
        stamps = pts_us[:n_frames]

        def t_of(i):
            return stamps[i]
    else:
        # CFR fallback on the caller's rate: exact
        # rational frame maths (the synthesis's
        # integer rule), never float seconds.
        from fractions import Fraction
        rate = Fraction(float(fps)).limit_denominator(
            100000)
        per_us = Fraction(1_000_000, 1) / rate

        def t_of(i):
            return int(per_us * i)
    # pair opposing transitions per leg into flashes
    edges = []                # frame indices
    pending = {}
    for fi, leg, direction in transitions:
        p = pending.get(leg)
        if p is None:
            pending[leg] = (fi, direction)
        elif direction != p[1]:
            edges.append(p[0])
            pending[leg] = None
        # same direction again: keep the earliest
    edges.sort()
    edge_us = [t_of(e) for e in edges]
    # merge edges closer than two frame periods (one
    # excursion seen by both legs counts once)
    if n_frames > 1:
        med_period = (t_of(n_frames - 1) - t_of(0)) \
            / max(1, n_frames - 1)
    else:
        med_period = 0.0
    merged = []
    for e in edge_us:
        if merged and e - merged[-1] < 2 * med_period:
            continue
        merged.append(e)
    # violation (counting rule in the docstring):
    # a flash is exempt only when it stands
    # >= sep from BOTH neighbours (integer us).
    n = len(merged)
    counted = []
    for i, e in enumerate(merged):
        prev_gap = e - merged[i - 1] if i > 0 \
            else float("inf")
        next_gap = merged[i + 1] - e if i + 1 < n \
            else float("inf")
        if not (prev_gap >= sep_us
                and next_gap >= sep_us):
            counted.append(e)
    violation = None
    need = max_in_window + 1
    for i, e in enumerate(counted):
        run_edges = [x for x in counted[i:]
                     if x - e < window_us]
        if len(run_edges) >= need:
            violation = run_edges[:need]
            break
    stats = {"frames": n_frames,
             "transitions": len(transitions),
             "flashes": len(merged),
             "flash_edges_s": [round(e / 1e6, 3)
                               for e in merged]}
    if violation is not None:
        return False, (
            f"flash: {need} non-exempt flashes within "
            f"{(violation[-1] - violation[0]) / 1e6:.3f}s "
            f"(edges "
            f"{[round(e / 1e6, 3) for e in violation]}; "
            f"> {max_in_window} in "
            f"{window_us / 1e6:g}s counting only "
            f"flashes < {sep_us / 1000:g} ms from a "
            "neighbour)"), stats
    return True, "", stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--spec", default=str(
        Path(__file__).resolve().parent.parent / "src"
        / "deliverable-spec.json"))
    ap.add_argument("--fps", type=float, default=30.0)
    args = ap.parse_args()
    try:
        fspec = load_flash_spec(args.spec)
    except Exception as e:
        print(f"flash: spec load failed ({e}); failing "
              f"closed")
        return 1
    ok, detail, stats = check_flash(args.file, fspec,
                                    fps=args.fps)
    print(f"flash: frames={stats.get('frames')} "
          f"transitions={stats.get('transitions')} "
          f"flashes={stats.get('flashes')}")
    if ok:
        print("FLASH PASS")
        return 0
    print(f"FLASH FAIL: {detail}")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
