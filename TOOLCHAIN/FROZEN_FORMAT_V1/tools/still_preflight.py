#!/usr/bin/env python3
"""FROZEN FORMAT — still-preflight BEFORE the full render
(stability build, 2026-11-24; shora #4 item 3).

The episode still-preflight: every data layer and the stills
pack run BEFORE any full render is packaged or started, and
the run is bound into a preflight record the render entry
points demand:

    validate_shotlist.py        (contracts + limits + audits)
    build_manifest.mjs          (the layout record)
    tools/geometry_check.mjs    (resolved boxes, no pixels)
    word_sync_audit.py          (word reveals vs ASR onsets;
                                 R7-F3, post-E8 fix build — a
                                 FAIL here fails the preflight,
                                 no bypass flag)
    window_gates.py             (the limits.json window gates
                                 from shotlist + manifest data:
                                 plate lead per element, text
                                 hold, band draw, count window,
                                 first reveal; R5-#15/#16 with the
                                 addendum's corrected plate logic)
    asset_mix.py                (the episode's asset mix from
                                 shotlist + pool data: text-page
                                 subject vs flat backing, people,
                                 maps, objects/places, graphics-
                                 only; W2, post-E8 fix build — a
                                 measurement embedded in the
                                 record, gated by episode_state
                                 D15, never by this tool)
    build_stills_pack.py        (the cold-review pack)

Layer order rationale: both new layers are pure-data checks on
inputs that already exist at that point (word-sync needs only
the shotlist + the ASR word timings; the window gates need the
shotlist + the manifest the layout layer just built), so they
run after geometry and before the host-render/pack steps —
a desynced or window-violating episode fails before any still
is rendered or packed, not after.

The stills themselves are rendered by the host project between
the geometry check and the pack (the library has no renderer);
this tool takes --stills-dir as an input and binds the key
still of every shot into the record:

    preflight-record.json {
      shotlist_sha256, pool_sha256, cues_sha256,
      manifest_sha256, pack_sha256,
      probes: [{shot_id, key_still, key_still_sha256,
                frame_in_shot}]   <- the shot's LAST frame:
                the held end state the key still shows, and
                the frame tools/determinism_check.py compares
                against the joined render
      window_gates: {...}   <- window_gates.compute output,
                               verbatim (the shared contract;
                               tools/window_gates.py)
      asset_mix: {...}      <- asset_mix.compute_mix output's
                               mix section, verbatim (the shared
                               contract; tools/asset_mix.py) —
                               the D15 gate reads text_flat_pct
                               from here
      asr_words_sha256      <- the ASR word timings the
                               word-sync layer audited against
      stills: {dir, count, fingerprint, files: [{name,
                sha256}]}   <- provenance (R5-#15 half): the
                fingerprint is a hash over the sorted
                (name, sha256) pairs of ALL stills in the
                host-rendered stills dir, not only the key
                stills bound in probes — a still in the pack
                can be tied to the render step that produced
                this dir
      record_sha256         <- self-hash (R6-F12): SHA-256
                               over the canonical record JSON
                               minus this field (the
                               episode_state _seal pattern);
                               verify with --verify-record
    }

package_render_inputs.py and render_chunks.py (full mode)
refuse a shotlist whose hash no record matches: a full render
can no longer start from data no preflight ever saw.

Usage:
  python3 tools/still_preflight.py --shotlist S --pool P \
      --cues C --assets-dir A --stills-dir D --asr-words W \
      --out preflight-record.json [--work-dir W] [--fps 30]
  python3 tools/still_preflight.py --verify-record R
Exit 0 and the record written when every layer passes;
exit 1 (and NO record) on the first failing layer.
--asr-words is required: without ASR word timings the
word-sync layer cannot run, and the preflight fails closed.
--verify-record recomputes the record's self-hash
(record_sha256) and exits 0 only when it matches.
"""
import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import asset_mix  # noqa: E402  (the asset-mix contract)
import build_stills_pack as bsp  # noqa: E402  (key-still rules)
import window_gates  # noqa: E402  (the window-gates contract)
import word_sync_audit as wsa  # noqa: E402  (R7-F3 layer logic)

