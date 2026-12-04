#!/usr/bin/env python3
"""E14 Gate 4 samples — the D12 MEASURED deliverable (stage entries
dated >= 2026-12-04): three ~20-second excerpts (beginning, middle,
end) at 960x540, 30 fps, ~60 s total, muxed with the episode's FULL
MIX for the matching windows (narration + music bed). The
scene_sample record declares the file by SHA-256 with its
resolution/fps/frames/duration/episode duration and the three
excerpt windows; the gate probes the file against the declaration.

Windows (episode time) — RE-CUT 2026-12-04 (D12 cure; the first
cut's seal was refused: its middle window 226.012-246.012 did not
cover the episode midpoint and its end window ended at 645.045,
not at the episode end):
  beginning  ep 0.000-20.000      SegA frames 0-599
  middle     ep 315.112-335.178   SegB frames 2936-3537 (602 fr):
             both edges snapped to cue boundaries — the start is
             E14_43's first frame = cue E14_059's start, the end
             is E14_45's last frame = cue E14_062's end — and the
             window covers the episode midpoint (325.775 s of
              651.55). No sentence is cut at either seam.
  end        ep 631.545-651.545   SegC frames 5884-6483 (600 fr):
             the segment's last 600 frames, ending at the episode
             end and including the silent EndCard (E14_76). No cue
             boundary falls inside the start range D12 leaves for
             this window (cue E14_116 spans 630.101-632.421), so
             the start edge is the frame-exact 631.545; the map
             below names the partial cue honestly. The narration
             master ends at 645.05; the window's remaining audio
             is the bed alone under the silent EndCard.

Audio — OWNER FIX ROUND 2026-12-04: the first sealed cut carried
the narration ONLY, and the owner, judging the sample by ear,
could not hear the music (his finding 1). Samples carry the FULL
MIX from now on. The mix is the episode's own recipe (the E13
Gate 5 audio build, unchanged): the real EBB track "Density &
Time" laid at episode time + 0.80 s (the offset measured on E5's
shipped mix), bed self-leveling computed from the bed alone over
the whole episode (15 s windows, correction clamped to +/-4 dB,
no narration-reactive element), ONE constant gain solved in a
closed loop on the full-episode mix so the mastered episode
measures the approved ratio REL -13.83 dB (pooled bed RMS over
narration-inactive 50 ms windows minus pooled narration RMS over
active windows), one-bus loudnorm to -14.5 LUFS, TP <= -1 dBTP —
fail-closed verification on the mastered episode mix, then the
same measurements re-run on the decoded samples file itself.
(The solve runs on the episode, not on the concatenated windows:
measured 2026-12-04, the recipe's loudnorm under-delivers on
60 s of material and the window-domain solve does not converge;
the windows are sliced from the mastered episode, so the sample
carries the exact Gate 5 audio.)
"""
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path.home() / "workspace/studio-work"
PILOT = ROOT / "front-projects/e14-panic-1893/06_FROZEN_PILOT"
WORK = ROOT / "runtime/e14/samples"
WORK.mkdir(parents=True, exist_ok=True)
REMOTION = PILOT / "node_modules/.bin/remotion"
NARRATION = ROOT / "runtime/e14/voice/narration_master.wav"
SHOTLIST = ROOT / "kit-wt-e14/docs/ledger/task/e14-panic-1893/shotlist.json"
CUES = ROOT / "runtime/e14/scenes/cues.json"
DATA = PILOT / "src/data.json"
EBB_MP3 = ROOT / "runtime/e3/bank/EBB-Density-and-Time.mp3"
EBB_WAV = WORK / "ebb-48k.wav"
EPISODE_S = 651.55
EBB_OFFSET_S = 0.80        # E5's shipped mix: track time = episode time + ~0.8 s
REL_V3_DB = -13.83         # approved ratio (owner-calibrated, E13 recipe)
LOUDNORM_TARGET = -14.5    # channel norm
SR = 48000
FPS = 30

# (label, segment, first frame, last frame) — see docstring.
PLAN = [("beginning", "SegA", 0, 599),
        ("middle", "SegB", 2936, 3537),
        ("end", "SegC", 5884, 6483)]


def run(cmd, **kw):
    subprocess.run(cmd, check=True, capture_output=True, text=True,
                   stdin=subprocess.DEVNULL, **kw)


