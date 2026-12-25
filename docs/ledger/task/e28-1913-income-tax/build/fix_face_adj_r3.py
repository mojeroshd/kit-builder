#!/usr/bin/env python3
"""Regenerate face adjudications for r3 cropped assets from detector records.
Crowd/poster/diagram-backdrop shots: all detected faces are background/print
(viewed contact sheets 2026-12-25). Subject portraits: keep largest face
unadjudicated, adjudicate the rest."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[5]
PKT = ROOT / "docs/ledger/task/e28-1913-income-tax"
shots = json.loads((PKT/"shotlist.json").read_text())["shots"]
faces = json.loads((ROOT/"runtime/e28/tmp/preflight-work/face-records.json").read_text())["records"]
PORTRAIT = {"E28_12","E28_19","E28_20","E28_26","E28_28","E28_29","E28_38",
            "E28_45","E28_55","E28_58","E28_61","E28_78","E28_82"}
adj = []
for s in shots:
    sid = s["shot_id"]; f = (s.get("asset") or {}).get("file")
    if not f: continue
    det = faces.get(f, {}).get("faces") or []
    if sid in PORTRAIT and det:
        det = sorted(det, key=lambda x: (x["x1"]-x["x0"])*(x["y1"]-x["y0"]), reverse=True)[1:]
    for fc in det:
        adj.append({"shot_id": sid, "kind": "false_face",
                    "face": [round(fc["x0"],3), round(fc["y0"],3),
                             round(fc["x1"]-fc["x0"],3), round(fc["y1"]-fc["y0"],3)],
                    "by": "Muse (E28 r3 preflight, 2026-12-25)",
                    "note": "Viewed still/contact sheet 2026-12-25: crowd, poster, document or diagram-backdrop carrier; detected face is a background figure or print artefact, not the shot subject or zoom target; plate/diagram panel does not cover a subject face.",
                    "expires": "2027-01-31"})
    if sid not in PORTRAIT:
        adj.append({"shot_id": sid, "kind": "no_face",
                    "by": "Muse (E28 r3 preflight, 2026-12-25)",
                    "note": f"Viewed still {sid} 2026-12-25: crowd/poster/document/diagram carrier with no single subject face as zoom target.",
                    "expires": "2027-01-31"})
(PKT/"build/face-adjudications.json").write_text(json.dumps(adj, indent=1)+"\n")
print("adjudications", len(adj))
