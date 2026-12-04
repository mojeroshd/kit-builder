#!/usr/bin/env python3
"""FROZEN FORMAT — regression tests for the post-E8 fix build's
asset-mix measurement (workstream W2; the D15 gate's data):

  GOOD E8's sealed shotlist+pool through tools/asset_mix.py ->
       exit 0 (the CLI reflects computation only) and the mix
       reproduces the owner's 2026-11-24 measurement: text-page
       flat backing 64.7% of runtime (±3pt), total text pages
       66.5% (±3pt), graphics-only 9.3% (±3pt), exactly ONE
       DocPage subject shot, 44 flat shots, 7 people,
       6 objects/places, 2 maps, 66 shots / 616.77 s in total
  GOOD a synthetic BALANCED shotlist (one DocPage subject, one
       portrait, one map, one place photo, one statement over a
       document) computes flat backing under the 40% cap
  BAD  a synthetic WALLPAPER shotlist (every statement over a
       newspaper page) computes flat backing over 90%
  GOOD a shot with no asset_id still classifies through its
       recorded asset.file matched against the pool files
  GOOD the still_preflight record (when the E8 runtime packet
       is present) embeds the asset_mix section next to
       window_gates, covered by the record's self-hash

E8 data: the kit packet copies in
docs/ledger/task/e8-panic-1792/ (shotlist + pool); the
preflight check additionally needs the runtime packet at
~/workspace/studio-work/runtime/e8/frozen/ and is skipped
with a note when it is absent.

Usage: python3 tools/asset_mix_negative_tests.py
Exit 0 when every expectation holds.
"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import asset_mix  # noqa: E402

CLI = HERE / "asset_mix.py"
PREFLIGHT = HERE / "still_preflight.py"
PACKET_E8 = HERE.parents[2] / "docs/ledger/task/e8-panic-1792"
RUNTIME_E8 = Path.home() / "workspace/studio-work/runtime/e8/frozen"


def run(cmd):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True)


def shot(sid, template, seconds, asset_id=None, file=None):
    s = {"shot_id": sid, "template": template,
         "start": 0.0, "end": float(seconds),
         "duration_s": float(seconds)}
    if asset_id:
        s["asset_id"] = asset_id
    if file:
        s["asset"] = {"file": file}
    return s


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---- E8's sealed data through the CLI ----------------
        out = td / "e8-mix.json"
        r = run([sys.executable, CLI,
                 "--shotlist", PACKET_E8 / "shotlist.json",
                 "--pool", PACKET_E8 / "pool.json",
                 "--out", out])
        mix = json.loads(out.read_text())["asset_mix"] \
            if out.exists() else {}
        expect("GOOD E8 asset-mix CLI exits 0 on the sealed "
               "data (exit code reflects computation only)",
               r.returncode == 0 and bool(mix),
               f"rc={r.returncode} stderr={r.stderr[-300:]}")
        expect("E8 text-page FLAT backing lands at the owner's "
               "measured 64.7% of runtime (±3pt)",
               abs(mix.get("text_flat_pct", -1) - 64.7) <= 3.0,
               f"flat={mix.get('text_flat_pct')}")
        total_text = mix.get("text_flat_pct", 0) \
            + mix.get("text_subject_pct", 0)
        expect("E8 total text pages land at the owner's "
               "measured 66.5% of runtime (±3pt)",
               abs(total_text - 66.5) <= 3.0, f"text={total_text}")
        expect("E8 graphics-only lands at the owner's measured "
               "9.3% of runtime (±3pt)",
               abs((mix.get("GRAPHICS_ONLY") or {}).get("pct", -1)
                   - 9.3) <= 3.0,
               json.dumps(mix.get("GRAPHICS_ONLY")))
        expect("E8 bucket table is sane: subject = 1 shot, "
               "flat = 44, people = 7, objects/places = 6, "
               "maps = 2, graphics = 6; 66 shots / 616.77 s",
               (mix.get("TEXT_PAGES_SUBJECT") or {}).get("shots") == 1
               and (mix.get("TEXT_PAGES_FLAT") or {}).get("shots") == 44
               and (mix.get("PEOPLE") or {}).get("shots") == 7
               and (mix.get("OBJECTS_PLACES") or {}).get("shots") == 6
               and (mix.get("MAPS") or {}).get("shots") == 2
               and (mix.get("GRAPHICS_ONLY") or {}).get("shots") == 6
               and sum((mix.get(b) or {}).get("shots", 0)
                       for b in asset_mix.BUCKETS) == 66
               and abs(mix.get("total_seconds", 0) - 616.77) < 0.01,
               json.dumps(mix)[:400])

        # ---- synthetic balanced mix --------------------------
        pool = {"assets": {
            "doc-a": {"file": "doc-a.jpg",
                      "content_class": "document",
                      "identity_as_read": "Printed newspaper page."},
            "face-a": {"file": "face-a.jpg",
                       "content_class": "photograph",
                       "identity_as_read": "Portrait of the banker, "
                                           "head and shoulders."},
            "map-a": {"file": "map-a.jpg",
                      "content_class": "map",
                      "identity_as_read": "Engraved plan of the city."},
            "place-a": {"file": "place-a.jpg",
                        "content_class": "photograph",
                        "identity_as_read": "Engraving of the bank "
                                            "building on Third Street."},
        }}
        balanced = {"shots": [
            shot("S1", "DocPage", 10, "doc-a", "doc-a.jpg"),
            shot("S2", "PhotoCard", 10, "face-a", "face-a.jpg"),
            shot("S3", "MapShot", 10, "map-a", "map-a.jpg"),
            shot("S4", "PhotoCard", 10, "place-a", "place-a.jpg"),
            shot("S5", "KineticStatement", 10, "doc-a", "doc-a.jpg"),
            shot("S6", "EndCard", 10),
        ]}
        bm = asset_mix.compute_mix(balanced, pool)["asset_mix"]
        expect("GOOD a balanced synthetic mix computes flat "
               "backing under the 40% cap (10 s of 60 s = 16.7%), "
               "with one shot in each other bucket",
               bm["text_flat_pct"] < 40.0
               and abs(bm["text_flat_pct"] - 16.667) < 0.01
               and bm["TEXT_PAGES_SUBJECT"]["shots"] == 1
               and bm["PEOPLE"]["shots"] == 1
               and bm["MAPS"]["shots"] == 1
               and bm["OBJECTS_PLACES"]["shots"] == 1
               and bm["GRAPHICS_ONLY"]["shots"] == 1,
               json.dumps(bm)[:300])

        # ---- synthetic wallpaper mix -------------------------
        wallpaper = {"shots": [
            shot(f"W{i}", "KineticStatement", 10, "doc-a",
                 "doc-a.jpg") for i in range(10)]
            + [shot("W-end", "EndCard", 1)]}
        wm = asset_mix.compute_mix(wallpaper, pool)["asset_mix"]
        expect("BAD a wallpaper synthetic mix (all statements "
               "over a text page) computes flat backing over 90%",
               wm["text_flat_pct"] > 90.0,
               f"flat={wm['text_flat_pct']}")

        # ---- F2 (v2.6): asset_id must not override the file --
        # The red team's fixture: a text-page file under a
        # NumberCard. Control (asset_id = the doc entry): flat
        # backing 50%. Bypass (asset_id = a PHOTO entry, same
        # shot file): before v2.6 this classified OBJECTS_PLACES
        # and text_flat_pct fell to 0.0 — D15 defeated by
        # relabelling. Now it is a hard data failure.
        f2_shots = {"shots": [
            shot(f"D{i}", "NumberCard", 10, "doc-a", "doc-a.jpg")
            for i in range(5)]
            + [shot(f"G{i}", "EndCard", 10) for i in range(5)]}
        cm = asset_mix.compute_mix(f2_shots, pool)["asset_mix"]
        expect("F2 control: doc file + doc asset_id computes "
               "text_flat_pct 50.0",
               cm["text_flat_pct"] == 50.0, json.dumps(cm)[:200])
        bypass = {"shots": [
            shot(f"D{i}", "NumberCard", 10, "place-a", "doc-a.jpg")
            for i in range(5)]
            + [shot(f"G{i}", "EndCard", 10) for i in range(5)]}
        err = None
        try:
            asset_mix.compute_mix(bypass, pool)
        except ValueError as exc:
            err = str(exc)
        expect("F2 bypass: doc file wearing a photo's asset_id "
               "is a hard failure naming the shot, never a "
               "silent OBJECTS_PLACES reclassification",
               err is not None and "D0" in err
               and "place-a" in err and "doc-a.jpg" in err,
               f"err={err}")
        (td / "f2-shotlist.json").write_text(json.dumps(bypass))
        (td / "f2-pool.json").write_text(json.dumps(pool))
        r = run([sys.executable, CLI,
                 "--shotlist", td / "f2-shotlist.json",
                 "--pool", td / "f2-pool.json"])
        expect("F2 bypass: the CLI exits 1 with the mismatch "
               "on stderr",
               r.returncode == 1 and "asset identity mismatch"
               in r.stderr,
               f"rc={r.returncode} stderr={r.stderr[-200:]}")

        # ---- asset.file fallback ------------------------------
        by_file = {"shots": [
            shot("F1", "KineticStatement", 10, file="doc-a.jpg")]}
        fm = asset_mix.compute_mix(by_file, pool)["asset_mix"]
        expect("GOOD a shot with no asset_id classifies through "
               "its asset.file matched against the pool files",
               fm["TEXT_PAGES_FLAT"]["shots"] == 1
               and fm["text_flat_pct"] == 100.0,
               json.dumps(fm)[:200])

        # ---- the preflight record embeds the mix -------------
        if not (RUNTIME_E8 / "pool.json").exists():
            print("SKIP: E8 runtime packet absent — the "
                  "preflight-embedding check is not run")
        else:
            shotlist = json.loads(
                (RUNTIME_E8 / "shotlist.json").read_text())
            shot55 = next(s for s in shotlist["shots"]
                          if s["shot_id"] == "E8_55")
            words = shot55["props"]["statement"]["words"]
            asr = [{"word": w["text"],
                    "start": shot55["start"] + w["at"],
                    "end": shot55["start"] + w["at"] + 0.2}
                   for w in words]
            cues = json.loads((RUNTIME_E8 / "cues.json").read_text())
            key = "spans" if "spans" in cues else "sentences"
            sub = {key: [c for c in cues[key]
                         if c["id"] == shot55["narration"]["cue_id"]]}
            (td / "cues55.json").write_text(json.dumps(sub))
            (td / "asr55.json").write_text(json.dumps({"words": asr}))
            # v2.12 item 9: the fixture's sealed alignment
            # binds this stream (master mode).
            (td / "narration-alignment.json").write_text(
                json.dumps(
                    {"schema": "narration-alignment.fixture",
                     "asr_sha256": hashlib.sha256(
                         (td / "asr55.json").read_bytes()
                     ).hexdigest()}))
            (td / "sl55.json").write_text(json.dumps({"shots": [shot55]}))
            stills = td / "stills55"
            stills.mkdir()
            for f in (RUNTIME_E8 / "stills").glob("E8_55*"):
                shutil.copy(f, stills / f.name)
            # Gate repair Z3 (2026-12-04): E8_55's backing
            # is a text page — under the repaired zoom
            # layer, detector silence on an in-scope
            # carrier is INCOMPLETE unless a no_face
            # adjudication attests the absence.
            face_adj55 = td / "face-adjudications55.json"
            face_adj55.write_text(json.dumps(
                [{"shot_id": "E8_55", "kind": "no_face",
                  "basis": "the E8_55 backing is a text "
                           "page; no face is present"}]))
            rec_p = td / "record55.json"
            r = run([sys.executable, PREFLIGHT,
                     "--shotlist", td / "sl55.json",
                     "--pool", RUNTIME_E8 / "pool.json",
                     "--cues", td / "cues55.json",
                     "--assets-dir", RUNTIME_E8 / "pool-src-files",
                     "--stills-dir", stills,
                     "--asr-words", td / "asr55.json",
                     "--face-adjudications", face_adj55,
                     "--alignment", td / "narration-alignment.json",
                     # v2.11 (CE-4, F-39): the sealed E8
                     # narration from the repo packet — no
                     # record is written without it.
                     "--narration", PACKET_E8 / "narration.md",
                     "--out", rec_p])
            record = json.loads(rec_p.read_text()) \
                if rec_p.exists() else {}
            pm = record.get("asset_mix") or {}
            expect("GOOD still_preflight embeds the asset_mix "
                   "section in the record (E8_55 is a statement "
                   "over a text page: flat = 100% of its runtime)",
                   r.returncode == 0
                   and pm.get("text_flat_pct") == 100.0
                   and pm.get("TEXT_PAGES_FLAT", {}).get("shots") == 1,
                   r.stdout[-300:] + r.stderr[-300:])
            r = run([sys.executable, PREFLIGHT,
                     "--verify-record", rec_p])
            expect("GOOD the record's self-hash still verifies "
                   "with the asset_mix section inside it",
                   r.returncode == 0 and "self-hash OK" in r.stdout,
                   r.stdout + r.stderr)

    print()
    if fails:
        print(f"ASSET-MIX NEGATIVE TESTS: FAIL ({len(fails)})")
        for f in fails:
            print(" -", f)
        return 1
    print("ASSET-MIX NEGATIVE TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