def decode_slice(src, start, dur, out):
    run(["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-t", str(dur),
         "-i", str(src), "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le",
         str(out)])


def read_f32(path):
    raw = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(path),
                          "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)


def write_wav(path, x):
    pcm = np.clip(x, -1.0, 1.0)
    raw = (pcm * 32767).astype(np.int16).tobytes()
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le",
                    "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "pcm_s16le", str(path)],
                   check=True, input=raw, capture_output=True)


def rms_db(x):
    return 10.0 * np.log10(np.mean(x ** 2) + 1e-12)


def pooled_rel(narr, bed_or_mix, bed_is_mix=False):
    """The approved-ratio measurement (E13 recipe, verbatim):
    50 ms windows, active = narration window RMS >= -50 dBFS;
    pooled (bed or mix) RMS over inactive windows minus pooled
    narration RMS over active windows."""
    hop = int(0.05 * SR)
    nh = len(narr) // hop
    nw = np.array([rms_db(narr[i * hop:(i + 1) * hop]) for i in range(nh)])
    bw = np.array([rms_db(bed_or_mix[i * hop:(i + 1) * hop])
                   for i in range(nh)])
    act = nw >= -50.0

    def pooled(w, m):
        return float(10 * np.log10(np.mean(10 ** (w[m] / 10.0))))
    other_act = pooled(bw, act) if bed_is_mix else pooled(nw, act)
    return pooled(bw, ~act) - other_act


def measure_loudness(path):
    check = subprocess.run(
        ["ffmpeg", "-y", "-i", str(path), "-af",
         "loudnorm=print_format=json", "-f", "null", "-"],
        capture_output=True, text=True)
    j = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",
                             check.stderr).group(0))
    return float(j["input_i"]), float(j["input_tp"])


def loudnorm_two_pass_wav(src, dst):
    """Measured loudnorm to I=-14.5, iterated (E13 recipe)."""
    cur = src
    for k in range(4):
        probe = subprocess.run(
            ["ffmpeg", "-y", "-i", str(cur), "-af",
             "loudnorm=I=-14.5:TP=-1.8:LRA=11:print_format=json",
             "-f", "null", "-"], capture_output=True, text=True)
        meas = json.loads(re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",
                                    probe.stderr).group(0))
        args = (f"loudnorm=I={LOUDNORM_TARGET}:TP=-1.8:LRA=11"
                f":measured_I={meas['input_i']}"
                f":measured_TP={meas['input_tp']}"
                f":measured_LRA={meas['input_lra']}"
                f":measured_thresh={meas['input_thresh']}"
                f":offset={meas['target_offset']}")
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


