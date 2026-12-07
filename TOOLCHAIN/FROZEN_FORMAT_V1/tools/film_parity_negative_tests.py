#!/usr/bin/env python3
"""film_parity_negative_tests.py — parity build (2026-12-07),
fix 2 of the Actions parity audit: the conformance checker
that did not exist.

Every case runs the REAL film_parity_check.py on synthetic
film pairs built here:

  identical        the same file against itself: every
                   frame identical, PSNR distribution null,
                   MAD exactly 0, SSIM exactly 1.
  encoder noise    the same frames at a much lower quality
                   encode: measured, finite PSNR in a sane
                   band, zero identical frames — the shape
                   of an honest cross-route pair.
  removed graphic  one 24x24 graphic deleted from film B
                   (the parity audit's executed
                   counterexample): the GLOBAL PSNR stays
                   high — global metrics alone would wave
                   it through — while the worst-tile leg
                   collapses on the affected tile.
  one-frame shift  film B shifted by one frame: pairing by
                   decoded index must show the damage
                   (SSIM median far below the noise pair).
  wrong word       film B renders APRIL where film A
                   renders MARCH inside a declared text
                   box: the box PSNR collapses and the OCR
                   leg's verdict is "different" (or NOT_RUN
                   where tesseract is absent — an
                   unavailable check, never a fake pass).
  pts offset       film B's stream starts 0.066667 s late
                   (the B-frame class): PTS-normalised
                   pairing still measures it identical;
                   the grid function itself refuses a
                   one-frame hole and a duplicate.
  chroma swap      film B's U/V planes are swapped: luma
                   stays near-lossless while chroma
                   collapses — a Y-only tool passes this.
  black flash      two black frames mid-film: the worst
                   frames and the 2-frame window name them
                   (the film average would pass it).
  audio            identical audio reads delay 0 /
                   correlation ~1; +300 ms reads late with
                   high correlation; a different tone's
                   correlation collapses; a missing track
                   reports MISSING_ONE.
  undeclared label FALLS vs RISES with no declared box:
                   the full-frame text leg flags it.
  refusals         a frame-count mismatch refuses; a
                   duration inconsistent with the frame
                   count and rate refuses (the L520
                   timeline-collapse class, exercised via
                   --fps against a known film).

Usage: python3 tools/film_parity_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKER = HERE / "film_parity_check.py"

FAILURES = []
W, H, FRAMES, FPS = 320, 180, 30, 30
TEXT_BOX = {"id": "headline", "frame": 5, "x": 60, "y": 20,
            "w": 200, "h": 44}
GRAPHIC = (250, 120, 24, 24)  # x, y, w, h


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name
          + (f" — {detail}" if detail and not cond else ""))
    if not cond:
        FAILURES.append(name)


def find_font():
    for cand in (
            "/usr/share/fonts/truetype/dejavu/"
            "DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/"
            "LiberationSans-Bold.ttf"):
        if Path(cand).is_file():
            return cand
    raise SystemExit("no test font found (DejaVu/Liberation)")


def build_frames(dirpath, word="MARCH", graphic=True,
                 shift=0, blackout=()):
    """30 PNG frames: dark ground, a moving light bar (so
    consecutive frames genuinely differ), a headline word
    in TEXT_BOX, and optionally the 24x24 graphic."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(find_font(), 30)
    d = Path(dirpath)
    d.mkdir(parents=True, exist_ok=True)
    for i in range(FRAMES):
        src = (i + shift) % FRAMES
        if i in blackout:
            Image.new("L", (W, H), 0).save(
                d / f"f{i:03d}.png")
            continue
        img = Image.new("L", (W, H), 24)
        dr = ImageDraw.Draw(img)
        # A wide, tall moving slab: a one-frame shift must
        # displace a large, bright region, or the shift case
        # measures the static background instead.
        bar_x = (src * 7) % 200
        dr.rectangle([bar_x, 84, bar_x + 110, 172], fill=120)
        dr.text((TEXT_BOX["x"] + 6, TEXT_BOX["y"] + 6),
                f"{word} 1933", font=font, fill=235)
        if graphic:
            gx, gy, gw, gh = GRAPHIC
            dr.rectangle([gx, gy, gx + gw - 1, gy + gh - 1],
                         fill=255)
        img.save(d / f"f{i:03d}.png")
    return d


