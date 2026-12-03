#!/usr/bin/env python3
"""FROZEN FORMAT v1 — v2.12 item 6 REMAINDER negative tests.

Covers the remainder build's checker/driver behaviours:

  * the encode floor (render_chunks): the 9M pin, the
    packet-sum measurement, and the segment-uniform filler
    re-encode that guarantees the spec floor on the
    lowest-complexity fixture (a black segment — the E12
    failure shape, where an ABR target alone measured
    ~19 kbps against a 9M target);
  * the highlight oracle (check_render section D): the
    reference is a band-off render of the SAME shot/frame;
    no reference -> UNDETERMINED (an INCOMPLETE outcome,
    never a FAIL, never the old cross-shot fallback);
  * doc_zoom_centre (check_render section A): scoped by
    the manifest-DECLARED move, with the anti-relabelling
    control (a pan whose zoom changes is rejected);
  * the named-FAIL adjudication path
    (adjudicate_run_record.py): releasing X must not
    release Y; hash mismatch rejected; expired rejected;
    incomplete sign-off rejected; a controlled check
    without its checker-defect ticket rejected.

Fixtures are generated in a temp dir (ffmpeg lavfi videos,
PIL frames, synthetic manifests). Usage:
    python3 v212_item6r_negative_tests.py
Exit code 0 when every expectation holds.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))

import render_chunks as rc  # noqa: E402

PY = sys.executable


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def make_video(path, frames_spec, size="320x180", fps=30):
    """frames_spec: list of (color, frame_count) lavfi segments
    concatenated into one h264 file with the pinned colour trio."""
    inputs = []
    filters = []
    for i, (color, _n) in enumerate(frames_spec):
        inputs += ["-f", "lavfi", "-i",
                   f"color={color}:s={size}:r={fps}"]
    n = len(frames_spec)
    if n == 1:
        filt = "[0:v]null[v]"
    else:
        filt = "".join(f"[{i}:v]" for i in range(n)) + \
            f"concat=n={n}:v=1:a=0[v]"
    total = sum(cnt for _c, cnt in frames_spec)
    r = sh(["ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", filt, "-map", "[v]",
            "-frames:v", str(total),
            "-c:v", "libx264", "-preset", "medium",
            "-profile:v", "high", "-pix_fmt", "yuv420p",
            "-b:v", rc.ENCODE_VIDEO_BITRATE, "-maxrate", "25M",
            "-bufsize", "31250k",
            "-x264-params", "colorprim=bt709:transfer=bt709:"
                            "colormatrix=bt709",
            "-color_primaries", "bt709", "-color_trc", "bt709",
            "-colorspace", "bt709", str(path)])
    if r.returncode != 0:
        raise RuntimeError(f"fixture encode failed: {r.stderr}")
    return path


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---------- encode floor ----------
        expect("render pin targets 9M",
               rc.ENCODE_VIDEO_BITRATE == "9M",
               rc.ENCODE_VIDEO_BITRATE)
        cmd = rc.render_command("remotion", "url",
                                {"segment": "S", "start": 0,
                                 "end": 9}, "d", 1)
        expect("render_command carries the 9M pin",
               "--video-bitrate" in cmd
               and cmd[cmd.index("--video-bitrate") + 1] == "9M",
               " ".join(cmd))

        # The lowest-complexity fixture: a segment of two
        # black chunks. The plain ABR encode measures in
        # the tens of kbps — the E12 shape.
        seg_dir = td / "floorseg"
        seg_dir.mkdir()
        items = []
        dests = {}
        for i, (start, end) in enumerate(((0, 59), (60, 119))):
            p = seg_dir / f"SEG-{start}-{end}.mp4"
            make_video(p, [("black", 60)])
            item = {"segment": "SEG", "start": start,
                    "end": end, "frames": 60}
            items.append(item)
            dests[start] = p
        before = {it["start"]: rc.measure_avg_video_bitrate_kbps(
            dests[it["start"]]) for it in items}
        expect("black chunks measure far below the floor "
               "before the pass (the defect shape)",
               all(v is not None and v < 1000
                   for v in before.values()),
               str(before))
        phases = rc.enforce_encode_floor(
            items, lambda it: dests[it["start"]],
            floor_kbps=8000.0, fps=30,
            seg_dims={"SEG": (320, 180)})
        after = {it["start"]: rc.measure_avg_video_bitrate_kbps(
            dests[it["start"]]) for it in items}
        expect("every floored chunk measures at/above "
               "the 8000 kbps floor",
               all(v is not None and v >= 8000
                   for v in after.values()),
               str(after))
        expect("floor pass reports one phase for the segment",
               len(phases) == 1
               and phases[0]["name"] == "encode-floor:SEG"
               and phases[0]["min_before_kbps"] < 8000
               and phases[0]["min_after_kbps"] >= 8000,
               str(phases))
        expect("floored chunks keep their frame counts",
               all(rc.probe_frames(dests[it["start"]]) == 60
                   for it in items))
        ps = [rc.parameter_sets(dests[it["start"]])
              for it in items]
        expect("floored chunks share ONE parameter-set "
               "tuple (the join contract survives)",
               ps[0] is not None and ps[0] == ps[1],
               str(ps))
        expect("chunk evidence re-issued over floored bytes",
               all(Path(str(dests[it["start"]])
                        + ".evidence.json").is_file()
                   for it in items),
               str(sorted(p.name for p in seg_dir.iterdir())))

        # A segment already above the floor is untouched.
        rich = td / "rich.mp4"
        make_video(rich, [("white", 30)])
        # White at CRF-less ABR is still low; use noise for
        # a genuinely rich chunk instead.
        r = sh(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                "-i", "nullsrc=s=320x180:r=30:d=2,geq=random(1)*255:128:128",
                "-frames:v", "60", "-c:v", "libx264",
                "-preset", "medium", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-b:v", "9M",
                "-maxrate", "25M", "-bufsize", "31250k",
                "-x264-params", "colorprim=bt709:"
                                "transfer=bt709:"
                                "colormatrix=bt709",
                "-color_primaries", "bt709", "-color_trc",
                "bt709", "-colorspace", "bt709", str(rich)])
        expect("noise fixture encodes", r.returncode == 0,
               r.stderr[-200:])
        rich_item = {"segment": "RICH", "start": 0, "end": 59,
                     "frames": 60}
        rich_avg = rc.measure_avg_video_bitrate_kbps(rich)
        rich_hash = hashlib.sha256(rich.read_bytes()).hexdigest()
        phases2 = rc.enforce_encode_floor(
            [rich_item], lambda it: rich,
            floor_kbps=8000.0, fps=30,
            seg_dims={"RICH": (320, 180)})
        if rich_avg is not None and rich_avg >= 8000:
            expect("above-floor segment is byte-untouched",
                   phases2 == []
                   and hashlib.sha256(
                       rich.read_bytes()).hexdigest() == rich_hash,
                   f"avg={rich_avg}")
        else:
            expect("noise fixture measures above the floor "
                   "(fixture sanity)", False,
                   f"avg={rich_avg}")

        # ---------- check_render: doc_zoom_centre scoping ----------
        a_dir = td / "zoom"
        a_dir.mkdir()

        def zoom_fixture(name, doc_el, band_el=None):
            els = [doc_el] + ([band_el] if band_el else [])
            manifest = {"env": {"width": 1920, "height": 1080,
                                "fps": 30},
                        "shots": [{"shot_id": "T1_01",
                                   "elements": els}]}
            shotlist = {"shots": [{
                "shot_id": "T1_01", "template": "DocPage",
                "duration_s": 2.0, "props": {}}]}
            mp = a_dir / f"{name}-manifest.json"
            sp = a_dir / f"{name}-shotlist.json"
            mp.write_text(json.dumps(manifest))
            sp.write_text(json.dumps(shotlist))
            out = a_dir / f"{name}-outcomes.json"
            r = sh([PY, "-B", str(TOOLS / "check_render.py"),
                    "--shotlist", str(sp), "--manifest", str(mp),
                    "--outcomes-out", str(out)])
            doc = json.loads(out.read_text()) \
                if out.is_file() else {}
            ids = [f["check_id"]
                   for f in doc.get("failures", [])]
            return ids

        DOC_BBOX = {"x": 673.11, "y": 64.8, "w": 573.78,
                    "h": 864}
        honest_pan = {"kind": "doc", "id": "T1_01:doc",
                      "frames": {"from": 0, "to": 60},
                      "bbox": DOC_BBOX,
                      "zoom": {"z": 1.5, "cx": 960,
                               "cy": 496.8, "land_s": 1.92},
                      "cam": {"move": "pan-v",
                              "from": {"z": 2, "cx": 960,
                                       "cy": 864},
                              "to": {"z": 2, "cx": 960,
                                     "cy": 216},
                              "land_s": 1.92}}
        ids = zoom_fixture("honest-pan", honest_pan)
        expect("honest band-less pan-v passes doc_zoom_centre "
               "(the E12 false positive)",
               "A:T1_01:doc_zoom_centre" not in ids, str(ids))

        zooming_pan = json.loads(json.dumps(honest_pan))
        zooming_pan["cam"]["to"]["z"] = 2.5
        ids = zoom_fixture("zooming-pan", zooming_pan)
        expect("a 'pan-v' whose zoom changes is rejected "
               "(anti-relabelling)",
               "A:T1_01:doc_zoom_centre" in ids, str(ids))

        drifting_pan = json.loads(json.dumps(honest_pan))
        drifting_pan["cam"]["to"]["cx"] = 900
        ids = zoom_fixture("drifting-pan", drifting_pan)
        expect("a 'pan-v' travelling on the x axis is rejected",
               "A:T1_01:doc_zoom_centre" in ids, str(ids))

        offcentre_push = {"kind": "doc", "id": "T1_01:doc",
                          "frames": {"from": 0, "to": 60},
                          "bbox": DOC_BBOX,
                          "zoom": {"z": 1.5, "cx": 700,
                                   "cy": 496.8, "land_s": 1.5}}
        ids = zoom_fixture("offcentre-push", offcentre_push)
        expect("band-less push-in off the document centre "
               "still fails (pre-v2.12 behaviour preserved)",
               "A:T1_01:doc_zoom_centre" in ids, str(ids))

        band_el = {"kind": "band", "id": "T1_01:band",
                   "bbox": {"x": 760, "y": 300, "w": 400,
                            "h": 200},
                   "frames": {"from": 0, "to": 60},
                   "lines": [{"x": 780, "y": 320, "w": 360,
                              "h": 40}]}
        ids = zoom_fixture("banded-zooming-pan", zooming_pan,
                           band_el)
        expect("a banded 'pan-v' whose zoom changes is "
               "rejected too",
               "A:T1_01:doc_zoom_centre" in ids, str(ids))
        ids = zoom_fixture("banded-honest-pan", honest_pan,
                           band_el)
        expect("a banded honest pan-v is not rejected by "
               "the anti-relabelling control",
               "A:T1_01:doc_zoom_centre" not in ids, str(ids))

        # ---------- check_render: highlight oracle ----------
        from PIL import Image, ImageDraw
        d_dir = td / "oracle"
        d_dir.mkdir()
        W, H, FPS, FRAMES = 320, 180, 30, 40
        LINE2 = (40, 80, 280, 92)       # x0, y0, x1, y1
        BAND = (30, 74, 290, 98)        # covers LINE2 + margin

        def page(with_band, opaque_band=False):
            img = Image.new("RGB", (W, H), (245, 242, 235))
            dr = ImageDraw.Draw(img, "RGBA")
            for (x0, y0, x1, y1) in ((40, 40, 280, 52), LINE2,
                                     (40, 120, 280, 132)):
                dr.rectangle([x0, y0, x1, y1], fill=(20, 20, 20))
            if with_band:
                if opaque_band:
                    dr.rectangle([BAND[0], BAND[1], BAND[2],
                                  BAND[3]], fill=(255, 217, 77))
                else:
                    dr.rectangle([BAND[0], BAND[1], BAND[2],
                                  BAND[3]],
                                 fill=(255, 217, 77, 140))
            return img

        def encode(frames, path):
            tmp = d_dir / (path.stem + "-frames")
            tmp.mkdir(exist_ok=True)
            for i, fr in enumerate(frames):
                fr.save(tmp / f"f{i:03d}.png")
            # Lossless: the oracle's channel eps (3) sits
            # just above the production masters' noise
            # floor; a default-CRF toy encode rings around
            # every glyph and drowns the differential.
            r = sh(["ffmpeg", "-y", "-v", "error", "-framerate",
                    str(FPS), "-i", str(tmp / "f%03d.png"),
                    "-c:v", "libx264", "-qp", "0",
                    "-pix_fmt", "yuv420p", str(path)])
            if r.returncode != 0:
                raise RuntimeError(r.stderr)

        seg_video = d_dir / "seg.mp4"
        encode([page(True)] * FRAMES
               + [page(True, opaque_band=True)] * FRAMES,
               seg_video)
        # The band-off reference: T1_01's own page, band
        # unpainted — one frame, at the with-frame index.
        bo_video = d_dir / "band-off.mp4"
        encode([page(False)], bo_video)

        doc_el_d = {"kind": "doc", "id": "T1_01:doc",
                    "frames": {"from": 0, "to": FRAMES},
                    "bbox": {"x": 0, "y": 0, "w": W, "h": H},
                    "zoom": {"z": 1.0, "cx": W / 2, "cy": H / 2,
                             "land_s": 1.0}}
        band_el_d = {"kind": "band", "id": "T1_01:band",
                     "bbox": {"x": BAND[0], "y": BAND[1],
                              "w": BAND[2] - BAND[0],
                              "h": BAND[3] - BAND[1]},
                     "frames": {"from": 0, "to": FRAMES},
                     "lines": [{"x": LINE2[0], "y": LINE2[1],
                                "w": LINE2[2] - LINE2[0],
                                "h": LINE2[3] - LINE2[1]}]}
        manifest_d = {"env": {"width": W, "height": H,
                              "fps": FPS},
                      "shots": [
                          {"shot_id": "T1_01",
                           "elements": [doc_el_d, band_el_d]},
                          {"shot_id": "T1_02",
                           "elements": [doc_el_d]}]}
        shotlist_d = {"shots": [
            {"shot_id": "T1_01", "template": "DocPage",
             "duration_s": FRAMES / FPS, "props": {}},
            {"shot_id": "T1_02", "template": "DocPage",
             "duration_s": FRAMES / FPS,
             "props": {"band_none": "second page shown as "
                                    "evidence"}}]}
        mp = d_dir / "manifest.json"
        sp = d_dir / "shotlist.json"
        mp.write_text(json.dumps(manifest_d))
        sp.write_text(json.dumps(shotlist_d))
        segs = d_dir / "segments.json"
        segs.write_text(json.dumps([{
            "video": str(seg_video), "fps": FPS,
            "shots": [{"shot_id": "T1_01", "start_frame": 0},
                      {"shot_id": "T1_02",
                       "start_frame": FRAMES}]}]))
        bosegs = d_dir / "band-off-segments.json"
        bosegs.write_text(json.dumps({"segments": [{
            "video": str(bo_video), "fps": FPS,
            "first_frame": FRAMES - 5,
            "shots": [{"shot_id": "T1_01",
                       "start_frame": 0}]}]}))

        def run_checker(extra):
            out = d_dir / "outcomes.json"
            r = sh([PY, "-B", str(TOOLS / "check_render.py"),
                    "--shotlist", str(sp), "--manifest", str(mp),
                    "--segments", str(segs),
                    "--outcomes-out", str(out), *extra])
            doc = json.loads(out.read_text()) \
                if out.is_file() else {}
            return r, doc

        # (1) No band-off reference: UNDETERMINED — an
        # INCOMPLETE entry, NOT a FAIL (the old code
        # borrowed T1_02's first frame here and failed the
        # honest band: the next shot's opaque band rect
        # collapses the differential).
        r, doc = run_checker([])
        d_fails = [f for f in doc.get("failures", [])
                   if f["check_id"] == "D:T1_01:highlight"]
        d_inc = [f for f in doc.get("incomplete", [])
                 if f["check_id"] == "D:T1_01:highlight"]
        expect("no band-off reference -> UNDETERMINED "
               "(INCOMPLETE), never a FAIL",
               not d_fails and len(d_inc) == 1
               and doc["sections"]["D"]["outcome"]
               == "INCOMPLETE",
               f"fails={d_fails} incomplete={d_inc}")
        # (2) With the band-off reference of the same
        # shot/frame: the honest band PASSes section D.
        r, doc = run_checker(["--band-off-segments",
                              str(bosegs)])
        d_fails = [f for f in doc.get("failures", [])
                   if f["check_id"].startswith("D:")]
        d_inc = [f for f in doc.get("incomplete", [])
                 if f["check_id"].startswith("D:")]
        expect("band-off reference -> section D PASSes "
               "the honest band",
               not d_fails and not d_inc
               and doc["sections"]["D"]["outcome"] == "PASS",
               f"fails={d_fails} incomplete={d_inc}")
        # (3) A band-off reference of a DIFFERENT page
        # (its ink sits nowhere near the band): the
        # containment proof FAILs — the reference is
        # used, not trusted. (A reference with NO ink at
        # all is the degenerate case: unmeasurable ->
        # INCOMPLETE, like any unusable reference.)
        wrong_bo = d_dir / "band-off-wrong.mp4"
        wrong = Image.new("RGB", (W, H), (245, 242, 235))
        _dr = ImageDraw.Draw(wrong)
        for (x0, y0, x1, y1) in ((40, 16, 280, 28),
                                 (40, 140, 280, 152),
                                 (40, 158, 280, 170)):
            _dr.rectangle([x0, y0, x1, y1], fill=(20, 20, 20))
        encode([wrong], wrong_bo)
        bosegs_wrong = d_dir / "band-off-segments-wrong.json"
        bosegs_wrong.write_text(json.dumps({"segments": [{
            "video": str(wrong_bo), "fps": FPS,
            "first_frame": FRAMES - 5,
            "shots": [{"shot_id": "T1_01",
                       "start_frame": 0}]}]}))
        r, doc = run_checker(["--band-off-segments",
                              str(bosegs_wrong)])
        d_fails = [f for f in doc.get("failures", [])
                   if f["check_id"] == "D:T1_01:highlight"]
        expect("band-off reference of another page -> "
               "highlight FAIL (the proof still bites)",
               len(d_fails) >= 1, str(doc.get("failures")))
        # (4) parse_outcomes expands the UNDETERMINED
        # channel into INCOMPLETE run-record entries.
        r2, doc2 = run_checker([])
        entries = rc.parse_outcomes(doc2)
        inc_entries = [e for e in entries
                       if e["outcome"] == "INCOMPLETE"
                       and e["check_id"] == "D:T1_01:highlight"]
        expect("parse_outcomes expands UNDETERMINED into "
               "an INCOMPLETE entry",
               len(inc_entries) == 1, str(entries))

        # ---------- band-off variant machinery ----------
        src_text = "a\nopacity: elOpacity(frame, band, 8, 5),\nb"
        expect("band-off patch replaces the one anchor",
               rc.patch_band_off_templates(src_text)
               == "a\nopacity: 0,\nb")
        for bad in ("no anchor here",
                    src_text + "\n" + src_text):
            try:
                rc.patch_band_off_templates(bad)
                ok = False
            except ValueError:
                ok = True
            expect("band-off patch refuses a missing/"
                   "duplicated anchor", ok)
        plan = rc.band_off_plan(manifest_d, {"fps": FPS,
                                             "segments": [{
                                                 "id": "SegA",
                                                 "shots": [
                                                     {"from": 0,
                                                      "shot": {"shot_id": "T1_01"}},
                                                     {"from": FRAMES,
                                                      "shot": {"shot_id": "T1_02"}}]}]})
        expect("band_off_plan picks the banded shot at "
               "band_to - 5",
               plan == [{"shot_id": "T1_01",
                         "segment": "SegA", "start_frame": 0,
                         "frame": FRAMES - 5}], str(plan))

        # End-to-end --band-off production against a fake
        # remotion (the render_pipeline convention): the
        # variant is a COPY — the source project's
        # templates.tsx keeps its anchor byte for byte.
        FAKE_REMOTION = """#!/bin/sh
