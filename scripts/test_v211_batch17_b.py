#!/usr/bin/env python3
"""v2.11 Batch 17, Segment B — media measurement:
the flash whole-frame model + pinned decode +
CFR precondition (B17-5), the face members /
orientation / redetection fixes and the ink
definitions (B17-6), the presented-timeline sync
engine + video-timeline leg + bake presented
decode (B17-9).

Run:  python3 scripts/test_v211_batch17_b.py
Exits 0 when every check passes. Detector-
dependent checks (YuNet) need the runtime
python3.13 with PYTHONPATH pointing at
runtime/kitdeps313, like every face suite; run
under a plainer interpreter they FAIL CLOSED
with that instruction in the detail, never skip.

Fixtures are minted by the real tools / real
ffmpeg constructions (INV-3). The pinned Batch
14/16 exhibits and the red-team constructions
live outside the repo (runtime scratch); those
checks run when the files are present, exactly
like B16-F6's exhibit guard.
"""
import json
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"
sys.path.insert(0, str(TOOLS))

import flash_check as fc          # noqa: E402
import final_gates as fg          # noqa: E402

RESULTS = []


def check(name, cond, detail=""):
    RESULTS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name
          + ((" :: " + str(detail)[:300]) if detail
             and not cond else ""))


def run(cmd, timeout=600, **kw):
    return subprocess.run(cmd, capture_output=True,
                          text=True, timeout=timeout, **kw)


def summary():
    bad = [n for n, ok in RESULTS if not ok]
    print()
    print(f"{len(RESULTS) - len(bad)}/{len(RESULTS)} "
          "checks passed")
    if bad:
        print("FAILED:")
        for n in bad:
            print("  -", n)
    return 1 if bad else 0


def _fspec():
    doc = json.loads((SRC / "deliverable-spec.json")
                     .read_text())
    return doc["flash"]


def _encode_frames(frame_fn, dest, w, h, n, fps=30,
                   pix="rgb24", crf=6):
    """Stream numpy frames through libx264 (the
    batch16 stimulus recipe, smaller geometry)."""
    import numpy as np  # noqa: F401
    if dest.exists():
        return dest
    cmd = ["ffmpeg", "-y", "-v", "error", "-f",
           "rawvideo", "-pix_fmt", pix, "-s",
           f"{w}x{h}", "-r", str(fps), "-i", "-",
           "-c:v", "libx264", "-preset", "veryfast",
           "-crf", str(crf), "-pix_fmt", "yuv420p",
           str(dest)]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                         stderr=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame_fn(i).astype("uint8")
                      .tobytes())
    p.stdin.close()
    rc = p.wait()
    assert rc == 0, (dest, p.stderr.read().decode())
    return dest


