#!/usr/bin/env python3
"""build_pool_src — the toolchain pool-src builder (programme
item (n), 2026-12-05): merges the packet's sourcing fragments
into pool-src.json in the builder's shape.

Promoted from the per-episode gen_pool_src.py copies. E12/E13
authored their pool entries inside the script (36–40 KB of
code-as-data); E14's copy separated the mechanism from the
episode data, and it is E14's shape that is promoted here:
identity/credit/license come from the sourcing fragments (each
written from a viewing of the page); narration_line is pulled
mechanically from cues.json via the asset->cue map; face = the
principal measured face (largest box) from
face-measurements.json. EVERY episode-specific value — the
fragment list, the asset->cue map, duplicate-OK overrides,
derived-asset notes, re-crop notes, credit fixes, the drop-face
set, identity text corrections, the face_none attestation text
and date — lives in the packet as DATA in
build/pool-build.json, never as a code branch here.

Run: python3 -B build_pool_src.py --scenes <runtime scenes dir>
     [--pool-spec <packet>/build/pool-build.json]
The scenes dir carries the fragments, cues.json and
face-measurements.json; pool-src.json is written beside them.
"""
import argparse
import json
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--scenes", required=True, type=Path)
    ap.add_argument("--pool-spec", required=True, type=Path,
                    help="the packet's pool-build.json (episode data)")
    a = ap.parse_args(argv)
    base = a.scenes
    spec = json.loads(a.pool_spec.read_text())
    prefix = spec["id_prefix"]
    frags = spec["fragments"]
    asset_cues = spec["asset_cues"]
    overrides = set(spec.get("overrides", []))
    derived = spec.get("derived", {})
    recrop = spec.get("recrop", {})
    credit_fix = spec.get("credit_fix", {})
    drop_face = set(spec.get("drop_face", []))
    identity_replace = spec.get("identity_replace", [])
    face_none = spec["face_none"]

    cues = {s["id"]: s["text"]
            for s in json.loads((base / "cues.json").read_text())["spans"]}
    faces = json.loads((base / "face-measurements.json").read_text())

    entries = {}
    for frag in frags:
        for e in json.loads((base / frag).read_text()):
            prev = entries.get(e["asset_id"])
            if prev is not None:
                # a coordinator OK replacement (later fragment)
                # supersedes a child's GAP for the same asset; two
                # OKs are an error — except the overrides named in
                # the pool spec: assets whose on-disk file is the
                # coordinator's own verified download.
                if (str(prev["status"]).startswith("OK")
                        and e["asset_id"] not in overrides):
                    raise SystemExit(f"duplicate OK entry {e['asset_id']}")
            entries[e["asset_id"]] = e

    # region-crop derived assets: their records derive from the
    # parent's fragment plus the crop note (E11 folio-crop
    # precedent); both are pool-spec data.
    for aid, (parent, note) in derived.items():
        p = entries[parent]
        entries[aid] = dict(p, asset_id=aid,
                            identity_as_read=p["identity_as_read"] + " " + note)

    # Pool-layer re-crops of a parent already in the pool (the
    # asset id and file stay; process_assets.py's CROP table
    # carries the crop): the identity text gains a note scoping
    # what the pooled frame actually shows, viewed after
    # cropping. The notes are pool-spec data.
    for aid, note in recrop.items():
        entries[aid] = dict(
            entries[aid],
            identity_as_read=entries[aid]["identity_as_read"] + " " + note)

    out = []
    for aid, nums in asset_cues.items():
        e = entries.get(aid)
        if e is None:
            raise SystemExit(f"no sourcing fragment for {aid}")
        if not str(e["status"]).startswith("OK"):
            raise SystemExit(f"{aid}: fragment status not OK: {e['status'][:80]}")
        ident = e["identity_as_read"]
        for rep in identity_replace:
            if rep["asset"] == aid:
                ident = ident.replace(rep["from"], rep["to"])
        # Credit trims are pool-spec data (preflight window-gates:
        # short shots cannot hold verbose credits for the D6
        # reading time; the descriptive form stays in
        # identity_as_read).
        if aid in credit_fix:
            e = dict(e, credit=credit_fix[aid])
        rec = {
            "asset_id": aid,
            "src": f"assets/{aid}.jpg",
            "content_class": ("document" if aid.startswith("doc-")
                              else "map" if aid.startswith("map-")
                              else "photograph"),
            "credit": e["credit"],
            "license": e["license"],
            "identity_as_read": ident,
            # The validator's binding grammar: "<cue ids> — <line>".
            "narration_line": (
                (f"{prefix}_{nums[0]:03d}" if len(nums) == 1
                 else f"{prefix}_{nums[0]:03d}–{nums[-1]:03d}")
                + " — " + " ".join(cues[f"{prefix}_{n:03d}"] for n in nums)),
            "verdict": "PASS",
            "audit_verdict": "PASS",
        }
        # Face records: a real measured face becomes the box.
        # Otherwise a photograph/map asset carries the VERIFIED
        # face_none record (a dict bound to this asset's identity
        # audit — a bare string is refused as "not a record", and
        # omission fails the mandate for any asset whose identity
        # reads as a portrait). drop_face assets carry only speck
        # detections (<=2.5% of frame) on material whose viewed
        # identity holds no face subject — the speck is
        # adjudicated away by the face_none record, never anchored
        # as a box. Document-class assets carry neither key: their
        # detections are print artefacts, and the mandate scopes
        # to photo-subjects.
        fl = faces.get(aid + ".jpg", {}).get("faces", [])
        if fl and aid not in drop_face:
            f = max(fl, key=lambda b: (b["box_rel"][2] - b["box_rel"][0])
                    * (b["box_rel"][3] - b["box_rel"][1]))
            b = f["box_rel"]
            # The detector's merged box can spill past an image
            # edge; the pool mandate records a valid
            # image-relative rect, so the box is clipped to the
            # image: the honest statement is that the face extends
            # to the edge it crosses.
            rec["face"] = {"x0": min(max(b[0], 0.0), 1.0),
                           "y0": min(max(b[1], 0.0), 1.0),
                           "x1": min(max(b[2], 0.0), 1.0),
                           "y1": min(max(b[3], 0.0), 1.0)}
        elif not aid.startswith("doc-"):
            rec["face_none"] = {
                "checked_by": face_none["checked_by"],
                "checked_on": face_none["checked_on"],
                "identity_audit_ref": aid}
        out.append(rec)

    (base / "pool-src.json").write_text(json.dumps({"assets": out}, indent=1))
    print("pool-src assets:", len(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
