#!/usr/bin/env python3
"""film_parity_check.py — cross-route film conformance
(parity build, 2026-12-07; checker spec completed the
same day from external audit 3's 31 executed cases).

WHAT THIS IS: the comparison tool the 2026-12-03 شورا
parity ruling requires and the repo never had. Two films
of the same episode produced by two render routes (the
GitHub Actions route and a Boxes.dev box) are decoded
with the same pinned decoder and compared:

  * per-frame PSNR-Y, SSIM-Y, MAD-Y and PSNR-U / PSNR-V
    (chroma: a Y-only read passes a gold-to-green text
    change and a whole-film colour loss — audit 3), each
    reported as a DISTRIBUTION (minimum, p0.1, p1,
    median, mean, maximum, ten worst frames). NO pass/fail
    floor is baked in: the ruling's interim floors were
    struck by the parity audit (they fail a known-good
    pair), thresholds are calibrated from PRIOR measured
    runs only — calibrating a floor on the run being
    judged is circular (audit 3: the logo film set its
    own floor at 24.4 dB) and is banned by the record.
  * WINDOWED worst cases (windows of 2, 12 and 150
    frames, sliding): averages alone pass a 2-frame
    black flash, a 400 ms freeze, 14 one-frame-late
    frames, one spliced frame, and ~180 s of black at
    episode scale (audit 3's executed cases). The worst
    window's mean MAD-Y and PSNR-Y (from mean MSE) and
    its start frame are reported per window size.
  * a TILE leg: each frame is cut into a grid (default
    16x9) and the worst tile's MAD-Y / PSNR-Y is reported
    per frame. Global metrics alone are blind to a small
    local defect — the parity audit's executed
    counterexample removed one 24x24 graphic from a
    1920x1080 frame and still measured 38.07 dB global
    PSNR-Y; the tile holding the graphic collapses.
  * a TEXT leg in two parts: caller-declared boxes (JSON:
    id, frame, x, y, w, h) get per-box PSNR-Y / SSIM-Y
    plus an OCR identity read; and with
    --full-text-stride S, a full-frame OCR comparison
    every S seconds, so a wrong label that nobody
    declared a box for (audit 3: a chart label changed
    40 -> 49 and passed) is still compared. OCR is
    ADVISORY evidence, never a verdict (see TOLERANCE).
  * an AUDIO leg: stream presence on both films, and
    when both carry audio — per-second RMS-difference
    distribution, and a delay/correlation read from an
    FFT cross-correlation of the waveforms (wrong,
    missing or delayed audio passed every earlier draft
    of this tool, which had no audio leg at all —
    audit 3).
  * a PLAN leg: each film's own stream facts are checked
    against the caller's expectation BEFORE pairing —
    frame count (--expect-frames) and the duration
    identity |stream duration - frames/fps| <= max(1.0 s,
    2 frames). A film whose timeline collapsed (the L520
    class: 200 s of video against 593 s of audio) refuses
    here even though two identically-broken films would
    "match".

ALIGNMENT: by PRESENTATION TIMESTAMP. Each film's
per-frame PTS are probed, normalised by that stream's
first frame PTS (so the documented 0.066667 s B-frame
stream-start offset cannot shift the pairing), and
quantised to the frame grid; the two films' grids must
be IDENTICAL (0..N-1, no holes, no duplicates) and their
stream durations equal within one frame, or the
comparison REFUSES — index matching on an unverified
grid measured 4.75 dB on a one-frame offset (audit 3).
Frames then pair by index on the verified grid.

SSIM-Y ESTIMATOR: uniform 8x8 window over all valid
positions, C1 = (0.01*255)^2, C2 = (0.03*255)^2, float64
integral images; the frame value is the SSIM map's mean.
PSNR is 10*log10(255^2 / MSE) per plane; an identical
plane reports psnr null (frames are counted in
identical_frames on the luma channel).

OCR TOLERANCE RULE (advisory): both reads use the
sibling unexpected_text_scan.py's ocr_words with a
two-pass consensus (PSM 6 + PSM 11, per-word max
confidence) and its tokens() normalisation (letter
words only — the $1,000,000 -> $1.000.000 failure class
in audit 3 came from comparing raw OCR text; numerals
and punctuation are not tokens here). A word is SOLID
at confidence >= 40 (the repo's OCR history:
antialiasing garbles land near conf 30, clean reads at
75+). Reads are reported as: identical (equal token
sets), tolerated (equal SOLID sets; differences only in
low-confidence words, at most max(1, floor(5% of the
larger set))), different (the solid sets differ). When
tesseract cannot run, the OCR parts report NOT_RUN —
an unavailable check is never a pass — while every
pixel and audio leg still reports.

EXIT CODES: 0 = measured and reported (no verdict on
quality — calibration data); 1 = REFUSED (inputs cannot
be honestly compared; the report says why); 2 = the
environment cannot run the tool (ffmpeg/ffprobe/numpy
missing).

Usage:
  python3 tools/film_parity_check.py FILM_A FILM_B \
      [--text-boxes boxes.json] [--full-text-stride S] \
      [--expect-frames N] [--fps F] \
      [--tile-cols 16] [--tile-rows 9] [--out report.json]
"""
import argparse
import importlib.util
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

