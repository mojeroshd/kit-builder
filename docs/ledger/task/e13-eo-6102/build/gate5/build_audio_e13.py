#!/usr/bin/env python3
"""E13 GATE 5 (2026-12-03) — E12 script carried over unchanged in recipe — episode audio: narration + MUSIC ONLY. The -05 segment-audio machinery applied to the whole episode as ONE segment (one bed excerpt at the E5 offset, bed self-leveling, one constant solved gain, one-bus loudnorm, closed-loop REL solve, fail-closed final verification — all unchanged).

Change vs -04 (the ONLY audio change): BED SELF-LEVELING (owner
preference on the -04 samples: the approved level is right, but the
EBB track's own dynamics make it quiet in places and loud in others;
he asked for the track itself to be evened out, and approved the -04
version as the fallback if it cannot be done cleanly). The leveling
is computed from the BED ALONE — a slow gain ride on 15 s windows,
correction clamped to +/-4 dB, no narration-reactive element (no
follower, no ducking, no pumping). It is applied to the raw bed
BEFORE the -04 chain (closed-loop gain solve on the one-bus mastered
mix), so the delivered file still has to measure the approved ratio
REL -13.83 dB +/- 1, -14.5 LUFS +/- 0.5, TP <= -1 dBTP or the build
fails closed, exactly as in -04. The -04 docstring follows.


Changes vs -03 (mux/concat machinery unchanged):

(1) MUSIC — the owner rejected the -03 synthesized bed (audible but
    too loud and artificial-sounding) and the -02 sub-bass pad before
    it. He then calibrated levels by ear on three 5 s tests and
    APPROVED test v3 (test-e6-music-test-20261121-03): the real bank
    track "Density & Time" by EBB — the same track E5's shipped mix
    used — at the v3 level. -04 applies exactly that recipe:
      * bed = excerpts of the real EBB track, laid at the samples'
        episode times + 0.80 s (the offset measured on E5's shipped
        mix by cross-correlation), one excerpt per segment;
      * NO synthesized pad, NO arpeggio, NO envelope follower — one
        CONSTANT gain for the whole samples file;
      * the gain is solved in a CLOSED LOOP on the finished file so
        the APPROVED RATIO holds where the brief verifies it: pooled
        bed RMS over narration-inactive 50 ms windows minus pooled
        narration RMS over active windows (active = narration
        >= -50 dBFS) equals REL_V3 = -13.83 dB — the v3 relationship
        measured on the music test's decomposed components
        (v1 = N + B, v2 = N + B/2 exactly, so N = 2*v2 - v1 and
        B = 2*(v1 - v2); reconstruction corr 0.999998; v3 = N + B/6
        measured -13.83 dB by this same method; its decoded-mp4 gap
        RMS over the owner's measured 2.15-2.75 s window is
        -32.75 dBFS vs the reported -32.77).

(2) MASTERING — one bus, not per segment. The brief masters the
    finished mix "scaling both components together so the approved
    ratio is preserved"; the inherited per-segment loudnorm cannot
    do that. MEASURED on this material: per-segment loudnorm
    (dynamic) shifted the pooled ratio by +3.28 dB, per-segment
    linear loudnorm by +2.41 dB — the bed's energy sits mostly in
    SegC while the narration is spread evenly, so any per-segment
    gain difference lands directly in the pooled ratio, and dynamic
    riding lifts the gaps further. -04 therefore loudnorms the
    CONCATENATED mix once (I=-14.5, TP=-1.0, two-pass measured),
    and the bed gain iterates against the mastered file's measured
    ratio (<= 3 iterations, fail-closed) until the file itself sits
    at the approved ratio within +/-0.5 dB, -14.5 LUFS +/- 0.5,
    TP <= -1 dBTP. (A plain volume trim cannot reach the norm: it
    pushed TP to -0.78, and ffmpeg's alimiter did not catch the
    TP-setting peaks at any ceiling — loudnorm's true-peak stage
    lands TP at -1.00.)

Per segment this writes SegX-narr.wav and SegX-bed.wav (the stems
at the solved gain — the small-speaker gate's spectral checks run
on them; its ratio criterion runs on the finished mix via --mix),
SegX.mp4; plus mix-raw.wav / mix-mastered.wav and the concatenated
e6-pilot-samples.mp4. No sound effects. Narration is the sealed
flat master, untouched.
"""
import json
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path.home() / "workspace/studio-work"
WORK = ROOT / "runtime/e13/full-render/audio-work"
WORK.mkdir(parents=True, exist_ok=True)
MASTER = ROOT / "runtime/e13/full-render/audio-work/narration_padded.wav"
if not MASTER.exists():
    # Pad the sealed narration master (583.91 s) with silence to
    # the full timeline length (590.43 s incl. the EndCard hold).
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i",
                    str(ROOT / "runtime/e13/voice/narration_master.wav"),
                    "-af", "apad", "-t", "590.43", "-ac", "1", "-ar", "48000",
                    "-c:a", "pcm_s16le", str(MASTER)], check=True)
