#!/usr/bin/env python3
"""The ONE loader for the deliverable spec
(src/deliverable-spec.json, tal-deliverable-spec v1).

Until v2.11 Batch 15 every consumer parsed the spec with
its own inline `json.loads` + schema check (ten tools).
None of them validated VALUES: Python's json accepts the
non-standard literals NaN / Infinity / -Infinity, an
overflowing exponent (1e999) parses to inf, and a
duplicated key silently keeps the last value — so a spec
carrying a NaN threshold or a doubled key loaded
everywhere and gates compared against nonsense or a
shadowed value (Hark, Batch 15 item G).

This loader is the single door. It refuses, at LOAD:

  * duplicate keys at any depth (object_pairs_hook);
  * NaN / Infinity / -Infinity literals (parse_constant)
    and any non-finite number anywhere in the document
    (a full walk — 1e999 never reaches parse_constant);
  * a wrong or missing schema marker;
  * a missing core group (av_parity, silence, black,
    loudness, media, flash);
  * a media group missing any key media_check consumes
    (the Batch 14 H8 hard-read, now shared: a deleted key
    fails the LOAD, never silently drops its leg).

Consumers keep their own group reads beyond this core;
a spec that passes here can still be incomplete for a
particular consumer, which keeps failing closed on its
own reads exactly as before.
"""
import json
import math
from pathlib import Path

CORE_GROUPS = ("av_parity", "silence", "black",
               "loudness", "media", "flash")

MEDIA_KEYS = ("codec", "profile", "level", "pix_fmt",
              "field_order", "width", "height",
              "color_primaries", "color_transfer",
              "color_space", "fps",
              "video_bitrate_floor_kbps", "audio_codec",
              "audio_profile", "audio_sample_rate",
              "audio_channels", "audio_bitrate_floor_kbps",
              "faststart", "edit_list_allowed")


def _no_dup_keys(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError(
                f"deliverable spec carries the key {key!r} "
                "twice — a duplicated key would silently "
                "shadow its first value")
        out[key] = value
    return out


def _bad_constant(name):
    raise ValueError(
        f"deliverable spec carries the non-finite literal "
        f"{name} — spec values must be finite numbers")


def _check_finite(node, where="spec"):
    if isinstance(node, float) and not math.isfinite(node):
        raise ValueError(
            f"deliverable spec value at {where} is not "
            f"finite ({node!r}) — spec values must be "
            "finite numbers")
    if isinstance(node, dict):
        for key, value in node.items():
            _check_finite(value, f"{where}.{key}")
    elif isinstance(node, list):
        for i, value in enumerate(node):
            _check_finite(value, f"{where}[{i}]")


EXPECTED_SPEC_VERSION = 1


def load_spec(path):
    """Parse + validate the deliverable spec at `path`.

    Raises ValueError on any defect (unreadable file
    raises OSError from the read). Returns the document.
    """
    doc = json.loads(Path(path).read_text(),
                     object_pairs_hook=_no_dup_keys,
                     parse_constant=_bad_constant)
    if not isinstance(doc, dict) \
            or doc.get("schema") != "tal-deliverable-spec":
        raise ValueError("not a tal-deliverable-spec file")
    # H8(2) (Batch 15): the schema VERSION is asserted,
    # not merely present — a spec written for another
    # schema version must fail to load in every consumer,
    # not parse as if it were this one.
    if doc.get("version") != EXPECTED_SPEC_VERSION:
        raise ValueError(
            f"spec version {doc.get('version')!r} != "
            f"expected {EXPECTED_SPEC_VERSION}")
    _check_finite(doc)
    for group in CORE_GROUPS:
        if group not in doc:
            raise ValueError(f"spec missing group {group}")
    media = doc.get("media")
    if isinstance(media, dict):
        missing = [k for k in MEDIA_KEYS if k not in media]
        if missing:
            raise ValueError(
                "spec media group missing key(s): "
                + ", ".join(missing))
    return doc