VALIDATOR = HERE / "validate_shotlist.py"
MANIFEST = HERE / "build_manifest.mjs"
GEOMETRY = HERE / "geometry_check.mjs"
PACKER = HERE / "build_stills_pack.py"
DEFAULT_LIMITS = HERE.parent / "src" / "limits.json"


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def _canonical(record) -> bytes:
    """The episode_state _seal encoding: canonical JSON over
    the record minus its digest field."""
    return (json.dumps({k: v for k, v in record.items()
                        if k != "record_sha256"},
                       sort_keys=True, ensure_ascii=False, indent=2,
                       allow_nan=False) + "\n").encode()


def seal_record(record) -> dict:
    record["record_sha256"] = sha256_bytes(_canonical(record))
    return record


def verify_record(record) -> bool:
    """Recompute the record's self-hash and compare."""
    stored = record.get("record_sha256")
    if not stored:
        return False
    return sha256_bytes(_canonical(record)) == stored


def stills_provenance(stills_dir: Path) -> dict:
    """Provenance for the host-render step (R5-#15 half): every
    still in the dir, bound by hash, plus a dir fingerprint =
    SHA-256 over the sorted (name, sha256) pairs."""
    files = []
    for p in sorted((p for p in stills_dir.iterdir() if p.is_file()),
                    key=lambda p: p.name):
        files.append({"name": p.name,
                      "sha256": sha256_bytes(p.read_bytes())})
    fp = hashlib.sha256()
    for f in files:
        fp.update(f["name"].encode())
        fp.update(b"\0")
        fp.update(f["sha256"].encode())
        fp.update(b"\n")
    return {
        "dir": str(stills_dir.resolve()),
        "render_step": "host-render: stills rendered by the host "
                       "project between the geometry and pack "
                       "layers, from the manifest this record "
                       "binds (manifest_sha256)",
        "count": len(files),
        "fingerprint": fp.hexdigest(),
        "files": files,
    }