try:
    import numpy as np
except ImportError:
    print("film_parity_check: numpy is required and not "
          "importable in this environment")
    raise SystemExit(2)

HERE = Path(__file__).resolve().parent
C1 = (0.01 * 255.0) ** 2
C2 = (0.03 * 255.0) ** 2
SOLID_CONF = 40.0
WINDOW_FRAMES = (2, 12, 150)


class Refused(Exception):
    """The two films cannot be honestly compared."""


def _tool_version(name):
    r = subprocess.run([name, "-version"], capture_output=True,
                       text=True)
    return (r.stdout or r.stderr).splitlines()[0].strip()


def probe(path):
    """Stream facts for one film, or Refused."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames",
         "-show_streams", "-show_format", "-of", "json",
         str(path)],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise Refused(f"ffprobe cannot read {path}: "
                      f"{(r.stderr or '').strip()[:200]}")
    try:
        doc = json.loads(r.stdout)
    except ValueError:
        raise Refused(f"ffprobe returned no JSON for {path}")
    video = [s for s in doc.get("streams", [])
             if s.get("codec_type") == "video"]
    if not video:
        raise Refused(f"no video stream in {path}")
    v = video[0]
    num, _, den = (v.get("avg_frame_rate") or "0/1").partition("/")
    try:
        fps = float(num) / float(den or 1)
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    frames = v.get("nb_read_frames") or v.get("nb_frames")
    duration = v.get("duration")
    if duration in (None, "N/A"):
        duration = (doc.get("format") or {}).get("duration")
    audio = [s for s in doc.get("streams", [])
             if s.get("codec_type") == "audio"]
    return {
        "path": str(path),
        "codec": v.get("codec_name"),
        "width": int(v["width"]), "height": int(v["height"]),
        "fps": fps,
        "start_time": float(v.get("start_time") or 0.0),
        "duration_s": float(duration) if duration else None,
        "frames_probed": int(frames) if frames else None,
        "audio_streams": len(audio),
    }


def frame_pts(path):
    """The video stream's per-frame presentation
    timestamps, in decode order (seconds, floats)."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0",
         "-show_entries",
         "frame=pts_time,best_effort_timestamp_time",
         "-of", "json", str(path)],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise Refused(f"ffprobe cannot read frame "
                      f"timestamps of {path}: "
                      f"{(r.stderr or '').strip()[:200]}")
    try:
        doc = json.loads(r.stdout)
    except ValueError:
        raise Refused(f"ffprobe returned no frame "
                      f"timestamps for {path}")
    out = []
    for fr in doc.get("frames", []):
        ts = fr.get("pts_time")
        if ts in (None, "N/A"):
            ts = fr.get("best_effort_timestamp_time")
        if ts in (None, "N/A"):
            raise Refused(f"a frame of {path} carries no "
                          "presentation timestamp — PTS "
                          "alignment is impossible")
        out.append(float(ts))
    return out


def pts_grid(pts, fps):
    """Quantise a PTS list to the frame grid, normalised
    by its first timestamp: [0, 1, 2, ...] for a clean
    stream. Returns (grid, first_divergence | None)."""
    if not pts:
        return [], 0
    base = pts[0]
    grid = [int(round((t - base) * fps)) for t in pts]
    for i, g in enumerate(grid):
        if g != i:
            return grid, i
    return grid, None