if [ "$1" = "bundle" ]; then
  prev=""; out=""
  for a in "$@"; do [ "$prev" = "--out-dir" ] && out="$a"; prev="$a"; done
  mkdir -p "$out"
  exit 0
fi
if [ "$1" = "render" ]; then
  cp "$TAL_RENDER_FAKE_FRESH_MP4" "$4"
  exit 0
fi
exit 0
"""
        bo_dir = td / "band-off-e2e"
        proj = bo_dir / "proj"
        (proj / "src" / "frozen").mkdir(parents=True)
        (proj / "node_modules" / ".bin").mkdir(parents=True)
        stub = proj / "node_modules" / ".bin" / "remotion"
        stub.write_text(FAKE_REMOTION)
        stub.chmod(0o755)
        anchor_line = ("opacity: elOpacity(frame, band, "
                       "8, 5),")
        (proj / "src" / "frozen" / "templates.tsx").write_text(
            "// fixture templates\nexport const x = {\n  "
            + anchor_line + "\n};\n")
        (proj / "src" / "index.tsx").write_text(
            "export default 0;\n")
        (proj / "package.json").write_text(
            '{"name": "fixture", "version": "1.0.0"}\n')
        data_bo = {"fps": FPS, "segments": [{
            "id": "SegA", "frames": 2 * FRAMES, "w": W,
            "h": H,
            "shots": [{"from": 0,
                       "shot": {"shot_id": "T1_01"}},
                      {"from": FRAMES,
                       "shot": {"shot_id": "T1_02"}}]}]}
        (proj / "src" / "data.json").write_text(
            json.dumps(data_bo))
        man_bo = bo_dir / "manifest.json"
        man_bo.write_text(json.dumps(manifest_d))
        out_bo = bo_dir / "out"
        env = {**os.environ,
               "TAL_RENDER_FAKE_FRESH_MP4": str(bo_video)}
        r = sh([PY, "-B", str(TOOLS / "render_chunks.py"),
                "--project", str(proj), "--out", str(out_bo),
                "--manifest", str(man_bo), "--band-off"],
               env=env)
        segfile = out_bo / "band-off-segments.json"
        doc = json.loads(segfile.read_text()) \
            if segfile.is_file() else {}
        entries = doc.get("segments", [])
        expect("--band-off production writes the reference "
               "index for the banded shot",
               r.returncode == 0 and len(entries) == 1
               and entries[0]["first_frame"] == FRAMES - 5
               and entries[0]["shots"] == [{
                   "shot_id": "T1_01", "start_frame": 0}]
               and Path(entries[0]["video"]).is_file(),
               f"rc={r.returncode} doc={doc} "
               f"err={r.stderr[-300:]}")
        variant_tpl = (out_bo / "band-off-project" / "src"
                       / "frozen" / "templates.tsx")
        expect("the variant copy carries the band-off "
               "patch; the source project is untouched",
               variant_tpl.is_file()
               and "opacity: 0," in variant_tpl.read_text()
               and anchor_line not in variant_tpl.read_text()
               and anchor_line in (
                   proj / "src" / "frozen"
                   / "templates.tsx").read_text())
        # A project whose band paint moved: production
        # refuses (the driver exits non-zero) rather than
        # deriving a variant it cannot trust.
        (proj / "src" / "frozen" / "templates.tsx").write_text(
            "// no anchor here\n")
        r = sh([PY, "-B", str(TOOLS / "render_chunks.py"),
                "--project", str(proj), "--out", str(out_bo),
                "--manifest", str(man_bo), "--band-off"],
               env=env)
        expect("--band-off production refuses a project "
               "without the band-paint anchor",
               r.returncode != 0, f"rc={r.returncode}")

    print(f"\n{len(fails)} failure(s)")
    for f in fails:
        print(" -", f)
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(main())