def main():
    shotlist = json.loads(SHOTLIST.read_text())
    digest = hashlib.sha256(NARRATION.read_bytes()).hexdigest()
    if digest != shotlist["master_sha256"]:
        raise SystemExit(f"narration master sha mismatch: {digest} != "
                         f"{shotlist['master_sha256']}")
    data = json.loads(DATA.read_text())
    segs = {s["id"]: s for s in data["segments"]}
    cues = json.loads(CUES.read_text())["spans"]
    shots = {s["shot_id"]: s for s in shotlist["shots"]}

    resolved = []
    for name, seg_id, f0, f1 in PLAN:
        seg = segs[seg_id]
        t0 = seg["start"] + f0 / FPS
        t1 = seg["start"] + (f1 + 1) / FPS
        present = []
        for w in seg["shots"]:
            if w["from"] <= f1 and w["from"] + w["durFrames"] - 1 >= f0:
                present.append(w["shot"]["shot_id"])
        resolved.append((name, seg_id, f0, f1, t0, t1, present))

    # ---- excerpt map first (before any review exists) ----
    lines = ["# E14 samples — excerpt map (built from the sealed "
             "shotlist BEFORE any video review)",
             "",
             "Sample file: e14-samples.mp4 = three excerpts "
             "(beginning, middle, end) at 960x540, 30 fps, with "
             "the episode's FULL MIX (narration + the EBB music "
             "bed at the approved REL -13.83 dB, self-leveled, "
             "the Gate 5 recipe — owner fix round 2026-12-04: "
             "the first cut carried narration only and the owner "
             "could not hear the music). A timed cold-review "
             "finding naming content absent from this map is "
             "rejected outright.", ""]
    offset = 0.0
    for name, seg_id, f0, f1, t0, t1, present in resolved:
        dur = (f1 - f0 + 1) / FPS
        lines.append(f"## {name}: sample {offset:.2f}-{offset + dur:.2f}s "
                     f"= episode {t0:.3f}-{t1:.3f}s ({seg_id} frames "
                     f"{f0}-{f1})")
        for sid in present:
            s = shots[sid]
            lines.append(f"- {sid} ({s['template']}) episode "
                         f"{s['start']:.2f}-{s['end']:.2f}s")
        for c in cues:
            if c["span_start"] < t1 - 1e-9 and c["span_end"] > t0 + 1e-9:
                whole = c["span_start"] >= t0 - 1 / FPS \
                    and c["span_end"] <= t1 + 1 / FPS
                overlap = min(c["span_end"], t1) \
                    - max(c["span_start"], t0)
                if whole:
                    tag = ""
                elif overlap < 1 / FPS:
                    tag = " (sub-frame edge touch only)"
                else:
                    tag = " (partial)"
                lines.append(f"  - cue {c['id']} episode "
                             f"{c['span_start']:.3f}-{c['span_end']:.3f}s"
                             + tag
                             + f": {c['text']}")
        lines.append("")
        offset += dur
    (WORK / "excerpt-map.md").write_text("\n".join(lines))
    print("excerpt map written", flush=True)

    # ---- audio: the episode's full mix for the three windows ----
    if not EBB_WAV.exists():
        run(["ffmpeg", "-y", "-v", "error", "-i", str(EBB_MP3),
             "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le",
             str(EBB_WAV)])
    n_ep = int(round(EPISODE_S * SR))
    narr_full_w = WORK / "mix-narr-full.wav"
    decode_slice(NARRATION, 0, EPISODE_S, narr_full_w)
    narr_full = read_f32(narr_full_w)
    narr_full = np.pad(narr_full, (0, max(0, n_ep - len(narr_full))))[:n_ep]
    bed_full_w = WORK / "mix-bed-full.wav"
    decode_slice(EBB_WAV, EBB_OFFSET_S, EPISODE_S, bed_full_w)
    bed_full = read_f32(bed_full_w)
    bed_full = np.pad(bed_full, (0, max(0, n_ep - len(bed_full))))[:n_ep]

    # bed self-leveling over the whole episode (bed alone, E13 -05)
    def _win_db(x, hop):
        n = len(x) // hop
        return np.array([rms_db(x[i * hop:(i + 1) * hop])
                         for i in range(n)])
    _hop = int(0.05 * SR)
    _bed_db = _win_db(bed_full, _hop)
    _win15 = int(15.0 / 0.05)
    _pad = _win15 // 2
    _padded = np.pad(_bed_db, _pad, mode="reflect")
    _kernel = np.ones(_win15) / _win15
    _smooth = np.convolve(_padded, _kernel, mode="valid")[:len(_bed_db)]
    _target = float(np.median(_smooth))
    _corr_db = np.clip(_target - _smooth, -4.0, 4.0)
    _corr_full = np.repeat(_corr_db, _hop)
    if len(_corr_full) < len(bed_full):
        _corr_full = np.pad(_corr_full,
                            (0, len(bed_full) - len(_corr_full)),
                            mode="edge")
    bed_full = bed_full * (10 ** (_corr_full[:len(bed_full)] / 20.0))
    leveling = {"window_s": 15.0, "clamp_db": 4.0,
                "correction_min_db": round(float(_corr_db.min()), 2),
                "correction_max_db": round(float(_corr_db.max()), 2)}
    print("leveling:", leveling, flush=True)

    # Closed-loop gain solve on the FULL-EPISODE mix (owner fix
    # round, second pass): the E13 recipe is tuned on episode-length
    # material — on the 60 s concatenated windows its measured
    # loudnorm under-delivers ~0.5 dB per pass and the solve
    # oscillates without converging (measured 2026-12-04: LUFS
    # stuck at -15.4 after 6 iterations). Solving on the episode
    # stems is also the more faithful sample: the windows are then
    # sliced from the mastered episode mix itself — the exact audio
    # Gate 5 will ship.
    narr_cat = narr_full
    bed_cat = bed_full

    # closed-loop gain solve on the mastered episode mix
    hop = int(0.05 * SR)
    nh = len(narr_cat) // hop
    nw_ = np.array([rms_db(narr_cat[i * hop:(i + 1) * hop])
                    for i in range(nh)])
    bw_ = np.array([rms_db(bed_cat[i * hop:(i + 1) * hop])
                    for i in range(nh)])
    act_ = nw_ >= -50.0
    _pooled = lambda w, m: float(  # noqa: E731
        10 * np.log10(np.mean(10 ** (w[m] / 10.0))))
    gain_db = (_pooled(nw_, act_) + REL_V3_DB) - _pooled(bw_, ~act_)
    print(f"initial gain {gain_db:+.2f} dB", flush=True)
    iterations = []
    mastered = None
    for it in range(6):
        gain = 10 ** (gain_db / 20.0)
        mix_raw_w = WORK / "mix-raw.wav"
        write_wav(mix_raw_w, narr_cat + bed_cat * gain)
        mastered_w = WORK / "mix-mastered.wav"
        loudnorm_two_pass_wav(mix_raw_w, mastered_w)
        mastered = read_f32(mastered_w)
        rel_file = pooled_rel(narr_cat, mastered[:len(narr_cat)],
                              bed_is_mix=True)
        i_db, tp_db = measure_loudness(mastered_w)
        iterations.append({"iter": it + 1, "gain_db": round(gain_db, 2),
                           "rel_on_mastered_wav": round(rel_file, 2),
                           "lufs": i_db, "tp": tp_db})
        print(iterations[-1], flush=True)
        if abs(rel_file - REL_V3_DB) <= 0.5 \
                and abs(i_db - LOUDNORM_TARGET) <= 0.5 and tp_db <= -1.0:
            break
        gain_db -= (rel_file - REL_V3_DB)
    else:
        raise SystemExit(f"gain solve FAILED to converge: {iterations}")

    # split the mastered EPISODE mix into the window audio files
    win_slices = []
    for name, seg_id, f0, f1, t0, t1, present in resolved:
        a, b = int(round(t0 * SR)), int(round(t1 * SR))
        win_slices.append((name, b - a))
    pos = 0
    win_audio = {}
    for (name, seg_id, f0, f1, t0, t1, present), (_, n) in zip(
            resolved, win_slices):
        a = int(round(t0 * SR))
        aw = WORK / f"sample-{name}-audio.wav"
        write_wav(aw, mastered[a:a + n])
        win_audio[name] = aw

    # ---- video parts (video only) + single audio encode ----
    # The audio is encoded ONCE over the whole samples file
    # (owner fix round, measured 2026-12-04): per-part AAC encodes
    # cold-start at each window — the middle window opens on a hot
    # narration transient and its encode overshot to +0.46 dBTP
    # from a -1.80 dBTP master. One continuous encode keeps the
    # encoder warm and the delivered file sample-true to the
    # mastered episode slices.
    vparts = []
    for name, seg_id, f0, f1, t0, t1, present in resolved:
        vid = WORK / f"sample-{name}-video.mp4"
        if not vid.exists():
            run([str(REMOTION), "render", seg_id, str(vid),
                 "--frames", f"{f0}-{f1}", "--log", "error"], cwd=PILOT)
        vparts.append(vid)
        print(name, "video ready", flush=True)

    vconcat = WORK / "vconcat.txt"
    vconcat.write_text("".join(f"file '{p}'\n" for p in vparts))
    samples_video = WORK / "samples-video.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
         "-i", str(vconcat), "-c", "copy", str(samples_video)])
    win_mix = np.concatenate([
        mastered[int(round(t0 * SR)):int(round(t1 * SR))]
        for name, seg_id, f0, f1, t0, t1, present in resolved])
    samples_audio = WORK / "samples-audio.wav"
    write_wav(samples_audio, win_mix)
    samples = WORK / "e14-samples.mp4"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(samples_video),
         "-i", str(samples_audio), "-map", "0:v:0", "-map", "1:a:0",
         "-vf", "scale=960:540", "-c:v", "libx264", "-crf", "20",
         "-preset", "medium", "-c:a", "aac", "-b:a", "160k",
         "-movflags", "+faststart", str(samples)])
    probe = subprocess.run(
        ["ffprobe", "-v", "error",
         "-show_entries", "stream=codec_type,codec_name,width,height,"
         "r_frame_rate,nb_frames",
         "-show_entries", "format=duration,size", "-of", "json",
         str(samples)], capture_output=True, text=True).stdout
    print(probe, flush=True)
    sha = hashlib.sha256(samples.read_bytes()).hexdigest()
    print("sha256:", sha, "size:", samples.stat().st_size, flush=True)

    # ---- verify the delivered file itself (decoded audio) ----
    dec_w = WORK / "samples-decoded.wav"
    run(["ffmpeg", "-y", "-v", "error", "-i", str(samples),
         "-ac", "1", "-ar", str(SR), "-c:a", "pcm_f32le", str(dec_w)])
    dec = read_f32(dec_w)
    win_narr = np.concatenate([
        narr_full[int(round(t0 * SR)):int(round(t1 * SR))]
        for name, seg_id, f0, f1, t0, t1, present in resolved])
    # Fidelity verification of the delivered file (owner fix round,
    # measured 2026-12-04): the episode master's REL/LUFS are the
    # binding mix statistics (verified in the solve above). An
    # excerpt's pooled REL is a property of the excerpt's window
    # population, NOT of the mix — the three D12 windows measure
    # -28.25 / -15.50 / -5.29 individually and -8.19 concatenated,
    # on the master slices themselves. So the delivered file is
    # verified as a faithful copy of the mastered slices: decoded
    # REL vs slice REL, per-window RMS agreement, TP ceiling.
    rel_slices = pooled_rel(win_narr, win_mix[:len(win_narr)],
                            bed_is_mix=True)
    n = min(len(dec), len(win_narr))
    rel_dec = pooled_rel(win_narr[:n], dec[:n], bed_is_mix=True)
    win_rms = []
    pos = 0
    for (name, seg_id, f0, f1, t0, t1, present), (_, n_s) in zip(
            resolved, win_slices):
        seg_m = win_mix[pos:pos + n_s]
        seg_d = dec[pos:pos + n_s]
        win_rms.append({
            "window": name,
            "master_rms_db": round(rms_db(seg_m), 2),
            "decoded_rms_db": round(rms_db(seg_d), 2)})
        pos += n_s
    i_dec, tp_dec = measure_loudness(samples)
    report = {
        "music": {
            "track": "Density & Time — EBB "
                     "(runtime/e3/bank/EBB-Density-and-Time.mp3)",
            "offset_s": EBB_OFFSET_S,
            "recipe": "bed self-leveling (bed alone, whole episode, "
                      "15 s windows, +/-4 dB clamp) + one constant "
                      "gain, closed-loop solved on the full-episode "
                      "mix; one-bus loudnorm (E13 Gate 5 recipe, "
                      "unchanged); the three windows are sliced from "
                      "the mastered episode mix",
            "leveling": leveling,
            "approved_rel_db": REL_V3_DB,
            "gain_iterations": iterations,
            "solved_gain_db": iterations[-1]["gain_db"],
        },
        "mastered_episode_mix_wav": {
            "rel_db": round(pooled_rel(narr_full,
                                       mastered[:len(narr_full)],
                                       bed_is_mix=True), 2),
            "lufs": iterations[-1]["lufs"], "tp_dbtp": iterations[-1]["tp"],
        },
        "delivered_file": {
            "file": "e14-samples.mp4", "sha256": sha,
            "size_bytes": samples.stat().st_size,
            "rel_db_on_decoded_audio": round(rel_dec, 2),
            "rel_db_on_master_slices": round(rel_slices, 2),
            "window_rms_master_vs_decoded": win_rms,
            "lufs_excerpt_measured": i_dec, "tp_dbtp": tp_dec,
        },
    }
    (WORK / "audio-verification.json").write_text(
        json.dumps(report, indent=1) + "\n")
    print(json.dumps(report["delivered_file"], indent=1), flush=True)
    rms_ok = all(abs(w["master_rms_db"] - w["decoded_rms_db"]) <= 0.25
                 for w in win_rms)
    if not (abs(rel_dec - rel_slices) <= 0.25 and rms_ok
            and tp_dec <= -1.0):
        raise SystemExit(f"delivered-file verification FAILED: "
                         f"{report['delivered_file']}")
    print("SAMPLES DONE", flush=True)


if __name__ == "__main__":
    sys.exit(main())
