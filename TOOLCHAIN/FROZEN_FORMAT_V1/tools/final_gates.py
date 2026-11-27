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
    doc = json.loads(Path(path).read_text())
    if doc.get("schema") != "tal-deliverable-spec":
        raise ValueError("not a tal-deliverable-spec file")
    for group in ("av_parity", "silence", "black", "loudness",
                  "media", "flash"):
        if group not in doc:
            raise ValueError(f"spec missing group {group}")
    # Batch 14 (Hark H8): the media group is hard-read
    # like every value in it — a deleted key must fail
    # the LOAD, never silently drop its leg (a deleted
    # media.faststart let a moov-at-end master pass:
    # the container legs read the group with .get()
    # defaults). The key set is exactly the set
    # media_check consumes.
    media_keys = ("codec", "profile", "level", "pix_fmt",
                  "field_order", "width", "height",
                  "color_primaries", "color_transfer",
                  "color_space", "fps",
                  "video_bitrate_floor_kbps", "audio_codec",
                  "audio_profile", "audio_sample_rate",
                  "audio_channels",
                  "audio_bitrate_floor_kbps", "faststart",
                  "edit_list_allowed")
    missing = [k for k in media_keys
               if k not in doc["media"]]
    if missing:
        raise ValueError(
            f"spec media group missing key(s): "
            f"{', '.join(missing)}")
    return doc


def box_walk(path):
    """Top-level MP4 box walk (headers only). Returns
    (order, moov_bytes or None): the box types in order and
    the moov payload (capped) for the edit-list scan."""
    order = []
    moov = None
    with open(path, "rb") as fh:
        size_total = Path(path).stat().st_size
        while fh.tell() < size_total:
            head = fh.read(8)
            if len(head) < 8:
                break
            size, typ = struct.unpack(">I4s", head)
            typ = typ.decode("latin1")
            if size == 1:
                size = struct.unpack(
                    ">Q", fh.read(8))[0]
                hdr = 16
            elif size == 0:
                size = size_total - fh.tell() + 8
                hdr = 8
            else:
                hdr = 8
            order.append(typ)
            if typ == "moov":
                take = min(size - hdr, 64 * 1024 * 1024)
                moov = fh.read(take)
                fh.seek(size - hdr - take, 1)
            else:
                fh.seek(size - hdr, 1)
    return order, moov


def media_check(f, mspec):
    """Returns (fails, measurements dict)."""
    fails = []
    meas = {}
    probe = run(["ffprobe", "-v", "error", "-show_entries",
                 "stream=codec_type,codec_name,profile,level,"
                 "pix_fmt,width,height,avg_frame_rate,"
                 "color_primaries,color_transfer,color_space,"
                 "field_order,"
                 "sample_rate,channels,bit_rate,duration",
                 "-of", "json", f])
    pdata = _probe_json(probe, fails, "media probe")
    streams = (pdata or {}).get("streams") or []
    vs = next((s for s in streams
               if s.get("codec_type") == "video"), None)
    as_ = next((s for s in streams
                if s.get("codec_type") == "audio"), None)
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
    # container: ftyp first, faststart (moov before
    # mdat), no edit lists.
    try:
        order, moov = box_walk(f)
    except OSError as e:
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
    if not mspec["edit_list_allowed"]:
        if moov is not None and b"elst" in moov:
            fails.append("media: edit list (elst) present "
                         "in moov")
    return fails, meas


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--plan-frames", type=int, required=True)
    ap.add_argument("--spec", default=str(DEFAULT_SPEC))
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
    checks = {cid: [] for cid in CHECK_IDS}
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
        print(f"file={f} frames=?/{args.plan_frames}")
        print("checks: " + " ".join(
            f"{c}=FAIL" if checks[c] else f"{c}=PASS"
            for c in CHECK_IDS))
        print(f"FINAL GATES FAIL "
              f"({sum(len(v) for v in checks.values())}):")
        for cid in CHECK_IDS:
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
        for c in CHECK_IDS))
    print(timing_line())
    fails = [x for cid in CHECK_IDS for x in checks[cid]]
    if fails:
        print(f"FINAL GATES FAIL ({len(fails)}):")
        for x in fails:
            print(f"  - {x}")
        return 1
    print("FINAL GATES PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
