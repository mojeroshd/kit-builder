#!/usr/bin/env python3
"""FROZEN FORMAT v1 — unexpected-text scan (early-detection layer,
owner-approved build, 2026-11-23; docs/DECISIONS.md).

OCR the probe stills of every NON-document shot and flag every
readable word that is neither (a) text the shot declares on screen
(the manifest's recorded strings, credit included) nor (b) text
recorded in the pool asset's audit fields (identity_as_read,
credit, narration_line). The E7 type case: a Harper's Weekly
running head — "HOUSEKEEPING." — sat at the top edge of a crowd
engraving backing a NumberCard; no record mentioned it, and it
reached the cold reviewers before any gate saw it. Text printed
on period images can be legitimate; this scan is a TRIAGE report,
not a gate — its job is that no visible word goes UNSEEN. The
coordinator adjudicates every flag (accept as period texture, or
fix the framing) in the stills triage.

Document shots are out of scope: a DocPage's page text is its
content and the band pipeline owns it. A shot is skipped when its
template is DocPage or its pool asset's content_class is
"document".

OCR route: the system tesseract binary — the same route the
DocPage band pipelines use (episode builds' make_pool.py) — with
two corrections those pipelines never needed on clean scans:
  * options BEFORE the input (`tesseract --psm 11 img - tsv`);
    in the trailing position tesseract 5.3 silently treats them
    as config files and the page-segmentation mode never applies;
  * preprocessing: grayscale + autocontrast, because the series
    grade defeats raw OCR. Three passes per still: the whole
    frame at 2x (plate-scale text); a 3x2 grid of overlapping
    tiles upscaled to ~1200 px tall; and the frame's top and
    bottom edge strips at 4x, each read under PSM 11 and PSM 6 —
    page furniture (running heads, folios, column edges) lives
    at page edges and reads only at that scale, and the mode
    matters as much as the scale: the E7 running head garbles
    under PSM 11 (HOUCSEAEEPIANG, conf 30) and reads cleanly
    under PSM 6 (HOUSEKEEPING., conf 75).
Two tolerances keep OCR noise out of the flag list without
hiding real words: a crop pass drops words whose box touches an
interior crop edge (they are truncated by construction — the
whole word is read by the neighbouring crop or the whole-frame
pass), and a read within one letter of a declared word counts
as that word misread. What survives both is flagged, however
odd it looks; triage decides.
A scan that inspected nothing FAILS (exit 1): an empty scan must
never look like a clean one.

Usage:
  python3 tools/unexpected_text_scan.py --manifest M.json \
      --shotlist S.json --pool P.json \
      (--stills-map MAP.json | --stills-dir DIR) [--out REPORT.json]
MAP.json: {"SHOT_ID": ["still.png", ...], ...}
--stills-dir: files named <shot_id>.<ext> or <shot_id><sep>*
Exit: 0 = scan ran (flags are data, printed and optionally
written); 1 = the scan inspected nothing or an input is broken.
"""
import argparse
import io
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps

# v2.11 (K1): csv_io (TOOLCHAIN/SYSTEM/scripts/python) is
# the ONE csv import in the first-party tree; this tool
# reads tesseract TSV through it. Loaded by file location
# — the number_normalizer pattern, reversed tree
# direction (Batch 9 ledger §1.5).
sys.path.insert(0, str(Path(__file__).resolve().parents[2]
                       / "SYSTEM" / "scripts" / "python"))
import csv_io  # noqa: E402


class OcrUnavailable(Exception):
    """An OCR pass could not run (v2.11, Class M1, F-44):
    the scan of that still is INCOMPLETE, never a clean
    zero-words read."""

WORD_RE = re.compile(r"[A-Za-z][A-Za-z'’\-]*[A-Za-z]|[A-Za-z]")


def tokens(text):
    out = set()
    for raw in WORD_RE.findall(text or ""):
        w = raw.upper().replace("’", "'").strip("'-")
        if len(w) >= 2:
            out.add(w)
    return out