EBB_MP3 = ROOT / "runtime/e3/bank/EBB-Density-and-Time.mp3"
EBB_WAV = WORK / "ebb-48k.wav"
SR = 48000
_pilot_data = json.loads((ROOT / "front-projects/e13-eo-6102/06_FROZEN_PILOT/src/data.json").read_text())
SEGMENTS = [(sg["id"], sg["start"], sg["frames"]) for sg in _pilot_data["segments"]]
EBB_OFFSET_S = 0.80        # E5's shipped mix: track time = episode time + ~0.8 s
REL_V3_DB = -13.83         # approved ratio (see docstring)
LOUDNORM_TARGET = -14.5    # channel norm for -04 (brief: -14.5 LUFS +/- 0.5)


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True, stdin=subprocess.DEVNULL)


def decode_slice(src, start, dur, out):
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(dur), "-i", str(src),
         "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(out)])


def read_f32(path):
    raw = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def write_wav(path, x):
    pcm = np.clip(x, -1.0, 1.0)
    raw = (pcm * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(SR), "-ac", "1",
                    "-i", "-", "-c:a", "pcm_s16le", str(path)],
                   check=True, input=raw, capture_output=True)


def rms_db(x):
    return 10.0 * np.log10(np.mean(x ** 2) + 1e-12)


def pooled_rel(narr, bed_or_mix, bed_is_mix=False):
    """Approved-ratio measurement: 50 ms windows, active = narration
    window RMS >= -50 dBFS; pooled (bed or mix) RMS over inactive
    windows minus pooled narration RMS over active windows. On a
    mix, the active term is also measured on the mix (the bed's
    contribution there is ~0.2 dB at this ratio)."""
    hop = int(0.05 * SR)
    nh = len(narr) // hop
    nw = np.array([rms_db(narr[i * hop:(i + 1) * hop]) for i in range(nh)])
    bw = np.array([rms_db(bed_or_mix[i * hop:(i + 1) * hop]) for i in range(nh)])
    act = nw >= -50.0

    def pooled(w, m):
        return float(10 * np.log10(np.mean(10 ** (w[m] / 10.0))))
    other_act = pooled(bw, act) if bed_is_mix else pooled(nw, act)
    return pooled(bw, ~act) - other_act


