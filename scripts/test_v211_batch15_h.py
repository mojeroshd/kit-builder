#!/usr/bin/env python3
"""v2.11 Batch 15 §H — the opencode addendum fixtures.

RED first at fe746c0 (the Batch 14 acceptance tree).
Every fixture names its report finding (redteam-opencode
triage, coordinator-verified 2026-11-27):

  H1 (F1)  data.json bound to the sealed preflight
  H2 (F15) assembly without --shotlist refuses
  H3 (F3)  join packet identity binds keyframe payloads
  H4 (F4)  face gate: doc-camera occluders through the
           doc element's own camera transform
  H5 (F7.1/F7.3) run_rollup: null self-hash rejected;
           stage follows the task_id shape
  H6 (F8/F9/F14) check_render: shared safe margins;
           section C recalibration pinned both ways
  H7 (F11) section D asserts band containment on pixels
  H8 (F12/F13) validate_srt at 100 ms; spec version;
           mutation plants for the unmutated keys;
           PROBE_RULES / small_speaker criteria in the
           spec; media SAR
  H9 (A2)  TimeBreakdown shared edges (layout.mjs)

Reuses test_v211_batch15's helpers (t15), the Batch 11
fake-Remotion harness (t11), the Batch 12 harness (t12)
and the Batch 6 face pool via a py3.13 driver.
"""
import hashlib
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
SRC = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "src"

import test_v211_batch15 as t15  # noqa: E402
import test_v211_batch11 as t11  # noqa: E402
import test_v211_batch12 as t12  # noqa: E402

expect = t15.expect
run = t15.run
sha = t15.sha
FAILURES = t15.FAILURES
PY13 = t15.PY13
KITDEPS = t15.KITDEPS
SPEC = SRC / "deliverable-spec.json"
LIMITS = SRC / "limits.json"
CHECK_RENDER = TOOLS / "check_render.py"


def _section(outcomes, letter):
    return outcomes.get("sections", {}).get(letter, {})


