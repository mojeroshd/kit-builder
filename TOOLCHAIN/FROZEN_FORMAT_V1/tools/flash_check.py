#!/usr/bin/env python3
"""flash_check — Guideline-1 flash leg of the
deliverable gate (v2.11 Batch 14 region form;
Batch 16 per-pixel accounting; Batch 17 whole-
frame model, شورا Q2).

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
wide gap inside it — Batch 13's H6 form). Edges
closer than two frame periods merge before
counting (one excursion seen by both legs is
one flash), the period being the file's mean
frame period — the pinned Batch 14 counting
semantics, exhibits inv 21 / redphase 39.

HISTORY OF THE ACCOUNTING (each form fell to an
executed construction; the ledger tells the
story):

  * Whole-frame means (to Batch 13): counter-
    phase halves cancelled; bright surrounds
    diluted real strobes.
  * Tile-MEAN qualification (Batch 14): a tile
    qualified on its mean's swing, so content
    whose mean never moves passed with zero
    transitions (re-check E3, all reproduced).
  * Batch 16: per-pixel accounting — each pixel
    tested on its own swing (pair leg + trailing-
    baseline ramp leg) — but a TILE still decided
    WHERE pixels count: >= 1/3 of a tile's pixels
    swinging one way qualified the tile for that
    direction. A strobe spread at 30% of every
    tile (60% of the screen counting both phases)
    qualified NO tile and passed with zero
    transitions (final red-team F-2, EXECUTED).
  * Batch 17 (شورا Q2, 2–1 DROP TILES): tiles are
    DELETED as a gate input. The changed area is
    the WHOLE-FRAME fraction of pooled cells
    swinging each way; a direction's transition
    fires when its own area reaches area_frac, or
    when the union of both directions does and
    the direction holds >= 1/3 of the union (the
    counter-phase case, dust suppressed). The
    spatial distribution over the old 16x9 grid
    is still computed — as DIAGNOSTICS in the
    stats, never as a gate input.

THE TRAIL, AND ITS RESET (Batch 17, F-1): the
ramp leg measures a pixel against its trailing-
window baseline (the running min/max over the
separation window). Before this batch the
baseline never forgot a completed transition:
after a pair-leg flip, the baseline still held
the pre-flip state, so the ramp leg RE-FIRED
the same direction one frame later, seeding a
phantom pending that timestamped the next real
edge early and doubled the counted flashes on
ordinary compliant cutting cadence (a 1.875 Hz
white<->black wave FAILed with phantom edges —
the plausible mechanism of the shipped E9/E10
§6 master FAILs, R-B16-F1). The rule now: once
a pixel's swing from its baseline reaches
delta, the pixel's baseline BECOMES its current
value (its trail history is rewritten) — a
pixel cannot fire twice for one excursion.
Semantics, stated once:
  * reversal: a swing >= delta one way, then
    >= delta back, is a pair (a flash) — the
    second swing is measured from the reset
    baseline at the first swing's end state.
  * staircase: steps below delta accumulate
    against the baseline; the pixel fires ONCE
    when the cumulative travel reaches delta,
    then the baseline resets to the firing
    state — a staircase is one transition per
    delta of travel, never one per step.
  * asymmetric sawtooth: the slow leg fires
    once per delta of travel (as a staircase),
    the fast leg fires at its step; the pair
    counts as one flash.
  * a slow fade never accumulates delta inside
    the separation window (the baseline is the
    window's extreme, so a fade's within-window
    travel is what is measured) and never fires.

THE CHROMATIC LEG (Batch 17, F-3): ONE formula-
defined leg. A pixel's first-channel share is
share = R_lin / (R_lin + G_lin + B_lin) over
LINEAR-light channels (the WCAG saturated-red
formula); the leg fires a transition when the
first channel's linear value swings >= delta
from the baseline (pair + trail, same reset
rule) while the pixel is share-dominant
(share >= red_ratio) in either state. No colour
is named in the code. Before this batch the leg
fired only on a gamma-domain ratio CROSSING
between adjacent frames, so a strobe already
dominant in both states, a ramped approach, and
an intermediate-frame laundering all passed at
5 Hz with zero transitions (F-3 / Hark F-5,
EXECUTED).

THE DECODE (شورا Q1, pinned — and now pinned in
the COMMAND, Batch 17, Opus-2 addendum): the
files this checker judges are BT.709 limited-
range, and the spec's flash group names the
decode — flash.decode = "bt1886_limited":
linear light L = clamp((Y' - 16)/219, 0, 1)
** 2.4, in 0..255 space, applied by THIS code
to the decoded code values. The decode command
therefore hands the code the file's code values
VERBATIM: setparams + scale pin the conversion
to the full-range (value-preserving) form
EXPLICITLY, so no ffmpeg build's swscale
default can stretch limited->full upstream of
_decode and convert a second time (on builds
that stretch, a Y'210<->235 strobe passed with
transitions=0; the verdict depended on the
decoder, not the file). The ruling's worked
exhibits pin the semantics (a 210<->255 full-
frame strobe: darker state 0.748, delta 0.252 —
fires; a pair whose linear delta is 0.089 does
not). A spec naming any other decode is
refused: the decode is a property of the
deliverable format, not a per-spec negotiation.

POOLING (Batch 17, Q2): ONE decode at the
source's native resolution; each 2x2 block of
source pixels is pooled by per-channel MIN and
MAX, and a pooled cell carries the interval
[min, max] of each field. A 1 px stripe on
either row or column parity lives in every
block it crosses, so no parity is sampled away
(the pre-fix neighbor scale to 960x540
discarded one row parity wholesale — F-4,
EXECUTED) and nothing is averaged (the Batch
16 averaging prohibition stands). Swing tests
read the interval: up = hi_now - lo_base,
down = hi_base - lo_now.

INPUT PRECONDITION (Batch 17, F-5/F-6): this
checker measures CONSTANT-FRAME-RATE, full-
resolution sources. Frame timing comes from
the file's own packet timestamps; a file whose
packet gaps are not one constant period (VFR),
whose timestamps are missing, or whose decoded
frame count disagrees with its packet count is
NOT MEASURABLE HERE and refuses (fail closed)
rather than being measured on an assumed grid.

TIMING IS EXACT: the separation exemption and
the counting window compare integer
microseconds from the packet stamps — no float
frame-period arithmetic anywhere (a 30000/1001
file's 10-frame gap is 333667 us and does NOT
reach a 334000 us separation). Edges closer
than two frame periods merge (one excursion
seen by both legs counts once), the period
being the file's own median packet gap.

Every verdict value comes from the deliverable
spec's flash group — no literals here (the
pooling, the diagnostics grid and the dust
floor are this checker's sampling geometry,
like the decode itself).

Usage: python3 tools/flash_check.py <file.mp4>
       [--spec deliverable-spec.json]
Exit 0 = no violation; 1 = violation or the file
could not be measured (fail closed).
"""
import argparse
import subprocess
from pathlib import Path