def ocr_words(img, region=None, scale=1.0, frame=None, psm=11):
    """One tesseract pass over a prepared image -> {word: conf}.

    When the image is an upscaled crop (region = its box in the
    original frame, scale = the upscale factor), a word whose box
    touches an INTERIOR edge of the crop is truncated by
    construction — its garbled fragments are dropped here; the
    whole word is read by the neighbouring crop or the
    whole-frame pass instead. Edges that coincide with the frame
    edge do not truncate.
    """
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".png", delete=True) as tf:
        img.save(tf.name)
        try:
            r = subprocess.run(["tesseract", "--psm", str(psm),
                                tf.name, "-", "tsv"],
                               capture_output=True, text=True)
        except OSError as exc:
            # v2.11 (Class M1, F-44): tesseract cannot even
            # start — the pass did not run. That is not "no
            # words found"; it is an unavailable check.
            raise OcrUnavailable(
                f"tesseract could not run: {exc}") from exc
    words = {}
    if r.returncode != 0:
        raise OcrUnavailable(
            f"tesseract exited {r.returncode}: "
            f"{(r.stderr or '')[:200]}")
    for row in csv_io.dict_reader(io.StringIO(r.stdout),
                                  delimiter="\t",
                                  quoting=csv_io.QUOTE_NONE):
        text = (row.get("text") or "").strip()
        try:
            conf = float(row.get("conf") or -1)
        except ValueError:
            conf = -1
        if not text or conf < 0:
            continue
        if region is not None:
            try:
                bx = region[0] + float(row["left"]) / scale
                by = region[1] + float(row["top"]) / scale
                bw = float(row["width"]) / scale
                bh = float(row["height"]) / scale
            except (KeyError, TypeError, ValueError):
                bx = None
            if bx is not None:
                tol = 3.0
                cut = (
                    (region[0] > 0 and bx <= region[0] + tol)
                    or (region[1] > 0 and by <= region[1] + tol)
                    or (region[2] < frame[0]
                        and bx + bw >= region[2] - tol)
                    or (region[3] < frame[1]
                        and by + bh >= region[3] - tol))
                if cut:
                    continue
        for w in tokens(text):
            if conf > words.get(w, -1):
                words[w] = conf
    return words


def scan_still(path):
    """All passes over one still -> {word: best_conf}."""
    src = Image.open(path).convert("L")
    frame = (src.width, src.height)
    found = {}
    big = ImageOps.autocontrast(src, cutoff=1)
    big = big.resize((big.width * 2, big.height * 2), Image.LANCZOS)
    for w, c in ocr_words(big).items():
        found[w] = max(c, found.get(w, -1))
    cols, rows = 3, 2
    tw, th = src.width / cols, src.height / rows
    for r_ in range(rows):
        for c_ in range(cols):
            x0 = max(0, int(c_ * tw - tw * 0.12))
            y0 = max(0, int(r_ * th - th * 0.12))
            x1 = min(src.width, int((c_ + 1) * tw + tw * 0.12))
            y1 = min(src.height, int((r_ + 1) * th + th * 0.12))
            tile = src.crop((x0, y0, x1, y1))
            scale = max(1.0, 1200 / max(1, tile.height))
            tile = ImageOps.autocontrast(tile, cutoff=1).resize(
                (int(tile.width * scale), int(tile.height * scale)),
                Image.LANCZOS)
            for w, cf in ocr_words(tile, region=(x0, y0, x1, y1),
                                   scale=scale, frame=frame).items():
                found[w] = max(cf, found.get(w, -1))
    # Edge strips at 4x: running heads and folios sit at the page's
    # top and bottom edges, at a scale no wider pass reaches. Each
    # strip is read twice: PSM 11 (sparse) and PSM 6 (uniform
    # block) — the E7 running head garbles under PSM 11
    # (HOUCSEAEEPIANG, conf 30) and reads cleanly under PSM 6
    # (HOUSEKEEPING., conf 75); neither mode alone is reliable on
    # letterpress page furniture.
    for y0, y1 in ((0, int(src.height * 0.18)),
                   (int(src.height * 0.88), src.height)):
        strip = src.crop((0, y0, src.width, y1))
        strip = ImageOps.autocontrast(strip, cutoff=1).resize(
            (strip.width * 4, strip.height * 4), Image.LANCZOS)
        for psm in (11, 6):
            for w, cf in ocr_words(strip, region=(0, y0, src.width, y1),
                                   scale=4.0, frame=frame,
                                   psm=psm).items():
                found[w] = max(cf, found.get(w, -1))
    return found