# ----------------------------------------------------------------
# H1 (F1) + H2 (F15) — render gate binding
# ----------------------------------------------------------------
def b15h_12(td):
    h = t12.Harness(td, "h12")
    # a preflight record in the shape still_preflight
    # writes (shotlist bound; manifest bound; at GREEN
    # also data-bound — the fixture computes the data
    # hash the way the fixed still_preflight will).
    shotlist = td / "shotlist.json"
    shotlist.write_text(json.dumps({"shots": []}))
    manifest = td / "manifest.json"
    manifest.write_text(json.dumps({"shots": []}))
    data_bytes = (h.project / "src" / "data.json").read_bytes()
    record = td / "preflight-record.json"
    # B17-7 migration (A-3): a record presented as a
    # preflight BINDING must carry record_sha256 as
    # well as data_sha256, both verifying — seal it
    # the way still_preflight's writer seals.
    _rec = {
        "shotlist_sha256": sha(shotlist.read_bytes()),
        "manifest_sha256": sha(manifest.read_bytes()),
        "data_sha256": sha(data_bytes)}
    _rec["record_sha256"] = t11.load_driver_module() \
        .record_self_hash(_rec)
    record.write_text(json.dumps(_rec))
    master = td / "master.m4a"
    t15.make_master_m4a(master)
    gate_args = ["--shotlist", str(shotlist),
                 "--manifest", str(manifest),
                 "--preflight-record", str(record)]

    # ---- H2 (F15): an assembly invocation without the
    # gate inputs assembles a deliverable today.
    r = h.full_run("--audio-master", str(master))
    final = h.out / "final.mp4"
    expect("B15H-H2 an assembly invocation without "
           "--shotlist/--manifest/--preflight-record "
           "REFUSES (no ungated deliverable)",
           r.returncode != 0 and not final.exists(),
           f"rc={r.returncode} final={final.exists()} "
           f"{(r.stdout + r.stderr)[-200:]}")

    # ---- H2 control: the --plan mechanics mode keeps
    # its semantics without gate inputs.
    r = h.full_run("--plan")
    expect("B15H-H2 control: --plan without gate inputs "
           "still works (mechanics mode)",
           r.returncode == 0,
           f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")

    # ---- H1 control: the gated assembly renders.
    before = len(h.renders())
    r = h.full_run("--audio-master", str(master), *gate_args)
    expect("B15H-H1 control: the gated assembly renders "
           "its chunks",
           len(h.renders()) > before,
           f"rc={r.returncode} renders={len(h.renders())} "
           f"{(r.stdout + r.stderr)[-200:]}")

    # ---- H1 (F1): edit ONLY data.json (repoint one
    # shot's asset) -> the render gate must refuse
    # BEFORE any chunk renders.
    data_p = h.project / "src" / "data.json"
    data = json.loads(data_p.read_text())
    data["segments"][0]["shots"][0]["shot"]["asset"] = \
        {"file": "other.jpg"}
    data_p.write_text(json.dumps(data))
    before = len(h.renders())
    r = h.full_run("--audio-master", str(master), *gate_args)
    expect("B15H-H1 editing ONLY data.json after the "
           "preflight refuses the render BEFORE any "
           "chunk renders (data.json is bound to the "
           "sealed preflight)",
           len(h.renders()) == before,
           f"rc={r.returncode} renders {before}->"
           f"{len(h.renders())} {(r.stdout + r.stderr)[-200:]}")
    data["segments"][0]["shots"][0]["shot"].pop("asset")
    data_p.write_text(json.dumps(data))

    # ---- H1b: the --manifest argument is compared to
    # the record.
    other_man = td / "manifest-other.json"
    other_man.write_text(json.dumps({"shots": [{"x": 1}]}) )
    before = len(h.renders())
    r = h.full_run("--audio-master", str(master),
                   "--shotlist", str(shotlist),
                   "--manifest", str(other_man),
                   "--preflight-record", str(record))
    expect("B15H-H1 a --manifest that differs from the "
           "preflight record's manifest_sha256 refuses "
           "the render",
           len(h.renders()) == before,
           f"rc={r.returncode} renders {before}->"
           f"{len(h.renders())} {(r.stdout + r.stderr)[-200:]}")


# ----------------------------------------------------------------
# H3 (F3) — join packet identity binds keyframe payloads
# ----------------------------------------------------------------
def b15h_3(td):
    mod = t11.load_driver_module()
    project = t11.make_project(td)
    src = t11.make_chunks_src(td)
    out = td / "out"
    t11.chunk_jobs(td, project, src, out)
    # B17-7 migration (Q4): the renderer env is an
    # input — the join and this process's own
    # enumerate_inputs must run under the SAME env
    # as the chunk jobs, as a production shell
    # carries it (the Batch 11 lesson).
    os.environ["TAL_RENDER_FAKE_CHUNKS_DIR"] = str(src)
    r = t11.join_run(project, out)
    expect("B15H-H3 control: the honest join passes",
           r.returncode == 0,
           (r.stdout + r.stderr)[-300:])
    if r.returncode != 0:
        return
    # Rebuild the proof inputs the way the join does.
    data = json.loads((project / "src" / "data.json").read_text())
    plan = mod.plan_chunks(data["segments"], t11.CHUNK_FRAMES
                           if hasattr(t11, "CHUNK_FRAMES") else 45)
    seg = data["segments"][0]
    parts = [c for c in plan if c["segment"] == seg["id"]]
    # Mirror the join (item C): the plan items carry
    # the enumerated input hashes, exactly as the
    # driver's main stamps them (PM-B15-8a — a bare
    # plan_chunks() item binds nothing and the loader
    # refuses it against driver-written records).
    categories = mod.enumerate_inputs(project)
    seg_inputs = mod.chunk_inputs(categories, data,
                                  seg["id"])
    for c in parts:
        c["inputs_sha256"], c["input_hash"] = seg_inputs
    chunks_dir = out / "chunks"
    files = [chunks_dir / mod.chunk_name(c["segment"],
                                         c["start"], c["end"])
             for c in parts]
    evidence = []
    for item, f in zip(parts, files):
        loaded, refusal = mod.load_chunk_evidence(f, item)
        assert refusal is None, refusal
        evidence.append(loaded)
    dest = out / f"{seg['id']}.mp4"

    def identity(entries):
        return next((e for e in entries
                     if e["check_id"].endswith(
                         ":packet-identity")), {})

    entries = mod.verify_joined_segment(seg, parts, files,
                                        evidence, dest, 30)
    expect("B15H-H3 control: packet-identity PASSes on "
           "the honest joined segment",
           identity(entries).get("outcome") == "PASS",
           str(identity(entries))[:240])

    # Flip 200 bytes inside a MID keyframe packet of the
    # joined file (size unchanged) — the report's repro.
    probe = run(["ffprobe", "-v", "error", "-select_streams",
                 "v:0", "-show_entries",
                 "packet=pts,size,flags,pos", "-of", "json",
                 str(dest)])
    packets = json.loads(probe.stdout)["packets"]
    keys = [p for p in packets
            if "K" in (p.get("flags") or "")
            and int(p["size"]) > 500
            and p.get("pos") not in (None, "N/A")]
    assert len(keys) >= 2, f"keyframe packets: {len(keys)}"
    victim = keys[len(keys) // 2]
    raw = bytearray(dest.read_bytes())
    pos = int(victim["pos"]) + 60
    for i in range(pos, pos + 200):
        raw[i] ^= 0xFF
    dest.write_bytes(bytes(raw))
    entries = mod.verify_joined_segment(seg, parts, files,
                                        evidence, dest, 30)
    expect("B15H-H3 a 200-byte flip inside a mid-chunk "
           "KEYFRAME packet (size unchanged) FAILs the "
           "packet-identity proof (payloads are bound, "
           "not just sizes)",
           identity(entries).get("outcome") == "FAIL",
           str(identity(entries))[:240])


# ----------------------------------------------------------------
# H4 (F4) — doc-camera occluders through the camera map
# ----------------------------------------------------------------
H4_DRIVER = r'''
import json, sys
sys.path.insert(0, "SCRIPTS_DIR_PLACEHOLDER")
import test_v211_batch6 as b6
from pathlib import Path
from PIL import Image
import tempfile

out = {"pool": b6.POOL_OK}
if b6.POOL_OK:
    with tempfile.TemporaryDirectory() as td:
        assets = Path(td) / "assets"
        assets.mkdir()
        crop, cbox = b6.face_crop(
            b6.POOL / "nixon-address-close.jpg")
        page = Image.new("RGB", (1600, 2000), (232, 228, 218))
        page.paste(crop, (500, 300))
        face_page = (500 + cbox[0], 300 + cbox[1],
                     cbox[2], cbox[3])
        (assets / "scan.jpg").write_bytes(b"")
        page.save(assets / "scan.jpg", quality=92)
        crop_frac = {"x0": 400 / 1600, "y0": 200 / 2000,
                     "x1": 1200 / 1600, "y1": 1100 / 2000}
        # view 400x450 -> kx = ky = 0.5 (the Batch 6
        # fixture used 800x900, kx = ky = 1: the
        # post-mortem's blind spot)
        vw, vh = 400, 450
        fx = (face_page[0] / 1600 - crop_frac["x0"]) \
            / (crop_frac["x1"] - crop_frac["x0"]) * vw + 560
        fy = (face_page[1] / 2000 - crop_frac["y0"]) \
            / (crop_frac["y1"] - crop_frac["y0"]) * vh + 90
        fw = face_page[2] / 1600 \
            / (crop_frac["x1"] - crop_frac["x0"]) * vw
        fh = face_page[3] / 2000 \
            / (crop_frac["y1"] - crop_frac["y0"]) * vh
        doc_el = {"id": "T_07:doc", "shot_id": "T_07",
                  "kind": "doc", "plate": False,
                  "bbox": {"x": 560, "y": 90, "w": vw,
                           "h": vh},
                  "frames": {"from": 0, "to": 149},
                  "crop": crop_frac,
                  "cam": {"move": "static",
                          "from": {"z": 1.0, "cx": 760,
                                   "cy": 315},
                          "to": {"z": 1.0, "cx": 760,
                                 "cy": 315},
                          "land_s": 2.5}}
        # the band in VIEW coordinates, exactly over the
        # derived face (true coverage 1.00)
        band_el = {"id": "T_07:band", "shot_id": "T_07",
                   "kind": "band", "plate": False,
                   "bbox": {"x": fx, "y": fy, "w": fw,
                            "h": fh},
                   "frames": {"from": 0, "to": 149}}
        man = {"env": dict(b6.ENV), "shots": [
            {"shot_id": "T_07",
             "elements": [doc_el, band_el]}]}
        sl = {"shots": [{"shot_id": "T_07",
                         "duration_s": 5.0,
                         "template": "DocPage",
                         "asset": {"file": "scan.jpg"}}]}
        fc = b6.run_layer(sl, man, assets)
        shots = fc.get("shots") or []
        rec = next((s for s in shots
                    if s.get("shot_id") == "T_07"), {})
        out["violations"] = rec.get("violations")
        out["state"] = rec.get("state") or fc.get("status")
print(json.dumps(out))
'''


def b15h_4(td):
    sys.path.insert(0, str(TOOLS))
    import face_overlap as fo
    # The report's numeric repro, executed against the
    # gate's own chain code (receipt in the ledger §5H).
    doc_el = {"bbox": {"x": 560, "y": 90, "w": 400,
                       "h": 450},
              "crop": {"x0": 0.25, "y0": 0.20,
                       "x1": 0.75, "y1": 0.65},
              "cam": {"from": {"z": 1.0, "cx": 760,
                               "cy": 315},
                      "to": {"z": 1.0, "cx": 760,
                             "cy": 315},
                      "land_s": 1.0}}
    chain = fo.doc_chain(1600, 2000, doc_el, 1920, 1080)
    face = fo._map_box(chain.at(0, 300, 10.0, 30),
                       {"x": 800, "y": 600, "w": 100,
                        "h": 100})
    band = {"x": 750, "y": 190, "w": 70, "h": 50}
    cam_at = getattr(chain, "cam_at", None)
    mapped = fo._map_box(cam_at(0, 300, 10.0, 30), band) \
        if cam_at else None

    def cov(inner, outer):
        ix = max(0.0, min(inner["x"] + inner["w"],
                          outer["x"] + outer["w"])
                 - max(inner["x"], outer["x"]))
        iy = max(0.0, min(inner["y"] + inner["h"],
                          outer["y"] + outer["h"])
                 - max(inner["y"], outer["y"]))
        return ix * iy / (inner["w"] * inner["h"])

    expect("B15H-H4 the doc chain exposes a camera-only "
           "map and the report's band (750,190,70,50) "
           "maps onto the face's derived box (coverage "
           "1.00, was 0.00 through the full chain)",
           mapped is not None and cov(face, mapped) > 0.99,
           f"face={face} mapped={mapped}")

    drv = td / "h4_driver.py"
    drv.write_text(H4_DRIVER.replace(
        "SCRIPTS_DIR_PLACEHOLDER", str(ROOT / "scripts")))
    env = dict(os.environ, PYTHONPATH=str(KITDEPS),
               TAL_CORPUS_ROOT=str(
                   Path.home() / "workspace/studio-work"))
    r = subprocess.run([str(PY13), str(drv)],
                       capture_output=True, text=True,
                       env=env, timeout=1200,
                       cwd=str(drv.parent))
    res = {}
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        pass
    expect("B15H-H4 driver ran (pool present)",
           res.get("pool") is True,
           (r.stdout + r.stderr)[-300:])
    if res.get("pool") is not True:
        return
    expect("B15H-H4 end-to-end (kx = ky = 0.5): a band "
           "in view coordinates exactly over the printed "
           "face produces a face violation (was: silent "
           "PASS — the band was mapped off the face)",
           bool(res.get("violations")),
           f"state={res.get('state')} "
           f"violations={res.get('violations')}")


# ----------------------------------------------------------------
# H5 (F7.1 / F7.3) — run_rollup honesty
# ----------------------------------------------------------------
def b15h_5(td):
    rc_mod = t15.load_module("render_chunks_b15h5",
                             TOOLS / "render_chunks.py")
    d = td / "records"
    d.mkdir()
    good = t15._d_record(rc_mod, "e15/render", 1, "PASS")
    (d / "good.json").write_text(json.dumps(good))
    # (1) null the self-hash and flip FAIL -> PASS.
    bad = t15._d_record(rc_mod, "e15/voice", 1, "FAIL",
                        hour=14)
    bad["outcome"] = "PASS"
    bad["record_sha256"] = None
    (d / "bad.json").write_text(json.dumps(bad))
    r, rep = t15._rollup_report(d)
    rejected = json.dumps(rep.get("rejected", [])) \
        if isinstance(rep, dict) else ""
    expect("B15H-H5 a record with a NULL record_sha256 "
           "and a flipped outcome is REJECTED by name "
           "(an empty self-hash is a failed record, not "
           "an unverifiable one)",
           "bad.json" in (r.stdout + rejected),
           f"rc={r.returncode} rep={str(rep)[:200]} "
           f"{r.stdout[-200:]}")
    # (2) episode/stage task_id under kind != stage.
    d2 = td / "records2"
    d2.mkdir()
    rec = t15._d_record(rc_mod, "e11/voice", 1, "PASS")
    rec["kind"] = "batch"
    rec["record_sha256"] = rc_mod.record_self_hash(rec)
    (d2 / "relabeled.json").write_text(json.dumps(rec))
    r, rep = t15._rollup_report(d2)
    stages = rep.get("stages", {}) if isinstance(rep, dict) \
        else {}
    expect("B15H-H5 an episode/stage-shaped task_id "
           "under kind 'batch' files under its STAGE "
           "line (voice), not under the kind",
           "voice" in stages,
           f"stages={list(stages)} rc={r.returncode}")



# ----------------------------------------------------------------
# H10 (report-3 F7) — face dedupe must not shrink geometry
# ----------------------------------------------------------------
def b15h_10(td):
    fo = t15.load_module("face_overlap_b15h10",
                         TOOLS / "face_overlap.py")

    def det(x, y, w, h, score, eyes=True):
        d = {"x": x, "y": y, "w": w, "h": h,
             "score": score, "landmarks": []}
        if eyes:
            d["landmarks"] = [(x + w * 0.3, y + h * 0.35),
                              (x + w * 0.7, y + h * 0.35)]
        return d

    # The report's construction: a full 400x400 box at
    # 0.60 and a same-origin truncated 400x200 box at
    # 0.90 (IoU 0.5). Score-order dedupe keeps ONLY the
    # truncated box; the union IS the face.
    full = det(100, 100, 400, 400, 0.60)
    trunc = det(100, 100, 400, 200, 0.90)
    out = fo.classify_detections([full, trunc])
    faces = out["faces"]
    expect("B15H-H10 overlapping detections of one face "
           "derive from the UNION geometry (the full "
           "400x400 box survives dedupe)",
           len(faces) == 1
           and faces[0]["w"] == 400
           and faces[0]["h"] == 400,
           str([(f["w"], f["h"], f["score"]) for f in faces]))
    # The consequence the report measured: an occluder
    # over the full box's bottom quarter is a 25% area
    # violation on the union, 0% on the truncated box.
    if faces:
        vis = {"x": faces[0]["x"], "y": faces[0]["y"],
               "w": faces[0]["w"], "h": faces[0]["h"]}
        cov = fo.union_coverage(
            vis, [(100, 400, 400, 100)])
        expect("B15H-H10 the bottom-quarter occluder "
               "covers 25% of the union-derived face "
               "(>= the 15% area rule)",
               cov >= 0.15, f"cov={cov}")
    # Guard the other direction: distinct faces stay
    # distinct — far apart, and overlapping below the
    # IoU rule (0.111 < 0.3).
    out = fo.classify_detections(
        [det(0, 0, 100, 100, 0.90),
         det(300, 300, 100, 100, 0.85),
         det(80, 0, 100, 100, 0.80)])
    expect("B15H-H10 genuinely distinct faces stay two "
           "(+ one separate) faces after clustering",
           len(out["faces"]) == 3,
           str([(f["x"], f["w"]) for f in out["faces"]]))
    # The review band unions the same way.
    out = fo.classify_detections(
        [det(0, 0, 200, 200, 0.40),
         det(0, 0, 200, 100, 0.42)])
    expect("B15H-H10 review-band detections union too "
           "(one band entry, union geometry)",
           len(out["review_band"]) == 1
           and out["review_band"][0]["h"] == 200,
           str(out["review_band"]))


# ----------------------------------------------------------------
# H11 (report-3 F9b) — roll-up lineage across a rename
# + the F9a/F9c regression pins (Batch 14, pinned here)
# ----------------------------------------------------------------
def b15h_11(td):
    rc_mod = t15.load_module("render_chunks_b15h11",
                             TOOLS / "render_chunks.py")
    A = "c" * 64
    # The rename set: e11/voice attempt-1 PASS; the
    # defect rerun filed under a NEW task_id whose
    # fabricated attempt-1 FAILED (so the within-task
    # rule cannot see the escape at all).
    d = td / "rename"
    d.mkdir()
    (d / "t1.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice", 1, "PASS", artifact=A)))
    (d / "u1.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice-repair", 1, "FAIL", artifact=A,
        hour=14)))
    (d / "u2.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice-repair", 2, "FAIL",
        cause="defect", artifact=A, hour=15)))
    r, rep = t15._rollup_report(d)
    eps = rep.get("episodes", {}) if isinstance(rep, dict) \
        else {}
    # B17-8 migration (R-2): the artifact-hash
    # backstop no longer CHARGES an escape across
    # unmerged populations (Hark: it charged a
    # repair to an unrelated task) — the shared
    # attempt-1 artifact is REPORTED as a lineage
    # suspect for a human to merge, and no escape is
    # charged across the rename.
    suspects = rep.get("lineage_suspects", []) \
        if isinstance(rep, dict) else []
    expect("B15H-H11 a defect rerun renamed to a new "
           "task_id is REPORTED as a lineage suspect "
           "with the original task (shared attempt-1 "
           "artifact) — and no escape is charged "
           "across the unmerged populations (B17-8)",
           r.returncode == 0
           and any(s.get("artifact_sha256") == A
                   and s.get("tasks") == [
                       "e11/voice", "e11/voice-repair"]
                   for s in suspects)
           and eps.get("e11", {}).get("escaped_defects")
           == 0,
           f"rc={r.returncode} eps={eps} "
           f"suspects={suspects} {r.stdout[-200:]}")
    # Negative control: the defect record bound to a
    # DIFFERENT artifact links nothing.
    d = td / "unlinked"
    d.mkdir()
    (d / "t1.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice", 1, "PASS", artifact=A)))
    (d / "u1.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice-repair", 1, "FAIL",
        artifact="d" * 64, hour=14)))
    (d / "u2.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice-repair", 2, "FAIL",
        cause="defect", artifact="d" * 64, hour=15)))
    r, rep = t15._rollup_report(d)
    eps = rep.get("episodes", {}) if isinstance(rep, dict) \
        else {}
    expect("B15H-H11 control: a defect rerun on a "
           "different artifact attributes no escape "
           "and raises no lineage suspect",
           r.returncode == 0
           and eps.get("e11", {}).get("escaped_defects")
           == 0
           and not (rep.get("lineage_suspects")
                    if isinstance(rep, dict) else None),
           f"rc={r.returncode} eps={eps} "
           f"suspects={rep.get('lineage_suspects') if isinstance(rep, dict) else None}")
    # REGRESSION PIN (report-3 F9a; Batch 14 item B): an
    # orphan attempt-2 with no attempt-1 is INCOMPLETE.
    d = td / "orphan"
    d.mkdir()
    (d / "o.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice", 2, "FAIL", cause="defect")))
    r, rep = t15._rollup_report(d)
    expect("B15H-REG an orphan attempt-2 (no attempt-1) "
           "is INCOMPLETE, exit 3, naming the task "
           "(Batch 14 pin)",
           r.returncode == 3 and "e11/voice" in r.stdout,
           f"rc={r.returncode} {r.stdout[-200:]}")
    # REGRESSION PIN (report-3 F9c; Batch 14): same
    # (task, attempt) under two run_ids with different
    # artifacts is a contradiction even when both PASS.
    d = td / "dup"
    d.mkdir()
    (d / "a.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice", 1, "PASS", artifact=A)))
    (d / "b.json").write_text(json.dumps(t15._d_record(
        rc_mod, "e11/voice", 1, "PASS",
        artifact="e" * 64, hour=14)))
    r, rep = t15._rollup_report(d)
    expect("B15H-REG same (task, attempt) under two "
           "run_ids with different artifacts is a "
           "contradiction, exit 1 (Batch 14 pin)",
           r.returncode == 1
           and "CONTRADICTION" in r.stdout,
           f"rc={r.returncode} {r.stdout[-200:]}")