def _integral(a):
    out = np.zeros((a.shape[0] + 1, a.shape[1] + 1),
                   dtype=np.float64)
    out[1:, 1:] = np.cumsum(np.cumsum(a, axis=0), axis=1)
    return out


def _window_sums(integral, k=8):
    return (integral[k:, k:] - integral[:-k, k:]
            - integral[k:, :-k] + integral[:-k, :-k])


def _psnr(mse):
    return None if mse == 0.0 else 10.0 * math.log10(
        255.0 * 255.0 / mse)


def frame_metrics(x, y, tile_cols, tile_rows):
    """(mse_y, psnr_y | None, ssim_y, mad_y, worst_tile_mad,
    worst_tile_psnr | None) for one luma frame pair."""
    xf = x.astype(np.float64)
    yf = y.astype(np.float64)
    d = xf - yf
    mse = float(np.mean(d * d))
    mad = float(np.mean(np.abs(d)))
    n = 64.0
    mx = _window_sums(_integral(xf)) / n
    my = _window_sums(_integral(yf)) / n
    vx = _window_sums(_integral(xf * xf)) / n - mx * mx
    vy = _window_sums(_integral(yf * yf)) / n - my * my
    cxy = _window_sums(_integral(xf * yf)) / n - mx * my
    np.maximum(vx, 0.0, out=vx)
    np.maximum(vy, 0.0, out=vy)
    ssim_map = ((2 * mx * my + C1) * (2 * cxy + C2)) / (
        (mx * mx + my * my + C1) * (vx + vy + C2))
    ssim = float(np.mean(ssim_map))
    ia = _integral(np.abs(d))
    iq = _integral(d * d)
    h, w = x.shape
    worst_mad = 0.0
    worst_tile_psnr = None
    for r in range(tile_rows):
        y0 = round(r * h / tile_rows)
        y1 = round((r + 1) * h / tile_rows)
        for c in range(tile_cols):
            x0 = round(c * w / tile_cols)
            x1 = round((c + 1) * w / tile_cols)
            area = float((y1 - y0) * (x1 - x0))
            t_mad = (ia[y1, x1] - ia[y0, x1] - ia[y1, x0]
                     + ia[y0, x0]) / area
            t_mse = (iq[y1, x1] - iq[y0, x1] - iq[y1, x0]
                     + iq[y0, x0]) / area
            worst_mad = max(worst_mad, float(t_mad))
            t_psnr = _psnr(t_mse)
            if t_psnr is not None and (worst_tile_psnr is None
                                       or t_psnr
                                       < worst_tile_psnr):
                worst_tile_psnr = t_psnr
    return mse, _psnr(mse), ssim, mad, worst_mad, \
        worst_tile_psnr


def plane_psnr(x, y):
    d = x.astype(np.float64) - y.astype(np.float64)
    return _psnr(float(np.mean(d * d)))


def distribution(values):
    """Nearest-rank distribution summary, or None."""
    vals = sorted(v for v in values if v is not None)
    if not vals:
        return None

    def pct(p):
        i = min(len(vals) - 1,
                max(0, math.ceil(p / 100.0 * len(vals)) - 1))
        return vals[i]

    return {"n": len(vals), "min": vals[0], "p0.1": pct(0.1),
            "p1": pct(1.0), "median": pct(50.0),
            "mean": sum(vals) / len(vals), "max": vals[-1]}


def worst_frames(values, k=10, largest=False):
    pairs = [(i, v) for i, v in enumerate(values)
             if v is not None]
    pairs.sort(key=lambda p: -p[1] if largest else p[1])
    return [{"frame": i, "value": v} for i, v in pairs[:k]]


