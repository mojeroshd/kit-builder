#!/usr/bin/env python3
"""v2.11 Batch 6 — Class B fixtures: the face-gate rebuild.

The gate's basis changes from the composite key still to the
RAW backing: multi-scale YuNet enumeration on the raw asset
(score >= 0.5; 0.3-0.5 review band; 0.5-0.7 marginal REVIEW
flag), geometry DERIVED from the transform chain (ERRATA
E-3), per-frame verdicts (worst frame decides), floor =
derived on-screen width >= 2% (max over the shot), the
either-eye disk rule, and the 15% area rule on the tightest
derived box (visible-portion denominator when frame-cropped).
Values are the OQ-12 RULING's — fixed before this build,
never back-fitted.

Ledger: docs/ledger/task/v211/batch-06.md (fixture plan §5).

Run: PYTHONPATH=<kitdeps313> <python3.13> -B \
    scripts/test_v211_batch6.py
Interpreter: python 3.13 + runtime/kitdeps313 (YuNet), like
every face suite. Runtime-corpus cases (the E9 pool assets)
skip LOUDLY when the runtime tree is absent.
"""
import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "TOOLCHAIN" / "FROZEN_FORMAT_V1" / "tools"
# Corpus/deps root (v2.11 Batch 13, PM-B9-3): the
# corpus and lab/deps trees live in the studio-work
# tree, NOT beside whichever checkout runs this file.
# TAL_CORPUS_ROOT overrides; the standing location is
# the default. (The ROOT.parent derivations are
# deleted — they silently bound the suite to one
# machine's sibling layout.)
CORPUS_ROOT = (Path(os.environ["TAL_CORPUS_ROOT"])
               if os.environ.get("TAL_CORPUS_ROOT")
               else Path.home() / "workspace"
               / "studio-work")
STUDIO = CORPUS_ROOT
POOL = STUDIO / "runtime" / "e9" / "frozen" / "pool-src-files"
FIX3 = TOOLS / "fixtures_fix3"
E9_STILLS = STUDIO / "runtime" / "e9" / "frozen" / "stills"
sys.path.insert(0, str(TOOLS))
sys.path.insert(0, str(ROOT / "TOOLCHAIN" / "SYSTEM" / "scripts"
                       / "python"))
sys.path.append(str(ROOT / "scripts"))

import face_overlap as fo  # noqa: E402

try:
    import still_preflight as sp
except Exception:  # noqa: BLE001 — pre-fix absence is a red
    sp = None
try:
    import episode_state as E
    import test_trust_model as tm
except Exception:  # noqa: BLE001
    E = tm = None

ENV = {"width": 1920, "height": 1080}
FPS = 30

POOL_OK = POOL.is_dir() and (POOL / "nixon-address-close.jpg").is_file()
needs_pool = unittest.skipUnless(
    POOL_OK, "LOUD SKIP: runtime E9 pool assets absent — the "
             "raw-backing fixtures cannot run here")


def sha(b):
    return hashlib.sha256(b).hexdigest()


def _detector(threshold=0.3):
    import cv2
    return cv2.FaceDetectorYN.create(
        str(fo.MODEL_PATH), "", (640, 640),
        score_threshold=threshold, nms_threshold=0.3,
        top_k=5000)


def native_face(asset):
    """The fixture's OWN read of a raw asset (setup only —
    assertions never rest on this): the best detection with
    its landmarks, via an independent YuNet instance."""
    import cv2
    img = cv2.imread(str(asset))
    h, w = img.shape[:2]
    det = _detector()
    det.setInputSize((w, h))
    _, faces = det.detect(img)
    best = None
    for row in faces:
        if best is None or row[14] > best[14]:
            best = row
    assert best is not None, f"setup: no face in {asset}"
    lm = [(float(best[4 + 2 * i]), float(best[5 + 2 * i]))
          for i in range(5)]
    return {"x": float(best[0]), "y": float(best[1]),
            "w": float(best[2]), "h": float(best[3]),
            "score": float(best[14]), "landmarks": lm,
            "img_w": w, "img_h": h}


def face_crop(asset, margin=0.45):
    """Crop the asset's face with margin (the evidence
    pack's planting method). Returns (PIL image, face box
    inside the crop)."""
    from PIL import Image
    f = native_face(asset)
    im = Image.open(asset).convert("RGB")
    mx, my = margin * f["w"], 0.40 * f["h"]
    x0 = max(0, int(f["x"] - mx))
    y0 = max(0, int(f["y"] - my))
    x1 = min(f["img_w"], int(f["x"] + f["w"] + mx))
    y1 = min(f["img_h"], int(f["y"] + f["h"] + my))
    crop = im.crop((x0, y0, x1, y1))
    box = (f["x"] - x0, f["y"] - y0, f["w"], f["h"])
    return crop, box


def photo_manifest(sid, frames, camera, focal, occluders,
                   registration=None):
    els = [{"id": f"{sid}:photo", "shot_id": sid,
            "kind": "photo",
            "bbox": {"x": 0, "y": 0, "w": 1920, "h": 1080},
            "frames": {"from": 0, "to": frames - 1},
            "plate": False, "camera": camera,
            "focal": focal}]
    els.extend(occluders)
    shot = {"shot_id": sid, "elements": els}
    if registration is not None:
        shot["registration"] = registration
    return {"env": dict(ENV), "shots": [shot]}


def plate(sid, bbox, frames, kind="plate", frosted=False):
    el = {"id": f"{sid}:{kind}-{bbox['y']}", "shot_id": sid,
          "kind": kind, "plate": True,
          "bbox": bbox, "frames": frames}
    if frosted:
        el["frosted"] = True
    return el


def shotlist(sid, asset_file, duration_s, template="PhotoFull"):
    return {"shots": [{"shot_id": sid, "duration_s": duration_s,
                       "template": template,
                       "asset": {"file": asset_file}}]}


def run_layer(sl, man, assets_dir, key_stills=None, rows=None,
              probe_stills=None):
    assert sp is not None, "still_preflight not importable"
    if probe_stills is not None:
        probes = probe_stills
    else:
        # legacy call shape: one key still per shot = a
        # one-probe list (the F-1 single-still exception
        # preserves its behaviour)
        probes = {sid: [v] for sid, v in
                  (key_stills or {}).items()}
    return sp.run_face_layer(sl, man, Path(assets_dir),
                             probes, rows or [], dict(ENV), FPS)