# ----------------------------------------------------------------
# H12 (report-3 F10) — the chunk media contract's one home
# ----------------------------------------------------------------
def b15h_12b(td):
    rc_mod = t15.load_module("render_chunks_b15h12",
                             TOOLS / "render_chunks.py")
    chunk = td / "chunk.mp4"
    t15.encode_noise_video(chunk, frames=30, w=320,
                           h=240)
    item = {"segment": "SegA", "start": 0, "end": 29,
            "frames": 30}
    dest = td / "SegA-000000-000029.mp4"
    import shutil
    shutil.copy(chunk, dest)
    ev_dir = td / "ev"
    ev_dir.mkdir()
    dest = ev_dir / dest.name
    shutil.copy(chunk, dest)

    def write(spec=None):
        try:
            rc_mod.write_chunk_evidence(
                dest, item, (320, 240), 30, 30, spec=spec)
            return "written"
        except SystemExit as e:
            return f"refused: {e}"
        except TypeError as e:
            return f"typeerror: {e}"

    out = write()
    ev = {}
    evp = Path(str(dest) + ".evidence.json")
    if evp.exists():
        ev = json.loads(evp.read_text())
    expect("B15H-H12 chunk evidence writes under the "
           "shipped spec and records the spec's hash",
           out == "written"
           and ev.get("spec_sha256")
           == t15.sha(t15.SPEC_PATH.read_bytes()),
           f"out={out} spec_sha256={ev.get('spec_sha256')}")
    # The report's mutation: spec media.codec -> hevc.
    doc = json.loads(t15.SPEC_PATH.read_text())
    doc["media"]["codec"] = "hevc"
    mut = td / "spec-hevc.json"
    mut.write_text(json.dumps(doc))
    out = write(spec=mut)
    expect("B15H-H12 with the spec's media.codec mutated "
           "to hevc, the chunk evidence writer refuses "
           "the h264 chunk (both consumers read the one "
           "spec)",
           out.startswith("refused"), f"out={out}")


