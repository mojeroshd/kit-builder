#!/usr/bin/env python3
"""FROZEN FORMAT v1 — final-file backstop gates (fail-closed, no
adjudication). Run on the FINAL encoded file before any delivery.
Every enforced value comes from the ONE deliverable spec
(src/deliverable-spec.json, v2.11 Batch 13 W5) — this file
carries no verdict literals:

  * frame_count: decoded video frame count == planned (exact)
  * av_parity:   audio vs video duration within the spec bound
  * silence:     no silence run >= the spec run length
  * black:       ANY black event >= the spec length is a FAIL —
                 detector output is never explained away
                 (owner ruling after E6 -02)
  * loudness:    integrated loudness inside the spec band
                 (OQ-9) and true peak at/under the spec ceiling
                 (OQ-11 item 2)
  * media:       the OQ-11 item 1 contract — codec/profile/
                 level/pix_fmt/field order (progressive,
                 Batch 14)/geometry/fps/BT.709 trio, the
                 whole-file average video bitrate floor, the
                 audio contract, faststart, no edit lists
  * flash:       the OQ-11 item 5 operational check
                 (tools/flash_check.py, both legs)

Usage: python3 tools/final_gates.py <file.mp4> --plan-frames N
       [--spec deliverable-spec.json]
"""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SPEC = HERE.parent / "src" / "deliverable-spec.json"

sys.path.insert(0, str(HERE))
import deliverable_spec  # noqa: E402

CHECK_IDS = ("frame_count", "av_parity", "silence", "black",
             "loudness", "media", "flash")


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def _probe_json(result, fails, label):
    """Parse an ffprobe JSON result, failing closed on any
    defect (audit 2026-11-22, finding 9): a detector that
    could not measure must never certify absence."""
    if result.returncode != 0:
        fails.append(f"{label}: ffprobe exited "
                     f"{result.returncode}; measurement "
                     f"unavailable, failing closed")
        return None
    try:
        return json.loads(result.stdout)
    except ValueError:
        fails.append(f"{label}: ffprobe output unparseable; "
                     f"measurement unavailable, failing closed")
        return None


def load_spec(path):
    """The spec, via the ONE shared loader
    (tools/deliverable_spec.py, v2.11 Batch 15): values
    are validated (no NaN/Infinity leaves, no duplicate
    keys), the core groups are present, and the media
    key set is hard-read (Batch 14, Hark H8 — a deleted
    key fails the LOAD, never silently drops its leg)."""
    return deliverable_spec.load_spec(path)


def _box_header(data, pos, container_end):
    """One box header at `pos`: (type, size, header_len).
    Only the 16 header bytes of `data` at `pos` are read;
    `container_end` is the absolute end of the containing
    region (a byte length for in-memory data, the file
    size for the top-level walk). Box sizes are
    validated BY RULE (v2.11 Batch 15, Hark G): a size
    in 2..7 is not a sentinel and not a box — the
    pre-fix walk seeked BACKWARD on it and chewed the
    file as garbage (measured: 3.35M phantom boxes over
    a 16 MiB crafted tail); a size smaller than its own
    header, a largesize below 16, or a box running past
    its container all fail the walk closed."""
    if pos + 8 > container_end:
        raise ValueError(
            f"box header at {pos} overruns its container "
            f"(ends {container_end})")
    size, typ = struct.unpack(">I4s", data[pos:pos + 8])
    typ = typ.decode("latin1")
    if size == 1:
        if pos + 16 > container_end:
            raise ValueError(
                f"largesize box at {pos} overruns its "
                "container")
        size = struct.unpack(">Q", data[pos + 8:pos + 16])[0]
        hdr = 16
        if size < 16:
            raise ValueError(
                f"box at {pos} declares largesize {size} "
                "(< 16) — not a box")
    elif size == 0:
        size = container_end - pos
        hdr = 8
    else:
        hdr = 8
        if size < 8:
            raise ValueError(
                f"box at {pos} declares size {size} "
                "(2..7 is neither a sentinel nor a box) "
                "— refusing the size by rule")
    if size < hdr or pos + size > container_end:
        raise ValueError(
            f"box {typ!r} at {pos} declares size {size} "
            f"outside its container (ends {container_end})")
    return typ, size, hdr


_CONTAINER_BOXES = {"moov", "trak", "edts", "mdia",
                    "minf", "stbl", "udta", "meta"}