# ================================================================
# B17-5 — flash: whole-frame model, trail reset,
#         one chromatic leg, pinned decode, CFR
# ================================================================
def section_flash(td):
    import numpy as np
    fspec = _fspec()
    W, H = 640, 360

    def solid(v, shape=(H, W, 3)):
        return np.full(shape, v, dtype=np.float64)

    # -- B5-01: the pinned exhibits must not move
    # (guarded like B16-F6: they live in runtime
    # scratch, not the repo).
    f5 = Path.home() / ("workspace/studio-work/"
                        "runtime/f5-test")
    if (f5 / "inv.mp4").exists():
        ok_i, _, st_i = fc.check_flash(
            str(f5 / "inv.mp4"), fspec, fps=30.0)
        check("B17-B5-01 inv.mp4 FAILs with the "
              "pinned 21 flashes",
              not ok_i and st_i.get("flashes") == 21,
              str(st_i))
        ok_r, _, st_r = fc.check_flash(
            str(f5 / "redphase.mp4"), fspec, fps=30.0)
        check("B17-B5-01 redphase.mp4 FAILs with "
              "the pinned 39 flashes",
              not ok_r and st_r.get("flashes") == 39,
              str(st_r))
        ok_p, _, _ = fc.check_flash(
            str(f5 / "patch.mp4"), fspec, fps=30.0)
        check("B17-B5-01 patch.mp4 PASSes (control)",
              ok_p)

    # -- B5-02: the executed 3 Hz boundary strobe
    # (Hark F-boundary) PASSes under the trail
    # reset — it FAILed with 16 phantom flashes.
    hk = Path.home() / ("workspace/studio-work/"
                        "runtime/final-redteam-"
                        "hark-verify/strobe_3hz.mp4")
    if hk.exists():
        ok_s, detail_s, st_s = fc.check_flash(
            str(hk), fspec, fps=30.0)
        check("B17-B5-02 the 3 Hz boundary strobe "
              "(Y 16<->235, 5 frames/state) PASSes",
              ok_s, f"{detail_s} {st_s}")

    # -- B5-03: F-1 shapes in-suite — compliant
    # waves the trail echo used to false-FAIL.
    wave1875 = _encode_frames(
        lambda i: solid(255.0 if (i // 8) % 2 else 0.0),
        td / "b5-wave1875.mp4", W, H, 96)
    ok_w, d_w, st_w = fc.check_flash(
        str(wave1875), fspec, fps=30.0)
    check("B17-B5-03 a compliant 1.875 Hz "
          "white<->black wave PASSes (F-1)",
          ok_w, f"{d_w} {st_w}")
    wave3 = _encode_frames(
        lambda i: solid(255.0 if (i // 5) % 2 else 0.0),
        td / "b5-wave3.mp4", W, H, 120)
    ok_w3, d_w3, st_w3 = fc.check_flash(
        str(wave3), fspec, fps=30.0)
    check("B17-B5-03 a white exactly-3 Hz wave "
          "PASSes (F-1; edges pair at alternate "
          "flips, runs of 3 are exempt)",
          ok_w3, f"{d_w3} {st_w3}")

    # -- B5-04: F-2 band geometry at 5 Hz — the
    # tile-qualification hole. 30% of the frame
    # strobing in phase; 30% + 30% counter-phase;
    # 40% control. All must FAIL now.
    def band(i, lo, hi, counter_lo=None):
        f = solid(0.0)
        on = (i // 3) % 2 == 0
        f[int(H * lo):int(H * hi), :, :] = \
            255.0 if on else 0.0
        if counter_lo is not None:
            f[int(H * counter_lo[0]):
              int(H * counter_lo[1]), :, :] = \
                0.0 if on else 255.0
        return f
    b30 = _encode_frames(
        lambda i: band(i, 0.35, 0.65),
        td / "b5-band30.mp4", W, H, 120)
    ok_b, d_b, _ = fc.check_flash(str(b30), fspec,
                                  fps=30.0)
    check("B17-B5-04 a 30%-of-frame band strobing "
          "at 5 Hz FAILs (F-2 variant B)", not ok_b,
          d_b)
    b3030 = _encode_frames(
        lambda i: band(i, 0.05, 0.35, (0.65, 0.95)),
        td / "b5-band3030.mp4", W, H, 120)
    ok_bb, d_bb, _ = fc.check_flash(
        str(b3030), fspec, fps=30.0)
    check("B17-B5-04 30% + 30% counter-phase bands "
          "at 5 Hz FAIL (F-2 variant A)", not ok_bb,
          d_bb)

    # -- B5-05: F-3 chromatic shapes at 5 Hz.
    def red_strobe(i, hi_rgb, lo_rgb):
        f = np.zeros((H, W, 3))
        f[:, :, :] = hi_rgb if (i // 3) % 2 == 0 \
            else lo_rgb
        return f
    r_both = _encode_frames(
        lambda i: red_strobe(i, (255, 0, 0),
                             (60, 0, 0)),
        td / "b5-redboth.mp4", W, H, 120)
    ok_rb, d_rb, _ = fc.check_flash(
        str(r_both), fspec, fps=30.0)
    check("B17-B5-05 red dominant in BOTH states "
          "(60,0,0)<->(255,0,0) at 5 Hz FAILs "
          "(F-3A: no ratio crossing exists)",
          not ok_rb, d_rb)
    r_crim = _encode_frames(
        lambda i: red_strobe(i, (255, 0, 65),
                             (0, 0, 0)),
        td / "b5-crimson.mp4", W, H, 120)
    ok_rc, d_rc, _ = fc.check_flash(
        str(r_crim), fspec, fps=30.0)
    check("B17-B5-05 crimson (255,0,65)<->black at "
          "5 Hz FAILs (F-3C: linear-light swing)",
          not ok_rc, d_rc)

    # -- B5-06: F-4 row parities — 1 px stripes on
    # the EVEN rows (the parity the neighbor
    # downscale discarded) and the odd rows.
    def stripes(i, parity):
        f = np.zeros((H, W, 3))
        f[parity::2, :, :] = 255.0 \
            if (i // 3) % 2 == 0 else 0.0
        return f
    for parity, tag in ((0, "even"), (1, "odd")):
        sp = _encode_frames(
            lambda i, p=parity: stripes(i, p),
            td / f"b5-stripes-{tag}.mp4", W, H, 120)
        ok_sp, d_sp, _ = fc.check_flash(
            str(sp), fspec, fps=30.0)
        check(f"B17-B5-06 1 px {tag}-row stripes "
              "at 5 Hz FAIL (F-4: min/max pooling "
              "keeps both parities)", not ok_sp, d_sp)

    # -- B5-07: the dither corpus (Hark) at 3 Hz:
    # counter-phase cells FAIL, the full-field
    # single-direction wave PASSes (B16-F8c/d/e
    # verdicts under the whole-frame model).
    def dither(i, cell):
        yy, xx = np.mgrid[0:H, 0:W]
        pat = (((xx // cell) + (yy // cell)) % 2
               ).astype(np.float64)
        f = np.zeros((H, W, 3))
        on = (i // 5) % 2 == 0
        red = (pat if on else 1.0 - pat) * 255.0
        f[:, :, 0] = red
        return f
    for cell, tag in ((12, "d12"), (60, "d60")):
        dp = _encode_frames(
            lambda i, c=cell: dither(i, c),
            td / f"b5-{tag}3.mp4", W, H, 120)
        ok_d, d_d, _ = fc.check_flash(
            str(dp), fspec, fps=30.0)
        check(f"B17-B5-07 red dither {cell} px at "
              "3 Hz FAILs", not ok_d, d_d)
    def full_field_red(i):
        f = np.zeros((H, W, 3))
        if (i // 5) % 2 == 0:
            f[:, :, 0] = 255.0
        return f
    full3 = _encode_frames(
        full_field_red, td / "b5-full3.mp4", W, H, 120)
    ok_f3, d_f3, st_f3 = fc.check_flash(
        str(full3), fspec, fps=30.0)
    check("B17-B5-07 full-field red at exactly "
          "3 Hz PASSes (the guideline boundary)",
          ok_f3, f"{d_f3} {st_f3}")

    # -- B5-08: the decode probe — the pinned
    # command must hand the code the file's code
    # values verbatim (Opus-2). Four quadrants at
    # Y' 16 / 90 / 155 / 235 (tv-tagged): decoded
    # RGB means must sit within +-4 of nominal.
    probe = td / "b5-probe.mp4"
    if not probe.exists():
        # yuv420p rawvideo in, planes written
        # directly, so the file's Y' planes carry
        # the four levels EXACTLY. (A gray build
        # goes through a full->limited conversion
        # on ENCODE — 16/90/155/235 arrived as
        # 30/93/149/218 in the file itself; that
        # rounding is the encoder's, not the
        # decode's business.)
        y = np.zeros((360, 640), dtype=np.uint8)
        y[:180, :320] = 16
        y[:180, 320:] = 90
        y[180:, :320] = 155
        y[180:, 320:] = 235
        u = np.full((180, 320), 128, dtype=np.uint8)
        frame = np.concatenate(
            [y.ravel(), u.ravel(), u.ravel()])
        p = subprocess.Popen(
            ["ffmpeg", "-y", "-v", "error", "-f",
             "rawvideo", "-pix_fmt", "yuv420p",
             "-s", "640x360", "-r", "30", "-i", "-",
             "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "0", "-pix_fmt", "yuv420p",
             "-color_range", "tv",
             "-color_primaries", "bt709",
             "-color_trc", "bt709",
             "-colorspace", "bt709", str(probe)],
            stdin=subprocess.PIPE,
            stderr=subprocess.PIPE)
        for _ in range(30):
            p.stdin.write(frame.tobytes())
        p.stdin.close()
        p.wait()
        assert p.returncode == 0
    cmd = fc.decode_command(str(probe))
    r = subprocess.run(cmd, capture_output=True)
    fr = np.frombuffer(r.stdout, dtype=np.uint8)
    fr = fr[:640 * 360 * 3].reshape(360, 640, 3)
    quads = [fr[90, 160, 0], fr[90, 480, 0],
             fr[270, 160, 0], fr[270, 480, 0]]
    nominal = [16, 90, 155, 235]
    check("B17-B5-08 decode probe: the pinned "
          "decode yields the file's code values "
          "verbatim (+-4) on all four levels",
          all(abs(int(q) - n) <= 4
              for q, n in zip(quads, nominal)),
          f"decoded {quads} vs nominal {nominal}")
    op2 = Path.home() / ("workspace/studio-work/"
                         "runtime/final-redteam-"
                         "verify-media/opus2-flash/"
                         "strobe_210_235.mp4")
    if op2.exists():
        ok_o, d_o, _ = fc.check_flash(
            str(op2), fspec, fps=30.0)
        check("B17-B5-08 the Y'210<->235 tv-tagged "
              "strobe FAILs under the pinned "
              "decode (Opus-2)", not ok_o, d_o)

    # -- B5-09: timing comes from the file's own
    # stamps: a 25 fps file judged with a wrong
    # fps=30 hint still follows its stamps; a VFR
    # file refuses.
    def wave_fps(i, half):
        return solid(255.0 if (i // half) % 2
                     else 0.0)
    w25_fail = _encode_frames(
        lambda i: wave_fps(i, 4), td / "b5-25fail.mp4",
        W, H, 100, fps=25)
    ok_25, d_25, st_25 = fc.check_flash(
        str(w25_fail), fspec, fps=30.0)
    check("B17-B5-09 a 25 fps strobe at 3.125 Hz "
          "FAILs even with an fps=30 hint (stamps "
          "are the authority)",
          not ok_25 and st_25.get("period_us") == 40000,
          f"{d_25} {st_25}")
    w25_pass = _encode_frames(
        lambda i: wave_fps(i, 5), td / "b5-25pass.mp4",
        W, H, 100, fps=25)
    ok_25p, d_25p, _ = fc.check_flash(
        str(w25_pass), fspec, fps=30.0)
    check("B17-B5-09 a 25 fps strobe at 2.5 Hz "
          "PASSes under the same wrong hint",
          ok_25p, d_25p)
    vfr = td / "b5-vfr.mp4"
    if not vfr.exists():
        a = _encode_frames(lambda i: wave_fps(i, 3),
                           td / "b5-vfr-a.mp4", W, H,
                           30, fps=30)
        b = _encode_frames(lambda i: wave_fps(i, 3),
                           td / "b5-vfr-b.mp4", W, H,
                           30, fps=10)
        lst = td / "b5-vfr.txt"
        lst.write_text(f"file '{a}'\nfile '{b}'\n")
        r = run(["ffmpeg", "-y", "-v", "error", "-f",
                 "concat", "-safe", "0", "-i",
                 str(lst), "-c", "copy", str(vfr)])
        assert r.returncode == 0, r.stderr
    ok_v, d_v, _ = fc.check_flash(str(vfr), fspec,
                                  fps=30.0)
    check("B17-B5-09 a VFR file REFUSES (not "
          "measurable here) instead of being "
          "measured on an assumed grid",
          not ok_v and "constant frame rate" in d_v,
          d_v)
    # 29.97 (30000/1001): the rational grid's
    # stamps alternate 33366/33367 us — inside the
    # CFR tolerance, so the file is measured, at
    # its own period.
    w2997 = _encode_frames(
        lambda i: wave_fps(i, 6), td / "b5-2997.mp4",
        W, H, 120, fps=29.97)
    ok_29, d_29, st_29 = fc.check_flash(
        str(w2997), fspec, fps=30.0)
    check("B17-B5-09 a 29.97 fps wave at 2.4975 Hz "
          "PASSes, measured at its own ~33367 us "
          "period",
          ok_29 and abs(st_29.get("period_us", 0)
                        - 33367) <= 1,
          f"{d_29} {st_29}")

    # -- B5-10: staggered quadrants (addendum):
    # four quadrants flashing in sequence. x1:
    # one pair per quadrant per 4 s — every edge
    # isolated, PASS. x4: the same pattern in a
    # 1 s cycle — edges 250 ms apart sum in the
    # counting window, FAIL.
    def staggered(i, cycle_frames):
        f = np.zeros((H, W, 3))
        t = i % cycle_frames
        q = t * 4 // cycle_frames
        on_from = q * cycle_frames // 4
        on_to = on_from + cycle_frames // 8
        if on_from <= t < on_to:
            y0 = (q // 2) * (H // 2)
            x0 = (q % 2) * (W // 2)
            f[y0:y0 + H // 2, x0:x0 + W // 2, :] = \
                255.0
        return f
    sq1 = _encode_frames(
        lambda i: staggered(i, 120),
        td / "b5-stag1.mp4", W, H, 240)
    ok_s1, d_s1, st_s1 = fc.check_flash(
        str(sq1), fspec, fps=30.0)
    check("B17-B5-10 staggered quadrants x1 "
          "(one flash per quadrant per 4 s) PASS",
          ok_s1, f"{d_s1} {st_s1}")
    sq4 = _encode_frames(
        lambda i: staggered(i, 30),
        td / "b5-stag4.mp4", W, H, 240)
    ok_s4, d_s4, st_s4 = fc.check_flash(
        str(sq4), fspec, fps=30.0)
    check("B17-B5-10 staggered quadrants x4 "
          "(the same flashes at 250 ms spacing) "
          "FAIL — staggered regions still sum in "
          "the counting window", not ok_s4,
          f"{d_s4} {st_s4}")

    # -- B5-11: trail semantics — a staircase
    # registers ONE transition per delta of
    # travel (and pairs with its return), a slow
    # fade registers none.
    def staircase(i):
        t = i % 60
        if t < 30:
            v = t * 8.5
        else:
            v = 255.0 - (t - 30) * 8.5
        return solid(v)
    sc = _encode_frames(staircase, td / "b5-stair.mp4",
                        W, H, 120)
    ok_sc, d_sc, st_sc = fc.check_flash(
        str(sc), fspec, fps=30.0)
    check("B17-B5-11 a 1 Hz triangle staircase "
          "registers transitions but PASSes "
          "(one transition per delta of travel, "
          "edges 1 s apart)",
          ok_sc and st_sc.get("transitions", 0) > 0,
          f"{d_sc} {st_sc}")
    fade = _encode_frames(
        lambda i: solid(100.0 + 60.0 * i / 119.0),
        td / "b5-fade.mp4", W, H, 120)
    ok_fd, d_fd, st_fd = fc.check_flash(
        str(fade), fspec, fps=30.0)
    check("B17-B5-11 a slow fade registers ZERO "
          "transitions and PASSes",
          ok_fd and st_fd.get("transitions") == 0,
          f"{d_fd} {st_fd}")


# ================================================================
# MP4 box surgery (suite-local, modelled on the
# red-team verification machinery): rewrite one
# track's stts entry list; optionally insert an
# empty edit. Moov-last files only (stco targets
# sit in mdat before moov and do not move).
# ================================================================
def _boxes(data, start, end):
    out = []
    pos = start
    while pos + 8 <= end:
        size, typ = struct.unpack(
            ">I4s", data[pos:pos + 8])
        hdr = 8
        if size == 1:
            size = struct.unpack(
                ">Q", data[pos + 8:pos + 16])[0]
            hdr = 16
        elif size == 0:
            size = end - pos
        out.append((pos, size, typ.decode("latin1"),
                    hdr))
        pos += size
    return out


def _find_box(data, start, end, path):
    cur = [(start, end)]
    for typ in path:
        nxt = []
        for (s, e) in cur:
            for (pos, size, t, hdr) in _boxes(data, s, e):
                if t == typ:
                    nxt.append((pos, size, hdr))
        if not nxt:
            return None
        if typ == path[-1]:
            return nxt[0]
        cur = [(pos + hdr, pos + size)
               for (pos, size, hdr) in nxt]
    return None


def _trak_of(data, handler):
    moov = _find_box(data, 0, len(data), ["moov"])
    for (pos, size, t, hdr) in _boxes(
            data, moov[0] + moov[2], moov[0] + moov[1]):
        if t != "trak":
            continue
        h = _find_box(data, pos + hdr, pos + size,
                      ["mdia", "hdlr"])
        if h and data[h[0] + h[2] + 8:
                      h[0] + h[2] + 12] == \
                handler.encode():
            return pos, size, hdr, moov
    return None


def read_stts(path, handler):
    data = Path(path).read_bytes()
    t = _trak_of(data, handler)
    assert t, f"no {handler} trak in {path}"
    tpos, tsize, thdr, _ = t
    spos, ssize, shdr = _find_box(
        data, tpos + thdr, tpos + tsize,
        ["mdia", "minf", "stbl", "stts"])
    count = struct.unpack(
        ">I", data[spos + shdr + 4:spos + shdr + 8])[0]
    entries = []
    off = spos + shdr + 8
    for i in range(count):
        entries.append(struct.unpack(
            ">II", data[off + 8 * i:off + 8 * i + 8]))
    return entries


def _bump(data, pos, delta):
    cur = struct.unpack(">I", data[pos:pos + 4])[0]
    data[pos:pos + 4] = struct.pack(">I", cur + delta)


def rewrite_stts(path_in, path_out, handler, new_entries):
    """Replace the track's stts entries (sizes of
    stbl/minf/mdia/trak/moov fixed; durations NOT
    rewritten — the constructions keep the file's
    declared durations exactly as they were)."""
    data = bytearray(Path(path_in).read_bytes())
    tpos, tsize, thdr, moov = _trak_of(data, handler)
    spos, ssize, shdr = _find_box(
        data, tpos + thdr, tpos + tsize,
        ["mdia", "minf", "stbl", "stts"])
    body = struct.pack(">II", 0, len(new_entries))
    for (c, d) in new_entries:
        body += struct.pack(">II", c, d)
    new_box = struct.pack(">I4s", 8 + len(body),
                          b"stts") + body
    delta = len(new_box) - ssize
    data[spos:spos + ssize] = new_box
    if delta != 0:
        _bump(data, moov[0], delta)
        _bump(data, tpos, delta)
        for path in (["mdia"], ["mdia", "minf"],
                     ["mdia", "minf", "stbl"]):
            b = _find_box(data, tpos + thdr,
                          tpos + tsize + delta, path)
            if b:
                _bump(data, b[0], delta)
    Path(path_out).write_bytes(bytes(data))


def insert_empty_edit(path_in, path_out, handler,
                      dwell_ms):
    """Insert an edts/elst with ONE empty edit
    (media_time = -1) of dwell_ms at the head of
    the track's edit list — the presented
    timeline starts with dwell the samples never
    carry."""
    data = bytearray(Path(path_in).read_bytes())
    tpos, tsize, thdr, moov = _trak_of(data, handler)
    mvhd = _find_box(data, moov[0] + moov[2],
                     moov[0] + moov[1], ["mvhd"])
    mts = struct.unpack(
        ">I", data[mvhd[0] + mvhd[2] + 12:
                   mvhd[0] + mvhd[2] + 16])[0]
    dwell_movie = int(round(dwell_ms * mts / 1000.0))
    new_entry = struct.pack(">I", dwell_movie) \
        + struct.pack(">i", -1) \
        + struct.pack(">hh", 1, 0)
    existing = _find_box(data, tpos + thdr,
                         tpos + tsize, ["edts", "elst"])
    if existing is not None:
        # the file already carries an edit list
        # (an AAC master's priming edit): PREPEND
        # the empty edit to its entries — a second
        # edts box would be ignored by the demuxer.
        epos, esize, ehdr = existing
        count = struct.unpack(
            ">I", data[epos + ehdr + 4:
                       epos + ehdr + 8])[0]
        data[epos + ehdr + 4:epos + ehdr + 8] = \
            struct.pack(">I", count + 1)
        at = epos + ehdr + 8
        data[at:at] = new_entry
        _bump(data, epos, len(new_entry))
        edts = _find_box(data, tpos + thdr,
                         tpos + tsize + len(new_entry),
                         ["edts"])
        _bump(data, edts[0], len(new_entry))
        _bump(data, moov[0], len(new_entry))
        _bump(data, tpos, len(new_entry))
    else:
        elst_body = struct.pack(">II", 0, 1) \
            + new_entry
        elst = struct.pack(">I4s", 8 + len(elst_body),
                           b"elst") + elst_body
        edts = struct.pack(">I4s", 8 + len(elst),
                           b"edts") + elst
        at = tpos + thdr
        data[at:at] = edts
        _bump(data, moov[0], len(edts))
        _bump(data, tpos, len(edts))
    Path(path_out).write_bytes(bytes(data))


def _rle(flat):
    out = []
    for d in flat:
        if out and out[-1][1] == d:
            out[-1] = (out[-1][0] + 1, d)
        else:
            out.append((1, d))
    return out


def _flat(entries):
    out = []
    for c, d in entries:
        out.extend([d] * c)
    return out


# ================================================================
# B17-9 — sync: presented timelines, shape floors,
#         Q3 aggregate, video grid leg, bake
# ================================================================
SR = 48000


def _wav(path, samples):
    import numpy as np
    s = np.clip(samples, -32768, 32767).astype("<i2")
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(s.tobytes())
    return path


def _noise_master(seconds, seed=7, beeps=True):
    import numpy as np
    rng = np.random.default_rng(seed)
    x = rng.standard_normal(int(seconds * SR)) * 1500
    if beeps:
        for t0 in range(0, int(seconds) - 1, 4):
            seg = slice(int(t0 * SR),
                        int(t0 * SR) + 2400)
            x[seg] += np.sin(
                2 * np.pi * 1000
                * np.arange(2400) / SR) * 12000
    return x


def _sync(final, master, bound=0.05):
    return fg.sync_offset_check(str(final),
                                str(master), bound)


def section_sync(td):
    import numpy as np

    # -- B9-01: an honest pair PASSes.
    master = _noise_master(20)
    m = _wav(td / "b9-master.wav", master)
    f = _wav(td / "b9-final.wav", master.copy())
    fails, detail = _sync(f, m)
    check("B17-B9-01 an honest final/master pair "
          "PASSes the sync leg", not fails,
          f"{fails} {detail}")

    # -- B9-02: T-1 muting — 74% of every window
    # zeroed. The old peak floor (0.5) passed it
    # at peak ~0.51; the shape floors must not.
    mut = master.copy()
    rng = np.random.default_rng(3)
    win = int(2.5 * SR)
    for w0 in range(0, len(mut), win):
        seg = mut[w0:w0 + win]
        blocks = len(seg) // 10
        kill = rng.choice(blocks,
                          size=int(blocks * 0.74),
                          replace=False)
        for bidx in kill:
            seg[bidx * 10:(bidx + 1) * 10] = 0
    fm = _wav(td / "b9-muted.wav", mut)
    fails, detail = _sync(fm, m)
    check("B17-B9-02 74% in-window muting FAILs "
          "(T-1; envelope + ratio floors)",
          len(fails) > 0, f"{fails} {detail}")

    # -- B9-03/04: substitution at 45% and at
    # Hark's 38% (measured peak ~0.78 — above the
    # old floor's reach, below the new peak floor,
    # and the envelope must agree).
    for frac, tag in ((0.45, "B9-03"), (0.38, "B9-04")):
        sub = master.copy()
        other = _noise_master(20, seed=99,
                              beeps=False)
        mask = rng.random(len(sub)) < frac
        # substitute in 100 ms grains (speech-like
        # replacement, not sample confetti)
        grain = SR // 10
        gm = np.repeat(
            rng.random(len(sub) // grain + 1) < frac,
            grain)[:len(sub)]
        sub[gm] = other[gm]
        fs = _wav(td / f"b9-sub{int(frac * 100)}.wav",
                  sub)
        fails, detail = _sync(fs, m)
        check(f"B17-{tag} {int(frac * 100)}% "
              "per-window substitution FAILs (T-1 / "
              "Hark T)", len(fails) > 0,
              f"{fails} {detail}")

    # -- B9-05: music-bed masking — the master
    # carries narration over the settled bed
    # (-13.83 dB); a final whose narration is
    # muted to the bed alone must FAIL (the bed
    # correlates with itself at peak ~0.2).
    bed = np.random.default_rng(11).standard_normal(
        len(master)) * 1500 * 10 ** (-13.83 / 20)
    m_bed = _wav(td / "b9-master-bed.wav",
                 master + bed)
    f_bed = _wav(td / "b9-final-bed.wav", bed.copy())
    fails, detail = _sync(f_bed, m_bed)
    check("B17-B9-05 narration muted under the "
          "music bed FAILs (peak ~0.2, not a "
          "match)", len(fails) > 0,
          f"{fails} {detail}")
    f_full = _wav(td / "b9-final-full.wav",
                  master + bed)
    fails, detail = _sync(f_full, m_bed)
    check("B17-B9-05 the honest bed+narration "
          "final PASSes against the bed master",
          not fails, f"{fails} {detail}")

    # -- B9-06: placement — a uniform +125 ms
    # sample shift FAILs (unchanged from Batch
    # 16); a one-frame lag on a 30 fps video
    # final is the tolerance itself and PASSes;
    # two frames FAIL.
    sh = np.concatenate(
        [np.zeros(int(0.125 * SR)), master])[:len(master)]
    fsh = _wav(td / "b9-shift125.wav", sh)
    fails, detail = _sync(fsh, m)
    check("B17-B9-06 a +125 ms placement shift "
          "FAILs", len(fails) > 0,
          f"{fails} {detail}")
    # The tolerance is ONE FRAME of the final's
    # own video (Q3), tighter than the 50 ms spec
    # bound: a PCM-in-MP4 final (exact sample
    # positions) at exactly one frame of lag
    # PASSes; at two frames it FAILs.
    def mp4_final(audio, name):
        aw = _wav(td / (name + ".wav"), audio)
        dest = td / (name + ".mp4")
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=black:s=320x240:r=30:d=20",
                 "-i", str(aw), "-map", "0:v",
                 "-map", "1:a", "-c:v", "libx264",
                 "-preset", "veryfast", "-pix_fmt",
                 "yuv420p", "-c:a", "pcm_s16le",
                 str(dest)])
        assert r.returncode == 0, r.stderr
        return dest
    # An honest delayed final keeps ALL its
    # content and runs long by the delay — an
    # earlier form of this fixture truncated the
    # tail to the master's length, which is a
    # different defect (missing content), not a
    # pure placement lag.
    one_frame = np.concatenate(
        [np.zeros(1600), master])
    f_1f = mp4_final(one_frame, "b9-final-1f")
    fails, detail = _sync(f_1f, m)
    check("B17-B9-06 a lag of exactly ONE frame "
          "(33.3 ms at 30 fps) PASSes — it is the "
          "tolerance itself", not fails,
          f"{fails} {detail}")
    two_frames = np.concatenate(
        [np.zeros(3200), master])
    f_2f = mp4_final(two_frames, "b9-final-2f")
    fails, detail = _sync(f_2f, m)
    check("B17-B9-06 a lag of TWO frames FAILs "
          "even though it is inside the old "
          "50 ms bound", len(fails) > 0,
          f"{fails} {detail}")

    # -- B9-07: the Q3 aggregate, both sides.
    # A 600 s pair: ONE bad window is 1/240 of
    # speech-active windows — tolerated and
    # REPORTED; TWO CONSECUTIVE bad windows
    # (5 s of continuous wrongness) FAIL.
    long_master = _noise_master(600, seed=21)
    ml = _wav(td / "b9-long-master.wav", long_master)
    one = long_master.copy()
    other = _noise_master(600, seed=33, beeps=False)
    w0 = 100 * SR
    one[w0:w0 + int(2.5 * SR)] = \
        other[w0:w0 + int(2.5 * SR)]
    f1 = _wav(td / "b9-long-one.wav", one)
    fails, detail = _sync(f1, ml)
    check("B17-B9-07 one bad window in 600 s is "
          "tolerated and reported, not failed "
          "(Q3 aggregate: <= 0.5%, not consecutive)",
          not fails and "tolerated" in detail,
          f"{fails} {detail}")
    two = long_master.copy()
    two[w0:w0 + int(5 * SR)] = other[w0:w0 + int(5 * SR)]
    f2 = _wav(td / "b9-long-two.wav", two)
    fails, detail = _sync(f2, ml)
    check("B17-B9-07 two consecutive bad windows "
          "FAIL (>= 5 s of continuous wrongness)",
          len(fails) > 0, f"{fails} {detail}")

    # -- B9-08: a mid-film jump with a compensating
    # jump back (60 s): the windows between the
    # jumps sit at a constant wrong lag — several
    # consecutive failing windows, FAIL.
    jm = _noise_master(60, seed=43)
    mj = _wav(td / "b9-jump-master.wav", jm)
    jumped = np.concatenate([
        jm[:20 * SR],
        jm[20 * SR + 9600:40 * SR + 9600],
        jm[40 * SR:]])
    fj = _wav(td / "b9-jump-final.wav",
              jumped[:60 * SR])
    fails, detail = _sync(fj, mj)
    check("B17-B9-08 a mid-film +200 ms jump with "
          "a compensating jump back FAILs",
          len(fails) > 0, f"{fails} {detail}")

    # -- B9-14 (coordinator acceptance addendum,
    # 2026-11-28): the shape floors are calibrated
    # for LOSSY production audio. B9-01..13 compare
    # WAV against WAV; production finals are AAC.
    # A speech-like master (harmonic stack,
    # syllabic envelope, pauses — NOT white noise:
    # AAC decorrelates white noise to a ~0.64
    # correlation peak by codec physics, measured)
    # encoded AAC 192k, the production codec,
    # PASSes; the same pair shifted +100 ms FAILs.
    # Calibration evidence: the coordinator's probe
    # on real E10 narration (P1-main.wav, AAC
    # 192k) measured 44/44 windows PASS at lag
    # 0.0000 s while the white-noise pair FAILed —
    # the Batch 16 T4c/T9c honest controls were
    # migrated to lossless for the same reason.
    t = np.arange(20 * SR) / SR
    env = (np.sin(2 * np.pi * 2.3 * t) > -0.2) \
        * (0.75 + 0.25 * np.sin(2 * np.pi * 0.9 * t))
    speech = np.zeros(20 * SR)
    for h, a in ((1, 1.0), (2, 0.6), (3, 0.45),
                 (4, 0.3), (5, 0.2), (7, 0.12)):
        speech += a * np.sin(
            2 * np.pi * 120 * h * t
            + 0.3 * np.sin(2 * np.pi * 5 * t))
    speech = speech * env * 9000
    sm = _wav(td / "b9-speech-master.wav", speech)

    def aac_final(audio, name):
        aw = _wav(td / (name + ".wav"), audio)
        dest = td / (name + ".mp4")
        r = run(["ffmpeg", "-y", "-v", "error",
                 "-f", "lavfi", "-i",
                 "color=c=black:s=320x240:r=30:d=20",
                 "-i", str(aw), "-map", "0:v",
                 "-map", "1:a", "-c:v", "libx264",
                 "-preset", "veryfast", "-pix_fmt",
                 "yuv420p", "-c:a", "aac", "-b:a",
                 "192k", "-ar", "48000", "-ac", "1",
                 str(dest)])
        assert r.returncode == 0, r.stderr
        return dest

    fsp = aac_final(speech, "b9-speech-final")
    fails, detail = _sync(fsp, sm)
    check("B17-B9-14 a speech-like master through "
          "the production AAC encode PASSes (floor "
          "calibration)", not fails,
          f"{fails} {detail}")
    shifted = np.concatenate(
        [np.zeros(int(0.1 * SR)),
         speech])[:20 * SR]
    fss = aac_final(shifted, "b9-speech-shift")
    fails, detail = _sync(fss, sm)
    check("B17-B9-14 the same AAC pair shifted "
          "+100 ms FAILs", len(fails) > 0,
          f"{fails} {detail}")

    # -- B9-09: T-4 — a final 2 s LONGER than its
    # master (extra tail no window tiles) FAILs
    # on the presented-duration binding.
    longer = np.concatenate(
        [master, _noise_master(2, seed=55)[:2 * SR]])
    fl = _wav(td / "b9-longer.wav", longer)
    fails, detail = _sync(fl, m)
    check("B17-B9-09 a final longer than the "
          "master by 2 s FAILs (presented "
          "durations must bind)", len(fails) > 0,
          f"{fails} {detail}")

    # -- B9-10: T-3 shapes. The master is an m4a
    # whose stts carries a mid-file timestamp
    # gap (0.5 s, then the 75 ms shape): sample
    # count unchanged. The gate must refuse it —
    # its two timelines disagree.
    m4a = td / "b9-master.m4a"
    r = run(["ffmpeg", "-y", "-v", "error", "-i",
             str(m), "-c:a", "aac", "-b:a", "192k",
             str(m4a)])
    assert r.returncode == 0, r.stderr
    honest_final = td / "b9-honest-final.m4a"
    r = run(["ffmpeg", "-y", "-v", "error", "-i",
             str(m), "-c:a", "aac", "-b:a", "192k",
             str(honest_final)])
    assert r.returncode == 0, r.stderr
    fails, detail = _sync(honest_final, m4a)
    check("B17-B9-10 an honest m4a master/final "
          "pair PASSes (control for the surgery)",
          not fails, f"{fails} {detail}")
    entries = read_stts(m4a, "soun")
    for gap_ms, tag in ((500, "500 ms"),
                        (75, "75 ms")):
        flat = _flat(entries)
        mid = len(flat) // 2
        flat[mid] += int(gap_ms * 48)
        gapped = td / f"b9-gapped{gap_ms}.m4a"
        rewrite_stts(m4a, gapped, "soun", _rle(flat))
        fails, detail = _sync(honest_final, gapped)
        check(f"B17-B9-10 a master with a {tag} "
              "stts gap FAILs — its two timelines "
              "disagree (T-3; the 75 ms shape also "
              "proves the min_hard_comp pinning)",
              len(fails) > 0
              and any("two timelines disagree"
                      in x for x in fails),
              f"{fails} {detail}")

    # -- B9-11: T-3 empty edit — a master whose
    # edit list opens with 0.5 s of dwell: the
    # presented decode carries the dwell, the
    # plain decode strips it; the gate refuses.
    edited = td / "b9-edited.m4a"
    insert_empty_edit(m4a, edited, "soun", 500)
    fails, detail = _sync(honest_final, edited)
    check("B17-B9-11 a master with a 0.5 s empty "
          "edit FAILs (T-3 dwell shape)",
          len(fails) > 0, f"{fails} {detail}")

    # -- B9-12: the video-timeline leg (T-2).
    # An honest small final PASSes media_check's
    # grid leg; the same file with frame 1+
    # shifted +125 ms (last frame compensated,
    # start/duration/count identical) FAILs it.
    vid = td / "b9-vid.mp4"
    r = run(["ffmpeg", "-y", "-v", "error",
             "-f", "lavfi", "-i",
             "testsrc2=s=320x240:r=30:d=4",
             "-i", str(m4a), "-map", "0:v",
             "-map", "1:a", "-c:v", "libx264",
             "-preset", "veryfast", "-pix_fmt",
             "yuv420p", "-c:a", "copy",
             "-shortest", str(vid)])
    assert r.returncode == 0, r.stderr
    spec = json.loads((SRC / "deliverable-spec.json")
                      .read_text())
    mspec = spec["media"]
    # B17-4 migration: the parity bound is a code
    # constant in final_gates now (it left the spec).
    parity = fg.AV_PARITY_MAX_ABS_S

    def grid_fail_lines(p):
        fl, _meas = fg.media_check(str(p), mspec,
                                   parity)
        return [x for x in fl if "frame grid" in x
                or "frame timestamps" in x]
    check("B17-B9-12 the honest video file has "
          "NO grid-leg failure",
          grid_fail_lines(vid) == [],
          str(grid_fail_lines(vid)))
    ventries = read_stts(vid, "vide")
    vflat = _flat(ventries)
    # +125 ms on frame 1's delta: every later frame
    # sits 125 ms off the grid the first and last
    # stamps define (125 ms = 3.75 frame deltas at
    # any timescale — a delta IS one frame).
    vflat[1] += int(round(vflat[0] * 3.75))
    shifted = td / "b9-vid-shifted.mp4"
    rewrite_stts(vid, shifted, "vide", _rle(vflat))
    lines = grid_fail_lines(shifted)
    check("B17-B9-12 video frames from frame 1 "
          "shifted +125 ms FAIL the grid leg (T-2)",
          len(lines) > 0, str(lines))

    # -- B9-13: the bake reads the PRESENTED
    # timeline (T-3): a gapped m4a master whose
    # two timelines disagree is refused by
    # bake_master_audio; the honest m4a master
    # bakes.
    import render_chunks as rc
    work = td / "bake-work"
    work.mkdir(exist_ok=True)
    plan = len(master)
    baked, detail_b = rc.bake_master_audio(
        str(m4a), plan, work)
    check("B17-B9-13 the honest m4a master bakes "
          "to the plan", baked is not None,
          detail_b)
    flat = _flat(entries)
    flat[len(flat) // 2] += int(1.0 * SR)
    gapped2 = td / "b9-gapped-bake.m4a"
    rewrite_stts(m4a, gapped2, "soun", _rle(flat))
    # Fixture premise, measured on the gate's own
    # decodes: a mid-file stts gap does NOT extend
    # the presented total on this ffmpeg (the
    # plain decode drops about the gap's worth of
    # samples; the presented total stays honest) —
    # what it breaks is the AGREEMENT between the
    # master's two timelines, and the placement of
    # every sound after the gap. The premise is
    # therefore the disagreement itself.
    pres = fg._decode_pcm(gapped2, presentation=True)
    plain = fg._decode_pcm(gapped2)
    premise = pres is not None and plain is not None \
        and abs(len(pres) - len(plain)) \
        > rc.BAKE_TOLERANCE_SAMPLES
    baked_g, detail_g = rc.bake_master_audio(
        str(gapped2), plan, work)
    check("B17-B9-13 a master with a 1.0 s stts "
          "gap is REFUSED by the bake (its two "
          "timelines disagree — sounds after the "
          "gap sit a full gap late)",
          premise and baked_g is None
          and "beyond the bake tolerance" in detail_g,
          f"premise={premise} "
          f"pres={None if pres is None else len(pres)} "
          f"plain={None if plain is None else len(plain)} "
          f"plan={plan} :: {detail_g}")


# ================================================================
# B17-6 — face (members, orientation, redetection,
#         chain validation) + ink + check_render
# ================================================================
def _det(x, y, w, h, score, eyes=None):
    if eyes is None:
        eyes = [(x + 0.3 * w, y + 0.35 * h),
                (x + 0.7 * w, y + 0.35 * h)]
    return {"x": float(x), "y": float(y), "w": float(w),
            "h": float(h), "score": float(score),
            "landmarks": eyes}


def _eval_face(fo, face, plates, size=(1920, 1080)):
    chain = fo.backdrop_chain(size[0], size[1],
                              size[0], size[1])
    carrier = {"bbox": {"x": 0, "y": 0, "w": size[0],
                        "h": size[1]}}
    # bound=10: the occluder dilation for transform
    # error — the identity chain's true error is 0;
    # 10 px keeps the fixture geometries honest
    # without bridging distinct eyes.
    return fo._evaluate_face(
        face, 0, carrier, chain, {},
        lambda ci, fr: list(plates), 10.0,
        size[0], size[1], 30, 1.0, 30)


def section_face(td):
    import face_overlap as fo

    # -- B6-01: G-1 — a claimed-but-not-extended
    # detection seeds its own face (the executed
    # geometry: truncated seed claiming the full
    # detection at IoU 0.44, centre 2 px below the
    # expanded box's edge).
    seed = _det(100, 100, 400, 176, 0.90,
                eyes=[(220, 140), (380, 140)])
    full = _det(100, 100, 400, 400, 0.60,
                eyes=[(220, 240), (380, 240)])
    out = fo.classify_detections([full, seed])
    boxes = sorted((f["x"], f["y"], f["w"], f["h"])
                   for f in out["faces"])
    check("B17-B6-01 the truncated seed no longer "
          "absorbs the full detection: TWO faces "
          "are classified (G-1)",
          boxes == [(100.0, 100.0, 400.0, 176.0),
                    (100.0, 100.0, 400.0, 400.0)],
          str(boxes))
    out_rev = fo.classify_detections([seed, full])
    boxes_rev = sorted((f["x"], f["y"], f["w"],
                        f["h"]) for f in out_rev["faces"])
    check("B17-B6-01 the classification is "
          "input-order invariant",
          boxes_rev == boxes, str(boxes_rev))
    # Tied scores: whichever detection seeds first,
    # the FULL face's eyes must be judged — as its
    # own face (truncated seeds first) or as the
    # seed the truncated detection joins as a
    # member (full seeds first). The pre-fix order
    # dependence was the full face VANISHING in one
    # order; a plate over its eyes must violate in
    # BOTH orders now.
    plate_full = (100, 220, 400, 40)
    tied_ok = []
    for pair in (
            [_det(100, 100, 400, 176, 0.90,
                  eyes=[(220, 140), (380, 140)]),
             _det(100, 100, 400, 400, 0.90,
                  eyes=[(220, 240), (380, 240)])],
            [_det(100, 100, 400, 400, 0.90,
                  eyes=[(220, 240), (380, 240)]),
             _det(100, 100, 400, 176, 0.90,
                  eyes=[(220, 140), (380, 140)])]):
        out_t = fo.classify_detections(pair)
        tied_ok.append(any(
            any(v["rule"] == "landmark-eye"
                for v in _eval_face(fo, f,
                                    [plate_full])
                ["violations"])
            for f in out_t["faces"]))
    check("B17-B6-01 tied scores: the full face's "
          "eyes are judged in BOTH input orders",
          all(tied_ok), str(tied_ok))
    # the H10 pair still unions (centre inside the
    # expanded seed): ONE face, the true 400x400.
    h10 = fo.classify_detections(
        [_det(100, 100, 400, 400, 0.60),
         _det(100, 100, 400, 200, 0.90)])
    check("B17-B6-01 the H10 pair still unions to "
          "the true box (ratified rule unchanged)",
          len(h10["faces"]) == 1
          and h10["faces"][0]["h"] == 400.0,
          str([(f["w"], f["h"]) for f in h10["faces"]]))

    # -- B6-02: G-1 judgement — plates over the
    # FULL face's eyes now violate (the pre-fix
    # code judged only the truncated seed and
    # PASSed).
    faces = {f["h"]: f for f in out["faces"]}
    plate = (100, 220, 400, 40)  # over y=240 eyes
    rec_full = _eval_face(fo, faces[400.0], [plate])
    check("B17-B6-02 a plate over the full face's "
          "eyes is a landmark-eye violation (G-1)",
          any(v["rule"] == "landmark-eye"
              for v in rec_full["violations"]),
          str(rec_full["violations"]))
    rec_seed = _eval_face(fo, faces[176.0], [plate])
    check("B17-B6-02 the truncated seed's own "
          "eyes (y=140) are NOT hit by that plate "
          "(control)",
          not any(v["rule"] == "landmark-eye"
                  for v in rec_seed["violations"]),
          str(rec_seed["violations"]))

    # -- B6-03: the IoU-0.333 merge — the second
    # face becomes a MEMBER and its eyes are
    # judged on its own geometry.
    a = _det(0, 0, 300, 300, 0.95,
             eyes=[(75, 105), (195, 105)])
    b = _det(150, 0, 300, 300, 0.90,
             eyes=[(270, 105), (390, 105)])
    out3 = fo.classify_detections([a, b])
    check("B17-B6-03 two faces at IoU 0.333 "
          "classify as one face WITH the second "
          "as a member (no silent absorption)",
          len(out3["faces"]) == 1
          and len(out3["faces"][0].get(
              "members", [])) == 2,
          str([(f["w"], f["h"],
                len(f.get("members", [])))
               for f in out3["faces"]]))
    plate_b = (250, 85, 190, 40)  # B's eyes only
    rec3 = _eval_face(fo, out3["faces"][0], [plate_b],
                      size=(900, 600))
    check("B17-B6-03 a plate over the MEMBER's "
          "eyes violates, naming the member",
          any(v["rule"] == "landmark-eye"
              and v.get("member", {}).get("x") == 150.0
              for v in rec3["violations"]),
          str(rec3["violations"]))

    # -- B6-04: G-5 — the union-eyes shape at two
    # scales: the member extends below the seed;
    # its eyes sit where the union's band never
    # looks. A plate there violates via the
    # member.
    s5 = _det(0, 0, 400, 300, 0.92,
              eyes=[(120, 105), (280, 105)])
    m5 = _det(0, 60, 400, 440, 0.88,
              eyes=[(120, 214), (280, 214)])
    out5 = fo.classify_detections([s5, m5])
    plate_m = (80, 194, 240, 40)  # member eyes only
    rec5 = _eval_face(fo, out5["faces"][0], [plate_m],
                      size=(900, 700))
    check("B17-B6-04 a plate over the extending "
          "member's eyes violates (G-5 union-eyes)",
          any(v["rule"] == "landmark-eye"
              and v.get("member", {}).get("y") == 60.0
              for v in rec5["violations"]),
          str(rec5["violations"]))
    rec5n = _eval_face(fo, out5["faces"][0], [],
                       size=(900, 700))
    check("B17-B6-04 no plate, no violation "
          "(control)",
          rec5n["violations"] == [],
          str(rec5n["violations"]))

    # -- B6-05: G-3 — ONE orientation authority.
    # The Hark fixtures (guarded): the Comment-
    # chunk PNG must NOT be rotated by detection
    # (the derivation path never rotates it); the
    # genuine-XMP PNG rotates identically on both
    # paths (Pillow folds it into EXIF).
    from PIL import Image, ImageOps
    hk = Path.home() / ("workspace/studio-work/"
                        "runtime/final-redteam-"
                        "hark-verify")
    for name, want in (("g3_comment.png", (400, 200)),
                       ("g3_xmp_itxt.png", (200, 400)),
                       ("g3_plain.png", (400, 200))):
        p = hk / name
        if p.exists():
            with Image.open(p) as im:
                got = fo._apply_orientation(
                    im.copy(), p).size
                ref = ImageOps.exif_transpose(
                    im.copy()).size
            check(f"B17-B6-05 {name}: detection and "
                  "derivation read the same "
                  "dimensions (one authority)",
                  got == ref == want,
                  f"fo={got} exif={ref} want={want}")

    # -- B6-06: malformed camera records fail as
    # NAMED validation errors, not KeyErrors.
    good_el = {"bbox": {"x": 560, "y": 90, "w": 400,
                        "h": 450},
               "crop": {"x0": 0.25, "y0": 0.20,
                        "x1": 0.75, "y1": 0.65},
               "cam": {"from": {"z": 1.0, "cx": 760,
                                "cy": 315},
                       "to": {"z": 1.0, "cx": 760,
                             "cy": 315},
                       "land_s": 1.0}}
    try:
        fo.doc_chain(1600, 2000, good_el, 1920, 1080)
        good_ok = True
    except Exception:
        good_ok = False
    check("B17-B6-06 a well-formed cam record "
          "builds its chain (control)", good_ok)
    for tag, bad_el in (
            ("cam missing 'to'",
             {**good_el, "cam": {"from": {
                 "z": 1.0, "cx": 760, "cy": 315}}}),
            ("cam 'from' missing fields",
             {**good_el, "cam": {
                 "from": {"z": 1.0},
                 "to": {"z": 1.0, "cx": 760,
                        "cy": 315}}}),
            ("zoom missing fields",
             {"bbox": dict(good_el["bbox"]),
              "zoom": {"z": 1.5}})):
        try:
            fo.doc_chain(1600, 2000, bad_el, 1920, 1080)
            raised = None
        except fo.FaceDataError as exc:
            raised = str(exc)
        except Exception as exc:  # KeyError etc.
            raised = f"WRONG TYPE: {type(exc).__name__}"
        check(f"B17-B6-06 malformed record ({tag}) "
              "raises FaceDataError, not a traceback "
              "type", raised is not None
              and not raised.startswith("WRONG"),
              str(raised))
    try:
        fo.photo_chain(1000, 800, None,
                       {"scaleFrom": 1.0}, 1920, 1080)
        raised = None
    except fo.FaceDataError as exc:
        raised = str(exc)
    except Exception as exc:
        raised = f"WRONG TYPE: {type(exc).__name__}"
    check("B17-B6-06 a malformed photo camera "
          "raises FaceDataError",
          raised is not None
          and not raised.startswith("WRONG"),
          str(raised))

    # -- B6-07: ink — the faint continuation both
    # measurers must now see, and the chromatic
    # shape only the oracle can see.
    import measure_text_block as mtb
    import pixel_oracle as oracle
    from PIL import ImageDraw
    page = Image.new("L", (800, 600), 246)
    dr = ImageDraw.Draw(page)
    for row, txt in enumerate(
            ("THE LEDGER OF THE PANIC", 
             "WAS KEPT IN A SINGLE HAND",
             "AND THE ACCOUNT CLOSED")):
        dr.text((40, 60 + row * 40), txt, fill=60)
    # the faint continuation: 224 on 246, its own
    # row of glyph blocks running to x ~ 728
    for gx in range(340, 722, 10):
        dr.rectangle([gx, 220, gx + 6, 228], fill=224)
    measured, _s, _f, _w, _h = mtb._extract_ink(page)
    max_x = max((x for x, y in measured), default=0)
    omask = oracle.ink_mask(page.convert("RGB"))
    o_cols = [i for i in range(800) if omask[:, i].any()]
    o_max = max(o_cols) if o_cols else 0
    check("B17-B6-07 the derivation sees the "
          "faint continuation (224 on 246) to "
          "its true end (x > 700)",
          max_x > 700, f"max_x={max_x}")
    check("B17-B6-07 the oracle sees it too, at "
          "least as far (containment superset)",
          o_max >= max_x, f"oracle={o_max} "
          f"derivation={max_x}")
    chroma = Image.new("RGB", (400, 200),
                       (159, 159, 159))
    dr2 = ImageDraw.Draw(chroma)
    dr2.rectangle([100, 80, 300, 120],
                  fill=(100, 200, 100))
    o_chroma = int(oracle.ink_mask(chroma).sum())
    gray_ink, _s2, _f2, _w2, _h2 = mtb._extract_ink(
        chroma.convert("L"))
    in_shape = sum(1 for (x, y) in gray_ink
                   if 100 <= x <= 300 and 80 <= y <= 120)
    check("B17-B6-07 iso-luminant chromatic ink: "
          "the oracle sees it, the grayscale "
          "derivation does not (independent "
          "definitions)", o_chroma > 5000
          and in_shape == 0,
          f"oracle={o_chroma} derivation={in_shape}")

    # -- B6-08: redetection at the carrier's
    # magnification (G-4). Detector-dependent:
    # the Nixon pool photo (guarded), downscaled
    # until its face is small; the tiles pass at
    # magnification must find what the 1.0 search
    # cannot confirm.
    pool = Path.home() / ("workspace/studio-work/"
                          "runtime/e9/frozen/"
                          "pool-src-files/"
                          "nixon-address-close.jpg")
    if pool.exists():
        try:
            import cv2  # noqa: F401
            detector_ok = True
        except ImportError:
            detector_ok = False
        if not detector_ok:
            check("B17-B6-08 detector unavailable "
                  "in this interpreter — run under "
                  "the runtime python3.13 with "
                  "kitdeps313 on PYTHONPATH",
                  False, "cv2 not importable")
        else:
            full = fo.enumerate_backing(str(pool), 1.0)
            if not full["faces"]:
                check("B17-B6-08 the pool photo "
                      "yields a face at native "
                      "scale (fixture premise)",
                      False, str(full["passes"]))
            else:
                face0 = full["faces"][0]
                from PIL import Image as _Im
                with _Im.open(pool) as im:
                    iw, ih = im.size
                # The G-4 construction, measured on
                # this detector: the photo pasted at
                # a scale where its face is 12 px
                # wide onto a 1920x1080 canvas (wide
                # enough that the 2x small-native
                # pass does not run — the ONLY pass
                # that can find the face is the
                # onscreen-tiles pass at the carrier
                # magnification). At 1.0 redetection
                # reports not_found; at 5.0 it finds
                # the face. (At 16 px and above the
                # native pass finds this portrait —
                # the gap lives at the floor.)
                scale = 12.0 / face0["w"]
                canvas = _Im.new("RGB", (1920, 1080),
                                 (20, 20, 20))
                with _Im.open(pool) as im:
                    canvas.paste(
                        im.resize(
                            (max(1, int(iw * scale)),
                             max(1, int(ih * scale)))),
                        (100, 100))
                small = td / "b6-canvas.jpg"
                canvas.save(small, quality=92)
                claimed = {"x": 100 + face0["x"] * scale,
                           "y": 100 + face0["y"] * scale,
                           "w": face0["w"] * scale,
                           "h": face0["h"] * scale}
                out_1x = fo.redetection_outcome(
                    str(small), claimed, 1.0)
                out_mag = fo.redetection_outcome(
                    str(small), claimed, 5.0)
                check("B17-B6-08 redetection at the "
                      "carrier magnification finds "
                      "the 12 px face the 1.0 search "
                      "misses (G-4 tiles pass)",
                      out_1x == "not_found"
                      and out_mag == "found",
                      f"1.0={out_1x} mag5={out_mag}")


# ================================================================
# check_render fixtures (Section A bands/limits,
# Section D draw-on) — the batch7 fixture pattern
# ================================================================
def _spring(u):
    import math
    u = min(1.0, max(0.0, u))
    raw = 1.0 - (1.0 + 6.0 * u) * math.exp(-6.0 * u)
    return raw / (1.0 - 7.0 * math.exp(-6.0))


def _make_page(w, h, region, band):
    """Warm paper with glyph-like ink rows; the
    band's passage drawn as whole lines inside the
    band rect (the batch7 make_page recipe)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (w, h), (14, 13, 11))
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = region
    d.rectangle([x0, y0, x1 - 1, y1 - 1],
                fill=(232, 224, 205))
    ink = (40, 36, 30)
    y = y0 + 26
    rng = 7
    while y < y1 - 20:
        if band is not None:
            bx, by, bw, bh = band
            if y + 7 > by and y < by + bh:
                y += 24
                rng += 3
                continue
        x = x0 + 30
        while x < x1 - 60:
            seg = 40 + ((x * 31 + y * 17 + rng) % 90)
            d.rectangle([x, y, min(x + seg, x1 - 30),
                         y + 7], fill=ink)
            x += seg + 16
        y += 24
        rng += 3
    if band is not None:
        bx, by, bw, bh = band
        ly = by + 14
        while ly < by + bh - 14:
            x = bx + 18
            while x < bx + bw - 60:
                seg = 40 + ((x * 29 + ly * 13) % 80)
                d.rectangle(
                    [x, ly, min(x + seg, bx + bw - 18),
                     ly + 7], fill=ink)
                x += seg + 16
            ly += 24
    return img


def _paint_band(img, rect, opacity=1.0, sweep=1.0):
    from PIL import Image, ImageDraw
    x, y, w, h = rect
    sw = max(1, int(round(w * sweep)))
    base = img.crop((x, y, x + sw, y + h))
    layer = Image.blend(
        base, Image.new("RGB", base.size,
                        (201, 162, 39)), 0.30)
    d = ImageDraw.Draw(layer)
    bw = max(2, int(round(h * 0.014)))
    d.rectangle([0, 0, sw - 1, h - 1],
                outline=(232, 199, 143), width=bw)
    img.paste(Image.blend(base, layer, opacity),
              (x, y))
    return img


def _run_check_render(td, name, manifest, shotlist,
                      limits_path, segments=None,
                      bo_segments=None):
    man_p = td / f"{name}-manifest.json"
    man_p.write_text(json.dumps(manifest))
    sl_p = td / f"{name}-shotlist.json"
    sl_p.write_text(json.dumps({"shots": shotlist}))
    out_p = td / f"{name}-outcomes.json"
    cmd = [sys.executable,
           str(TOOLS / "check_render.py"),
           "--manifest", str(man_p),
           "--shotlist", str(sl_p),
           "--limits", str(limits_path),
           "--outcomes-out", str(out_p)]
    if segments is not None:
        seg_p = td / f"{name}-segments.json"
        seg_p.write_text(json.dumps(segments))
        cmd += ["--segments", str(seg_p)]
    if bo_segments is not None:
        bo_p = td / f"{name}-band-off.json"
        bo_p.write_text(json.dumps(
            {"segments": bo_segments}))
        cmd += ["--band-off-segments", str(bo_p)]
    r = run(cmd, timeout=900)
    outcomes = {}
    if out_p.exists():
        outcomes = json.loads(out_p.read_text())
    return outcomes, r.stdout + r.stderr


def _section_f_lines(outcomes, section):
    # check_render's outcomes doc carries the
    # failure lines in the TOP-LEVEL failures list
    # as {check_id, line} dicts, the check_id
    # prefixed by its section ("A:*:", "D:*:").
    out = []
    for f in outcomes.get("failures", []) or []:
        if isinstance(f, dict):
            if str(f.get("check_id", "")).startswith(
                    section + ":"):
                out.append(str(f.get("line", "")))
        elif isinstance(f, str):
            out.append(f)
    return out


def section_render(td):
    limits_path = SRC / "limits.json"
    doc_bbox = {"x": 186, "y": 262, "w": 1548,
                "h": 556}
    zoom = {"z": 1.5, "cx": 960, "cy": 540,
            "land_s": 2.0}

    def manifest_with(bands):
        els = [{"id": "S1:doc", "kind": "doc",
                "bbox": dict(doc_bbox),
                "frames": {"from": 0, "to": 239},
                "zoom": dict(zoom)}]
        for i, (bbox, draw) in enumerate(bands):
            els.append({"id": f"S1:band{i}",
                        "kind": "band", "bbox": bbox,
                        "frames": {"from": 30, "to": 200},
                        "draw": draw})
        return {"env": {"width": 1920, "height": 1080,
                        "fps": 30},
                "title": {"text": "T", "width": 10},
                "shots": [{"shot_id": "S1",
                           "template": "DocPage",
                           "elements": els}]}
    shotlist = [{"shot_id": "S1", "template": "DocPage",
                 "duration_s": 8.0, "asset_id": "A1",
                 "asset": {"file": "page.jpg"},
                 "narration": {"cue_id": "C1"},
                 "props": {}}]
    clean_band = ({"x": 376, "y": 428, "w": 1150,
                   "h": 138}, {"from": 1.0, "to": 3.0})
    bad_band = ({"x": 700, "y": 428, "w": 1150,
                 "h": 138}, {"from": 1.0, "to": 1.3})

    # control: the clean band alone — no band F lines
    outcomes, log = _run_check_render(
        td, "a-clean", manifest_with([clean_band]),
        shotlist, limits_path)
    lines = _section_f_lines(outcomes, "A")
    band_lines = [x for x in lines
                  if "band" in x and "S1" in x]
    check("B17-B6-09 control: a clean single band "
          "raises no band failure in Section A",
          band_lines == [], f"{band_lines} :: {log[-300:]}")

    # the second band leaves the frame AND draws
    # too fast: BOTH failures must fire (the
    # first-band-only form saw neither).
    outcomes, log = _run_check_render(
        td, "a-two", manifest_with([clean_band,
                                    bad_band]),
        shotlist, limits_path)
    lines = _section_f_lines(outcomes, "A")
    check("B17-B6-09 a SECOND band leaving the "
          "frame FAILs Section A (every band is "
          "judged, not the first)",
          any("highlight band leaves the frame" in x
              for x in lines), str(lines))
    check("B17-B6-09 a SECOND band with a 0.3 s "
          "draw window FAILs Section A (every "
          "band's draw is judged)",
          any("band draw window" in x for x in lines),
          str(lines))

    # limits-absent: deleting the band-fit zoom
    # key must fail closed with a named F line —
    # the old form silently judged by the literal
    # 1.15 buried in the code.
    doc = json.loads(limits_path.read_text())
    del doc["gates"]["docpage_band_fit_min_zoom"]
    thin = td / "limits-thin.json"
    thin.write_text(json.dumps(doc))
    outcomes, log = _run_check_render(
        td, "a-thin", manifest_with([clean_band]),
        shotlist, thin)
    lines = _section_f_lines(outcomes, "A")
    check("B17-B6-09 a limits file missing "
          "gates.docpage_band_fit_min_zoom FAILs "
          "closed, naming the key (no literal "
          "fallback)",
          any("docpage_band_fit_min_zoom" in x
              and "absent" in x for x in lines),
          f"{lines} :: {log[-200:]}")

    # -- B6-10: the draw-on proof under a push-in
    # that moves the band's centre. The end-state
    # zones (the old form) sit ~half a band away
    # from the early band and read its drawn zone
    # cold; the proof must measure the zones at
    # the early frame's own camera state.
    sid = "D1"
    doc = dict(doc_bbox)
    base_band = {"x": 500, "y": 428, "w": 700,
                 "h": 138}
    zoom_d = {"z": 2.0, "cx": 1300, "cy": 800,
              "land_s": 5.0}
    fx = doc["x"] + doc["w"] / 2
    fy = doc["y"] + doc["h"] / 2

    def state(t):
        p = _spring(t / zoom_d["land_s"])
        z = 1.0 + (zoom_d["z"] - 1.0) * p
        return (z, fx + (zoom_d["cx"] - fx) * p,
                fy + (zoom_d["cy"] - fy) * p)

    def rect_at(t, rect):
        z, cx, cy = state(t)
        x0 = cx + z * (rect["x"] - fx)
        x1 = cx + z * (rect["x"] + rect["w"] - fx)
        y0 = cy + z * (rect["y"] - fy)
        y1 = cy + z * (rect["y"] + rect["h"] - fy)
        return (int(round(x0)), int(round(y0)),
                int(round(x1 - x0)), int(round(y1 - y0)))

    # The page is composed in END-state coordinates
    # (the doc and its passage as the landed camera
    # sees them); each frame is the WHOLE
    # composition warped by the similarity that
    # takes the end camera state to the state at t
    # — the camera moves the page and the band
    # together, as the renderer does. (An earlier
    # form of this fixture moved only the band over
    # a static page; the band then sat over the
    # wrong passage at early frames and the
    # containment proof failed it honestly.)
    end_rect = rect_at(7.0, base_band)
    end_doc = rect_at(7.0, doc)
    page = _make_page(
        1920, 1080,
        (end_doc[0], end_doc[1],
         end_doc[0] + end_doc[2],
         end_doc[1] + end_doc[3]), end_rect)
    from PIL import Image as _Im2
    z_e, cx_e, cy_e = state(7.0)
    frames_dir = td / "d1-frames"
    frames_dir.mkdir(exist_ok=True)
    n_frames = 210
    for f in range(n_frames):
        img = page.copy()
        t = f / 30
        if 6 <= f < 200:
            fi = min(1.0, max(0.0, (f - 6) / 8))
            fo = min(1.0, max(0.0, (200 - f) / 5))
            op = min(fi, fo)
            if op > 0:
                sweep = _spring((t - 0.2) / 1.8) \
                    if t >= 0.2 else 0.0
                if sweep > 0:
                    _paint_band(img, end_rect,
                                opacity=op, sweep=sweep)
        z_t, cx_t, cy_t = state(t)
        r = z_t / z_e
        if abs(r - 1.0) > 1e-9:
            img_r = img.resize(
                (max(1, round(1920 * r)),
                 max(1, round(1080 * r))),
                _Im2.LANCZOS)
            frame = _Im2.new("RGB", (1920, 1080),
                             (14, 13, 11))
            frame.paste(img_r,
                        (round(cx_t - r * cx_e),
                         round(cy_t - r * cy_e)))
            img = frame
        img.save(frames_dir / f"f{f:03d}.png")
    video = td / "d1.mp4"
    r = run(["ffmpeg", "-y", "-v", "error",
             "-framerate", "30", "-i",
             str(frames_dir / "f%03d.png"),
             "-c:v", "libx264", "-preset", "veryfast",
             "-crf", "10", "-pix_fmt", "yuv420p",
             str(video)])
    assert r.returncode == 0, r.stderr
    manifest = {
        "env": {"width": 1920, "height": 1080,
                "fps": 30},
        "title": {"text": "T", "width": 10},
        "shots": [{"shot_id": sid,
                   "template": "DocPage",
                   "elements": [
                       {"id": f"{sid}:doc",
                        "kind": "doc",
                        "bbox": dict(doc),
                        "frames": {"from": 0, "to": 209},
                        "zoom": dict(zoom_d)},
                       {"id": f"{sid}:band",
                        "kind": "band",
                        "bbox": dict(base_band),
                        "frames": {"from": 6, "to": 200},
                        "draw": {"from": 0.2,
                                 "to": 2.0}}]}]}
    bx0 = (base_band["x"] - doc["x"]) / doc["w"]
    by0 = (base_band["y"] - doc["y"]) / doc["h"]
    shotlist_d = [{"shot_id": sid,
                   "template": "DocPage",
                   "duration_s": 7.0, "asset_id": "A1",
                   "asset": {"file": "page.jpg"},
                   "narration": {"cue_id": "C1"},
                   "props": {"band": {
                       "x0": bx0, "y0": by0,
                       "x1": bx0 + base_band["w"]
                       / doc["w"],
                       "y1": by0 + base_band["h"]
                       / doc["h"]}}}]
    segments = [{"video": str(video), "fps": 30,
                 "shots": [{"shot_id": sid,
                            "start_frame": 0}]}]
    # v2.12 item 6 (remainder): the highlight oracle
    # measures a band only against a band-off render of
    # the same shot/frame — this fixture's frames 200+
    # are that reference (the camera has landed by
    # t=5 s, so frame 205 shows the with-frame's exact
    # camera state with the band gone). first_frame
    # shifts the index: the reference for the
    # with-frame (band_to - 5 = 195) lands on frame 205.
    bo_segments = [{"video": str(video), "fps": 30,
                    "first_frame": -10,
                    "shots": [{"shot_id": sid,
                               "start_frame": 0}]}]
    outcomes, log = _run_check_render(
        td, "d-move", manifest, shotlist_d,
        limits_path, segments, bo_segments=bo_segments)
    d_sec = outcomes.get("sections", {}).get("D", {})
    check("B17-B6-10 an honest draw-on under a "
          "centre-moving push-in PASSes Section D "
          "(zones measured at the early frame's "
          "camera state)",
          d_sec.get("outcome") == "PASS",
          f"{d_sec} :: {log[-400:]}")


def main():
    td = Path(tempfile.mkdtemp(prefix="b17b-"))
    section_flash(td)
    section_sync(td)
    section_face(td)
    section_render(td)
    return summary()


if __name__ == "__main__":
    raise SystemExit(main())