class GateFixtures(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="b6-"))
        self.assets = self.tmp / "assets"
        self.assets.mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def copy_asset(self, name):
        dst = self.assets / name
        shutil.copy(POOL / name, dst)
        return dst

    # -- the E9_32 shape, rebuilt on the raw basis ----------
    @needs_pool
    def test_b01_plate_over_lower_face_fails_from_raw(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        cs = max(1920 / f["img_w"], 1080 / f["img_h"])  # 3.0
        der = {"x": f["x"] * cs, "y": f["y"] * cs,
               "w": f["w"] * cs, "h": f["h"] * cs}
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        occ = plate("T_01", {"x": der["x"] - 20,
                             "y": der["y"] + der["h"] * 0.5,
                             "w": der["w"] + 40,
                             "h": der["h"] * 0.5},
                    {"from": 0, "to": 119})
        man = photo_manifest("T_01", 120, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_01", asset.name, 4.0), man,
                       self.assets)
        self.assertEqual(fc["tool"], "face_overlap/2.11")
        self.assertTrue(fc["violations"],
                        "a plate over the lower half of the "
                        "face must violate on the raw basis")
        self.assertTrue(any(v["rule"] == "area"
                            for v in fc["violations"]))
        face = fc["shots"][0]["faces"][0]
        self.assertAlmostEqual(face["max_width_px"],
                               der["w"], delta=der["w"] * 0.2)
        # must-build twin: no plate -> PASS, no violations
        man2 = photo_manifest("T_01", 120, cam,
                              {"x": 0.5, "y": 0.5}, [])
        fc2 = run_layer(shotlist("T_01", asset.name, 4.0),
                        man2, self.assets)
        self.assertEqual(fc2["violations"], [])
        self.assertEqual(fc2["shots"][0]["state"], "PASS")

    @needs_pool
    def test_b02_frosted_eye_band_fails_on_landmark(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        cs = 3.0
        der = {"x": f["x"] * cs, "y": f["y"] * cs,
               "w": f["w"] * cs, "h": f["h"] * cs}
        eye_y = f["landmarks"][0][1] * cs
        band_h = 0.0827 * der["h"]
        occ = plate("T_02", {"x": der["x"],
                             "y": eye_y - band_h / 2,
                             "w": der["w"], "h": band_h},
                    {"from": 0, "to": 119}, frosted=True)
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_02", 120, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_02", asset.name, 4.0), man,
                       self.assets)
        self.assertTrue(any(v["rule"] == "landmark-eye"
                            for v in fc["violations"]),
                        "the 8.27% frosted eye band must fail "
                        "on the landmark rule: "
                        + json.dumps(fc["violations"])[:300])
        self.assertFalse(any(v["rule"] == "area"
                             for v in fc["violations"]),
                         "8.27% is below the area limit — the "
                         "area rule must NOT be what fires")

    # -- per-frame evaluation --------------------------------
    @needs_pool
    def test_b03_mid_shot_occlusion_fails(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        cs = 3.0
        der = {"x": f["x"] * cs, "y": f["y"] * cs,
               "w": f["w"] * cs, "h": f["h"] * cs}
        occ = plate("T_03", {"x": der["x"] - 20,
                             "y": der["y"] + der["h"] * 0.5,
                             "w": der["w"] + 40,
                             "h": der["h"] * 0.5},
                    {"from": 85, "to": 95})  # ~3 s only
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_03", 300, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_03", asset.name, 10.0), man,
                       self.assets)
        self.assertTrue(fc["violations"],
                        "occlusion at ~3 s with clean probes "
                        "must fail (per-frame evaluation)")
        self.assertTrue(all(85 <= v["frame"] <= 95
                            for v in fc["violations"]))

    @needs_pool
    def test_b04_sub_second_eye_occlusion_fails(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        cs = 3.0
        der = {"x": f["x"] * cs, "y": f["y"] * cs,
               "w": f["w"] * cs, "h": f["h"] * cs}
        eye_y = f["landmarks"][0][1] * cs
        band_h = 0.0827 * der["h"]
        occ = plate("T_04", {"x": der["x"],
                             "y": eye_y - band_h / 2,
                             "w": der["w"], "h": band_h},
                    {"from": 72, "to": 83})  # 0.4 s at 2.4 s
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_04", 300, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_04", asset.name, 10.0), man,
                       self.assets)
        self.assertTrue(any(v["rule"] == "landmark-eye"
                            for v in fc["violations"]),
                        "a 0.4 s eye occlusion between "
                        "integer-second probes must fail")

    # -- occluder kinds ---------------------------------------
    @needs_pool
    def test_b05_matte_and_map_occluders_fail(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        cs = 3.0
        der = {"x": f["x"] * cs, "y": f["y"] * cs,
               "w": f["w"] * cs, "h": f["h"] * cs}
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        box = {"x": der["x"] - 20, "y": der["y"] + der["h"] * 0.5,
               "w": der["w"] + 40, "h": der["h"] * 0.5}
        for kind in ("matte", "map"):
            occ = plate("T_05", box, {"from": 0, "to": 119},
                        kind=kind)
            man = photo_manifest("T_05", 120, cam,
                                 {"x": 0.5, "y": 0.5}, [occ])
            fc = run_layer(shotlist("T_05", asset.name, 4.0),
                           man, self.assets)
            self.assertTrue(fc["violations"],
                            f"a {kind} registered as an "
                            f"occluder must cover faces")

    def _docpage_case(self, use_registration):
        """A printed portrait inside a document scan; the
        highlight band (doc-camera space) covers its lower
        half. Returns the layer's face_check."""
        from PIL import Image
        crop, cbox = face_crop(POOL / "nixon-address-close.jpg")
        page = Image.new("RGB", (1600, 2000), (232, 228, 218))
        # portrait printed at page (500, 300), native detail
        page.paste(crop, (500, 300))
        face_page = (500 + cbox[0], 300 + cbox[1],
                     cbox[2], cbox[3])
        page_path = self.assets / "scan.jpg"
        page.save(page_path, quality=92)
        # the excerpt (crop) = the portrait region of the page
        crop_frac = {"x0": 400 / 1600, "y0": 200 / 2000,
                     "x1": 1200 / 1600, "y1": 1100 / 2000}
        # doc view: 800x900 at (560, 90); the face's base-frame
        # box derives from the crop mapping (fixture arithmetic)
        vw, vh = 800, 900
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
                  "bbox": {"x": 560, "y": 90, "w": vw, "h": vh},
                  "frames": {"from": 0, "to": 149},
                  "crop": crop_frac,
                  "cam": {"move": "push-in",
                          "from": {"z": 1.0, "cx": 960, "cy": 540},
                          "to": {"z": 1.5, "cx": 960, "cy": 540},
                          "land_s": 2.5}}
        band_el = {"id": "T_07:band", "shot_id": "T_07",
                   "kind": "band", "plate": False,
                   "bbox": {"x": fx - 10, "y": fy + fh * 0.5,
                            "w": fw + 20, "h": fh * 0.5},
                   "frames": {"from": 0, "to": 149}}
        els = [doc_el] if use_registration else [doc_el, band_el]
        man = {"env": dict(ENV), "shots": [
            {"shot_id": "T_07", "elements": els}]}
        if use_registration:
            man["shots"][0]["registration"] = [
                {"id": "T_07:doc", "shot_id": "T_07",
                 "kind": "doc", "role": "face-carrier",
                 "space": "frame", "bbox": doc_el["bbox"],
                 "frames": doc_el["frames"], "basis": "element"},
                {"id": "T_07:band", "shot_id": "T_07",
                 "kind": "band", "role": "occluder",
                 "space": "doc-camera", "via": "T_07:doc",
                 "bbox": band_el["bbox"],
                 "frames": band_el["frames"], "basis": "element"}]
        sl = {"shots": [{"shot_id": "T_07", "duration_s": 5.0,
                         "template": "DocPage",
                         "asset": {"file": "scan.jpg"}}]}
        return run_layer(sl, man, self.assets)

    @needs_pool
    def test_b07_docpage_band_over_printed_portrait_fails(self):
        for via_graph in (False, True):
            fc = self._docpage_case(via_graph)
            self.assertTrue(
                fc["violations"],
                f"a DocPage band over a printed portrait must "
                f"fail (registration path: {via_graph})")

    # -- E-3 derivation ---------------------------------------
    @needs_pool
    def test_b06_floor_derivation_480x360(self):
        from PIL import Image
        crop, cbox = face_crop(POOL / "nixon-address-close.jpg")
        # plant the face at exactly 30 px wide on a 480x360
        # backing (the brief's E-3 fixture shape)
        scale = 30.0 / cbox[2]
        nw = int(crop.width * scale)
        nh = int(crop.height * scale)
        small = crop.resize((nw, nh))
        backing = Image.new("RGB", (480, 360), (18, 16, 13))
        backing.paste(small, (100, 60))
        path = self.assets / "small-backing.jpg"
        backing.save(path, quality=92)
        cam = {"scaleFrom": 1.04, "scaleTo": 1.20,
               "txFrom": -1.2, "txTo": 1.2}
        man = photo_manifest("T_06", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_06", path.name, 4.0), man,
                       self.assets)
        faces = fc["shots"][0]["faces"]
        self.assertTrue(faces, "the 30 px native face must "
                               "be enumerated on the raw backing")
        face = faces[0]
        # the derivation is RECORDED, not asserted: cover
        # scale 1920/480 = 4, camera max 1.20 -> the derived
        # maximum is native x 4 x 1.20 (~144 px for a 30 px
        # face), NOT the draft's ~270 px
        self.assertAlmostEqual(face["derivation"]["cover_scale"],
                               4.0, delta=0.01)
        self.assertAlmostEqual(face["max_width_px"],
                               face["raw"]["w"] * 4.0 * 1.20,
                               delta=face["raw"]["w"] * 0.35)
        self.assertTrue(face["protected"])
        self.assertGreaterEqual(face["max_width_frac"], 0.02)

    @needs_pool
    def test_b06b_glance_band_logged_not_protected(self):
        from PIL import Image
        crop, cbox = face_crop(POOL / "nixon-address-close.jpg")
        # v2.11 Batch 15 (CE-B15-H10): the gate derives
        # the UNION box across detection scales, which is
        # wider than the truncated crop box this fixture
        # was sized from (measured: derived max_frac
        # 0.023 at the old scale — over the 2% protection
        # floor). The paste is rescaled so the union-
        # derived max returns to the glance band's design
        # point (~1.875%).
        scale = 24.5 / cbox[2]
        small = crop.resize((int(crop.width * scale),
                             int(crop.height * scale)))
        page = Image.new("RGB", (480, 360), (232, 228, 218))
        page.paste(small, (100, 60))
        path = self.assets / "glance-page.jpg"
        page.save(path, quality=92)
        # doc view 480x360, zoom 1 -> 1.2: derived max =
        # ~30 x 1.0 x 1.2 = ~36 px = 1.875% -> glance band
        doc_el = {"id": "T_06B:doc", "shot_id": "T_06B",
                  "kind": "doc", "plate": False,
                  "bbox": {"x": 720, "y": 360, "w": 480, "h": 360},
                  "frames": {"from": 0, "to": 119},
                  "cam": {"move": "push-in",
                          "from": {"z": 1.0, "cx": 960, "cy": 540},
                          "to": {"z": 1.2, "cx": 960, "cy": 540},
                          "land_s": 2.0}}
        occ = plate("T_06B", {"x": 700, "y": 340, "w": 520,
                              "h": 400}, {"from": 0, "to": 119})
        man = {"env": dict(ENV), "shots": [
            {"shot_id": "T_06B", "elements": [doc_el, occ]}]}
        sl = {"shots": [{"shot_id": "T_06B", "duration_s": 4.0,
                         "template": "DocPage",
                         "asset": {"file": "glance-page.jpg"}}]}
        fc = run_layer(sl, man, self.assets)
        self.assertEqual(fc["violations"], [],
                         "a sub-floor face is not protected — "
                         "covering it is no violation")
        glance = fc["shots"][0]["glance"]
        self.assertTrue(glance, "a 1.5-2% face must be logged "
                                "as a glance record, not silent")
        self.assertTrue(0.015 <= glance[0]["max_width_frac"]
                        < 0.02)

    # -- unregistered face on the composite -------------------
    @needs_pool
    def test_b08_face_on_composite_only_fails(self):
        """F-1 fixture change (recorded 2026-11-26): the
        batch's original plant put the unregistered face in
        ONE still; under the coordinator's F-1 fix a
        single-still unmatched detection is a review record,
        not a refusal (B-08d), so the must-refuse plant now
        puts the face in TWO probe stills (mid + final,
        pasted 8 px apart — inside the cross-still matching
        tolerance). Corroborated across independent frames
        it still refuses: a real unregistered face persists
        across the shot's frames."""
        from PIL import Image
        asset = self.copy_asset("white-house.jpg")
        crop, _cbox = face_crop(POOL / "nixon-address-close.jpg")
        big = crop.resize((crop.width * 3, crop.height * 3))
        probes = []
        for name, frame, dx in (("mid", 60, 0),
                                ("final", 119, 8)):
            still = Image.new("RGB", (1920, 1080), (18, 16, 13))
            still.paste(big, (300 + dx, 200))
            p = self.tmp / f"T_08__{name}.png"
            still.save(p)
            probes.append((p, frame))
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_08", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_08", asset.name, 4.0), man,
                       self.assets,
                       probe_stills={"T_08": probes})
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg,
                        "a face on the composite but on no "
                        "registered asset, corroborated in "
                        ">= 2 probe stills, must fail the build")
        self.assertTrue(all(v.get("corroborated")
                            for v in unreg),
                        "the refusal must record its "
                        "corroboration across stills")
        self.assertFalse(any(
            v.get("uncorroborated_single_still")
            for v in unreg))

    @needs_pool
    def test_b08d_single_still_phantom_is_review(self):
        """F-1 must-build pair to B-08: the same phantom in
        exactly ONE of two probe stills does NOT refuse —
        it becomes a recorded cross-check REVIEW record in
        the face_check output (visible, not silent, not a
        violation). This is the E9_19 / E10_03 / LAB S5
        shape from the census: a still-side detector
        artifact with no corroboration."""
        from PIL import Image
        asset = self.copy_asset("white-house.jpg")
        crop, _cbox = face_crop(POOL / "nixon-address-close.jpg")
        big = crop.resize((crop.width * 3, crop.height * 3))
        mid = Image.new("RGB", (1920, 1080), (18, 16, 13))
        mid_path = self.tmp / "T_08D__mid.png"
        mid.save(mid_path)
        fin = Image.new("RGB", (1920, 1080), (18, 16, 13))
        fin.paste(big, (300, 200))
        fin_path = self.tmp / "T_08D__final.png"
        fin.save(fin_path)
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_08D", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_08D", asset.name, 4.0), man,
                       self.assets,
                       probe_stills={"T_08D": [(mid_path, 60),
                                               (fin_path, 119)]})
        self.assertFalse(any(v["rule"] == "unregistered-face"
                             for v in fc["violations"]),
                         "an unmatched detection in ONE of "
                         ">= 2 stills must not refuse")
        self.assertEqual(fc["violations"], [])
        shot = next(s for s in fc["shots"]
                    if s["shot_id"] == "T_08D")
        self.assertEqual(len(shot["cross_check_review"]), 1,
                         "the single-still phantom must be a "
                         "recorded review record, not silent")
        self.assertTrue(any(
            r.get("shot_id") == "T_08D"
            for r in fc["cross_check_review"]),
            "the review record must surface in the "
            "face_check aggregate")

    @needs_pool
    def test_b08s_single_probe_still_exception(self):
        """F-1 exception: a shot with exactly ONE probe
        still available keeps the old behaviour — an
        unmatched detection fires on 1 — and the violation
        is marked uncorroborated-single-still."""
        from PIL import Image
        asset = self.copy_asset("white-house.jpg")
        crop, _cbox = face_crop(POOL / "nixon-address-close.jpg")
        still = Image.new("RGB", (1920, 1080), (18, 16, 13))
        big = crop.resize((crop.width * 3, crop.height * 3))
        still.paste(big, (300, 200))
        still_path = self.tmp / "T_08S__final.png"
        still.save(still_path)
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_08S", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_08S", asset.name, 4.0), man,
                       self.assets,
                       key_stills={"T_08S": (still_path, 119)})
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg,
                        "a one-still shot keeps the old "
                        "behaviour: the unmatched face fires")
        self.assertTrue(all(
            v.get("uncorroborated_single_still")
            for v in unreg),
            "the violation must be marked "
            "uncorroborated-single-still")

    @needs_pool
    def test_b08c_truncated_still_detections_explained(self):
        """Census-driven (E9_32's real key still, vendored):
        the composite detector returns the face in
        truncated boxes (the evidence pack's measured
        pathology: height -25...-38% vs the raw box, score
        0.52-0.61 vs 0.90 raw). With no occluders the shot
        is clean: every still detection is the SAME
        registered face and must be explained by it — no
        unregistered-face violation."""
        asset = self.copy_asset("nixon-address-close.jpg")
        cam = {"scaleFrom": 1.04, "scaleTo": 1.20,
               "txFrom": -1.2, "txTo": 1.2}
        man = photo_manifest("T_08C", 375, cam,
                             {"x": 0.5, "y": 0.33}, [])
        fc = run_layer(shotlist("T_08C", asset.name, 12.467),
                       man, self.assets,
                       key_stills={"T_08C": (
                           FIX3 / "E9_32__final_1080.jpg", 374)})
        self.assertFalse(
            any(v["rule"] == "unregistered-face"
                for v in fc["violations"]),
            f"violations={fc['violations']}")
        shot = next(s for s in fc["shots"]
                    if s["shot_id"] == "T_08C")
        self.assertEqual(shot["state"], "PASS")

    @needs_pool
    def test_b08b_registered_face_on_still_passes(self):
        from PIL import Image
        asset = self.copy_asset("nixon-address-close.jpg")
        f = native_face(asset)
        crop, cbox = face_crop(POOL / "nixon-address-close.jpg")
        # plant the still's face exactly on the derived box
        # (static camera, centre focal -> derived = native x3)
        big = crop.resize((crop.width * 3, crop.height * 3))
        still = Image.new("RGB", (1920, 1080), (18, 16, 13))
        still.paste(big, (int(f["x"] * 3 - cbox[0] * 3),
                          int(f["y"] * 3 - cbox[1] * 3)))
        still_path = self.tmp / "T_08B__final.png"
        still.save(still_path)
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_08B", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_08B", asset.name, 4.0), man,
                       self.assets,
                       key_stills={"T_08B": (still_path, 119)})
        self.assertFalse(any(v["rule"] == "unregistered-face"
                             for v in fc["violations"]),
                         "a still face matching a derived face "
                         "is registered, not a violation")
        self.assertEqual(fc["violations"], [])

    # -- malformed occluder rows -------------------------------
    def test_b10_malformed_occluder_named_error(self):
        self.assertTrue(hasattr(fo, "FaceDataError"),
                        "the gate must define the named "
                        "FaceDataError")
        with self.assertRaises(fo.FaceDataError):
            fo.check_shot({
                "shot_id": "T_10", "frames": 30,
                "env": dict(ENV), "carriers": [],
                "occluders": [[10, 10, 50]],  # 3 numbers
            })

    # -- profile: multi-scale + eye-band fallback --------------
    @needs_pool
    def test_b11_profile_dead_band_multiscale(self):
        from PIL import Image
        crop, cbox = face_crop(POOL / "connally.jpg")
        # plant at 8% of a 2400x1800 canvas (upscaled k~1.7 —
        # the pack's dead-band regime: single-scale misses)
        scale = (0.08 * 2400) / cbox[2]
        big = crop.resize((int(crop.width * scale),
                           int(crop.height * scale)))
        canvas = Image.new("RGB", (2400, 1800), (18, 16, 13))
        canvas.paste(big, (300, 200))
        path = self.assets / "profile-canvas.jpg"
        canvas.save(path, quality=92)
        # setup proof: the single-scale library read misses it
        self.assertEqual(fo.detect_faces(str(path)), [],
                         "setup: single-scale detection must "
                         "miss the planted profile")
        enum = fo.enumerate_backing(str(path), max_magnification=0.8)
        self.assertTrue(enum["faces"],
                        "multi-scale enumeration must find "
                        "the profile the single scale misses")
        face = enum["faces"][0]
        self.assertGreaterEqual(face["score"], 0.5)
        # its eye landmarks are unreliable (profile geometry)
        self.assertEqual(face["eye_path"], "band")
        # a plate over the eye band of the derived box fails
        cs = 0.8  # cover: max(1920/2400, 1080/1800)
        off_y = (1080 - 1800 * cs) * 0.5
        fx = (300 + cbox[0] * scale) * cs
        fy = (200 + cbox[1] * scale) * cs + off_y
        fw, fh = cbox[2] * scale * cs, cbox[3] * scale * cs
        occ = plate("T_11", {"x": fx - 5,
                             "y": fy + fh * 0.30,
                             "w": fw + 10, "h": fh * 0.12},
                    {"from": 0, "to": 119})
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_11", 120, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_11", path.name, 4.0), man,
                       self.assets)
        self.assertTrue(any(v["rule"] == "landmark-eye"
                            for v in fc["violations"]),
                        "the eye-band fallback must catch a "
                        "band over a profile's eye band")

    # -- review bands ------------------------------------------
    @needs_pool
    def test_b12_marginal_face_carries_review_flag(self):
        asset = self.copy_asset("connally.jpg")
        enum = fo.enumerate_backing(str(asset))
        self.assertTrue(enum["faces"])
        face = enum["faces"][0]
        self.assertTrue(0.5 <= face["score"] < 0.7,
                        f"setup: the Connally profile scores "
                        f"marginal natively (got "
                        f"{face['score']:.3f})")
        self.assertTrue(face.get("review"),
                        "a 0.5-0.7 face is accepted WITH a "
                        "REVIEW flag, never silently trusted")

    def test_b12b_classification_bands(self):
        cls = fo.classify_detections
        out = cls([{"x": 0, "y": 0, "w": 10, "h": 10,
                    "score": 0.29},
                   {"x": 100, "y": 0, "w": 10, "h": 10,
                    "score": 0.42},
                   {"x": 200, "y": 0, "w": 10, "h": 10,
                    "score": 0.62},
                   {"x": 300, "y": 0, "w": 10, "h": 10,
                    "score": 0.91}])
        self.assertEqual(len(out["faces"]), 2)
        self.assertEqual(len(out["review_band"]), 1)
        self.assertEqual(out["review_band"][0]["score"], 0.42)
        by_score = {f["score"]: f for f in out["faces"]}
        self.assertTrue(by_score[0.62].get("review"))
        self.assertFalse(by_score[0.91].get("review"))

    # -- enumeration states ------------------------------------
    @needs_pool
    def test_b13_missing_backing_incomplete_zero_faces_logged(self):
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_13", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        fc = run_layer(shotlist("T_13", "not-on-disk.jpg", 4.0),
                       man, self.assets)
        self.assertEqual(fc["shots"][0]["state"], "INCOMPLETE",
                         "a carrier with no raw backing is "
                         "INCOMPLETE, never a pass")
        self.assertEqual(fc["status"], "INCOMPLETE")
        # face-free asset: explicit NO_FACES state, layer PASS
        asset = self.copy_asset("white-house.jpg")
        man2 = photo_manifest("T_13", 120, cam,
                              {"x": 0.5, "y": 0.5}, [])
        fc2 = run_layer(shotlist("T_13", asset.name, 4.0), man2,
                        self.assets)
        self.assertEqual(fc2["shots"][0]["state"], "NO_FACES")
        self.assertEqual(fc2["status"], "PASS")

    # -- union of occluders -------------------------------------
    @needs_pool
    def test_b14_union_of_occluders(self):
        asset = self.copy_asset("nixon-address-close.jpg")
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        # v2.11 Batch 15 (CE-B15-H10): the gate derives
        # the UNION box across detection scales, so the
        # naive native x3 box this fixture planted over
        # no longer matches the derived face. The subject
        # is the coverage arithmetic, not the derivation
        # (pinned elsewhere): read the gate's own derived
        # box from an unoccluded run and plant over it.
        bare = photo_manifest("T_14", 120, cam,
                              {"x": 0.5, "y": 0.5}, [])
        fc0 = run_layer(shotlist("T_14", asset.name, 4.0),
                        bare, self.assets)
        der = fc0["shots"][0]["faces"][0]["derived_at"]["0"]
        top = plate("T_14", {"x": der["x"], "y": der["y"],
                             "w": der["w"], "h": der["h"] * 0.10},
                    {"from": 0, "to": 119})
        bottom = plate("T_14", {"x": der["x"],
                                "y": der["y"] + der["h"] * 0.90,
                                "w": der["w"],
                                "h": der["h"] * 0.10},
                       {"from": 0, "to": 119})
        man = photo_manifest("T_14", 120, cam,
                             {"x": 0.5, "y": 0.5}, [top, bottom])
        fc = run_layer(shotlist("T_14", asset.name, 4.0), man,
                       self.assets)
        self.assertTrue(any(v["rule"] == "area"
                            for v in fc["violations"]),
                        "two 10% plates union to 20% >= 15%")
        man1 = photo_manifest("T_14", 120, cam,
                              {"x": 0.5, "y": 0.5}, [top])
        fc1 = run_layer(shotlist("T_14", asset.name, 4.0), man1,
                        self.assets)
        self.assertEqual(fc1["violations"], [],
                         "one 10% plate alone passes")

    # -- frame-cropped denominator ------------------------------
    @needs_pool
    def test_b15_frame_cropped_visible_denominator(self):
        from PIL import Image
        crop, cbox = face_crop(POOL / "nixon-address-close.jpg")
        # The face (300 px wide) sits WHOLE in a 2400x1080
        # backing (fully detectable); the cover/focal chain
        # derives it at x 1700..2000, so the FRAME crops it:
        # visible width 220 of the full derived 300.
        scale = 300.0 / cbox[2]
        big = crop.resize((int(crop.width * scale),
                           int(crop.height * scale)))
        backing = Image.new("RGB", (2400, 1080), (18, 16, 13))
        backing.paste(big, (int(1980 - cbox[0] * scale),
                            int(300 - cbox[1] * scale)))
        path = self.assets / "cropped-backing.jpg"
        backing.save(path, quality=92)
        fh = cbox[3] * scale
        fy = 300.0
        # cover scale = max(1920/2400, 1080/1080) = 1.0;
        # focal x = 280/480 = 0.5833 -> off_x = -280, so the
        # derived box is 1700..2000 (fixture arithmetic).
        # Plate 105x155 over the visible chin/jaw: 16275 px^2
        # = ~17% of the VISIBLE box (220 x fh) but ~13% of
        # the full box (300 x fh).
        occ = plate("T_15", {"x": 1700, "y": fy + fh - 155,
                             "w": 105, "h": 155},
                    {"from": 0, "to": 119})
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_15", 120, cam,
                             {"x": 0.5833, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_15", path.name, 4.0), man,
                       self.assets)
        self.assertTrue(any(v["rule"] == "area"
                            for v in fc["violations"]),
                        "coverage is measured on the VISIBLE "
                        "portion of a frame-cropped face")

    # -- transform-chain agreement (the pack, reproduced) -------
    @unittest.skipUnless(
        POOL_OK and E9_STILLS.is_dir(),
        "LOUD SKIP: runtime E9 stills absent")
    def test_b16_chain_agrees_with_pack_measurements(self):
        man = json.loads((STUDIO / "runtime" / "e9" / "frozen"
                          / "manifest.json").read_text())
        shot = next(s for s in man["shots"]
                    if s["shot_id"] == "E9_01")
        photo = next(e for e in shot["elements"]
                     if e["kind"] == "photo")
        asset = POOL / "nixon-address-whpo.jpg"
        f = native_face(asset)
        chain = fo.photo_chain(f["img_w"], f["img_h"],
                               photo.get("focal"), photo["camera"],
                               1920, 1080)
        frames_total = photo["frames"]["to"] + 1
        for frame, still in ((0, "start"), (133, "mid"),
                             (266, "final")):
            ax, ay, bx, by = chain.at(frame, frames_total,
                                      8.867, FPS)
            a = ax
            cx = ax * (f["x"] + f["w"] / 2) + bx
            cy = ay * (f["y"] + f["h"] / 2) + by
            dets = fo.detect_faces(
                str(E9_STILLS / f"E9_01__{still}.png"))
            self.assertTrue(dets)
            best = min(dets, key=lambda d:
                       (d["x"] + d["w"] / 2 - cx) ** 2
                       + (d["y"] + d["h"] / 2 - cy) ** 2)
            err = ((best["x"] + best["w"] / 2 - cx) ** 2
                   + (best["y"] + best["h"] / 2 - cy) ** 2) ** 0.5
            self.assertLessEqual(
                err, 30.0,
                f"frame {frame}: derived centre {err:.1f} px "
                f"from the measured one (pack: 3-24 px)")
            w_err = (best["w"] - a * f["w"]) / (a * f["w"])
            self.assertTrue(-0.05 <= w_err <= 0.15,
                            f"frame {frame}: width error "
                            f"{w_err:+.1%} (pack: +3...+12%)")

    # -- manual additions ---------------------------------------
    @needs_pool
    def test_b17_manual_face_addition(self):
        asset = self.copy_asset("white-house.jpg")
        import cv2
        img = cv2.imread(str(asset))
        ih, iw = img.shape[:2]
        # a face the detector cannot see (setup: NO_FACES
        # without the row, proven in B-13); add it by hand
        # over the asset's centre at raw scale
        box = [iw * 0.4, ih * 0.3, iw * 0.2, ih * 0.3]
        rows = [{"shot_id": "T_17", "kind": "manual_face",
                 "face": box, "by": "coordinator",
                 "note": "reviewer saw a face the detector "
                         "missed"}]
        # derived position (cover, static camera, centre focal)
        cs = max(1920 / iw, 1080 / ih)
        off = ((1920 - iw * cs) * 0.5, (1080 - ih * cs) * 0.5)
        der = {"x": box[0] * cs + off[0], "y": box[1] * cs + off[1],
               "w": box[2] * cs, "h": box[3] * cs}
        occ = plate("T_17", {"x": der["x"] - 10,
                             "y": der["y"] + der["h"] * 0.5,
                             "w": der["w"] + 20,
                             "h": der["h"] * 0.5},
                    {"from": 0, "to": 119})
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_17", 120, cam,
                             {"x": 0.5, "y": 0.5}, [occ])
        fc = run_layer(shotlist("T_17", asset.name, 4.0), man,
                       self.assets, rows=rows)
        faces = fc["shots"][0]["faces"]
        self.assertTrue(any(fc_["source"] == "manual"
                            for fc_ in faces),
                        "the manual addition must be recorded "
                        "as a face with source 'manual'")
        self.assertTrue(fc["violations"],
                        "a plate over a manually added face "
                        "must fail")

    # -- F-1b: cross-check false_face adjudications ------------
    # The F-1 corroboration fix left one residual (§8): a
    # persistent texture feature OF a registered backing
    # (E10_03's vault door) corroborates in every probe still,
    # so corroboration cannot clear it, yet raw enumeration
    # finds no face on the asset at any scale. The F-1b
    # adjudication extends the item-9 discipline to cross-
    # check events: a false_face row naming the shot + the
    # still-event box (frame space) stands only when the
    # event maps onto a registered carrier, gate-FIXED
    # re-detection over the event's raw preimage region on
    # that carrier finds no face, and the row carries the
    # viewed-crop receipt (a crop OF THE STILL at the event)
    # + the standing receipt fields.

    def _b19_plant(self, sid):
        """The E10_03 shape in miniature: a face visible only
        on the composited probe stills (pasted into two of
        them, so it corroborates), over a registered carrier
        whose raw asset is faceless (white-house). Returns
        (fc_without_rows, probes, manifest, shotlist); the
        caller reads the violation's event box from the
        first run and authors the row, as production would."""
        from PIL import Image
        asset = self.copy_asset("white-house.jpg")
        crop, _cbox = face_crop(POOL / "nixon-address-close.jpg")
        big = crop.resize((crop.width * 3, crop.height * 3))
        probes = []
        for name, frame, dx in (("mid", 60, 0),
                                ("final", 119, 8)):
            still = Image.new("RGB", (1920, 1080), (18, 16, 13))
            still.paste(big, (300 + dx, 200))
            p = self.tmp / f"{sid}__{name}.png"
            still.save(p)
            probes.append((p, frame))
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest(sid, 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        sl = shotlist(sid, asset.name, 4.0)
        fc = run_layer(sl, man, self.assets,
                       probe_stills={sid: probes})
        return fc, probes, man, sl

    def _cross_row(self, sid, violation, probes, **over):
        """Author a cross-check false_face row naming the
        violation's event box, with the gate-fixed
        re-detection proof and a viewed-crop receipt — the
        crop is cut from the probe still the event was
        reported on, at the event box, and hashed."""
        from PIL import Image
        face = violation["face"]
        still = next(p for p, f in probes
                     if f == violation["frame"])
        im = Image.open(still).convert("RGB")
        x0 = max(0, int(face["x"]))
        y0 = max(0, int(face["y"]))
        x1 = min(im.width, int(face["x"] + face["w"] + 0.5))
        y1 = min(im.height, int(face["y"] + face["h"] + 0.5))
        crop_path = self.tmp / f"{sid}__viewed-crop.png"
        im.crop((x0, y0, x1, y1)).save(crop_path)
        row = {"shot_id": sid, "kind": "false_face",
               "event": [face["x"], face["y"],
                         face["w"], face["h"]],
               "note": "a persistent texture feature of the "
                       "registered backing, not a person",
               "by": "coordinator", "expires": "2027-01-01",
               "redetection": {"params_id": "gate-fixed/1",
                               "outcome": "not_found"},
               "viewed_crop_sha256":
                   sha(crop_path.read_bytes())}
        row.update(over)
        return row

    @needs_pool
    def test_b19_cross_check_false_face_stands(self):
        """F-1b must-build (the E10_03 shape): a persistent
        corroborated still event on a registered carrier,
        faceless raw preimage, valid row -> the shot passes
        WITH the adjudicated entry recorded, never a silent
        drop."""
        fc, probes, man, sl = self._b19_plant("T_19")
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg,
                        "plant check: without a row the "
                        "corroborated unmatched event must "
                        "refuse (the F-1 behaviour)")
        row = self._cross_row("T_19", unreg[0], probes)
        fc2 = run_layer(sl, man, self.assets,
                        probe_stills={"T_19": probes},
                        rows=[row])
        self.assertEqual(fc2["violations"], [],
                         "a stood cross-check row converts "
                         "the violation — the shot must pass: "
                         + json.dumps(fc2["violations"])[:300])
        self.assertEqual(fc2["status"], "PASS")
        adj = [a for a in fc2["adjudicated"]
               if a.get("kind") == "false_face"
               and a.get("shape") == "cross_check"]
        self.assertEqual(len(adj), 1,
                         "the stood row must be recorded as "
                         "an adjudicated entry on the shot "
                         "record (visible forever)")
        self.assertEqual(adj[0]["redetection"],
                         {"params_id": "gate-fixed/1",
                          "outcome": "not_found"})
        self.assertAlmostEqual(adj[0]["event"]["x"],
                               row["event"][0], delta=0.01,
                               msg="the entry records the "
                                   "row's named event (the "
                                   "gate's 2-dp box rounding; "
                                   "the seal traces by IoU)")
        shot = fc2["shots"][0]
        self.assertTrue(any(
            a.get("shape") == "cross_check"
            for a in shot["adjudicated"]),
            "the adjudicated entry must ride on the shot "
            "record itself")

    @needs_pool
    def test_b19a_cross_row_without_proof_refused(self):
        """F-1b must-refuse A (gate side): the same event
        with a row carrying NO re-detection proof, or
        author-chosen parameters, never stands — the
        violation remains."""
        fc, probes, man, sl = self._b19_plant("T_19A")
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg, "plant check")
        row = self._cross_row("T_19A", unreg[0], probes)
        del row["redetection"]
        fc2 = run_layer(sl, man, self.assets,
                        probe_stills={"T_19A": probes},
                        rows=[row])
        self.assertTrue(any(
            v["rule"] == "unregistered-face"
            for v in fc2["violations"]),
            "a row without the gate-fixed re-detection "
            "proof must not stand")
        self.assertFalse(any(
            a.get("shape") == "cross_check"
            for a in fc2["adjudicated"]))
        row2 = self._cross_row(
            "T_19A", unreg[0], probes,
            redetection={"params_id": "author-chosen/1",
                         "outcome": "not_found"})
        fc3 = run_layer(sl, man, self.assets,
                        probe_stills={"T_19A": probes},
                        rows=[row2])
        self.assertTrue(any(
            v["rule"] == "unregistered-face"
            for v in fc3["violations"]),
            "author-chosen re-detection parameters must "
            "never stand")
        self.assertFalse(any(
            a.get("shape") == "cross_check"
            for a in fc3["adjudicated"]))

    @needs_pool
    def test_b19b_cross_row_without_carrier_refused(self):
        """F-1b must-refuse B: an event that maps onto NO
        registered carrier has no raw preimage, so its row
        can never stand — the violation remains. (The
        carrier element's recorded frame box covers only
        the frame's top-left; the event sits outside it.)"""
        from PIL import Image
        asset = self.copy_asset("white-house.jpg")
        crop, _cbox = face_crop(POOL / "nixon-address-close.jpg")
        big = crop.resize((crop.width * 2, crop.height * 2))
        probes = []
        for name, frame in (("mid", 60), ("final", 119)):
            still = Image.new("RGB", (1920, 1080), (18, 16, 13))
            still.paste(big, (1000, 150))
            p = self.tmp / f"T_19B__{name}.png"
            still.save(p)
            probes.append((p, frame))
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        els = [{"id": "T_19B:photo", "shot_id": "T_19B",
                "kind": "photo",
                "bbox": {"x": 0, "y": 0, "w": 400, "h": 300},
                "frames": {"from": 0, "to": 119},
                "plate": False, "camera": cam,
                "focal": {"x": 0.5, "y": 0.5}}]
        man = {"env": dict(ENV),
               "shots": [{"shot_id": "T_19B", "elements": els}]}
        sl = shotlist("T_19B", asset.name, 4.0)
        fc = run_layer(sl, man, self.assets,
                       probe_stills={"T_19B": probes})
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg,
                        "plant check: the event outside "
                        "every carrier must refuse without "
                        "a row")
        row = self._cross_row("T_19B", unreg[0], probes)
        fc2 = run_layer(sl, man, self.assets,
                        probe_stills={"T_19B": probes},
                        rows=[row])
        self.assertTrue(any(
            v["rule"] == "unregistered-face"
            for v in fc2["violations"]),
            "an event mapping onto no registered carrier "
            "has no preimage — its row can never stand")
        self.assertFalse(any(
            a.get("shape") == "cross_check"
            for a in fc2["adjudicated"]))

    @needs_pool
    def test_b19c_cross_row_preimage_face_refused(self):
        """F-1b must-refuse C: the event's raw preimage DOES
        contain a face — a real enumeration miss. Plant
        (probe-verified): face B pasted on the raw canvas,
        face A pasted OVER it; enumeration surfaces only A
        (B is its dedupe/NMS shadow), B's derived position
        matches nothing (centre distance and the truncation
        shape both fail against A's derived box), so B's
        still event is unmatched — but gate-fixed
        re-detection over B's preimage region finds B, so
        the row fails and the violation stands."""
        from PIL import Image
        f = native_face(POOL / "nixon-address-close.jpg")
        src = Image.open(
            POOL / "nixon-address-close.jpg").convert("RGB")
        face_im = src.crop((int(f["x"]), int(f["y"]),
                            int(f["x"] + f["w"]),
                            int(f["y"] + f["h"])))
        canvas = Image.open(
            POOL / "white-house.jpg").convert("RGB").resize(
                (1600, 1200))
        canvas.paste(face_im.resize((170, 196)), (710, 460))
        canvas.paste(face_im.resize((240, 276)), (600, 400))
        asset = self.assets / "shadow.jpg"
        canvas.save(asset, quality=92)
        probes = []
        for name, frame in (("mid", 60), ("final", 119)):
            still = Image.new("RGB", (1920, 1080), (18, 16, 13))
            # B's derived position: cover scale 1.2, centre
            # focal -> (710*1.2, 460*1.2 - 180), size x1.2
            still.paste(face_im.resize((204, 235)), (852, 372))
            p = self.tmp / f"T_19C__{name}.png"
            still.save(p)
            probes.append((p, frame))
        cam = {"scaleFrom": 1.0, "scaleTo": 1.0,
               "txFrom": 0.0, "txTo": 0.0}
        man = photo_manifest("T_19C", 120, cam,
                             {"x": 0.5, "y": 0.5}, [])
        sl = shotlist("T_19C", "shadow.jpg", 4.0)
        fc = run_layer(sl, man, self.assets,
                       probe_stills={"T_19C": probes})
        unreg = [v for v in fc["violations"]
                 if v["rule"] == "unregistered-face"]
        self.assertTrue(unreg,
                        "plant check: B's still event must "
                        "be unmatched and corroborated: "
                        + json.dumps(fc["violations"])[:300])
        row = self._cross_row("T_19C", unreg[0], probes)
        fc2 = run_layer(sl, man, self.assets,
                        probe_stills={"T_19C": probes},
                        rows=[row])
        self.assertTrue(any(
            v["rule"] == "unregistered-face"
            for v in fc2["violations"]),
            "a face in the event's raw preimage is a real "
            "enumeration miss — the row must fail and the "
            "violation stand")
        self.assertFalse(any(
            a.get("shape") == "cross_check"
            for a in fc2["adjudicated"]))