def encode(frames_dir, out, crf=18, vf=None):
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate",
           str(FPS), "-i", str(Path(frames_dir) / "f%03d.png")]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", str(crf), str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return Path(out)


def encode_av(frames_dir, out, freq=None, delay_ms=0):
    """Video + an optional audio track (optionally
    delayed), for the audio leg's cases. The audio is
    seeded pink noise: aperiodic, so its waveform
    cross-correlation has ONE sharp peak (a periodic
    tone's correlation is ambiguous — the leg's first
    fixture taught that). `freq` selects the seed for
    compatibility with the call sites: 440 -> seed 42
    (the reference noise), anything else -> seed 7 (a
    different noise = wrong audio)."""
    cmd = ["ffmpeg", "-y", "-v", "error", "-framerate",
           str(FPS), "-i", str(Path(frames_dir) / "f%03d.png")]
    if freq is not None:
        seed = 42 if freq == 440 else 7
        cmd += ["-f", "lavfi", "-i",
                f"anoisesrc=color=pink:seed={seed}"
                f":duration=1:amplitude=0.7"]
    cmd += ["-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-crf", "18"]
    if freq is not None:
        if delay_ms:
            cmd += ["-filter_complex",
                    f"[1:a]adelay={delay_ms}:all=1[a]",
                    "-map", "0:v", "-map", "[a]"]
        cmd += ["-c:a", "aac", "-shortest"]
    cmd += [str(out)]
    r = subprocess.run(cmd, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    return Path(out)


def build_colour_frames(dirpath):
    """COLOUR frames (the greyscale fixtures cannot
    exercise the chroma leg): a gold slab on a blue field."""
    from PIL import Image, ImageDraw
    d = Path(dirpath)
    d.mkdir(parents=True, exist_ok=True)
    for i in range(FRAMES):
        img = Image.new("RGB", (W, H), (24, 40, 90))
        dr = ImageDraw.Draw(img)
        x = 20 + (i * 7) % 180
        dr.rectangle([x, 70, x + 90, 120],
                     fill=(220, 180, 40))
        dr.rectangle([30, 20, 290, 44], fill=(200, 60, 60))
        img.save(d / f"f{i:03d}.png")
    return d


def build_label_frames(dirpath, word):
    """Frames carrying ONE large word low in the frame —
    a chart label nobody declared a box for."""
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(find_font(), 44)
    d = Path(dirpath)
    d.mkdir(parents=True, exist_ok=True)
    for i in range(FRAMES):
        img = Image.new("L", (W, H), 24)
        dr = ImageDraw.Draw(img)
        dr.text((110, 66), word, font=font, fill=235)
        img.save(d / f"f{i:03d}.png")
    return d


def run_checker(a, b, *extra):
    out = Path(a).with_suffix(".report.json")
    r = subprocess.run(
        [sys.executable, str(CHECKER), str(a), str(b),
         "--out", str(out), *extra],
        capture_output=True, text=True)
    report = json.loads(out.read_text()) if out.is_file() \
        else None
    return r, report


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        fa = encode(build_frames(tmp / "base"),
                    tmp / "a.mp4", crf=18)

        # identical --------------------------------------
        r, rep = run_checker(fa, fa)
        check("identical pair measures (exit 0)",
              r.returncode == 0 and rep
              and rep["outcome"] == "MEASURED",
              (r.stdout + r.stderr)[:200])
        if rep:
            fr = rep["frames"]
            check("identical pair: all frames identical, "
                  "MAD 0, SSIM 1, PSNR null",
                  fr["identical_frames"] == FRAMES
                  and fr["mad_y"]["max"] == 0.0
                  and fr["ssim_y"]["min"] == 1.0
                  and fr["psnr_y_db"] is None,
                  str(fr)[:200])

        # encoder noise ----------------------------------
        fnoise = encode(build_frames(tmp / "base2"),
                        tmp / "noise.mp4", crf=34)
        r, rep = run_checker(fa, fnoise)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("encoder-noise pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            fr = rep["frames"]
            check("noise pair: finite PSNR in a sane band, "
                  "no identical frames",
                  fr["psnr_y_db"] is not None
                  and 15.0 < fr["psnr_y_db"]["median"] < 50.0
                  and fr["identical_frames"] == 0,
                  str(fr["psnr_y_db"])[:160])
            noise_ssim = fr["ssim_y"]["median"]

        # removed graphic --------------------------------
        fnograf = encode(build_frames(tmp / "nograf",
                                      graphic=False),
                         tmp / "nograf.mp4", crf=18)
        r, rep = run_checker(fa, fnograf)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("removed-graphic pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            glob = rep["frames"]["psnr_y_db"]["min"]
            tile = rep["tiles"]["worst_tile_psnr_y_db"]["min"]
            tile_mad = rep["tiles"]["worst_tile_mad_y"]["max"]
            # At this fixture's scale the 24x24 graphic is
            # ~1% of the frame, so the honest invariant is
            # the GAP: the global figure sits far above the
            # affected tile's collapse (at the audit's
            # 1920x1080 scale the same removal measured
            # 38.07 dB globally). A global-only read
            # understates the defect by that gap.
            check("removed graphic: GLOBAL PSNR sits far "
                  "above the affected tile (global metrics "
                  "alone understate the defect)",
                  glob is not None and tile is not None
                  and glob - tile > 6.0,
                  f"global min PSNR={glob} tile min={tile}")
            check("removed graphic: the worst-tile leg "
                  "collapses on the affected tile",
                  tile is not None and tile < 12.0
                  and tile_mad > 60.0,
                  f"worst tile PSNR={tile} MAD={tile_mad}")

        # one-frame shift --------------------------------
        fshift = encode(build_frames(tmp / "shift", shift=1),
                        tmp / "shift.mp4", crf=18)
        r, rep = run_checker(fa, fshift)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("one-frame-shift pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            check("shifted pairing shows the damage (SSIM "
                  "median clearly below the noise pair)",
                  rep["frames"]["ssim_y"]["median"]
                  < noise_ssim - 0.02,
                  f"shift SSIM={rep['frames']['ssim_y']['median']} "
                  f"vs noise {noise_ssim}")

        # wrong word in a text box -----------------------
        fword = encode(build_frames(tmp / "word",
                                    word="APRIL"),
                       tmp / "word.mp4", crf=18)
        boxes = tmp / "boxes.json"
        boxes.write_text(json.dumps([TEXT_BOX]))
        r, rep = run_checker(fa, fword, "--text-boxes",
                             str(boxes))
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("wrong-word pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            tb = rep["text_boxes"]
            pixel = tb["pixel"] if isinstance(tb, dict) \
                else tb
            check("wrong word: the box pixel leg collapses",
                  pixel[0]["psnr_y_db"] is not None
                  and pixel[0]["psnr_y_db"] < 25.0,
                  str(tb)[:200])
            if isinstance(tb, list):
                ocr = tb[0].get("ocr", {})
                if "verdict" in ocr:
                    check("wrong word: OCR verdict is "
                          "'different' (MARCH vs APRIL is "
                          "solid on both sides)",
                          ocr["verdict"] == "different",
                          str(ocr)[:240])
                else:
                    check("wrong word: OCR leg reports "
                          "NOT_RUN without tesseract, "
                          "never a fake pass",
                          ocr.get("status") == "NOT_RUN",
                          str(ocr)[:200])
            else:
                check("wrong word: OCR leg reports NOT_RUN "
                      "when tesseract is unavailable",
                      tb.get("ocr", {}).get("status")
                      == "NOT_RUN", str(tb)[:200])
        # the same box over the identical pair: OCR must
        # agree with itself.
        r, rep = run_checker(fa, fa, "--text-boxes",
                             str(boxes))
        if rep and isinstance(rep.get("text_boxes"), list):
            ocr = rep["text_boxes"][0].get("ocr", {})
            if "verdict" in ocr:
                check("identical pair: OCR verdict is "
                      "'identical'",
                      ocr["verdict"] == "identical",
                      str(ocr)[:240])

        # PTS offset (the B-frame class) ------------------
        foff = tmp / "offset.mp4"
        r0 = subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(fa),
             "-c", "copy", "-output_ts_offset", "0.066667",
             str(foff)], capture_output=True, text=True)
        assert r0.returncode == 0, r0.stderr
        r, rep = run_checker(fa, foff)
        check("PTS-offset pair measures: the 0.066667 s "
              "stream offset does not poison the pairing",
              r.returncode == 0 and rep
              and rep["outcome"] == "MEASURED"
              and rep["frames"]["identical_frames"] == FRAMES,
              (r.stdout + r.stderr)[:200])
        # The grid function itself, on synthetic PTS lists:
        # an offset grid is clean; a hole and a duplicate
        # diverge exactly where they occur.
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "film_parity_check", CHECKER)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        clean = [i / 30 + 0.066667 for i in range(30)]
        grid, div = mod.pts_grid(clean, 30)
        check("pts_grid: an offset clean grid verifies",
              div is None and grid == list(range(30)))
        hole = [i / 30 for i in range(30) if i != 10] \
            + [30 / 30]
        _, div = mod.pts_grid(hole, 30)
        check("pts_grid: a one-frame hole diverges at the "
              "hole", div == 10, f"div={div}")
        dup = [i / 30 for i in range(30)]
        dup[11] = 10 / 30
        _, div = mod.pts_grid(dup, 30)
        check("pts_grid: a duplicated timestamp diverges "
              "at the duplicate", div == 11, f"div={div}")

        # chroma swap (Y-only blindness) ------------------
        fcol = encode(build_colour_frames(tmp / "col"),
                      tmp / "colour.mp4", crf=18)
        fswap = encode(build_colour_frames(tmp / "col2"),
                       tmp / "swap.mp4", crf=18,
                       vf="format=yuv420p,swapuv")
        r, rep = run_checker(fcol, fswap)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("chroma-swap pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            fr = rep["frames"]
            check("chroma swap: luma stays near-lossless "
                  "while the chroma planes collapse (a "
                  "Y-only tool would pass this)",
                  (fr["psnr_y_db"] is None
                   or fr["psnr_y_db"]["median"] > 35.0)
                  and fr["psnr_u_db"]["median"] < 30.0
                  and fr["psnr_v_db"]["median"] < 30.0,
                  f"Y={fr['psnr_y_db']} U={fr['psnr_u_db']}")

        # 2-frame black flash (windowed leg) --------------
        fflash = encode(build_frames(tmp / "flash",
                                     blackout=(14, 15)),
                        tmp / "flash.mp4", crf=18)
        r, rep = run_checker(fa, fflash)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("black-flash pair measures (exit 0)", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            w2 = rep["windows"].get("2f", {})
            worst = rep["frames"]["worst_frames"]["psnr_y"]
            check("flash: the worst frames are the flash "
                  "frames and the 2-frame window names "
                  "them (averages alone would pass this)",
                  worst and worst[0]["frame"] in (14, 15)
                  and w2.get("worst_start_frame") in (13, 14)
                  and w2.get("worst_mean_mad_y", 0) > 40.0,
                  f"worst={worst[:2]} w2={w2}")

        # audio leg ---------------------------------------
        fav = encode_av(build_frames(tmp / "av"), tmp / "av.mp4",
                        freq=440)
        r, rep = run_checker(fav, fav)
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("audio pair (identical) measures", ok,
              (r.stdout + r.stderr)[:200])
        if ok:
            env = rep["audio"].get("correlation", {})
            check("identical audio: PRESENT_BOTH, delay 0, "
                  "correlation ~1",
                  rep["audio"]["status"] == "PRESENT_BOTH"
                  and env.get("b_delay_ms") == 0
                  and env.get("best_correlation", 0) > 0.99,
                  str(rep["audio"])[:240])
        fdelay = encode_av(build_frames(tmp / "av2"),
                           tmp / "av-delay.mp4", freq=440,
                           delay_ms=300)
        r, rep = run_checker(fav, fdelay)
        if rep and rep["outcome"] == "MEASURED":
            env = rep["audio"].get("correlation", {})
            check("delayed audio: the leg reports B late "
                  "by ~300 ms with high correlation",
                  200 <= (env.get("b_delay_ms") or 0) <= 400
                  and env.get("best_correlation", 0) > 0.9,
                  str(env)[:200])
        fwrong = encode_av(build_frames(tmp / "av3"),
                           tmp / "av-wrong.mp4", freq=880)
        r, rep = run_checker(fav, fwrong)
        if rep and rep["outcome"] == "MEASURED":
            env = rep["audio"].get("correlation", {})
            check("wrong audio: the leg's correlation "
                  "collapses",
                  env.get("best_correlation", 1) < 0.5,
                  str(env)[:200])
        r, rep = run_checker(fav, fa)
        if rep and rep["outcome"] == "MEASURED":
            check("missing audio on one side: the leg "
                  "reports MISSING_ONE, never silence",
                  rep["audio"]["status"] == "MISSING_ONE",
                  str(rep["audio"])[:200])

        # full-frame text leg (undeclared label) ----------
        flab_a = encode(build_label_frames(tmp / "lab-a",
                                           "FALLS"),
                        tmp / "lab-a.mp4", crf=18)
        flab_b = encode(build_label_frames(tmp / "lab-b",
                                           "RISES"),
                        tmp / "lab-b.mp4", crf=18)
        r, rep = run_checker(flab_a, flab_b,
                             "--full-text-stride", "1")
        ok = r.returncode == 0 and rep \
            and rep["outcome"] == "MEASURED"
        check("label pair measures with the full-frame "
              "text leg on", ok, (r.stdout + r.stderr)[:200])
        if ok:
            leg = rep.get("full_frame_text", {})
            if "frames" in leg:
                check("undeclared label: the full-frame leg "
                      "flags the changed word (FALLS vs "
                      "RISES) with no declared box",
                      leg["different_frames"] == [0],
                      str(leg)[:240])
            else:
                check("undeclared label: full-frame leg "
                      "reports NOT_RUN without tesseract",
                      leg.get("status") == "NOT_RUN",
                      str(leg)[:200])

        # refusals ---------------------------------------
        short = tmp / "short"
        build_frames(short)
        for p in sorted(short.glob("*.png"))[29:]:
            p.unlink()
        fshort = encode(short, tmp / "short.mp4", crf=18)
        r, rep = run_checker(fa, fshort)
        check("frame-count mismatch REFUSES (exit 1)",
              r.returncode == 1 and rep
              and rep["outcome"] == "REFUSED"
              and "frame-count mismatch" in rep["refusal"],
              (r.stdout + r.stderr)[:200])
        r, rep = run_checker(fa, fa, "--fps", "10")
        check("duration inconsistent with frames/fps "
              "REFUSES (the L520 class)",
              r.returncode == 1 and rep
              and rep["outcome"] == "REFUSED"
              and "inconsistent" in rep["refusal"],
              (r.stdout + r.stderr)[:200])
        r, rep = run_checker(fa, fa, "--expect-frames", "31")
        check("--expect-frames mismatch REFUSES",
              r.returncode == 1 and rep
              and rep["outcome"] == "REFUSED",
              (r.stdout + r.stderr)[:200])

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILING: {FAILURES}")
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
