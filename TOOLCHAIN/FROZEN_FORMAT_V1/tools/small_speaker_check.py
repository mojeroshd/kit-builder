#!/usr/bin/env python3
"""Small-speaker music check — Frozen Format pilot iteration -03.

WHY THIS GATE EXISTS: the -01/-02 music bed measured fine on meters
(final-file gap RMS -24 dBFS) and an AI reviewer analysing the digital
signal heard it, yet the owner heard NOTHING on his speakers — three
times. Root cause (measured): the in-house pad's energy sat below
180 Hz (98.5% of the raw bed's energy < 100 Hz); laptop/phone
speakers cannot reproduce that band, so the music physically never
reached his ears. Full-band meters are spectrum-blind; this gate is
not. It simulates a small-speaker playback chain on the MIX STEMS and
measures whether the bed is actually present in narration gaps there.

Simulation chain (per the vetted external consultation recorded in
docs/FROZEN_FORMAT_V1.md): mono sum, double high-pass at 250 Hz
(24 dB/oct total), presence EQ +3 dB @ 2.5 kHz, low-pass 11 kHz.

PASS criteria (ALL must hold):
  * band loss (bed RMS after the chain vs before, dB) >= -6 dB
  * mono-sum loss >= -3 dB (0 dB by construction for a mono pipeline)
  * L/R correlation > +0.3 (1.0 by construction for mono)
  * >= 90% of narration gaps >= 0.7 s (first 150 ms of each gap
    skipped — forward masking) measure the bed at >= -12 dB relative
    to the narration level, both on the simulated stems
  * recovery: in >= 90% of those gaps the bed reaches within 3 dB of
    its gap level <= 300 ms after speech offset

Levels are RMS-based (reported as dB rel); the thresholds are
reasoned starting points, NOT validated standards — the owner's ear
on the delivered samples is the final calibration (see the method
doc). Run on the -02 stems this check MUST FAIL; on -03 it passes.

Usage:
  small_speaker_check.py --narration NARR.wav --bed BED.wav [--label X]
Both stems must be the exact tracks that were mixed (the bed stem is
the follower-applied bed), same length, any sample rate (ffmpeg
normalizes to 48 kHz mono/stereo PCM for measurement).
Exit 0 = PASS, 1 = FAIL.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np

SR = 48000
WIN = int(0.05 * SR)  # 50 ms measurement windows


def load_wav(path: Path, workdir: Path, name: str, filt: str | None) -> np.ndarray:
    """Decode to float array shaped (n, ch) at 48 kHz via ffmpeg."""
    out = workdir / f"{name}.wav"
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(path)]
    if filt:
        cmd += ["-af", filt]
    cmd += ["-ar", str(SR), "-c:a", "pcm_s16le", str(out)]
    subprocess.run(cmd, check=True, stdin=subprocess.DEVNULL)
    import wave
    with wave.open(str(out), "rb") as w:
        ch = w.getnchannels()
        n = w.getnframes()
        raw = w.readframes(n)
    a = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    return a.reshape(-1, ch)


def rms_db(x: np.ndarray) -> float:
    if x.size == 0:
        return float("-inf")
    r = float(np.sqrt(np.mean(x ** 2)))
    return 20 * np.log10(r) if r > 0 else float("-inf")


def win_rms_db(x: np.ndarray) -> np.ndarray:
    n = len(x) // WIN
    if n == 0:
        return np.array([])
    a = x[: n * WIN].reshape(n, WIN)
    r = np.sqrt(np.mean(a ** 2, axis=1))
    return np.where(r > 0, 20 * np.log10(np.maximum(r, 1e-12)), -240.0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--narration", required=True)
    ap.add_argument("--bed", required=True)
    ap.add_argument("--label", default="mix")
    ap.add_argument("--json-out")
    args = ap.parse_args()

    with tempfile.TemporaryDirectory() as td:
        work = Path(td)
        narr = load_wav(Path(args.narration), work, "narr", None)
        bed = load_wav(Path(args.bed), work, "bed", None)
        chain = "highpass=f=250,highpass=f=250,equalizer=f=2500:width_type=o:width=1:g=3,lowpass=f=11000"
        bed_sim = load_wav(Path(args.bed), work, "bedsim", chain)
        narr_sim = load_wav(Path(args.narration), work, "narrsim", chain)

    # --- channel metrics on the raw bed ---
    if bed.shape[1] >= 2:
        l, r = bed[:, 0], bed[:, 1]
        mono = (l + r) / 2.0
        mono_loss = rms_db(mono) - rms_db(bed)
        denom = float(np.sqrt(np.mean(l ** 2) * np.mean(r ** 2)))
        corr = float(np.mean(l * r) / denom) if denom > 0 else 1.0
    else:
        mono_loss = 0.0
        corr = 1.0
    bed_mono = bed.mean(axis=1)
    bed_sim_mono = bed_sim.mean(axis=1)
    narr_mono = narr.mean(axis=1)
    narr_sim_mono = narr_sim.mean(axis=1)
    band_loss = rms_db(bed_sim_mono) - rms_db(bed_mono)

    # --- gap analysis on the simulated stems ---
    narr_w = win_rms_db(narr_sim_mono)
    bed_w = win_rms_db(bed_sim_mono)
    active = narr_w >= -38.0
    narr_level = float(np.median(narr_w[active])) if active.any() else float("nan")
    # gaps: runs of inactive windows >= 0.7 s
    gaps = []
    i = 0
    while i < len(active):
        if not active[i]:
            j = i
            while j < len(active) and not active[j]:
                j += 1
            if (j - i) * 0.05 >= 0.7:
                gaps.append((i, j))
            i = j
        else:
            i += 1
    gap_stats = []
    for (a, b) in gaps:
        skip = 3  # first 150 ms: forward masking
        seg = bed_w[a + skip:b]
        if seg.size == 0:
            continue
        level = float(np.median(seg))
        # recovery: first window reaching within 3 dB of the gap level
        rec = None
        for k in range(a, b):
            if bed_w[k] >= level - 3.0:
                rec = (k - a) * 0.05
                break
        gap_stats.append({"start_s": round(a * 0.05, 2),
                          "dur_s": round((b - a) * 0.05, 2),
                          "bed_db_rel": round(level - narr_level, 2),
                          "recovery_s": None if rec is None else round(rec, 3)})
    rels = [g["bed_db_rel"] for g in gap_stats]
    recs = [g["recovery_s"] for g in gap_stats if g["recovery_s"] is not None]
    frac_present = (sum(1 for x in rels if x >= -12.0) / len(rels)) if rels else 0.0
    frac_recovered = (sum(1 for x in recs if x <= 0.300) / len(gap_stats)) if gap_stats else 0.0

    checks = {
        "band_loss_db >= -6": round(band_loss, 2),
        "mono_sum_loss_db >= -3": round(mono_loss, 2),
        "lr_correlation > 0.3": round(corr, 3),
        "gaps_>=0.7s": len(gap_stats),
        "frac_gaps_bed >= -12 dB rel >= 0.90": round(frac_present, 3),
        "frac_gaps_recovery <= 300 ms >= 0.90": round(frac_recovered, 3),
    }
    ok = bool(band_loss >= -6.0 and mono_loss >= -3.0 and corr > 0.3
              and frac_present >= 0.90 and frac_recovered >= 0.90 and len(gap_stats) > 0)
    report = {"label": args.label, "pass": ok, "checks": checks,
              "narration_level_db_sim": round(narr_level, 2),
              "gap_median_bed_db_rel": round(float(np.median(rels)), 2) if rels else None,
              "gaps": gap_stats}
    print(json.dumps(report, indent=1))
    print(f"SMALL-SPEAKER CHECK [{args.label}]: {'PASS' if ok else 'FAIL'}")
    if args.json_out:
        Path(args.json_out).write_text(json.dumps(report, indent=1), encoding="utf-8")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