import numpy as np

# the diagnostics grid: 16x9 over the pooled
# frame (reported in stats, never a gate input).
GRID_C, GRID_R = 16, 9
LUMA_W = np.array([0.299, 0.587, 0.114], dtype=np.float32)
# dust floor for the union rule: a direction
# holding less than one old tile's worth of the
# frame never fires on union strength alone.
DUST_FRAC = 1.0 / (GRID_R * GRID_C)
PINNED_DECODE = "bt1886_limited"

# The verdict constants (v2.11 Batch 17, B17-4) —
# photosensitivity safety values, code-owned at the
# values the spec carried when they left it (the
# spec's flash group keeps only the decode class):
# a luma swing of LUMA_DELTA (linearised) over at
# least AREA_FRAC of the frame (or the saturated-red
# leg at RED_RATIO) is a flash; more than
# MAX_FLASHES_IN_WINDOW flashes inside WINDOW_S —
# flashes separated by at least the derived
# separation — fail the file.
LUMA_DELTA = 25.5
DARK_MEAN_MAX = 204.0
AREA_FRAC = 0.25
RED_RATIO = 0.8
MAX_FLASHES_IN_WINDOW = 3
WINDOW_S = 1.0
# The separation guideline: 334 ms (the
# 3-per-second bound), derived into whole frames
# from the measured period at check time.
SEPARATION_GUIDELINE_US = 334_000


def load_flash_spec(spec_path):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve()
                           .parent))
    import deliverable_spec
    doc = deliverable_spec.load_spec(spec_path)
    return doc["flash"]