# ----------------------------------------------------------------
# H13 (report-3 F4) — SUPERSEDED by programme item a
# (whole-system synthesis §2a): the encoder category no
# longer content-hashes the installed tree. The governed
# install routes build node_modules FROM the lockfile
# (npm ci), so the lockfile's hash plus the Remotion
# binary's version bind what executes; an in-place edit
# of an installed package file is outside that contract
# and must NOT invalidate (the walk cost ~15,200 file
# hashes per invocation). This test now asserts the NEW
# contract in both directions.
# ----------------------------------------------------------------
def b15h_13(td):
    h = t15.t12.Harness(td, "h13")
    remo = h.project / "node_modules" / "@remotion" \
        / "renderer"
    remo.mkdir(parents=True, exist_ok=True)
    (remo / "index.js").write_text(
        "export const render = 1;\n", encoding="utf-8")
    r = h.full_run()
    ev0 = h.evidence("SegA", 0)
    (remo / "index.js").write_text(
        "export const render = 2; // in-place edit\n",
        encoding="utf-8")
    before = len(h.renders())
    r = h.full_run()
    ev1 = h.evidence("SegA", 0)
    expect("B15H-H13 (item a) editing an installed "
           "@remotion package file does NOT move the "
           "ENCODER category hash and the chunk carries "
           "(no re-render) — the node_modules walk is "
           "gone (synthesis §2a supersedes H13)",
           r.returncode == 0
           and ev1.get("inputs_sha256", {}).get("encoder")
           == ev0.get("inputs_sha256", {}).get("encoder")
           and len(h.renders()) == before,
           f"rc={r.returncode} encoder "
           f"{ev0.get('inputs_sha256', {}).get('encoder')} "
           f"-> {ev1.get('inputs_sha256', {}).get('encoder')} "
           f"renders {before}->{len(h.renders())}")
    lock = h.project / "package-lock.json"
    lock.write_text(lock.read_text() + "\n", encoding="utf-8")
    before = len(h.renders())
    r = h.full_run()
    ev2 = h.evidence("SegA", 0)
    expect("B15H-H13 (item a) editing package-lock.json "
           "moves the ENCODER category hash and the chunk "
           "does not carry (re-renders)",
           r.returncode == 0
           and ev2.get("inputs_sha256", {}).get("encoder")
           != ev1.get("inputs_sha256", {}).get("encoder")
           and len(h.renders()) > before,
           f"rc={r.returncode} encoder "
           f"{ev1.get('inputs_sha256', {}).get('encoder')} "
           f"-> {ev2.get('inputs_sha256', {}).get('encoder')} "
           f"renders {before}->{len(h.renders())}")

# ----------------------------------------------------------------
# H6 (F9 / F14) — check_render margins + section C pin
# ----------------------------------------------------------------
def _cr_run(td, name, manifest, shotlist, segments=None,
            extra_argv=()):
    return t15._f_run(td, name, manifest, shotlist,
                      segments, extra_argv=extra_argv)


def b15h_6(td):
    from PIL import Image
    import numpy as np
    # ---- H6(2): shared safe margins. A text element
    # 30 px from the side edge passes the old 20 px
    # literal; the shared global margin is 0.033*1920
    # = 63.4 px.
    def margin_manifest(x):
        return {
            "env": {"width": 1920, "height": 1080,
                    "fps": 30},
            "title": {"text": "T", "width": 10},
            "shots": [{"shot_id": "M1",
                       "template": "QuoteCard",
                       "elements": [
                           {"id": "M1:t", "kind": "text",
                            "bbox": {"x": x, "y": 400,
                                     "w": 800, "h": 100},
                            "frames": {"from": 0, "to": 89},
                            "fontSize": 40}]}]}
    shotlist = [{"shot_id": "M1", "template": "QuoteCard",
                 "duration_s": 3.0, "props": {}}]
    r, outcomes = _cr_run(td, "m30", margin_manifest(30),
                          shotlist)
    expect("B15H-H6 section A reads the SHARED safe "
           "margins: text 30 px from the edge FAILs "
           "(the old 20 px literal passed it)",
           _section(outcomes, "A").get("outcome") == "FAIL",
           f"A={_section(outcomes, 'A')}")
    r, outcomes = _cr_run(td, "m70", margin_manifest(70),
                          shotlist)
    expect("B15H-H6 control: text 70 px from the edge "
           "passes section A",
           _section(outcomes, "A").get("outcome") != "FAIL",
           f"A={_section(outcomes, 'A')}")

    # ---- H6(3): section C recalibration, both
    # directions. A text-only shot whose midpoint is
    # dark: accepted ONLY when every element passed
    # its section-B probe in the same run.
    def c_case(name, with_glyphs):
        frames_dir = td / f"{name}-frames"
        frames_dir.mkdir()
        rng = np.random.default_rng(7)
        for i in range(90):
            img = np.full((1080, 1920, 3), 20, np.uint8)
            if with_glyphs:
                # sparse bright strokes inside the
                # text bbox (700,480,520,120)
                for gx in range(720, 1200, 24):
                    img[500:580, gx:gx + 8] = 210
            Image.fromarray(img).save(
                frames_dir / f"f{i:03d}.png")
        video = td / f"{name}.mp4"
        t15.ff(["-framerate", "30", "-i",
                str(frames_dir / "f%03d.png"),
                "-c:v", "libx264", "-profile:v", "high",
                "-pix_fmt", "yuv420p",
                "-vf", "setparams=color_primaries=bt709"
                ":color_trc=bt709:colorspace=bt709",
                "-video_track_timescale", "15360",
                str(video)])
        manifest = {
            "env": {"width": 1920, "height": 1080,
                    "fps": 30},
            "title": {"text": "T", "width": 10},
            "shots": [{"shot_id": "C1",
                       "template": "QuoteCard",
                       "elements": [
                           {"id": "C1:t", "kind": "text",
                            "bbox": {"x": 700, "y": 480,
                                     "w": 520, "h": 120},
                            "frames": {"from": 0, "to": 89},
                            "fontSize": 40}]}]}
        shotlist = [{"shot_id": "C1",
                     "template": "QuoteCard",
                     "duration_s": 3.0, "props": {}}]
        segments = [{"video": str(video), "fps": 30,
                     "shots": [{"shot_id": "C1",
                                "start_frame": 0}]}]
        return _cr_run(td, name, manifest, shotlist,
                       segments)

    r, outcomes = c_case("cok", True)
    expect("B15H-H6 section C: dark midpoint + every "
           "section-B probe passed -> the recalibrated "
           "acceptance holds (C does not FAIL)",
           _section(outcomes, "C").get("outcome") != "FAIL",
           f"C={_section(outcomes, 'C')} "
           f"B={_section(outcomes, 'B')}")
    r, outcomes = c_case("cbad", False)
    expect("B15H-H6 section C: dark midpoint + a FAILED "
           "probe -> section C FAILs (the exception "
           "never widens past its calibration)",
           _section(outcomes, "C").get("outcome") == "FAIL",
           f"C={_section(outcomes, 'C')} "
           f"B={_section(outcomes, 'B')}")


