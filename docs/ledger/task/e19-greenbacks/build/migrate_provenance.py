#!/usr/bin/env python3
"""E19 migration 2026-12-11 (red-team fixes e9405fd1):
re-fetch every claim source with the new source_fetch.
Text responses: excerpt snapshot = verbatim byte slice of
the response around the pinpoint (excerpt_offset proven).
Binary/PDF or pinpoint-not-verbatim: full response bound
as snapshot, existing excerpt note bound as transcription.
Updates claim-verification.json bindings in place."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path.home() / "workspace/studio-work/kit-wt-e19"
PK = ROOT / "docs/ledger/task/e19-greenbacks"
spec = importlib.util.spec_from_file_location(
    "source_fetch", ROOT / "scripts/source_fetch.py")
sf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sf)


def fetch_retry(*a, **kw):
    import time
    for i in range(4):
        try:
            return sf.fetch(*a, **kw)
        except Exception:
            if i == 3:
                raise
            time.sleep(10 * (i + 1))


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    cv_path = PK / "claim-verification.json"
    cv = json.loads(cv_path.read_text())
    full_dir = PK / "research/sources/full"
    full_dir.mkdir(exist_ok=True)
    for s in cv["sources"]:
        prov_path = PK / s["provenance"]["artifact"]
        old_prov = json.loads(prov_path.read_text())
        url = old_prov["url"]
        import urllib.request
        req = urllib.request.Request(
            url, headers={"User-Agent": "Mozilla/5.0"})
        import time
        for i in range(4):
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    raw = r.read()
                break
            except Exception:
                if i == 3:
                    raise
                time.sleep(10 * (i + 1))
        pin = s["pinpoint"].encode()
        idx = raw.find(pin)
        old_snap = s["snapshot"]["artifact"]
        if idx >= 0:
            lo = max(0, idx - 1500)
            hi = min(len(raw), idx + len(pin) + 1500)
            excerpt = raw[lo:hi]
            snap_rel = ("research/sources/excerpt-"
                        + s["id"].lower() + ".txt")
            (PK / snap_rel).write_bytes(excerpt)
            record = fetch_retry(url, excerpt=str(PK / snap_rel))
            s["snapshot"] = {"artifact": snap_rel,
                             "sha256": sha(excerpt)}
            s.pop("transcription", None)
            kind = f"excerpt@{record['excerpt_offset']}"
        else:
            ext = ".pdf" if raw[:4] == b"%PDF" else ".bin"
            snap_rel = ("research/sources/full/"
                        + s["id"].lower() + ext)
            (PK / snap_rel).write_bytes(raw)
            record = fetch_retry(url, snapshot_out=str(PK / snap_rel))
            s["transcription"] = {
                "artifact": old_snap,
                "sha256": sha((PK / old_snap).read_bytes())}
            s["snapshot"] = {"artifact": snap_rel,
                             "sha256": sha(raw)}
            kind = f"full{ext}+transcription"
        prov_path.write_text(json.dumps(record, indent=2) + "\n")
        s["provenance"] = {
            "artifact": s["provenance"]["artifact"],
            "sha256": sha(prov_path.read_bytes())}
        print(s["id"], kind, len(raw), flush=True)
    cv_path.write_text(json.dumps(cv, indent=1,
                                  ensure_ascii=False) + "\n")
    print("claim-verification rebound:", len(cv["sources"]),
          "sources")


if __name__ == "__main__":
    sys.exit(main())
