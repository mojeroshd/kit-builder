#!/usr/bin/env python3
"""Thumbnail contract checker (docs/thumbnail-policy.md).

Restored 2026-11-22 (audit item P): the policy file is the Gate-5
authority for thumbnails but declared its own checker missing.
This is the minimal checker the policy's contract needs — it
validates a thumbnails directory against the recorded contract:

- the directory holds exactly one file, all of them images
  (no extra files of any kind);
- each image is a genuine, decodable JPG or PNG;
- each is 16:9 within 1% and at least 1280x720;
- each is at most 2,000,000 bytes;
- one thumbnail ships by default (owner 2026-12-11);
  three only for Test & Compare at >=3,000 expected impressions.

"No artificial enlargement" cannot be proven from pixels (the
same limit publication_step.validate_owner_image records); this
checker verifies the measurable contract and says so.

Usage: thumbnail_contract.py THUMBNAILS_DIR
Exit 0 and "THUMBNAIL CONTRACT: PASS" when the contract holds;
exit 1 with one line per violation otherwise.
"""
import hashlib
import sys
from pathlib import Path

MAX_BYTES = 2_000_000
MIN_WIDTH, MIN_HEIGHT = 1280, 720
EXPECTED_COUNT = 1


def validate_thumbnails(directory):
    """Return the list of contract violations for a directory."""
    from PIL import Image
    directory = Path(directory)
    if not directory.is_dir():
        return [f"not a directory: {directory}"]
    entries = sorted(directory.iterdir())
    files = [p for p in entries if p.is_file() and not p.is_symlink()]
    errors = []
    if len(entries) != EXPECTED_COUNT or len(files) != EXPECTED_COUNT:
        errors.append(
            f"thumbnails/ must contain exactly {EXPECTED_COUNT} image "
            f"files and nothing else (no extra files, subdirectories "
            f"or symlinks); found {len(entries)} entr(ies)")
    for path in entries:
        if path.is_symlink() or not path.is_file():
            errors.append(f"{path.name}: not a regular file — "
                          "thumbnails/ holds only the one image")
    digests = {}
    for path in files:
        name = path.name
        if path.stat().st_size > MAX_BYTES:
            errors.append(f"{name}: exceeds {MAX_BYTES} bytes")
        try:
            with Image.open(path) as image:
                fmt, width, height = image.format, image.width, image.height
                image.load()  # full decode: verify() passes truncated JPEGs
        except Exception:
            errors.append(f"{name}: not a decodable image")
            continue
        if fmt not in ("JPEG", "PNG"):
            errors.append(f"{name}: format {fmt}, must be JPG or PNG")
        if width < MIN_WIDTH or height < MIN_HEIGHT:
            errors.append(
                f"{name}: {width}x{height} is below "
                f"{MIN_WIDTH}x{MIN_HEIGHT}")
        if height and abs(width * 9 - height * 16) > height * 16 * 0.01:
            errors.append(f"{name}: {width}x{height} is not 16:9 "
                          "within 1%")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest in digests:
            errors.append(
                f"{name}: byte-identical to {digests[digest]} — the "
                "duplicate thumbnail bytes")
        digests[digest] = name
    return errors


def validate_thumbnail_bytes(name, raw):
    """One-image contract over raw bytes — the seal's
    single validator (red-team 2026-12-11: the seal
    reimplemented a weaker check and oversize /
    wrong-ratio / truncated images passed)."""
    import io
    from PIL import Image
    errors = []
    if len(raw) > MAX_BYTES:
        errors.append(f"{name}: exceeds {MAX_BYTES} bytes")
    try:
        with Image.open(io.BytesIO(raw)) as image:
            fmt, width, height = (image.format,
                                  image.width,
                                  image.height)
            image.load()
    except Exception:
        return errors + [f"{name}: not a decodable image"]
    if fmt not in ("JPEG", "PNG"):
        errors.append(f"{name}: format {fmt}, must be JPG or PNG")
    if width < MIN_WIDTH or height < MIN_HEIGHT:
        errors.append(f"{name}: {width}x{height} is below "
                      f"{MIN_WIDTH}x{MIN_HEIGHT}")
    if height and abs(width * 9 - height * 16) > height * 16 * 0.01:
        errors.append(f"{name}: {width}x{height} is not 16:9 "
                      "within 1%")
    return errors


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("usage: thumbnail_contract.py THUMBNAILS_DIR",
              file=sys.stderr)
        return 2
    errors = validate_thumbnails(argv[0])
    if errors:
        print("THUMBNAIL CONTRACT: FAIL")
        for error in errors:
            print("  - " + error)
        return 1
    print("THUMBNAIL CONTRACT: PASS (1 image, JPG/PNG, "
          "16:9 within 1%, >=1280x720, <=2,000,000 bytes each; "
          "no-artificial-enlargement is not pixel-provable and "
          "remains an attestation)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