def windowed_worst(mses, mads, fps):
    """Worst sliding window per size in WINDOW_FRAMES:
    the window with the highest mean MAD (and its PSNR
    from mean MSE), with its start frame. Averages over
    the whole film pass local defects; these do not."""
    out = {}
    n = len(mses)
    cm = np.concatenate(([0.0], np.cumsum(mses)))
    cd = np.concatenate(([0.0], np.cumsum(mads)))
    for size in WINDOW_FRAMES:
        if n < size:
            continue
        wm = (cm[size:] - cm[:-size]) / size
        wd = (cd[size:] - cd[:-size]) / size
        start = int(np.argmax(wd))
        out[f"{size}f"] = {
            "window_frames": size,
            "window_seconds": size / fps,
            "worst_start_frame": start,
            "worst_mean_mad_y": float(wd[start]),
            "worst_psnr_y_db": _psnr(float(wm[start])),
        }
    return out


def _video_pipe(path):
    return subprocess.Popen(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-map", "0:v:0", "-pix_fmt", "yuv420p",
         "-f", "rawvideo", "-"],
        stdout=subprocess.PIPE)


def _read_exact(stream, size):
    buf = b""
    while len(buf) < size:
        chunk = stream.read(size - len(buf))
        if not chunk:
            return None
        buf += chunk
    return buf


def _split_yuv(buf, w, h):
    y = np.frombuffer(buf[:w * h], dtype=np.uint8) \
        .reshape(h, w)
    cw, ch = w // 2, h // 2
    u = np.frombuffer(buf[w * h:w * h + cw * ch],
                      dtype=np.uint8).reshape(ch, cw)
    v = np.frombuffer(buf[w * h + cw * ch:],
                      dtype=np.uint8).reshape(ch, cw)
    return y, u, v


def load_scanner():
    spec = importlib.util.spec_from_file_location(
        "unexpected_text_scan", HERE / "unexpected_text_scan.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def ocr_read(scanner, img):
    """Two-pass consensus read -> {word: best conf}."""
    words = {}
    for psm in (6, 11):
        for w, c in scanner.ocr_words(img, psm=psm).items():
            if c > words.get(w, -1):
                words[w] = c
    return words


def ocr_compare(a, b):
    """The stated tolerance rule over two consensus reads."""
    set_a, set_b = set(a), set(b)
    solid_a = {w for w, c in a.items() if c >= SOLID_CONF}
    solid_b = {w for w, c in b.items() if c >= SOLID_CONF}
    symdiff = len(set_a ^ set_b)
    tol = max(1, int(0.05 * max(len(set_a), len(set_b))))
    if set_a == set_b:
        verdict = "identical"
    elif solid_a == solid_b and symdiff <= tol:
        verdict = "tolerated"
    else:
        verdict = "different"
    return {"verdict": verdict, "advisory": True,
            "a_words": {w: a[w] for w in sorted(a)},
            "b_words": {w: b[w] for w in sorted(b)},
            "solid_a": sorted(solid_a),
            "solid_b": sorted(solid_b),
            "symmetric_difference": symdiff,
            "tolerance": tol}


def prepare_ocr_image(crop):
    from PIL import Image, ImageOps
    img = Image.fromarray(crop, mode="L")
    img = ImageOps.autocontrast(img, cutoff=1)
    return img.resize((img.width * 3, img.height * 3),
                      Image.LANCZOS)


def audio_leg(pa, pb, ia, ib):
    """Presence, per-second RMS difference, and a
    waveform delay/correlation read. All data, no
    verdict: wrong, missing or delayed audio must be
    VISIBLE here (it passed every tool with no leg)."""
    leg = {"a_streams": ia["audio_streams"],
           "b_streams": ib["audio_streams"]}
    if ia["audio_streams"] == 0 and ib["audio_streams"] == 0:
        leg["status"] = "MISSING_BOTH"
        return leg
    if ia["audio_streams"] == 0 or ib["audio_streams"] == 0:
        leg["status"] = "MISSING_ONE"
        return leg
    leg["status"] = "PRESENT_BOTH"
    rate = 8000

    def decode(path):
        r = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(path),
             "-map", "0:a:0", "-ac", "1", "-ar", str(rate),
             "-f", "f32le", "-"],
            capture_output=True)
        if r.returncode != 0:
            return None
        return np.frombuffer(r.stdout, dtype=np.float32)

    sa, sb = decode(pa), decode(pb)
    if sa is None or sb is None or sa.size == 0 \
            or sb.size == 0:
        leg["status"] = "UNDECODABLE"
        return leg
    leg["a_seconds"] = sa.size / rate
    leg["b_seconds"] = sb.size / rate
    leg["length_difference_s"] = abs(sa.size - sb.size) / rate
    n = min(sa.size, sb.size)
    sa, sb = sa[:n], sb[:n]
    win = rate  # 1 s windows
    nwin = n // win
    if nwin:
        wa = sa[:nwin * win].reshape(nwin, win)
        wb = sb[:nwin * win].reshape(nwin, win)
        rms_a = np.sqrt(np.mean(wa * wa, axis=1))
        rms_b = np.sqrt(np.mean(wb * wb, axis=1))
        leg["rms_a"] = float(np.sqrt(np.mean(sa * sa)))
        leg["rms_b"] = float(np.sqrt(np.mean(sb * sb)))
        leg["per_second_rms_abs_diff"] = distribution(
            [float(v) for v in np.abs(rms_a - rms_b)])
    leg["correlation"] = _waveform_correlation(sa, sb, rate)
    return leg