class SealFixtures(unittest.TestCase):
    """B-09 / B-17 seal side: item-9 adjudications stand only
    on gate-FIXED re-detection proof + a viewed-crop receipt,
    verified by the seal (episode_state), not attested."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="b6-seal-"))

    def tearDown(self):
        shutil.rmtree(self.dir, ignore_errors=True)

    def _record(self, entry, row, crop_bytes=b"crop-bytes"):
        rec = tm.build_current_record(self.dir)
        rec["layers"]["face_overlap"] = "PASS"
        if crop_bytes is not None:
            (self.dir / "crop.jpg").write_bytes(crop_bytes)
        rec["face_check"] = {
            "tool": "face_overlap/2.11", "violations": [],
            "adjudicated": [entry], "shots": []}
        rec["manifest_540p_sha256"] = "ab" * 32
        rec["receipt"]["tools"]["face_overlap.py"] = sha(
            (TOOLS / "face_overlap.py").read_bytes())
        if row is not None:
            raw = (json.dumps([row], indent=1) + "\n").encode()
            (self.dir / "face-adjudications.json").write_bytes(raw)
            rec["face_adjudications_sha256"] = sha(raw)
        else:
            rec["face_adjudications_sha256"] = None
        tm.seal(rec)
        entry_rec = tm.write_packet(self.dir, rec)
        return E._d6_machine_errors(entry_rec, self.dir)

    def _entry_row(self, **over):
        crop_sha = sha(b"crop-bytes")
        e = {"shot_id": "T_01", "kind": "false_face",
             "face": {"x": 100, "y": 100, "w": 50, "h": 50},
             "note": "poster on the wall, not a person",
             "by": "coordinator", "expires": "2027-01-01",
             "redetection": {"params_id": "gate-fixed/1",
                             "outcome": "not_found"},
             "viewed_crop_sha256": crop_sha}
        e.update(over)
        row = {"shot_id": "T_01", "kind": "false_face",
               "face": [100, 100, 50, 50],
               "note": e["note"], "by": "coordinator",
               "expires": "2027-01-01",
               "redetection": dict(e["redetection"]),
               "viewed_crop_sha256": crop_sha}
        if "redetection" in over:
            row["redetection"] = over["redetection"]
        if "viewed_crop_sha256" in over:
            row["viewed_crop_sha256"] = over["viewed_crop_sha256"]
        return e, row

    def test_b09_valid_item9_adjudication_accepted(self):
        if E is None:
            self.skipTest("episode_state harness unavailable")
        e, row = self._entry_row()
        errs = self._record(e, row)
        self.assertFalse(any("face" in x.lower() for x in errs),
                         "a valid item-9 adjudication (gate-"
                         "fixed proof + viewed crop) must stand: "
                         + str(errs)[:300])

    def test_b09_missing_redetection_refused(self):
        if E is None:
            self.skipTest("episode_state harness unavailable")
        e, row = self._entry_row()
        del e["redetection"]
        del row["redetection"]
        errs = self._record(e, row)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "no re-detection proof -> the phantom "
                        "adjudication must not stand")

    def test_b09_author_chosen_params_rejected(self):
        if E is None:
            self.skipTest("episode_state harness unavailable")
        bad = {"params_id": "author-chosen/1",
               "outcome": "not_found"}
        e, row = self._entry_row(redetection=bad)
        errs = self._record(e, row)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "author-chosen re-detection parameters "
                        "must be rejected")

    def test_b09_viewed_crop_missing_refused(self):
        if E is None:
            self.skipTest("episode_state harness unavailable")
        e, row = self._entry_row(
            viewed_crop_sha256=sha(b"never-written"))
        errs = self._record(e, row, crop_bytes=None)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "a viewed-crop receipt naming no packet "
                        "file must not stand")

    def _cross_entry_row(self, **over):
        crop_sha = sha(b"crop-bytes")
        e = {"shot_id": "T_01", "kind": "false_face",
             "shape": "cross_check",
             "rule": "unregistered-face",
             "event": {"x": 300, "y": 200, "w": 150, "h": 170},
             "face": {"x": 300, "y": 200, "w": 150, "h": 170,
                      "score": 0.7},
             "note": "vault-door texture, not a person",
             "by": "coordinator", "expires": "2027-01-01",
             "redetection": {"params_id": "gate-fixed/1",
                             "outcome": "not_found"},
             "viewed_crop_sha256": crop_sha}
        e.update(over)
        row = {"shot_id": "T_01", "kind": "false_face",
               "event": [300, 200, 150, 170],
               "note": e["note"], "by": "coordinator",
               "expires": "2027-01-01",
               "redetection": dict(e["redetection"]),
               "viewed_crop_sha256": crop_sha}
        if "redetection" in over:
            row["redetection"] = over["redetection"]
        if "viewed_crop_sha256" in over:
            row["viewed_crop_sha256"] = \
                over["viewed_crop_sha256"]
        return e, row

    def test_b19s_cross_check_adjudication_accepted(self):
        """F-1b seal side, must-build: a cross-check
        false_face entry tracing to a bound row carrying
        the gate-fixed re-detection proof + a viewed-crop
        receipt (of the still, in the packet by hash) +
        standing receipt fields STANDS at seal, with the
        same rigour as an item-9 row."""
        if E is None:
            self.skipTest("episode_state harness unavailable")
        e, row = self._cross_entry_row()
        errs = self._record(e, row)
        self.assertFalse(any("face" in x.lower() for x in errs),
                         "a valid cross-check adjudication "
                         "must stand at seal: "
                         + str(errs)[:300])

    def test_b19s_cross_check_missing_proof_refused(self):
        """F-1b seal side, must-refuse A: the bound row
        carries no re-detection proof — the seal refuses
        it."""
        if E is None:
            self.skipTest("episode_state harness unavailable")
        e, row = self._cross_entry_row()
        del e["redetection"]
        del row["redetection"]
        errs = self._record(e, row)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "no re-detection proof -> the "
                        "cross-check adjudication must not "
                        "stand at seal")

    def test_b19s_cross_check_author_params_refused(self):
        """F-1b seal side: author-chosen re-detection
        parameters are rejected, exactly as for item-9
        rows."""
        if E is None:
            self.skipTest("episode_state harness unavailable")
        bad = {"params_id": "author-chosen/1",
               "outcome": "not_found"}
        e, row = self._cross_entry_row(redetection=bad)
        errs = self._record(e, row)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "author-chosen re-detection "
                        "parameters must be rejected at seal")

    def test_b17b_manual_entry_without_bound_row_refused(self):
        if E is None:
            self.skipTest("episode_state harness unavailable")
        rec = tm.build_current_record(self.dir)
        rec["layers"]["face_overlap"] = "PASS"
        rec["face_check"] = {
            "tool": "face_overlap/2.11", "violations": [],
            "adjudicated": [],
            "shots": [{"shot_id": "T_01", "state": "PASS",
                       "faces": [{"source": "manual",
                                  "raw": {"x": 1, "y": 2,
                                          "w": 30, "h": 40}}]}]}
        rec["manifest_540p_sha256"] = "ab" * 32
        rec["receipt"]["tools"]["face_overlap.py"] = sha(
            (TOOLS / "face_overlap.py").read_bytes())
        rec["face_adjudications_sha256"] = None
        tm.seal(rec)
        entry_rec = tm.write_packet(self.dir, rec)
        errs = E._d6_machine_errors(entry_rec, self.dir)
        self.assertTrue(any("face" in x.lower() for x in errs),
                        "a manual face in the record tracing "
                        "to no bound row must refuse the seal")


if __name__ == "__main__":
    unittest.main(verbosity=2)