# ----------------------------------------------------------------
# H7 (F11) — section D asserts containment on pixels
# ----------------------------------------------------------------
def b15h_7(td):
    from PIL import Image
    import numpy as np

    def d_case(name, band_dy):
        frames_dir = td / f"{name}-frames"
        frames_dir.mkdir()
        # page with two dark text lines at y 400..440
        # and 460..500, x 400..1100
        lines = [(400, 400, 700, 40), (400, 460, 700, 40)]
        band = (392, 392 + band_dy, 716, 116)
        for i in range(120):
            img = np.zeros((1080, 1920, 3), np.uint8)
            img[:] = (232, 228, 218)
            for (x, y, w, h) in lines:
                img[y:y + h, x:x + w] = (30, 30, 30)
            if i <= 89:
                # band draws on over frames 0..60,
                # holds to 89, gone from 90
                frac = min(1.0, i / 60.0) if i > 0 else 0.0
                bw = int(band[2] * frac)
                if bw > 0:
                    img[band[1]:band[1] + band[3],
                        band[0]:band[0] + bw] = \
                        (212, 175, 55)
            Image.fromarray(img).save(
                frames_dir / f"f{i:03d}.png")
        video = td / f"{name}.mp4"
        t15.ff(["-framerate", "30", "-i",
                str(frames_dir / "f%03d.png"),
                "-c:v", "libx264", "-profile:v", "high",
                "-pix_fmt", "yuv420p", "-crf", "10",
                "-vf", "setparams=color_primaries=bt709"
                ":color_trc=bt709:colorspace=bt709",
                "-video_track_timescale", "15360",
                str(video)])
        manifest = {
            "env": {"width": 1920, "height": 1080,
                    "fps": 30},
            "title": {"text": "T", "width": 10},
            "shots": [{"shot_id": "D1",
                       "template": "DocPage",
                       "elements": [
                           {"id": "D1:doc", "kind": "doc",
                            "bbox": {"x": 0, "y": 0,
                                     "w": 1920, "h": 1080},
                            "frames": {"from": 0,
                                       "to": 119}},
                           {"id": "D1:band", "kind": "band",
                            "bbox": {"x": band[0],
                                     "y": band[1],
                                     "w": band[2],
                                     "h": band[3]},
                            "frames": {"from": 0, "to": 89},
                            "draw": {"from": 0.0,
                                     "to": 2.0}}]}]}
        shotlist = [{"shot_id": "D1", "template": "DocPage",
                     "duration_s": 4.0, "asset_id": "A1",
                     "asset": {"file": "page.jpg"},
                     "props": {}}]
        segments = [{"video": str(video), "fps": 30,
                     "shots": [{"shot_id": "D1",
                                "start_frame": 0}]}]
        # v2.12 item 6 (remainder): the highlight oracle
        # measures a band only against a band-off render
        # of the same shot/frame — this fixture's frames
        # 90+ ARE that reference (the same static page,
        # the band gone from 90), so the band-off index
        # names this video with first_frame shifted:
        # the reference index for the with-frame
        # (band_to - 5 = 84) lands on frame 90.
        bo_p = td / f"{name}-band-off.json"
        bo_p.write_text(json.dumps({"segments": [{
            "video": str(video), "fps": 30,
            "first_frame": -6,
            "shots": [{"shot_id": "D1",
                       "start_frame": 0}]}]}))
        return _cr_run(td, name, manifest, shotlist,
                       segments,
                       extra_argv=["--band-off-segments",
                                   str(bo_p)])

    r, outcomes = d_case("dok", 0)
    expect("B15H-H7 control: the painted band contains "
           "the spoken lines' ink -> section D does "
           "not FAIL",
           _section(outcomes, "D").get("outcome") != "FAIL",
           f"D={_section(outcomes, 'D')} "
           f"{(r.stdout + r.stderr)[-200:]}")
    r, outcomes = d_case("dshift", 200)
    expect("B15H-H7 a painted band shifted 200 px off "
           "the spoken lines' ink FAILs section D on "
           "CONTAINMENT (band_verdict wired in; the "
           "band exists and is warm — only containment "
           "can refuse it)",
           _section(outcomes, "D").get("outcome") == "FAIL",
           f"D={_section(outcomes, 'D')} "
           f"{(r.stdout + r.stderr)[-200:]}")