def _find_box(data, start, end, target, depth=0):
    """Whether a box of type `target` exists as a BOX
    (a header at a box boundary) anywhere in the box
    tree data[start:end] — the parsed replacement for
    the pre-fix substring scan, which a title containing
    'elst' tripped and a 64 MiB scan cap blinded
    (v2.11 Batch 15, Hark G). Container boxes are
    descended into; `meta` carries 4 bytes of
    version/flags before its children."""
    if depth > 8:
        raise ValueError("box tree deeper than 8 levels")
    pos = start
    while pos < end:
        typ, size, hdr = _box_header(data, pos, end)
        body = pos + hdr
        if typ == target:
            return True
        if typ in _CONTAINER_BOXES:
            inner = body + 4 if typ == "meta" else body
            if _find_box(data, inner, pos + size,
                         target, depth + 1):
                return True
        pos += size
    return False


MOOV_READ_CAP = 512 * 1024 * 1024


def box_walk(path):
    """Top-level MP4 box walk. Returns (order,
    moov_bytes or None): the box types in order and the
    FULL moov payload for the parsed edit-list check —
    no scan cap (the pre-fix 64 MiB cap let a real elst
    beyond it pass unseen); a moov beyond the read cap
    fails closed instead of being prefix-scanned."""
    order = []
    moov = None
    size_total = Path(path).stat().st_size
    with open(path, "rb") as fh:
        pos = 0
        while pos < size_total:
            fh.seek(pos)
            head = fh.read(16)
            if len(head) < 8:
                break
            # the header is validated against the
            # remaining file as its container (sizes are
            # relative to the box start).
            try:
                typ, size, hdr = _box_header(
                    head, 0, size_total - pos)
            except ValueError as e:
                raise ValueError(
                    f"{e} (at file offset {pos})") from e
            order.append(typ)
            if typ == "moov":
                if size - hdr > MOOV_READ_CAP:
                    raise ValueError(
                        f"moov is {size - hdr} bytes — too "
                        "large to verify; failing closed "
                        "rather than scanning a prefix")
                fh.seek(pos + hdr)
                moov = fh.read(size - hdr)
            pos += size
    return order, moov


def _decode_pcm(path):
    """The file's audio decoded to 48 kHz mono s16 PCM
    (ffmpeg honours the container's edit list on decode,
    so this is the TIMELINE the listener hears), or None
    when undecodable."""
    import numpy as np
    r = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path),
         "-map", "0:a:0", "-ac", "1", "-ar", "48000",
         "-f", "s16le", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype=np.int16) \
        .astype(np.float32)