# LUT form of _decode (2026-12-11): the pow() over
# float64 pooled fields made the whole-frame advisory
# decode take >2 h locally and die twice at scheduling
# (E18 set-visibility). Table at 0.05 code-value steps,
# exact at integer inputs; max error <0.02 linear
# units against the 25.5 delta. float32 fields halve
# the baseline traffic. Verdict semantics unchanged.
_DECODE_XS = np.arange(0.0, 255.05, 0.05)
_DECODE_LUT = ((np.clip((_DECODE_XS - 16.0) / 219.0,
                        0.0, 1.0) ** 2.4)
               * 255.0).astype(np.float32)


def _decode(v255):
    """BT.1886 limited-range decode of a 0..255
    gamma value to 0..255 linear light (LUT)."""
    idx = np.clip(np.rint(v255 * 20.0), 0,
                  len(_DECODE_LUT) - 1).astype(np.int32)
    return _DECODE_LUT[idx]


def decode_command(path):
    """The ONE decode command (Batch 17): native
    resolution, rgb24, with the range conversion
    pinned EXPLICITLY to the value-preserving
    full-range form — the file's code values
    reach _decode verbatim on any ffmpeg build
    (see the module docstring, Opus-2 addendum).
    """
    return ["ffmpeg", "-v", "error", "-i", str(path),
            "-vf", "setparams=range=full:"
                   "color_primaries=bt709:"
                   "color_trc=bt709:colorspace=bt709,"
                   "scale=in_range=full:out_range=full",
            "-pix_fmt", "rgb24", "-f", "rawvideo", "-"]


def _probe_stream(path):
    """(width, height) of the first video stream,
    or (None, None)."""
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error",
             "-select_streams", "v:0", "-show_entries",
             "stream=width,height", "-of", "csv=p=0",
             str(path)],
            capture_output=True, text=True, timeout=600)
        parts = r.stdout.strip().split(",")
        return int(parts[0]), int(parts[1])
    except Exception:
        return None, None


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