def _waveform_correlation(sa, sb, rate, max_lag_s=2.0):
    """FFT cross-correlation of the two waveforms (the
    delay/correlation read). An earlier envelope version
    correlated 100 ms RMS envelopes: it could not tell
    two carriers apart under the same envelope and was
    ambiguous on periodic envelopes — the waveform read
    is the honest one. R[k] = sum a[n+k] * b[n] peaks at
    k = -(B's delay in samples): b[n] = a[n - D] is B
    playing D samples late, reported as b_delay_ms > 0.
    The zero-lag correlation is normalised by the
    full-signal energies (exact there); the best-lag
    correlation is normalised by the winning lag's
    overlap energies, so a large delay on a short read
    is not understated."""
    a = sa.astype(np.float64)
    b = sb.astype(np.float64)
    a = a - a.mean()
    b = b - b.mean()
    ea = float(np.sum(a * a))
    eb = float(np.sum(b * b))
    if ea == 0.0 or eb == 0.0:
        return {"note": "at least one film's audio is "
                        "silent — nothing to correlate"}
    n = a.size
    nfft = 1 << int(np.ceil(np.log2(2 * n)))
    # float32 FFT: correlation tolerances do not need
    # float64, and an episode-length read at float64
    # would peak near a gigabyte.
    fa = np.fft.rfft(a.astype(np.float32), nfft)
    fb = np.fft.rfft(b.astype(np.float32), nfft)
    r = np.fft.irfft(fa * np.conj(fb), nfft)
    maxlag = min(int(max_lag_s * rate), n - 1)
    lags = np.concatenate((np.arange(0, maxlag + 1),
                           np.arange(-maxlag, 0)))
    vals = np.concatenate((r[:maxlag + 1],
                             r[nfft - maxlag:]))
    denom = float(np.sqrt(ea * eb))
    i = int(np.argmax(vals))
    k = int(lags[i])
    # best_correlation is normalised by the OVERLAP's
    # energies at the winning lag, not the full signals':
    # a 300 ms delay on a 1 s read would otherwise cap
    # near sqrt(0.7) however perfect the alignment.
    if k >= 0:
        ea_o = float(np.sum(a[k:] * a[k:]))
        eb_o = float(np.sum(b[:n - k] * b[:n - k]))
    else:
        ea_o = float(np.sum(a[:n + k] * a[:n + k]))
        eb_o = float(np.sum(b[-k:] * b[-k:]))
    best_corr = float(vals[i] / np.sqrt(ea_o * eb_o)) \
        if ea_o > 0.0 and eb_o > 0.0 else 0.0
    return {
        "correlation_at_zero_lag": float(r[0] / denom),
        "b_delay_ms": float(-k * 1000.0 / rate),
        "best_correlation": best_corr,
        "note": "b_delay_ms positive = film B's audio "
                "plays LATE against film A's; the search "
                "window is +-2 s",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Cross-route film conformance: per-frame "
                    "+ windowed PSNR-Y / SSIM-Y / MAD-Y, "
                    "chroma, tile, text and audio legs. "
                    "Reports distributions; no baked-in "
                    "pass/fail floor.")
    ap.add_argument("film_a")
    ap.add_argument("film_b")
    ap.add_argument("--text-boxes",
                    help="JSON list of {id, frame, x, y, w, h} "
                         "text regions, in film pixels")
    ap.add_argument("--full-text-stride", type=float,
                    default=0.0,
                    help="seconds between full-frame OCR "
                         "comparisons (0 = off); covers "
                         "labels nobody declared a box for")
    ap.add_argument("--expect-frames", type=int,
                    help="the plan's frame count; each film "
                         "must decode exactly this many frames")
    ap.add_argument("--fps", type=float,
                    help="override the probed frame rate for "
                         "both films (duration identity)")
    ap.add_argument("--tile-cols", type=int, default=16)
    ap.add_argument("--tile-rows", type=int, default=9)
    ap.add_argument("--out", help="write the JSON report here")
    args = ap.parse_args(argv)

    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print(f"film_parity_check: {tool} is not on PATH — "
                  "the environment cannot run this tool")
            return 2

    report = {
        "tool": "film_parity_check", "version": 2,
        "outcome": None, "refusal": None,
        "decoder": {"ffmpeg": _tool_version("ffmpeg"),
                    "ffprobe": _tool_version("ffprobe")},
        "thresholds": "none baked in — distributions are "
                      "reported for calibration from PRIOR "
                      "measured runs only; a floor may "
                      "never be calibrated on the run being "
                      "judged (parity ruling 2026-12-03; "
                      "audit 3, 2026-12-07)",
    }

    def finish(code):
        if args.out:
            Path(args.out).write_text(
                json.dumps(report, indent=2) + "\n")
        return code

    try:
        pa = Path(args.film_a)
        pb = Path(args.film_b)
        for p in (pa, pb):
            if not p.is_file():
                raise Refused(f"film not found: {p}")
        ia, ib = probe(pa), probe(pb)
        report["films"] = {"a": ia, "b": ib}
        if (ia["width"], ia["height"]) != (ib["width"],
                                           ib["height"]):
            raise Refused(
                f"dimension mismatch: {ia['width']}x"
                f"{ia['height']} vs {ib['width']}x"
                f"{ib['height']}")
        if ia["width"] % 2 or ia["height"] % 2:
            raise Refused("odd frame dimensions — yuv420p "
                          "chroma planes are not defined")
        fps_a = args.fps or ia["fps"]
        fps_b = args.fps or ib["fps"]
        if not fps_a or not fps_b:
            raise Refused("could not determine a frame rate "
                          "for both films")
        if abs(fps_a - fps_b) / max(fps_a, fps_b) > 0.001:
            raise Refused(f"frame-rate mismatch: {fps_a} vs "
                          f"{fps_b}")
        fps = fps_a
        # Plan leg: each film against the caller's facts.
        for tag, info in (("a", ia), ("b", ib)):
            if info["frames_probed"] is None:
                raise Refused(f"film {tag}: ffprobe counted "
                              "no frames")
            if args.expect_frames is not None and \
                    info["frames_probed"] != args.expect_frames:
                raise Refused(
                    f"film {tag}: probed frame count "
                    f"{info['frames_probed']} != expected "
                    f"{args.expect_frames}")
            if info["duration_s"] is not None:
                expect = info["frames_probed"] / fps
                slack = max(1.0, 2.0 / fps)
                if abs(info["duration_s"] - expect) > slack:
                    raise Refused(
                        f"film {tag}: stream duration "
                        f"{info['duration_s']:.3f}s is "
                        f"inconsistent with "
                        f"{info['frames_probed']} frames at "
                        f"{fps} fps (expected {expect:.3f}s) "
                        "— the timeline does not match its "
                        "own frame count")
        if ia["frames_probed"] != ib["frames_probed"]:
            raise Refused(
                f"frame-count mismatch: "
                f"{ia['frames_probed']} vs "
                f"{ib['frames_probed']} probed frames")
        if ia["duration_s"] is not None \
                and ib["duration_s"] is not None \
                and abs(ia["duration_s"] - ib["duration_s"]) \
                > 1.0 / fps + 0.05:
            raise Refused(
                f"stream durations differ: "
                f"{ia['duration_s']:.3f}s vs "
                f"{ib['duration_s']:.3f}s (more than one "
                "frame) — PTS alignment requires equal "
                "durations")
        # PTS alignment: both grids must be the clean
        # 0..N-1 grid after first-timestamp normalisation.
        grids = {}
        for tag, p in (("a", pa), ("b", pb)):
            pts = frame_pts(p)
            grid, div = pts_grid(pts, fps)
            if div is not None:
                raise Refused(
                    f"film {tag}: PTS grid diverges at "
                    f"frame {div} (quantised index "
                    f"{grid[div]} != {div}) — a hole, a "
                    "duplicate or an offset timestamp; "
                    "index pairing on this grid would "
                    "compare the wrong frames")
            grids[tag] = grid
        if len(grids["a"]) != len(grids["b"]):
            raise Refused(
                f"decoded frame-count mismatch: "
                f"{len(grids['a'])} vs {len(grids['b'])}")

        boxes = []
        if args.text_boxes:
            boxes = json.loads(
                Path(args.text_boxes).read_text())
            for box in boxes:
                if box["frame"] < 0 \
                        or box["x"] < 0 or box["y"] < 0 \
                        or box["w"] <= 0 or box["h"] <= 0 \
                        or box["x"] + box["w"] > ia["width"] \
                        or box["y"] + box["h"] > ia["height"]:
                    raise Refused(
                        f"text box {box.get('id')!r} is out "
                        f"of frame bounds: {box}")
        wanted = {b["frame"]: b for b in boxes}
        crops = {}
        stride = int(round(args.full_text_stride * fps)) \
            if args.full_text_stride > 0 else 0
        full_frames = {}  # idx -> (luma A, luma B)

        w, h = ia["width"], ia["height"]
        size = w * h * 3 // 2
        procs = [_video_pipe(pa), _video_pipe(pb)]
        mses, psnrs, ssims, mads = [], [], [], []
        psnr_us, psnr_vs = [], []
        tile_mads, tile_psnrs = [], []
        identical = 0
        idx = 0
        try:
            while True:
                fa = _read_exact(procs[0].stdout, size)
                fb = _read_exact(procs[1].stdout, size)
                if fa is None and fb is None:
                    break
                if (fa is None) != (fb is None):
                    raise Refused(
                        f"decoded frame-count mismatch at "
                        f"frame {idx}: one film ended first")
                xa, ua, va = _split_yuv(fa, w, h)
                xb, ub, vb = _split_yuv(fb, w, h)
                mse, p, s, m, tm, tp = frame_metrics(
                    xa, xb, args.tile_cols, args.tile_rows)
                mses.append(mse)
                psnrs.append(p)
                ssims.append(s)
                mads.append(m)
                psnr_us.append(plane_psnr(ua, ub))
                psnr_vs.append(plane_psnr(va, vb))
                tile_mads.append(tm)
                tile_psnrs.append(tp)
                if p is None:
                    identical += 1
                if idx in wanted:
                    b = wanted[idx]
                    crops[b["id"]] = (
                        xa[b["y"]:b["y"] + b["h"],
                           b["x"]:b["x"] + b["w"]].copy(),
                        xb[b["y"]:b["y"] + b["h"],
                           b["x"]:b["x"] + b["w"]].copy())
                if stride and idx % stride == 0:
                    full_frames[idx] = (xa.copy(), xb.copy())
                idx += 1
        finally:
            for proc in procs:
                proc.stdout.close()
                proc.wait()
        if idx == 0:
            raise Refused("no frames decoded from either film")
        if idx != len(grids["a"]):
            raise Refused(
                f"decoded {idx} frames but the PTS grid "
                f"carries {len(grids['a'])}")
        if args.expect_frames is not None \
                and idx != args.expect_frames:
            raise Refused(
                f"decoded {idx} frames, expected "
                f"{args.expect_frames}")
        missing = [b["id"] for b in boxes
                   if b["id"] not in crops]
        if missing:
            raise Refused(
                f"text boxes name frames beyond the "
                f"decoded count {idx}: {missing}")

        report["alignment"] = {
            "method": "presentation timestamps: each "
                      "stream's per-frame PTS normalised "
                      "by its first frame's PTS and "
                      "quantised to the frame grid; both "
                      "grids verified identical (0..N-1) "
                      "and durations equal within one "
                      "frame before any pairing",
            "start_time_a": ia["start_time"],
            "start_time_b": ib["start_time"],
            "frames_paired": idx,
        }
        report["frames"] = {
            "psnr_y_db": distribution(psnrs),
            "ssim_y": distribution(ssims),
            "mad_y": distribution(mads),
            "psnr_u_db": distribution(psnr_us),
            "psnr_v_db": distribution(psnr_vs),
            "identical_frames": identical,
            "worst_frames": {
                "psnr_y": worst_frames(psnrs),
                "ssim_y": worst_frames(ssims),
                "mad_y": worst_frames(mads, largest=True),
                "psnr_u": worst_frames(psnr_us),
                "psnr_v": worst_frames(psnr_vs),
            },
        }
        report["windows"] = windowed_worst(mses, mads, fps)
        report["tiles"] = {
            "grid": [args.tile_cols, args.tile_rows],
            "worst_tile_mad_y": distribution(tile_mads),
            "worst_tile_psnr_y_db": distribution(tile_psnrs),
            "worst_tile_mad_frames": worst_frames(
                tile_mads, largest=True),
        }
        report["audio"] = audio_leg(pa, pb, ia, ib)
        if boxes:
            pixel = []
            for b in boxes:
                ca, cb = crops[b["id"]]
                _, p, s, m, _, _ = frame_metrics(ca, cb, 1, 1)
                pixel.append({"id": b["id"],
                              "frame": b["frame"],
                              "psnr_y_db": p, "ssim_y": s,
                              "mad_y": m})
            scanner = None
            ocr_by_id = {}
            ocr_status = None
            try:
                scanner = load_scanner()
                for b in boxes:
                    ca, cb = crops[b["id"]]
                    ocr_by_id[b["id"]] = ocr_compare(
                        ocr_read(scanner,
                                 prepare_ocr_image(ca)),
                        ocr_read(scanner,
                                 prepare_ocr_image(cb)))
            except Exception as exc:  # OcrUnavailable & kin
                ocr_status = {"status": "NOT_RUN",
                              "reason": f"OCR unavailable: "
                                        f"{exc}"}
            if ocr_status is not None:
                report["text_boxes"] = {
                    "pixel": pixel, "ocr": ocr_status}
            else:
                report["text_boxes"] = [
                    {**px, "ocr": ocr_by_id[px["id"]]}
                    for px in pixel]
        if stride:
            leg = {"stride_seconds": args.full_text_stride,
                   "frames_compared": len(full_frames)}
            try:
                scanner = load_scanner()
                entries = []
                for fidx in sorted(full_frames):
                    fa_l, fb_l = full_frames[fidx]
                    cmp_ = ocr_compare(
                        ocr_read(scanner,
                                 prepare_ocr_image(fa_l)),
                        ocr_read(scanner,
                                 prepare_ocr_image(fb_l)))
                    entries.append({"frame": fidx, **cmp_})
                leg["frames"] = entries
                leg["different_frames"] = [
                    e["frame"] for e in entries
                    if e["verdict"] == "different"]
            except Exception as exc:
                leg["status"] = "NOT_RUN"
                leg["reason"] = f"OCR unavailable: {exc}"
            report["full_frame_text"] = leg
        report["outcome"] = "MEASURED"
    except Refused as exc:
        report["outcome"] = "REFUSED"
        report["refusal"] = str(exc)

    if report["outcome"] == "MEASURED":
        f = report["frames"]
        print(f"MEASURED {report['alignment']['frames_paired']} "
              f"paired frames")
        print(f"  PSNR-Y dB: {f['psnr_y_db']}")
        print(f"  SSIM-Y:    {f['ssim_y']}")
        print(f"  MAD-Y:     {f['mad_y']}")
        print(f"  PSNR-U/V:  {f['psnr_u_db']} / "
              f"{f['psnr_v_db']}")
        print(f"  identical frames: {f['identical_frames']}")
        print(f"  windows: {report['windows']}")
        print(f"  audio: {report['audio'].get('status')}")
        return finish(0)
    print(f"REFUSED: {report['refusal']}")
    return finish(1)


if __name__ == "__main__":
    raise SystemExit(main())