def _levenshtein(a, b):
    if abs(len(a) - len(b)) > 1:
        return 2
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--shotlist", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--stills-map")
    ap.add_argument("--stills-dir")
    ap.add_argument("--out")
    ap.add_argument("--min-conf", type=float, default=40.0)
    ap.add_argument("--min-len", type=int, default=4)
    args = ap.parse_args()

    manifest = json.loads(Path(args.manifest).read_text())
    shotlist = {s["shot_id"]: s
                for s in json.loads(Path(args.shotlist).read_text())["shots"]}
    pool = json.loads(Path(args.pool).read_text())["assets"]

    stills = {}
    if args.stills_map:
        raw = json.loads(Path(args.stills_map).read_text())
        stills = {k: [Path(p) for p in v] for k, v in raw.items()}
    elif args.stills_dir:
        d = Path(args.stills_dir)
        ids = sorted((s["shot_id"] for s in manifest["shots"]),
                     key=len, reverse=True)
        for f in sorted(d.iterdir()):
            if f.suffix.lower() not in (".png", ".jpg", ".jpeg"):
                continue
            for sid in ids:
                if f.name == f"{sid}{f.suffix}" or (
                        f.name.startswith(sid)
                        and not f.name[len(sid)].isalnum()):
                    stills.setdefault(sid, []).append(f)
                    break
    if not stills:
        print("SCAN EMPTY: no stills were mapped to shots — "
              "an empty scan is not a clean scan")
        return 1

    man = {sh["shot_id"]: sh for sh in manifest["shots"]}
    report = {"shots": {}, "flags": []}
    scanned = 0
    incomplete = []
    for sid, paths in sorted(stills.items()):
        mshot = man.get(sid)
        shot = shotlist.get(sid)
        if mshot is None or shot is None:
            print(f"SCAN: stills named for unknown shot {sid} — skipped")
            continue
        asset = pool.get(shot.get("asset_id") or "", {})
        if shot["template"] == "DocPage" \
                or asset.get("content_class") == "document":
            report["shots"][sid] = {"skipped": "document shot"}
            continue
        expected = set()
        for e in mshot["elements"]:
            if e.get("text"):
                expected |= tokens(e["text"])
        for field in ("identity_as_read", "credit", "narration_line"):
            expected |= tokens(asset.get(field))
        found = {}
        try:
            for p in paths:
                for w, c in scan_still(p).items():
                    found[w] = max(c, found.get(w, -1))
        except OcrUnavailable as exc:
            # v2.11 (Class M1, F-44): this shot's scan did
            # not run — recorded as scan-incomplete, and the
            # run exits INCOMPLETE below.
            report["shots"][sid] = {"scan_incomplete": str(exc)}
            incomplete.append(sid)
            continue
        scanned += 1
        flags = []
        for w, c in sorted(found.items()):
            if c < args.min_conf or len(w) < args.min_len:
                continue
            if w in expected:
                continue
            if any(w in e or e in w for e in expected if len(e) >= 4):
                continue  # OCR split/merge of a declared word
            if any(_levenshtein(w, e) <= 1 for e in expected
                   if len(e) >= 4 and abs(len(e) - len(w)) <= 1):
                continue  # one-letter OCR misread of a declared word
            flags.append({"word": w, "conf": round(c)})
            report["flags"].append({"shot_id": sid, "word": w,
                                    "conf": round(c),
                                    "stills": [str(p) for p in paths]})
        report["shots"][sid] = {"words_read": len(found),
                                "flags": flags}
    if incomplete:
        # v2.11 (Class M1, F-44): at least one shot's scan
        # did not run — the scan is INCOMPLETE (exit 3),
        # however the scanned shots read.
        print(f"SCAN INCOMPLETE: OCR could not run for "
              f"{len(incomplete)} shot(s): "
              f"{', '.join(incomplete)} — an unscanned shot "
              f"is not a clean shot")
        if args.out:
            Path(args.out).write_bytes(
                json.dumps(report, indent=1).encode("utf-8"))
            print(f"wrote {args.out}")
        return 3
    if scanned == 0:
        print("SCAN EMPTY: every mapped shot was skipped or unknown — "
              "an empty scan is not a clean scan")
        return 1
    print(f"unexpected-text scan: {scanned} shots scanned, "
          f"{len(report['flags'])} undeclared words flagged")
    for f in report["flags"]:
        print(f"  FLAG {f['shot_id']}: {f['word']} (conf {f['conf']})")
    if args.out:
        # K2a (W-24): binary write of the canonical encoding.
        Path(args.out).write_bytes(
            json.dumps(report, indent=1).encode("utf-8"))
        print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