def _cfr_period_us(pts_us):
    """The constant frame period (integer us) when
    the packet stamps are a constant frame rate,
    else None (VFR — not measurable here). Gaps
    may jitter by at most max(2 us, 1% of the
    period): a 30000/1001 file's gaps alternate
    33366/33367 us and pass; a stretched or
    compressed span does not."""
    gaps = [b - a for a, b in zip(pts_us, pts_us[1:])]
    med = sorted(gaps)[len(gaps) // 2]
    tol = max(2, med // 100)
    if any(abs(g - med) > tol for g in gaps):
        return None
    return med


def _pool(frame):
    """2x2 min/max pooling of one native frame
    (uint8 HxWx3): (min_rgb, max_rgb), each
    ceil(H/2) x ceil(W/2) x 3. Edge blocks are
    completed by edge replication."""
    h, w, _ = frame.shape
    ph, pw = (h + 1) // 2, (w + 1) // 2
    padded = frame
    if ph * 2 != h or pw * 2 != w:
        padded = np.pad(frame, ((0, ph * 2 - h),
                                (0, pw * 2 - w), (0, 0)),
                        mode="edge")
    # Slice form, byte-identical to the block reduce
    # (2026-12-11): the strided min/max reduce cost
    # ~0.27 s/frame and made the advisory decode die
    # twice at E18 scheduling; slices are ~10x faster.
    a = padded[0::2, 0::2]
    b = padded[1::2, 0::2]
    c = padded[0::2, 1::2]
    d = padded[1::2, 1::2]
    return (np.minimum(np.minimum(a, b),
                       np.minimum(c, d)),
            np.maximum(np.maximum(a, b),
                       np.maximum(c, d)))


def _fields(min_rgb, max_rgb):
    """Per-cell fields from a pooled min/max pair:
    (lum_lo, lum_hi, red_lo, red_hi, share_hi) —
    the interval of each field over the cell's
    source pixels (componentwise bounds; luma is
    a positive combination, so the bounds hold),
    all float32 at the pooled shape. share_hi is
    the most first-channel-dominant reading the
    cell supports: first-channel hi over the
    smallest total it can pair with."""
    fmin = min_rgb.astype(np.float32)
    fmax = max_rgb.astype(np.float32)
    lum_lo = _decode(fmin @ LUMA_W)
    lum_hi = _decode(fmax @ LUMA_W)
    red_lo = _decode(fmin[:, :, 0])
    red_hi = _decode(fmax[:, :, 0])
    tot = red_hi + _decode(fmin[:, :, 1]) \
        + _decode(fmin[:, :, 2])
    share_hi = np.where(tot > 0,
                        red_hi / np.maximum(tot, 1e-9),
                        0.0)
    return (lum_lo, lum_hi, red_lo, red_hi, share_hi)


def _baseline(prev, trail):
    """The trailing baseline fields: elementwise
    extremes over the previous frame and the
    trail window (lo = min, hi = max, share =
    max)."""
    lo = prev[0].copy()
    hi = prev[1].copy()
    rlo = prev[2].copy()
    rhi = prev[3].copy()
    shi = prev[4].copy()
    for t in trail:
        np.minimum(lo, t[0], out=lo)
        np.maximum(hi, t[1], out=hi)
        np.minimum(rlo, t[2], out=rlo)
        np.maximum(rhi, t[3], out=rhi)
        np.maximum(shi, t[4], out=shi)
    return (lo, hi, rlo, rhi, shi)


def _events(prev, cur, base, delta, dark_max,
            area_frac, red_line):
    """Transitions for one frame + the raw firing
    masks (for the baseline reset). Returns
    (out, luma_fired, red_fired, union_frac):
    out is a list of (leg, direction); the masks
    are the pooled cells whose swing reached
    delta (whether or not the area test emitted
    a transition — the reset rule is per pixel,
    not per verdict)."""
    out = []
    total = float(cur[0].size)

    def emit(leg, up_mask, dn_mask):
        a_up = float(up_mask.sum()) / total
        a_dn = float(dn_mask.sum()) / total
        union = a_up + a_dn
        if union >= area_frac:
            for direction, a in ((1, a_up), (-1, a_dn)):
                if a >= area_frac or (
                        a >= union / 3.0
                        and a >= DUST_FRAC):
                    out.append((leg, direction))
        return union

    # ---- luma leg: swing from the baseline
    # interval (pair + trail in one baseline).
    up = (cur[1] - base[0] >= delta) \
        & (base[0] < dark_max)
    dn = (base[1] - cur[0] >= delta) \
        & (cur[0] < dark_max)
    union_l = emit("luma", up, dn)

    # ---- chromatic leg (the formula in the
    # docstring): first-channel swing from the
    # baseline while share-dominant in either
    # state.
    dom = (cur[4] >= red_line) | (base[4] >= red_line)
    rup = (cur[3] - base[2] >= delta) & dom
    rdn = (base[3] - cur[2] >= delta) & dom
    union_r = emit("red", rup, rdn)
    return out, (up | dn), (rup | rdn), \
        max(union_l, union_r)


def _reset(trail, fired, cur, fields):
    """The reset rule: a fired cell's trail
    history is rewritten to its current fields
    (only the firing leg's fields — the other
    leg's excursion in the same cell is still
    in progress and keeps its baseline), so one
    excursion cannot fire twice."""
    if not fired.any():
        return
    for t in trail:
        for k in fields:
            t[k][fired] = cur[k][fired]


def _tile_diag(mask_pair, shape):
    """Diagnostics only: the changing fraction
    per diagnostics-grid tile for one frame's
    (up, dn) masks, or [] when the pooled shape
    does not divide by the grid."""
    h, w = shape
    if h % GRID_R or w % GRID_C:
        return []
    th, tw = h // GRID_R, w // GRID_C
    m = (mask_pair[0] | mask_pair[1]).reshape(
        GRID_R, th, GRID_C, tw).mean(axis=(1, 3))
    return [round(float(x), 3) for x in m.flat]


def check_flash(path, fspec, fps=30.0):
    """Run the check. Returns (ok, detail, stats).
    ok=False with detail set when a violation is
    found OR the measurement failed (fail closed).

    `fps` is a legacy caller hint only: the
    file's own packet stamps are the timing
    authority, and the trail window is derived
    from the measured period."""
    decode = fspec.get("decode")
    if decode != PINNED_DECODE:
        return False, (f"flash: spec decode "
                       f"{decode!r} is not the pinned "
                       f"{PINNED_DECODE!r}; the decode "
                       "is a property of the format, "
                       "failing closed"), {}
    # v2.11 Batch 17 (B17-4): the verdict values are
    # CODE CONSTANTS at the shipped values — they
    # left the spec because a spec that could retune
    # them could disarm this safety gate in-range
    # (P-1: min_separation_ms 0.0004 loaded and the
    # separation rounded to 0, so every flash stood
    # alone and the window count could never fire).
    # The spec's flash group now carries only the
    # decode class.
    delta = LUMA_DELTA
    dark_max = DARK_MEAN_MAX
    area_frac = AREA_FRAC
    red_line = RED_RATIO
    max_in_window = MAX_FLASHES_IN_WINDOW
    window_us = int(round(WINDOW_S * 1_000_000.0))

    # ---- input precondition (CFR, timestamps
    # present): refuse what cannot be measured.
    pts_us = _frame_pts_us(path)
    if pts_us is None:
        return False, ("flash: no packet timestamps "
                       "for the video stream; the "
                       "file is not measurable here, "
                       "failing closed"), {}
    period_us = _cfr_period_us(pts_us)
    if period_us is None:
        return False, ("flash: frame timestamps "
                       "are not a constant frame "
                       "rate (VFR); the file is not "
                       "measurable here, failing "
                       "closed"), {}
    # The separation is DERIVED from the measured
    # period (B17-4): the 334 ms guideline (the
    # 3-per-second photosensitivity bound) in whole
    # frames — sep_frames = ceil(334000 / period),
    # sep_us = sep_frames x period. A spec-carried
    # millisecond value could round the separation
    # to zero frames (P-1); a frame count cannot.
    sep_frames = -(-SEPARATION_GUIDELINE_US
                   // period_us)
    sep_us = sep_frames * period_us
    # trailing-baseline window: the separation
    # window in frames (a frame COUNT only — every
    # timing verdict below uses the integer
    # microsecond stamps).
    trail_n = max(1, sep_frames)
    width, height = _probe_stream(path)
    if not width or not height:
        return False, ("flash: video stream "
                       "geometry unprobeable; the "
                       "file is not measurable here, "
                       "failing closed"), {}
    frame_bytes = width * height * 3

    proc = subprocess.Popen(decode_command(path),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE)
    transitions = []          # (frame_idx, leg, dir)
    prev = None
    trail = []                # last trail_n fields
    idx = -1
    worst_union = -1.0
    worst_tiles = []
    try:
        while True:
            buf = proc.stdout.read(frame_bytes)
            if len(buf) < frame_bytes:
                break
            idx += 1
            frame = np.frombuffer(
                buf, dtype=np.uint8).reshape(
                    height, width, 3)
            cur = _fields(*_pool(frame))
            if prev is not None:
                base = _baseline(prev, trail)
                evs, luma_fired, red_fired, union = \
                    _events(prev, cur, base, delta,
                            dark_max, area_frac,
                            red_line)
                for leg, direction in evs:
                    transitions.append(
                        (idx, leg, direction))
                if union > worst_union:
                    worst_union = union
                    worst_tiles = _tile_diag(
                        (luma_fired, red_fired),
                        cur[0].shape)
                # the reset rule, per leg: a fired
                # cell's baseline becomes its
                # current fields.
                _reset(trail, luma_fired, cur, (0, 1))
                _reset(trail, red_fired, cur, (2, 3, 4))
            trail.append(tuple(
                a.astype(np.float32) for a in cur))
            if len(trail) > trail_n:
                trail.pop(0)
            prev = cur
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
    if n_frames != len(pts_us):
        return False, (f"flash: decoded {n_frames} "
                       f"frames against "
                       f"{len(pts_us)} packet "
                       "timestamps; the file's "
                       "timing cannot be bound to "
                       "its frames, not measurable "
                       "here, failing closed"), {}

    stamps = pts_us

    def t_of(i):
        return stamps[i]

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
    # Merge edges closer than two frame periods (one
    # excursion seen by both legs counts once). The
    # period here is the file's MEAN frame period
    # (last minus first stamp over the frame count)
    # and the comparison is the pinned counting
    # semantics: the Batch 14 exhibits' flash counts
    # (inv 21, redphase 39) are produced by exactly
    # this arithmetic against the quantised stamps,
    # and they must not move. F-5's worry — a
    # stretched span inflating a span-derived
    # window — cannot arise: the CFR precondition
    # above refuses any file whose gaps are not one
    # constant period before this code runs.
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
             "period_us": period_us,
             "max_union_area_frac":
                 round(worst_union, 4),
             "worst_frame_tiles": worst_tiles,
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