def run(cmd):
    return subprocess.run([str(c) for c in cmd],
                          capture_output=True, text=True)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shotlist")
    ap.add_argument("--pool")
    ap.add_argument("--cues")
    ap.add_argument("--assets-dir")
    ap.add_argument("--stills-dir")
    ap.add_argument("--asr-words", default=None)
    ap.add_argument("--adjudications", default=None,
                    help="voice-stage adjudication record (JSON) for "
                         "the word-sync layer's spelling variants; "
                         "its SHA-256 is bound into the record")
    ap.add_argument("--limits", default=str(DEFAULT_LIMITS))
    ap.add_argument("--out")
    ap.add_argument("--work-dir", default=None)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--verify-record", default=None)
    a = ap.parse_args()

    if a.verify_record:
        record = json.loads(Path(a.verify_record).read_text())
        if verify_record(record):
            print(f"record self-hash OK: {a.verify_record} "
                  f"({record['record_sha256'][:12]}…)")
            return 0
        print(f"PREFLIGHT RECORD FAIL: {a.verify_record} carries "
              f"no valid record_sha256 self-hash — the record's "
              f"contents do not match its seal")
        return 1

    missing = [n for n in ("shotlist", "pool", "cues", "assets_dir",
                           "stills_dir", "out")
               if getattr(a, n) is None]
    if missing:
        ap.error("missing required arguments: "
                 + ", ".join("--" + m.replace("_", "-")
                             for m in missing))

    shotlist_p = Path(a.shotlist)
    out_p = Path(a.out)
    work = Path(a.work_dir) if a.work_dir else out_p.parent / "preflight-work"
    work.mkdir(parents=True, exist_ok=True)

    def fail(layer, r):
        print(f"PREFLIGHT FAIL at {layer}:")
        print((r.stdout + r.stderr)[-2000:])
        print("no preflight record written — the full render "
              "must not start")
        return 1

    r = run([sys.executable, VALIDATOR, "--shotlist", shotlist_p,
             "--pool", a.pool, "--cues", a.cues,
             "--assets-dir", a.assets_dir])
    if r.returncode != 0:
        return fail("validator", r)
    print("preflight: validator PASS")

    manifest_p = work / "manifest.json"
    r = run(["node", MANIFEST, shotlist_p, manifest_p])
    if r.returncode != 0:
        return fail("layout/manifest", r)
    print("preflight: layout PASS")

    r = run(["node", GEOMETRY, shotlist_p,
             "--assets-dir", a.assets_dir])
    if r.returncode != 0:
        return fail("geometry", r)
    print("preflight: geometry PASS")

    # --- word-sync layer (R7-F3): word reveals vs the ASR
    # spoken onsets, word_sync_audit.py's own logic and its
    # limits.json tolerances. A FAIL fails the preflight;
    # there is no bypass flag, and a missing --asr-words
    # fails closed — the layer cannot be skipped.
    if not a.asr_words:
        print("PREFLIGHT FAIL at word-sync: --asr-words is "
              "required (the episode's ASR word timings); the "
              "word-sync layer cannot be skipped")
        print("no preflight record written — the full render "
              "must not start")
        return 1
    limits = json.loads(Path(a.limits).read_text())
    gates_l = limits.get("gates") or {}
    asr_raw = Path(a.asr_words).read_bytes()
    asr_doc = json.loads(asr_raw)
    asr_words = asr_doc["words"] if isinstance(asr_doc, dict) \
        else asr_doc
    # Voice-stage adjudication record (v2.5): spelling variants pair
    # in the word-sync layer ONLY when this record names them; its
    # hash is bound into the preflight record below, next to the ASR
    # hash, so the record that was consumed cannot be swapped later.
    variants = frozenset()
    adjudications_sha = None
    if a.adjudications:
        try:
            variants, adjudications_sha = wsa.load_adjudications(
                a.adjudications)
        except (ValueError, KeyError, TypeError,
                json.JSONDecodeError) as e:
            print(f"PREFLIGHT FAIL at word-sync: adjudication record "
                  f"unusable: {e}")
            print("no preflight record written — the full render "
                  "must not start")
            return 1
        print(f"preflight: word-sync adjudications bound "
              f"({len(variants)} variant pair(s), sha256 "
              f"{adjudications_sha[:12]}…)")
    shotlist_doc = json.loads(shotlist_p.read_bytes())
    violations, stats = wsa.audit(
        shotlist_doc, asr_words,
        gates_l.get("word_sync_early_tolerance_s", 0.05),
        gates_l.get("word_sync_late_tolerance_s", 0.20), variants)
    if violations:
        print(f"PREFLIGHT FAIL at word-sync: {len(violations)} "
              f"violation(s) ({stats['words_mode_shots']} "
              f"words-mode shots, {stats['words_checked']} words "
              f"checked):")
        for v in violations[:20]:
            print(f"  - {v}")
        print("no preflight record written — the full render "
              "must not start")
        return 1
    print(f"preflight: word-sync PASS ({stats['words_checked']} "
          f"words in {stats['words_mode_shots']} words-mode shots)")

    # --- window-gates layer (R5-#15/#16, corrected plate
    # logic): the limits.json window gates over the manifest
    # the layout layer just built. Any failing gate fails
    # the preflight; the full section lands in the record.
    manifest_doc = json.loads(manifest_p.read_bytes())
    wg = window_gates.compute(shotlist_doc, manifest_doc, limits)
    wg_fails = [n for n, g in wg["window_gates"].items()
                if g["status"] != "pass"]
    if wg_fails:
        print(f"PREFLIGHT FAIL at window-gates: "
              f"{', '.join(wg_fails)}:")
        for n in wg_fails:
            for v in wg["window_gates"][n]["violations"]:
                print(f"  - {v.get('shot_id')}: {v.get('detail')}")
        print("no preflight record written — the full render "
              "must not start")
        return 1
    print("preflight: window-gates PASS ("
          + ", ".join(f"{n}={g['status']}"
                      for n, g in wg["window_gates"].items()) + ")")

    # --- asset-mix measurement (W2): the shotlist + pool mix,
    # embedded in the record as a sibling section. A pure
    # measurement — this tool never fails on it; the 40%
    # flat-backing cap is the episode-state gate's (D15).
    pool_doc = json.loads(Path(a.pool).read_bytes())
    mix = asset_mix.compute_mix(shotlist_doc, pool_doc)["asset_mix"]
    print(f"preflight: asset-mix measured (text-page flat "
          f"backing {mix['text_flat_pct']:.1f}% of runtime, "
          f"subject {mix['text_subject_pct']:.1f}%)")

    pack_dir = work / "stills-pack"
    r = run([sys.executable, PACKER, "--manifest", manifest_p,
             "--shotlist", shotlist_p, "--cues", a.cues,
             "--stills-dir", a.stills_dir, "--out", pack_dir])
    if r.returncode != 0:
        return fail("stills pack", r)
    print("preflight: stills pack PASS")

    shotlist_raw = shotlist_p.read_bytes()
    manifest_raw = manifest_p.read_bytes()
    pack_raw = (pack_dir / "pack.json").read_bytes()
    pack = json.loads(pack_raw)
    # Chain integrity: the pack must describe THESE inputs.
    if pack["inputs"]["shotlist_sha256"] != sha256_bytes(shotlist_raw) \
            or pack["inputs"]["manifest_sha256"] != sha256_bytes(manifest_raw):
        print("PREFLIGHT FAIL: the pack's input hashes do not "
              "match the shotlist/manifest this run produced")
        return 1

    shotlist = json.loads(shotlist_raw)
    ids = [s["shot_id"] for s in shotlist["shots"]]
    by_shot = bsp.shot_stills(Path(a.stills_dir), ids)
    probes = []
    for shot in shotlist["shots"]:
        sid = shot["shot_id"]
        key = bsp.key_still(by_shot[sid])
        dur = shot.get("duration_s")
        if dur is None:
            dur = float(shot["end"]) - float(shot["start"])
        frames = int(round(dur * a.fps))
        probes.append({
            "shot_id": sid,
            "key_still": key.name,
            "key_still_sha256": sha256_bytes(key.read_bytes()),
            "frame_in_shot": frames - 1,
            "fps": a.fps,
        })

    record = {
        "tool": "still_preflight.py",
        "version": "2.2",
        "created": datetime.now(timezone.utc).isoformat(),
        "shotlist_sha256": sha256_bytes(shotlist_raw),
        "pool_sha256": sha256_bytes(Path(a.pool).read_bytes()),
        "cues_sha256": sha256_bytes(Path(a.cues).read_bytes()),
        "manifest_sha256": sha256_bytes(manifest_raw),
        "pack_sha256": sha256_bytes(pack_raw),
        "pack_dir": str(pack_dir.resolve()),
        "stills_dir": str(Path(a.stills_dir).resolve()),
        "fps": a.fps,
        "layers": {"validator": "PASS", "layout": "PASS",
                   "geometry": "PASS", "word_sync": "PASS",
                   "window_gates": "PASS", "stills_pack": "PASS"},
        "probes": probes,
        "window_gates": wg["window_gates"],
        "asset_mix": mix,
        "asr_words_sha256": sha256_bytes(asr_raw),
        "adjudications_sha256": adjudications_sha,
        "stills": stills_provenance(Path(a.stills_dir)),
    }
    seal_record(record)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(record, indent=1) + "\n")
    print(f"preflight record -> {out_p} "
          f"({len(probes)} probes bound; shotlist "
          f"{record['shotlist_sha256'][:12]}…)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