def measure_loudness(path):
    check = subprocess.run(
        ["ffmpeg", "-y", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", check.stderr).group(0))
    return float(j["input_i"]), float(j["input_tp"])


def loudnorm_two_pass_wav(src, dst):
    """Measured loudnorm to I=-14.5, iterated (wav in/out). The raw
    mix's true peak already sits at -1.03, so every dB of loudness
    must come from loudnorm's limiting and one pass under-delivers
    (measured: -19.12 -> -15.41 -> -14.79 over two passes). Iterate
    the measured two-pass until |I - target| <= 0.25 (max 4 passes).
    TP target -1.3: loudnorm's own measurement of its output runs
    ~0.25 dB hot of the target, and the brief's ceiling is -1.0."""
    cur = src
    for k in range(4):
        probe = subprocess.run(
            ["ffmpeg", "-y", "-i", str(cur), "-af",
             "loudnorm=I=-14.5:TP=-1.8:LRA=11:print_format=json", "-f", "null", "-"],
            capture_output=True, text=True)
        meas = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", probe.stderr).group(0))
        args = (f"loudnorm=I={LOUDNORM_TARGET}:TP=-1.8:LRA=11:measured_I={meas['input_i']}"
                f":measured_TP={meas['input_tp']}:measured_LRA={meas['input_lra']}"
                f":measured_thresh={meas['input_thresh']}:offset={meas['target_offset']}")
        out = dst if k == 3 else Path(str(dst) + f".pass{k}.wav")
        run(["ffmpeg", "-y", "-v", "error", "-i", str(cur), "-af", args,
             "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out)])
        i_db, _ = measure_loudness(out)
        if abs(i_db - LOUDNORM_TARGET) <= 0.25:
            if out != dst:
                shutil.move(str(out), str(dst))
            return
        cur = out
    if cur != dst:
        shutil.move(str(cur), str(dst))


# ---- decode the EBB track once (48 kHz mono float) ----
if not EBB_WAV.exists():
    run(["ffmpeg", "-y", "-v", "error", "-i", str(EBB_MP3),
         "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(EBB_WAV)])

# ---- slices ----
slices = {}
for seg_id, start, frames in SEGMENTS:
    dur = frames / 30.0
    narr_w = WORK / f"{seg_id}-narr.wav"
    bedraw_w = WORK / f"{seg_id}-bedraw.wav"
    decode_slice(MASTER, start, dur, narr_w)
    decode_slice(EBB_WAV, start + EBB_OFFSET_S, dur, bedraw_w)
    narr = read_f32(narr_w)
    bed = read_f32(bedraw_w)
    n = min(len(narr), len(bed), int(dur * SR))
    slices[seg_id] = (start, frames, narr[:n], bed[:n])

narr_cat = np.concatenate([v[2] for v in slices.values()])
bed_cat = np.concatenate([v[3] for v in slices.values()])
seg_lens = {sid: len(v[2]) for sid, v in slices.items()}

# ---- bed self-leveling (iteration -05): even out the track's OWN
# dynamics. 50 ms window levels of the bed alone, smoothed over a
# 15 s moving average; the gain ride is (median smoothed level -
# smoothed level), clamped to +/-4 dB, interpolated per sample.
# Nothing in this computation looks at the narration.
def _win_db(x, hop):
    n = len(x) // hop
    return np.array([rms_db(x[i * hop:(i + 1) * hop]) for i in range(n)])

def _spread_db(x):
    w = _win_db(x, int(2.0 * SR))
    return round(float(np.percentile(w, 90) - np.percentile(w, 10)), 2)

_bed_raw_cat = bed_cat.copy()
_hop = int(0.05 * SR)
_bed_db = _win_db(bed_cat, _hop)
_win15 = int(15.0 / 0.05)
_pad = _win15 // 2
_padded = np.pad(_bed_db, _pad, mode="reflect")
_kernel = np.ones(_win15) / _win15
_smooth = np.convolve(_padded, _kernel, mode="valid")[:len(_bed_db)]
_target = float(np.median(_smooth))
_corr_db = np.clip(_target - _smooth, -4.0, 4.0)
_corr_full = np.repeat(_corr_db, _hop)
if len(_corr_full) < len(bed_cat):
    _corr_full = np.pad(_corr_full, (0, len(bed_cat) - len(_corr_full)), mode="edge")
bed_cat = bed_cat * (10 ** (_corr_full[:len(bed_cat)] / 20.0))
LEVELING = {
    "window_s": 15.0, "clamp_db": 4.0,
    "correction_min_db": round(float(_corr_db.min()), 2),
    "correction_max_db": round(float(_corr_db.max()), 2),
    "bed_2s_window_spread_p90_p10_db_before": _spread_db(_bed_raw_cat),
    "bed_2s_window_spread_p90_p10_db_after": _spread_db(bed_cat),
}
print("leveling:", LEVELING)
# write the leveled bed back into the per-segment slices (stems)
_pos = 0
for _sid in slices:
    _n = seg_lens[_sid]
    _st, _fr, _na, _be = slices[_sid]
    slices[_sid] = (_st, _fr, _na, bed_cat[_pos:_pos + _n])
    _pos += _n

# ---- closed-loop gain solve on the mastered concatenated mix ----
rel_raw = pooled_rel(narr_cat, bed_cat)
# initial guess: exact on the raw stems
hop = int(0.05 * SR)
nh = len(narr_cat) // hop
nw_ = np.array([rms_db(narr_cat[i * hop:(i + 1) * hop]) for i in range(nh)])
bw_ = np.array([rms_db(bed_cat[i * hop:(i + 1) * hop]) for i in range(nh)])
act_ = nw_ >= -50.0
_pooled = lambda w, m: float(10 * np.log10(np.mean(10 ** (w[m] / 10.0))))
gain_db = (_pooled(nw_, act_) + REL_V3_DB) - _pooled(bw_, ~act_)
print(f"EBB raw rel {rel_raw:.2f} dB; initial gain {gain_db:+.2f} dB")

iterations = []
mastered = None
for it in range(6):  # lab: E9's 3-iteration cap tuned to E9 material; the lab mix's loudnorm response contracts ~0.55x per step and needs ~4-5 (observed errors 7.79 -> 1.46 -> 0.83); convergence criteria unchanged, still fail-closed
    gain = 10 ** (gain_db / 20.0)
    mix = narr_cat + bed_cat * gain
    mix_raw_w = WORK / "mix-raw.wav"
    write_wav(mix_raw_w, mix)
    mastered_w = WORK / "mix-mastered.wav"
    loudnorm_two_pass_wav(mix_raw_w, mastered_w)
    mastered = read_f32(mastered_w)
    rel_file = pooled_rel(narr_cat, mastered[:len(narr_cat)], bed_is_mix=True)
    i_db, tp_db = measure_loudness(mastered_w)
    iterations.append({"iter": it + 1, "gain_db": round(gain_db, 2),
                        "rel_on_mastered_wav": round(rel_file, 2),
                        "lufs": i_db, "tp": tp_db})
    print(iterations[-1])
    if abs(rel_file - REL_V3_DB) <= 0.5 and abs(i_db - LOUDNORM_TARGET) <= 0.5 and tp_db <= -1.0:
        break
    gain_db -= (rel_file - REL_V3_DB)
else:
    raise SystemExit(f"gain solve FAILED to converge: {iterations}")

# ---- stems at the solved gain + per-segment mux + concat ----
report = {"music": {
    "track": "Density & Time — EBB (runtime/e3/bank/EBB-Density-and-Time.mp3)",
    "offset_s": EBB_OFFSET_S,
    "recipe": "bed self-leveling (bed alone, 15 s windows, +/-4 dB clamp) + constant gain, no follower, no synthesis",
    "leveling": LEVELING,
    "approved_rel_db": REL_V3_DB, "raw_rel_db": round(rel_raw, 2),
    "gain_iterations": iterations,
    "solved_gain_db": iterations[-1]["gain_db"],
    "rel_on_stems_at_solved_gain": round(pooled_rel(narr_cat, bed_cat * (10 ** (iterations[-1]["gain_db"] / 20.0))), 2),
}}
# ---- stems at the solved gain (per-segment mastered audio kept
# for the full render's mux) ----
pos = 0
for seg_id, start, frames in SEGMENTS:
    n = seg_lens[seg_id]
    bed_seg = slices[seg_id][3] * (10 ** (iterations[-1]["gain_db"] / 20.0))
    write_wav(WORK / f"{seg_id}-bed.wav", bed_seg)
    seg_audio = WORK / f"{seg_id}-audio.wav"
    write_wav(seg_audio, mastered[pos:pos + n])
    pos += n
    report[seg_id] = {"window_s": [start, round(start + frames / 30.0, 3)], "frames": frames}
    print(seg_id, report[seg_id])

# ---- verify the mastered mix itself (fail closed) ----
rel_final = pooled_rel(narr_cat, mastered[:len(narr_cat)], bed_is_mix=True)
i_db, tp_db = measure_loudness(WORK / "mix-mastered.wav")
report["master"] = {"lufs": i_db, "true_peak_dbtp": tp_db, "target_lufs": LOUDNORM_TARGET,
                    "rel_on_mastered_wav_db": round(rel_final, 2),
                    "rel_delta_vs_approved": round(rel_final - REL_V3_DB, 2)}
print("master:", report["master"])
if not (abs(i_db - LOUDNORM_TARGET) <= 0.5 and tp_db <= -1.0 and abs(rel_final - REL_V3_DB) <= 1.0):
    raise SystemExit(f"master verification FAILED: {report['master']}")
(WORK / "audio-report.json").write_text(json.dumps(report, indent=1) + "\n")
print("mix:", WORK / "mix-mastered.wav")