def _noise_mp4(dest, frames=30, movflags=None,
               editlist0=True, sar=None):
    """encode_noise_video's recipe with the container
    flags left to the caller."""
    import numpy as np
    rng = np.random.default_rng(11)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-",
           "-f", "lavfi", "-i",
           "anoisesrc=color=pink:r=48000:a=0.5"]
    vf = "setparams=color_primaries=bt709:" \
        "color_trc=bt709:colorspace=bt709"
    if sar:
        vf += f",setsar={sar}"
    cmd += ["-vf", vf,
            "-c:v", "libx264", "-profile:v", "high",
            "-level", "4.0", "-pix_fmt", "yuv420p",
            "-b:v", "8M", "-maxrate", "25M",
            "-bufsize", "25M", "-preset", "veryfast",
            "-video_track_timescale", "90000",
            "-c:a", "aac", "-profile:a", "aac_low",
            "-b:a", "256k", "-ar", "48000", "-ac", "1",
            "-t", str(frames / 30)]
    if movflags:
        cmd += ["-movflags", movflags]
    if editlist0:
        cmd += ["-use_editlist", "0"]
    cmd += [str(dest)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    for _ in range(frames):
        # a FRESH noise frame per frame (PM-B15-8c:
        # repeating one frame lets inter prediction
        # crush the video bitrate under the spec
        # floor, and the plant stops measuring what
        # it plants)
        proc.stdin.write(rng.integers(
            0, 256, (1080, 1920, 3),
            dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, f"noise encode: {dest}"


def _moov_last_mp4(dest, frames=90):
    """A deliverable-shaped file whose ONLY media defect
    is the moov placement (moov after mdat, no faststart)
    — the media.faststart plant's fixture.

    Built in pieces because a one-shot encode cannot
    isolate the plant: with B-frames the muxer writes the
    x264 encoder delay as a video start offset (the
    Batch 16 start-offset leg's own shape, 66.7 ms here),
    and without them it stretches the first frame
    interval to absorb the AAC priming — either way the
    file carries a second, unplanted media defect and
    the faststart=false flip can never flip (the plant's
    original failure). So: video alone with -bf 0 (no
    reordering delay, no audio timeline to compensate
    against), audio alone as ADTS with the priming frame
    dropped (the production recipe — render_chunks'
    priming-frame drop — in miniature), then a
    stream-copy mux with no edit list and no faststart
    flag. Every other media leg passes on the result;
    the flip is the isolation proof."""
    import numpy as np
    td = dest.parent
    vonly = td / (dest.stem + "-vonly.mp4")
    rng = np.random.default_rng(11)
    cmd = ["ffmpeg", "-v", "error", "-y",
           "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", "1920x1080", "-r", "30", "-i", "-",
           "-vf", "setparams=color_primaries=bt709:"
           "color_trc=bt709:colorspace=bt709",
           "-c:v", "libx264", "-profile:v", "high",
           "-level", "4.0", "-pix_fmt", "yuv420p",
           "-b:v", "8M", "-maxrate", "25M",
           "-bufsize", "25M", "-preset", "veryfast",
           "-bf", "0", "-video_track_timescale", "90000",
           "-t", str(frames / 30), str(vonly)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    for _ in range(frames):
        proc.stdin.write(rng.integers(
            0, 256, (1080, 1920, 3),
            dtype=np.uint8).tobytes())
    proc.stdin.close()
    proc.wait()
    assert proc.returncode == 0, \
        f"moov-last video encode: {dest}"
    raw_aac = td / (dest.stem + "-audio.aac")
    t15.ff(["-f", "lavfi", "-i",
            "anoisesrc=color=pink:r=48000:a=0.5",
            "-c:a", "aac", "-profile:a", "aac_low",
            "-b:a", "256k", "-ar", "48000", "-ac", "1",
            "-t", str(frames / 30), str(raw_aac)])
    data = raw_aac.read_bytes()
    flen = ((data[3] & 0x03) << 11) | (data[4] << 3) \
        | ((data[5] & 0xE0) >> 5)
    fixed_aac = td / (dest.stem + "-audio-fixed.aac")
    fixed_aac.write_bytes(data[flen:])
    t15.ff(["-i", str(vonly), "-i", str(fixed_aac),
            "-c", "copy", "-use_editlist", "0", str(dest)])


# ----------------------------------------------------------------
# H8 (F12/F13) — spec sharpenings
# ----------------------------------------------------------------
def b15h_8(td):
    import importlib.util
    # (1) validate_srt: the cue-vs-spoken-span check is
    # the CONSTRUCTION contract (±100 ms, OQ-11), not
    # the 333 ms owner tolerance (which still governs
    # overlap / duration / reading-floor notes).
    spec_ps = importlib.util.spec_from_file_location(
        "publication_step_b15h",
        ROOT / "scripts" / "publication_step.py")
    ps = importlib.util.module_from_spec(spec_ps)
    spec_ps.loader.exec_module(ps)
    narration = "hello world"
    word_times = [(1000, 1650), (1650, 2300)]

    def srt(start, end):
        return (f"1\n00:00:{start // 1000:02d},"
                f"{start % 1000:03d} --> 00:00:"
                f"{end // 1000:02d},{end % 1000:03d}\n"
                f"hello world\n").encode()

    def accepts(data):
        try:
            ps.validate_srt(data, narration,
                            word_times=word_times)
            return True
        except ValueError:
            return False

    expect("B15H-H8 validate_srt: a cue 300 ms off its "
           "spoken span FAILS (the 100 ms construction "
           "bound, not 333)",
           not accepts(srt(1300, 2600)),
           "300 ms shift accepted")
    expect("B15H-H8 validate_srt control: a cue 50 ms "
           "off its spoken span passes",
           accepts(srt(1050, 2350)),
           "50 ms shift refused")

    # (2) the shared loader asserts the spec version
    # (asserted through the final_gates CLI, a consumer
    # of the one loader).
    sys.path.insert(0, str(TOOLS))
    bad = t15.mutated_spec(td, version=999)
    probe_file = td / "verprobe.mp4"
    t15.encode_noise_video(probe_file, frames=30)
    r = t15.final_gates(probe_file, 30, spec=bad)
    expect("B15H-H8 the spec loader refuses a spec "
           "whose version is not the expected schema "
           "version (final_gates fails closed at LOAD: "
           "no checks line is ever printed)",
           r.returncode != 0
           and t15.checks_line(r.stdout) == "",
           f"rc={r.returncode} "
           f"{(r.stdout + r.stderr)[-200:]}")

    # (3) mutation plants for the keys no suite mutated.
    def fg_checks(path, spec_path, frames=90):
        r = t15.final_gates(path, frames, spec=spec_path)
        line = t15.checks_line(r.stdout)
        return r, line

    # media.faststart: a plain (moov-last) file, built
    # by _moov_last_mp4 so moov placement is its ONLY
    # media defect (see the helper for why a one-shot
    # encode cannot isolate this plant).
    plain = td / "plain.mp4"
    _moov_last_mp4(plain, frames=90)
    r, line = fg_checks(plain, None, frames=90)
    expect("B15H-H8 plant media.faststart: a moov-last "
           "file FAILs media under the shipped spec",
           "media=FAIL" in line, line)
    m = t15.mutated_spec(td, **{"media.faststart": False})
    r, line = fg_checks(plain, m, frames=90)
    expect("B15H-H8 plant media.faststart=false flips "
           "the media leg to PASS on the same file",
           "media=PASS" in line, line)

    # media.edit_list_allowed: a file WITH an edit list
    # (the Batch 13 recipe: B-frames, no suppression).
    elst = td / "elst.mp4"
    _noise_mp4(elst, frames=90, movflags="+faststart",
               editlist0=False)
    r, line = fg_checks(elst, None, frames=90)
    has_elst = b"elst" in elst.read_bytes()
    expect("B15H-H8 plant media.edit_list_allowed: an "
           "edit-list file FAILs media under the "
           "shipped spec",
           (not has_elst) or "media=FAIL" in line,
           f"elst={has_elst} {line}")
    m = t15.mutated_spec(
        td, **{"media.edit_list_allowed": True})
    r, line = fg_checks(elst, m, frames=90)
    expect("B15H-H8 plant media.edit_list_allowed=true "
           "flips the media leg to PASS on the same file",
           (not has_elst) or "media=PASS" in line,
           f"elst={has_elst} {line}")

    # flash.*: a full-frame strobe.
    strobe = td / "strobe.mp4"
    t15.ff(["-f", "lavfi", "-i",
            "testsrc2=size=320x180:rate=30",
            "-vf", "format=gray,geq=lum_expr="
            "'if(eq(mod(N\\,6)\\,0)\\,255\\,0)'",
            "-t", "3", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", str(strobe)])
    fc = [sys.executable, str(TOOLS / "flash_check.py"),
          str(strobe)]
    r = run(fc)
    expect("B15H-H8 plant flash: the strobe FAILs "
           "flash_check under the shipped spec",
           r.returncode == 1,
           f"rc={r.returncode} {r.stdout[-200:]}")
    m = t15.mutated_spec(
        td, **{"flash.max_flashes_in_window": 1000})
    r = run(fc + ["--spec", str(m)])
    # B17-4 migration: max_flashes_in_window is a
    # code constant in flash_check now — a spec
    # carrying it refuses at load, so the loosened
    # run is a REFUSAL and the strobe never passes.
    expect("B15H-H8 plant flash.max_flashes_in_window "
           "loosened: the spec refuses at load (the "
           "value is a code constant since B17-4)",
           r.returncode != 0,
           f"rc={r.returncode} {r.stdout[-200:]}")

    # music.*: small_speaker_check on matched stems
    # (the Batch 14 E2 construction).
    import numpy as np
    rng = np.random.default_rng(5)
    sr = 48000
    n = 12 * sr
    narr = np.zeros(n)
    for a, b in ((0, 4 * sr), (6 * sr, 10 * sr)):
        narr[a:b] = t15._pink(b - a, rng) * 0.5
    bed = t15._pink(n, rng)
    act = narr != 0
    pa = float(np.mean(narr[act] ** 2))
    pb = float(np.mean(bed[~act] ** 2))
    bed = bed * float(np.sqrt(
        pa / pb * 10 ** ((-13.83 + 0.05) / 10)))
    np_ = td / "narr.wav"
    bp = td / "bed.wav"
    t15._write_wav(np_, narr)
    t15._write_wav(bp, bed)
    ssc = [sys.executable,
           str(TOOLS / "small_speaker_check.py"),
           "--narration", str(np_), "--bed", str(bp)]
    r = run(ssc)
    expect("B15H-H8 plant music: matched stems PASS "
           "small_speaker_check under the shipped spec",
           r.returncode == 0,
           (r.stdout + r.stderr)[-240:])
    m = t15.mutated_spec(
        td, **{"music.ratio_tolerance_db": 0.01})
    r = run(ssc + ["--spec", str(m)])
    expect("B15H-H8 plant music.ratio_tolerance_db "
           "tightened to 0.01 flips the verdict to FAIL",
           r.returncode == 1,
           f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")

    # word_sync.*: audit() with the spec's tolerances
    # vs a tightened late tolerance.
    import word_sync_audit as wsa
    shotlist = {"shots": [{
        "shot_id": "S1", "start": 0.0, "end": 6.0,
        "template": "KineticStatement",
        "props": {"statement": {
            "text": "The bank held",
            "words": [{"text": t, "at": a} for t, a in
                      zip(("The", "bank", "held"),
                          (0.1, 1.0, 2.0))]}}}]}
    asr = [{"word": w, "start": s, "end": e}
           for w, s, e in (("The", 0.0, 0.3),
                           ("bank", 0.9, 1.2),
                           ("held", 1.9, 2.2))]
    shipped = json.loads(SPEC.read_text())["word_sync"]
    v_shipped, _ = wsa.audit(
        shotlist, asr, shipped["early_tolerance_s"],
        shipped["late_tolerance_s"])
    mut = json.loads(t15.mutated_spec(
        td, **{"word_sync.late_tolerance_s": 0.05}
    ).read_text())["word_sync"]
    v_mut, _ = wsa.audit(
        shotlist, asr, mut["early_tolerance_s"],
        mut["late_tolerance_s"])
    expect("B15H-H8 plant word_sync: words 100 ms late "
           "pass at the shipped late tolerance and FAIL "
           "at a tightened one",
           len(v_shipped) == 0 and len(v_mut) > 0,
           f"shipped={v_shipped} mutated={v_mut}")

    # first_reveal.*: validate_shotlist on the fix2
    # packet with a matte shot's first text at 0.4 s.
    import test_v211_batch1 as t1
    def shots_mut(shotlist):
        for s in shotlist["shots"]:
            s.pop("asset_id", None)
            s["asset"] = None
            # the first-reveal branch reads the text
            # props' reveal[0] on a shot with no
            # real-image backing
            s.setdefault("props", {})["quote"] = \
                {"reveal": [0.4, 2.0]}
    sp, pp, cp, narration = t1.validator_packet(
        td, shots_mut=shots_mut)
    vs_cmd = [sys.executable,
              str(TOOLS / "validate_shotlist.py"),
              "--shotlist", str(sp), "--pool", str(pp),
              "--cues", str(cp), "--narration",
              str(narration), "--assets-dir",
              str(t1.FIX2 / "assets")]
    r = run(vs_cmd)
    out_shipped = r.stdout + r.stderr
    m = t15.mutated_spec(
        td, **{"first_reveal.max_offset_s": 0.3})
    r = run(vs_cmd + ["--spec", str(m)])
    out_mut = r.stdout + r.stderr
    expect("B15H-H8 plant first_reveal: a first text "
           "reveal at 0.4 s is clean at the shipped "
           "0.5 s bound and named at a mutated 0.3 s "
           "bound",
           "first text reveals" not in out_shipped
           and "first text reveals" in out_mut,
           f"shipped has={('first text reveals' in out_shipped)} "
           f"mutated has={('first text reveals' in out_mut)}")

    # determinism.*: the determinism_negative_tests
    # construction — a still differing from the bound
    # frame; channel_delta decides whether the
    # difference counts.
    import determinism_negative_tests as dnt
    frames_dir = td / "det-frames"
    frames_dir.mkdir()
    for g in range(60):
        dnt.shot_frame(0, g).save(frames_dir / f"f{g:04d}.png")
    video = td / "det.mp4"
    t15.ff(["-framerate", "30", "-i",
            str(frames_dir / "f%04d.png"),
            "-c:v", "libx264", "-crf", "10",
            "-pix_fmt", "yuv420p", str(video)])
    stills = td / "det-stills"
    stills.mkdir()
    # the key still, shifted by +20 in R on every pixel
    # (a real difference under delta 8, invisible
    # under delta 250)
    img = dnt.shot_frame(0, 47).convert("RGB")
    arr = np.asarray(img).astype(int)
    arr[:, :, 0] = np.clip(arr[:, :, 0] + 20, 0, 255)
    Image_mod = __import__("PIL.Image", fromlist=["Image"])
    Image_mod.fromarray(arr.astype("uint8")).save(
        stills / "T-A__final.png")
    segments = td / "det-segments.json"
    segments.write_text(json.dumps([{
        "video": str(video), "fps": 30,
        "shots": [{"shot_id": "T-A", "start_frame": 0}]}]))
    record = td / "det-record.json"
    record.write_text(json.dumps({"probes": [{
        "shot_id": "T-A", "key_still": "T-A__final.png",
        "frame_in_shot": 59, "fps": 30}]}))
    det = [sys.executable,
           str(TOOLS / "determinism_check.py"),
           "--segments", str(segments),
           "--preflight-record", str(record),
           "--stills-dir", str(stills)]
    r = run(det)
    expect("B15H-H8 plant determinism: a still shifted "
           "+20 in R FAILs under the shipped "
           "channel_delta 8",
           r.returncode == 1,
           f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")
    m = t15.mutated_spec(
        td, **{"determinism.channel_delta": 250})
    r = run(det + ["--spec", str(m)])
    expect("B15H-H8 plant determinism.channel_delta "
           "250 flips the same still to PASS",
           r.returncode == 0,
           f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")

    # (4) PROBE_RULES + small_speaker criteria live in
    # the spec: mutating the spec copy flips each
    # consumer.
    spec_doc = json.loads(SPEC.read_text())
    expect("B15H-H8 the spec carries probe_rules and "
           "small_speaker groups (the verdict values' "
           "one home)",
           "probe_rules" in spec_doc
           and "small_speaker" in spec_doc,
           f"groups={sorted(spec_doc)}")
    have_groups = "probe_rules" in spec_doc \
        and "small_speaker" in spec_doc
    # B17-4 migration: probe std bounds are finite
    # now — [500.0, None] refuses at load before it
    # can flip anything. The plant keeps its shape
    # with an IN-RANGE impossible floor: a text
    # min_std of 200 (the range ceiling is 255).
    m = t15.mutated_spec(
        td, **{"probe_rules.text": [200.0, 255.0]}) \
        if have_groups else None
    manifest = {
        "env": {"width": 1920, "height": 1080, "fps": 30},
        "title": {"text": "T", "width": 10},
        "shots": [{"shot_id": "P1",
                   "template": "QuoteCard",
                   "elements": [
                       {"id": "P1:t", "kind": "text",
                        "bbox": {"x": 700, "y": 480,
                                 "w": 520, "h": 120},
                        "frames": {"from": 0, "to": 89},
                        "fontSize": 40}]}]}
    shotlist = [{"shot_id": "P1", "template": "QuoteCard",
                 "duration_s": 3.0, "props": {}}]
    vid = td / "probe.mp4"
    t15.ff(["-f", "lavfi", "-i",
            "testsrc2=size=1920x1080:rate=30",
            "-t", "3", "-c:v", "libx264",
            "-pix_fmt", "yuv420p", str(vid)])
    segments = [{"video": str(vid), "fps": 30,
                 "shots": [{"shot_id": "P1",
                            "start_frame": 0}]}]
    r, outcomes = t15._f_run(td, "probe", manifest,
                             shotlist, segments)
    expect("B15H-H8 control: the probe passes under "
           "the shipped probe_rules",
           _section(outcomes, "B").get("outcome") != "FAIL",
           f"B={_section(outcomes, 'B')}")
    if not have_groups:
        expect("B15H-H8 plant probe_rules: a spec-carried "
               "text min_std of 500 flips section B to FAIL",
               False, "spec carries no probe_rules group")
        expect("B15H-H8 plant small_speaker criteria: a "
               "spec-carried band-loss floor of -0.01 dB "
               "flips small_speaker_check to FAIL",
               False, "spec carries no small_speaker group")
        m = None
    # the same run against a spec whose probe_rules
    # demand an impossible std for text: section B
    # must FAIL (the values live in the spec now).
    man_p = td / "probe2-manifest.json"
    man_p.write_text(json.dumps(manifest))
    sl_p = td / "probe2-shotlist.json"
    sl_p.write_text(json.dumps({"shots": shotlist}))
    seg_p = td / "probe2-segments.json"
    seg_p.write_text(json.dumps(segments))
    out_p = td / "probe2-outcomes.json"
    if m is not None:
        r = run([sys.executable, str(CHECK_RENDER),
                 "--manifest", str(man_p), "--shotlist",
                 str(sl_p), "--limits", str(LIMITS),
                 "--segments", str(seg_p), "--spec", str(m),
                 "--outcomes-out", str(out_p)], timeout=600)
        outcomes2 = json.loads(out_p.read_text()) \
            if out_p.exists() else {}
        expect("B15H-H8 plant probe_rules: a spec-carried "
               "text min_std of 200 flips section B to FAIL",
               _section(outcomes2, "B").get("outcome")
               == "FAIL",
               f"B={_section(outcomes2, 'B')}")
        m2 = t15.mutated_spec(
            td, **{"small_speaker.band_loss_min_db": -0.01})
        r = run(ssc + ["--spec", str(m2)])
        expect("B15H-H8 plant small_speaker criteria: a "
               "spec-carried band-loss floor of -0.01 dB "
               "flips small_speaker_check to FAIL",
               r.returncode == 1,
               f"rc={r.returncode} {(r.stdout + r.stderr)[-200:]}")

    # (5) SAR: an anamorphic file FAILs media naming
    # the aspect ratio; the 1:1 control passes.
    ana = td / "anamorphic.mp4"
    _noise_mp4(ana, frames=30, movflags="+faststart",
               sar=2)
    r, line = fg_checks(ana, None, frames=30)
    expect("B15H-H8 media probes sample_aspect_ratio: "
           "a SAR 2:1 file FAILs media naming SAR "
           "(its display width is not the deliverable)",
           "media=FAIL" in line
           and "aspect" in (r.stdout + r.stderr).lower(),
           line)


# ----------------------------------------------------------------
# H9 (A2) — TimeBreakdown shared edges
# ----------------------------------------------------------------
H9_DRIVER = r'''
import { layoutShot, assertRegistrationClearance }
  from %LAYOUT%;
import fs from "node:fs";
const spec = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
let maxMismatch = 0, built = 0, errors = [];
for (const cfg of spec.configs) {
  const shot = { shot_id: cfg.id, template: "TimeBreakdown",
    start: 0, end: 6, duration_s: 6,
    narration: { cue_id: "C1" },
    props: { chart: cfg.chart, source: "Fixture data" },
    asset_id: "A1", asset: { file: "wide.jpg" },
    credit: "Public domain" };
  try {
    const m = layoutShot(shot, { width: 1920, height: 1080,
                                 fps: 30 });
    const els = m.shots ? m.shots[0].elements : m.elements;
    const chart = els.find(e => e.kind === "chart");
    for (const row of chart.geometry.rows) {
      const rs = row.rects;
      for (let k = 0; k + 1 < rs.length; k++) {
        const mm = Math.abs(rs[k + 1].x - (rs[k].x + rs[k].w));
        if (mm > maxMismatch) maxMismatch = mm;
      }
    }
    built++;
  } catch (e) { errors.push(String(e.message || e)); }
}
// the dust GUARD still fires on a planted real overlap
let planted = 0;
try {
  assertRegistrationClearance("PLANT", [
    { space: "frame", kind: "chart-label", role: "axis",
      id: "PLANT-axis", bbox: { x: 400, y: 900, w: 300, h: 40 } },
    { space: "frame", kind: "chart-callout", role: "callout",
      id: "PLANT-callout", bbox: { x: 430, y: 880, w: 260, h: 50 } },
  ]);
} catch (e) {
  if (String(e.message).includes("registration clearance"))
    planted = 1; else throw e;
}
console.log(JSON.stringify({ maxMismatch, built, errors,
                             planted }));
'''


def b15h_9(td):
    def chart(total, parts):
        segs = []
        for i, v in enumerate(parts):
            segs.append({
                "label": f"S{i}", "before": v,
                "after": v, "beforeText": str(v),
                "afterText": str(v)})
        return {"beforeLabel": "Before",
                "afterLabel": "After",
                "beforeTotal": total, "afterTotal": total,
                "reveal": [0.5, 4.0], "out": 5.0,
                "segments": segs}

    configs = []
    cases = [(3, [1, 1, 1]), (7, [2, 2, 3]),
             (9, [3, 3, 3]), (11, [4, 3, 4]),
             (13, [5, 4, 4]), (17, [6, 5, 6]),
             (19, [7, 6, 6]), (23, [8, 7, 8]),
             (29, [10, 9, 10]), (31, [11, 10, 10]),
             (37, [13, 12, 12]), (41, [14, 13, 14]),
             (6, [1, 2, 3]), (12, [5, 4, 3]),
             (100, [33, 33, 34]), (1000, [333, 333, 334])]
    for i, (tot, parts) in enumerate(cases):
        configs.append({"id": f"TB{i}",
                        "chart": chart(tot, parts)})
    driver = td / "tb_driver.mjs"
    layout_url = json.dumps("file://" + str(SRC / "layout.mjs"))
    driver.write_text(H9_DRIVER.replace("%LAYOUT%",
                                        layout_url))
    spec_p = td / "tb_spec.json"
    spec_p.write_text(json.dumps({"configs": configs}))
    r = run(["node", str(driver), str(spec_p)], timeout=300)
    res = {}
    try:
        res = json.loads(r.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        pass
    expect("B15H-H9 TimeBreakdown neighbours share one "
           "edge exactly on the rounded values (max "
           "edge mismatch 0 across the sweep; the "
           "independent-rounding dust is gone)",
           res.get("built", 0) >= 10
           and res.get("maxMismatch", 1) < 1e-9,
           f"res={res} {(r.stdout + r.stderr)[-200:]}")
    expect("B15H-H9 control: the clearance guard still "
           "fires on a planted real overlap",
           res.get("planted") == 1,
           f"res={res}")


def main():
    sections = [("H12", b15h_12), ("H3", b15h_3),
                ("H10", b15h_10), ("H11", b15h_11),
                ("H13", b15h_13), ("H12B", b15h_12b),
                ("H4", b15h_4), ("H5", b15h_5),
                ("H6", b15h_6), ("H7", b15h_7),
                ("H8", b15h_8), ("H9", b15h_9)]
    only = os.environ.get("B15H_ONLY")
    if only:
        want = set(only.split(","))
        sections = [s for s in sections if s[0] in want]
    for name, fn in sections:
        with tempfile.TemporaryDirectory(
                prefix=f"b15h-{name}-") as td:
            try:
                fn(Path(td))
            except Exception as exc:  # noqa: BLE001
                import traceback
                expect(f"B15H-{name} section completed "
                       f"without harness error", False,
                       f"{exc!r} "
                       + traceback.format_exc()[-400:])
    print(f"\n{'ALL PASS' if not FAILURES else 'FAILURES: ' + str(len(FAILURES))}")
    for f in FAILURES:
        print(f"  - {f}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