def sync_offset_check(final_path, master_path, bound_s):
    """The post-join sync-OFFSET proof (v2.11 Batch 15,
    Batch 14 §7.6's binding acceptance condition for
    R-B13-1): cross-correlate the final file's audio
    against the audio master it was assembled from, in
    three windows across the file, and measure the
    timeline PLACEMENT offset. av_parity compares only
    durations — an assembly that shifted the audio by
    the head-trim amount passes parity while every word
    lands 125 ms late; this leg measures the placement
    itself, against the spec's av_parity bound. Returns
    (fails, detail).

    Estimator (fixed after the first fixture run,
    PM-B15-2; window geometry completed by PM-B15-7):
    each window is taken from the FINAL,
    searched in the master over ±1 s, and scored by
    LOCAL-ENERGY-NORMALISED correlation. The first
    estimator (unnormalised, windows anchored on the
    longer file, tail window running off the final's
    end) read −0.4615 s on a bake whose true offset was
    0 — pink noise's broad autocorrelation plus a
    window the two files did not share. Among peaks
    within 0.002 of the best normalised score, the one
    nearest zero offset wins: periodic content aliases
    at its period, and the placement question is which
    strong alignment sits nearest zero."""
    import numpy as np
    sr = 48000
    a = _decode_pcm(final_path)
    b = _decode_pcm(master_path)
    if a is None or b is None:
        return (["sync_offset: audio unmeasurable on "
                 "the final file or the audio master; "
                 "failing closed"], "")
    a = a.astype(np.float64)
    b = b.astype(np.float64)
    shorter = min(len(a), len(b))
    search = 1 * sr
    win = min(5 * sr, shorter)
    if shorter > search and win > shorter - search:
        # PM-B15-7: a window spanning the whole shorter
        # file leaves no search neighbourhood — the
        # search segment can never be longer than the
        # window, so every window is skipped and a
        # measurable pair reports "no measurable
        # window". Cap the window so ±search of context
        # exists; production-length files are unaffected
        # (the 5 s cap dominates there).
        win = shorter - search
    bound = bound_s * sr
    lags = []
    for frac in (0.05, 0.5, 0.9):
        centre = int(shorter * frac)
        w0 = min(max(0, centre - win // 2), len(a) - win)
        aseg = a[w0:w0 + win]
        if len(aseg) < sr // 2:
            continue
        if float(np.sqrt((aseg ** 2).mean())) < 30.0:
            continue  # a silent window proves nothing
        b_lo = max(0, w0 - search)
        b_hi = min(len(b), w0 + win + search)
        bseg = b[b_lo:b_hi]
        if len(bseg) <= len(aseg):
            continue
        n = 1 << int(np.ceil(np.log2(
            len(aseg) + len(bseg))))
        corr = np.fft.irfft(
            np.fft.rfft(bseg, n)
            * np.conj(np.fft.rfft(aseg, n)), n)
        valid = corr[:len(bseg) - len(aseg) + 1]
        cs = np.concatenate(
            [[0.0], np.cumsum(bseg ** 2)])
        starts = np.arange(len(valid))
        energy = cs[starts + len(aseg)] - cs[starts]
        ea = float((aseg ** 2).sum())
        if ea <= 0:
            continue
        norm = valid / np.sqrt(
            np.maximum(energy, 1e-9) * ea)
        peak = float(norm.max())
        if peak < 0.5:
            continue  # no trustworthy alignment here
        near = np.flatnonzero(norm >= peak - 0.002)
        k = int(min(near, key=lambda i: abs((b_lo + int(i)) - w0)))
        lags.append((b_lo + k) - w0)
    if not lags:
        return (["sync_offset: no measurable audio "
                 "window in the final file or the "
                 "master; failing closed"], "")
    worst = max(abs(x) for x in lags)
    spread = max(lags) - min(lags)
    detail = ("sync_offset: window offsets "
              + ", ".join(f"{x / sr:+.4f}s" for x in lags)
              + f"; max |offset| {worst / sr:.4f}s "
              f"(bound {bound_s:.3f}s)")
    fails = []
    if worst > bound:
        fails.append(
            f"sync_offset: the final file's audio sits "
            f"{worst / sr:.4f}s off the audio master's "
            f"timeline (bound {bound_s:.3f}s) — the "
            "assembly misplaced the audio (e.g. the head "
            "trim applied twice or not at all)")
    if spread > bound:
        fails.append(
            f"sync_offset: window offsets disagree by "
            f"{spread / sr:.4f}s — the audio is not one "
            "rigid timeline against the master")
    return fails, detail


def media_check(f, mspec):
    """Returns (fails, measurements dict)."""
    fails = []
    meas = {}
    probe = run(["ffprobe", "-v", "error", "-show_entries",
                 "stream=codec_type,codec_name,profile,level,"
                 "pix_fmt,width,height,avg_frame_rate,"
                 "sample_aspect_ratio,"
                 "color_primaries,color_transfer,color_space,"
                 "field_order,"
                 "sample_rate,channels,bit_rate,duration",
                 "-of", "json", f])
    pdata = _probe_json(probe, fails, "media probe")
    streams = (pdata or {}).get("streams") or []
    # v2.11 Batch 15 (Hark G): exactly one video + one
    # audio stream is the deliverable contract — the
    # pre-fix first-of-type selection let an extra stream
    # ride along unmeasured and unjudged.
    vids = [s for s in streams
            if s.get("codec_type") == "video"]
    auds = [s for s in streams
            if s.get("codec_type") == "audio"]
    meas["streams"] = len(streams)
    if len(vids) > 1:
        fails.append(
            f"media: {len(vids)} video streams — the "
            "deliverable carries exactly one (extra video "
            "stream(s) present)")
    if len(auds) > 1:
        fails.append(
            f"media: {len(auds)} audio streams — the "
            "deliverable carries exactly one (extra audio "
            "stream(s) present)")
    # H8(5) (Batch 15): sample aspect ratio is part of
    # the deliverable contract — the spec's pixels are
    # square. A DECLARED non-1:1 SAR fails by name. An
    # undeclared one (ffprobe omits the field on plain
    # encodes; "0:1"/"N/A") is square by definition in
    # MP4 playback and is recorded, not failed — the
    # leg's target is an anamorphic deliverable, and
    # E10's shipped master declares 1:1 explicitly.
    if vids:
        sar = vids[0].get("sample_aspect_ratio")
        meas["sample_aspect_ratio"] = sar
        if sar not in (None, "", "0:1", "N/A", "1:1"):
            fails.append(
                f"media: sample_aspect_ratio {sar!r} — "
                "the deliverable is square-pixel (1:1)")
    # container: ftyp first, faststart (moov before
    # mdat), no edit lists — computed FIRST, before any
    # stream-shape return below, so the box walk judges
    # every file by rule, stream-less files included.
    try:
        order, moov = box_walk(f)
    except (OSError, ValueError, struct.error) as e:
        fails.append(f"media: box walk failed ({e}); "
                     f"failing closed")
        order, moov = [], None
    meas["boxes"] = ",".join(order[:6])
    if not order or order[0] != "ftyp":
        fails.append("media: first box is not ftyp")
    if mspec["faststart"]:
        if "moov" not in order or "mdat" not in order or \
                order.index("moov") > order.index("mdat"):
            fails.append("media: moov not before mdat "
                         "(faststart required)")
    if moov is not None and not mspec["edit_list_allowed"]:
        # the edit-list leg PARSES the box tree (an
        # 'elst' box inside a trak's edts) — a title
        # whose text contains 'elst' is not an edit list.
        try:
            if _find_box(moov, 0, len(moov), "elst"):
                fails.append("media: edit list (elst) "
                             "present in moov")
        except ValueError as e:
            fails.append(f"media: box walk failed ({e}); "
                         f"failing closed")
    vs = vids[0] if vids else None
    as_ = auds[0] if auds else None
    if vs is None:
        fails.append("media: no video stream")
        return fails, meas
    def chk(name, got, want):
        meas[name] = got
        if got != want:
            fails.append(f"media: {name} {got!r} != "
                         f"spec {want!r}")
    chk("codec", vs.get("codec_name"), mspec["codec"])
    chk("profile", vs.get("profile"), mspec["profile"])
    chk("level", vs.get("level"), mspec["level"])
    chk("pix_fmt", vs.get("pix_fmt"), mspec["pix_fmt"])
    chk("field_order", vs.get("field_order"),
        mspec["field_order"])
    chk("width", vs.get("width"), mspec["width"])
    chk("height", vs.get("height"), mspec["height"])
    chk("color_primaries", vs.get("color_primaries"),
        mspec["color_primaries"])
    chk("color_transfer", vs.get("color_transfer"),
        mspec["color_transfer"])
    chk("color_space", vs.get("color_space"),
        mspec["color_space"])
    afr = vs.get("avg_frame_rate") or "0/1"
    try:
        num, den = afr.split("/")
        fps = float(num) / float(den)
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    meas["fps"] = round(fps, 3)
    if abs(fps - float(mspec["fps"])) > 0.01:
        fails.append(f"media: fps {fps:.3f} != spec "
                     f"{mspec['fps']}")
    # whole-file average video bitrate: sum of video
    # packet bytes over the video stream duration.
    pk = run(["ffprobe", "-v", "error", "-select_streams",
              "v:0", "-show_entries", "packet=size",
              "-of", "csv=p=0", f])
    if pk.returncode != 0:
        fails.append("media: packet probe failed; bitrate "
                     "unmeasured, failing closed")
        vdur = 0.0
    else:
        total = sum(int(x) for x in pk.stdout.split()
                    if x.isdigit())
        vdur = float(vs.get("duration") or 0.0)
        avg = (total * 8 / vdur / 1000.0) if vdur else 0.0
        meas["video_bitrate_kbps"] = round(avg, 1)
        if avg < float(mspec["video_bitrate_floor_kbps"]):
            fails.append(
                f"media: average video bitrate "
                f"{avg:.0f} kbps below floor "
                f"{mspec['video_bitrate_floor_kbps']} kbps")
    if as_ is None:
        fails.append("media: no audio stream")
    else:
        chk("audio_codec", as_.get("codec_name"),
            mspec["audio_codec"])
        chk("audio_profile", as_.get("profile"),
            mspec["audio_profile"])
        chk("audio_sample_rate",
            int(as_.get("sample_rate") or 0),
            mspec["audio_sample_rate"])
        chk("channels", as_.get("channels"),
            mspec["audio_channels"])
        abr = as_.get("bit_rate")
        if abr is None:
            pk = run(["ffprobe", "-v", "error",
                      "-select_streams", "a:0",
                      "-show_entries", "packet=size",
                      "-of", "csv=p=0", f])
            if pk.returncode == 0 and as_.get("duration"):
                total = sum(int(x) for x in pk.stdout.split()
                            if x.isdigit())
                abr = int(total * 8
                          / float(as_["duration"]))
        meas["audio_bitrate_kbps"] = (
            round(int(abr) / 1000.0, 1) if abr else None)
        if not abr or int(abr) < int(
                mspec["audio_bitrate_floor_kbps"]) * 1000:
            fails.append(
                f"media: audio bitrate "
                f"{meas['audio_bitrate_kbps']} kbps below "
                f"floor "
                f"{mspec['audio_bitrate_floor_kbps']} kbps")
    return fails, meas


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--plan-frames", type=int, required=True)
    ap.add_argument("--spec", default=str(DEFAULT_SPEC))
    ap.add_argument("--audio-master",
                    help="the audio master the final file "
                         "was assembled from; enables the "
                         "sync_offset leg (the post-join "
                         "timeline-placement proof, Batch "
                         "14 §7.6)")
    args = ap.parse_args()
    f = args.file
    try:
        spec = load_spec(args.spec)
    except Exception as e:
        print(f"file={f} frames=?/{args.plan_frames}")
        print(f"spec: cannot load deliverable spec "
              f"({e}); failing closed")
        print("FINAL GATES FAIL (1):")
        print(f"  - spec load: {e}")
        return 1
    # Batch 14 (F-4.2): the run names the exact spec
    # it judged against, so any --spec override is
    # loud in the recorded gate output.
    spec_sha = hashlib.sha256(
        Path(args.spec).read_bytes()).hexdigest()
    print(f"spec_sha256={spec_sha}")
    check_ids = list(CHECK_IDS)
    if args.audio_master:
        check_ids.append("sync_offset")
    checks = {cid: [] for cid in check_ids}
    phases = {}
    _mark = time.monotonic()

    def phase(name):
        nonlocal _mark
        now = time.monotonic()
        phases[name] = now - _mark
        _mark = now

    def timing_line():
        return "timing: " + " ".join(
            f"{k}={v:.1f}s" for k, v in phases.items())

    probe = run(["ffprobe", "-v", "error", "-count_frames",
                 "-select_streams", "v:0", "-show_entries",
                 "stream=nb_read_frames,duration",
                 "-of", "json", f])
    pdata = _probe_json(probe, checks["frame_count"],
                        "video probe")
    vstream = (pdata or {}).get("streams") or []
    if not vstream:
        if not checks["frame_count"]:
            checks["frame_count"].append(
                "video probe: no video stream found")
        # The media leg (incl. the box walk BY RULE)
        # still judges a stream-less file — a crafted
        # box size must refuse here, not pass unseen
        # behind the probe's early return.
        _mf, _ = media_check(f, spec["media"])
        checks["media"].extend(_mf)
        print(f"file={f} frames=?/{args.plan_frames}")
        print("checks: " + " ".join(
            f"{c}=FAIL" if checks[c] else f"{c}=PASS"
            for c in check_ids))
        print(f"FINAL GATES FAIL "
              f"({sum(len(v) for v in checks.values())}):")
        for cid in check_ids:
            for x in checks[cid]:
                print(f"  - {x}")
        phase("probe")
        print(timing_line())
        return 1
    vstream = vstream[0]
    frames = int(vstream["nb_read_frames"])
    vdur = float(vstream["duration"])
    if frames != args.plan_frames:
        checks["frame_count"].append(
            f"frame_count {frames} != plan "
            f"{args.plan_frames}")
    aprobe = run(["ffprobe", "-v", "error",
                  "-select_streams", "a:0", "-show_entries",
                  "stream=duration", "-of", "json", f])
    adata = _probe_json(aprobe, checks["av_parity"],
                        "audio probe")
    astream = (adata or {}).get("streams") or []
    if not astream:
        checks["av_parity"].append("no audio stream")
        adur = 0.0
    else:
        adur = float(astream[0]["duration"])
    parity_max = float(spec["av_parity"]["max_abs_s"])
    if abs(adur - vdur) > parity_max:
        checks["av_parity"].append(
            f"audio/video duration parity "
            f"{abs(adur - vdur):.3f}s > {parity_max}s "
            f"(a={adur:.2f} v={vdur:.2f})")
    phase("probe")

    ss = spec["silence"]
    sil = run(["ffmpeg", "-v", "info", "-i", f, "-af",
               f"silencedetect=noise={ss['noise_db']}dB"
               f":d={ss['detect_min_s']}",
               "-f", "null", "-"])
    if sil.returncode != 0:
        checks["silence"].append(
            f"silencedetect: ffmpeg exited "
            f"{sil.returncode}; silence unmeasured, "
            f"failing closed")
        sil_events = []
    else:
        sil_events = re.findall(
            r"silence_duration: ([0-9.]+)", sil.stderr)
    bad_sil = [float(x) for x in sil_events
               if float(x) >= float(ss["fail_run_s"])]
    if bad_sil:
        checks["silence"].append(
            f"silence runs >= {ss['fail_run_s']} s: "
            f"{bad_sil}")
    phase("silence")

    bs = spec["black"]
    blk = run(["ffmpeg", "-v", "info", "-i", f, "-vf",
               f"blackdetect=d={bs['detect_min_s']}"
               f":pix_th={bs['pix_th']}",
               "-an", "-f", "null", "-"])
    if blk.returncode != 0:
        checks["black"].append(
            f"blackdetect: ffmpeg exited {blk.returncode}; "
            f"black frames unmeasured, failing closed")
        blk_events = []
    else:
        blk_events = re.findall(
            r"black_start:([0-9.]+) black_end:([0-9.]+)",
            blk.stderr)
    bad_blk = [(a, b) for a, b in blk_events
               if float(b) - float(a)
               >= float(bs["fail_event_s"])]
    if bad_blk:
        checks["black"].append(
            f"black events >= {bs['fail_event_s']} s: "
            f"{bad_blk}")
    phase("black")

    loud = run(["ffmpeg", "-v", "info", "-i", f, "-af",
                "loudnorm=print_format=json",
                "-f", "null", "-"])
    m = None
    if loud.returncode != 0:
        checks["loudness"].append(
            f"loudnorm: ffmpeg exited {loud.returncode}; "
            f"loudness unmeasured, failing closed")
    else:
        m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}",
                      loud.stderr, re.S)
        if not m:
            checks["loudness"].append(
                "loudnorm: no measurement JSON in ffmpeg "
                "output; loudness unmeasured, failing "
                "closed")
    lufs = tp = None
    if m:
        lj = json.loads(m.group(0))
        lufs, tp = float(lj["input_i"]), \
            float(lj["input_tp"])
        import math
        if not (math.isfinite(lufs)
                and math.isfinite(tp)):
            checks["loudness"].append(
                f"loudnorm: non-finite measurement "
                f"(LUFS={lufs}, TP={tp}); failing closed")
        else:
            lo = float(spec["loudness"]
                       ["integrated_min_lufs"])
            hi = float(spec["loudness"]
                       ["integrated_max_lufs"])
            if not (lo <= lufs <= hi):
                checks["loudness"].append(
                    f"integrated loudness {lufs} LUFS "
                    f"outside {lo}..{hi}")
            tp_max = float(spec["loudness"]
                           ["true_peak_max_dbtp"])
            if tp > tp_max:
                checks["loudness"].append(
                    f"true peak {tp} dBTP above {tp_max}")
    phase("loudnorm")

    mfails, mmeas = media_check(f, spec["media"])
    checks["media"].extend(mfails)
    phase("media")

    if args.audio_master:
        sfails, sdetail = sync_offset_check(
            f, args.audio_master, parity_max)
        checks["sync_offset"].extend(sfails)
        if sdetail:
            print(sdetail)
        phase("sync_offset")

    sys.path.insert(0, str(HERE))
    import flash_check
    fps = mmeas.get("fps") or float(spec["media"]["fps"])
    ok, detail, fstats = flash_check.check_flash(
        f, spec["flash"], fps=fps)
    if not ok:
        checks["flash"].append(detail)
    phase("flash")

    print(f"file={f} frames={frames}/{args.plan_frames} "
          f"vdur={vdur:.2f} adur={adur:.2f} "
          f"silence_events={len(sil_events)} "
          f"black_events={len(blk_events)} LUFS={lufs} "
          f"TP={tp} "
          f"vbitrate={mmeas.get('video_bitrate_kbps')}kbps "
          f"flashes={fstats.get('flashes')}")
    print("checks: " + " ".join(
        f"{c}=FAIL" if checks[c] else f"{c}=PASS"
        for c in check_ids))
    print(timing_line())
    fails = [x for cid in check_ids for x in checks[cid]]
    if fails:
        print(f"FINAL GATES FAIL ({len(fails)}):")
        for x in fails:
            print(f"  - {x}")
        return 1
    print("FINAL GATES PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
