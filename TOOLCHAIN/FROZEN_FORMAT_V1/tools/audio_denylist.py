"""Audio denylist (root-fix batch 2, item 6, 2026-12-04):
the banned horn sting, refused by hash at preflight.

The channel's two-note "gold motif" sting (motif.wav) is
banned permanently — the owner rejected E6 over it, and the
ban is recorded in DECISIONS (2026-11-21, method reset),
docs/FROZEN_FORMAT_V1.md ("Audio by construction") and the
channel-taste checklist ("banned forever, not merely
unused"). Until this batch the ban lived only in prose and
in the E6 packet's own record: nothing stopped a later
episode's audio folder from carrying the file back in.

The E6 record (docs/ledger/task/e6-wildcat/
scene-sample-record.json, "audio") names the sting by
SHA-256 — two forms of the same banned sound:

  0ae652e2…4baa  motif.wav itself;
  8c465707…1341  the -02 bank's re-leveled copy — the copy
                 that actually aired, seven placements.

Both are denied: banning only the original would leave
the aired form legal. still_preflight hashes every audio
file among the episode's audio assets (the packet
directory's audio files plus any --audio-file paths) and
fails on a match. The scan is over file CONTENT hashes,
so a rename does not evade it; a re-encode would — that
residual is recorded honestly: the hash ban covers the
recorded forms, and the channel-taste checklist's human
ear remains the backstop for a re-rendered sting.
"""

import hashlib
from pathlib import Path

# The banned forms, exactly as recorded in the E6 packet's
# scene-sample record ("audio" field). The standing test
# re-derives both from that record and refuses drift.
BANNED_AUDIO_SHA256 = {
    "0ae652e2c2b59fb3d1a80427b9b227860ff4c873caa5d4321"
    "cb2b29700114baa":
        "motif.wav — the banned two-note 'gold motif' "
        "sting (original form, E6 record)",
    "8c4657073411026a5dde065e626d27dd550d3b0773b888c03"
    "b8199f757791341":
        "motif.wav — the -02 bank's re-leveled copy of "
        "the banned sting (the form that aired in E6)",
}

AUDIO_EXTS = {".wav", ".mp3", ".flac", ".ogg", ".m4a",
              ".aac", ".aif", ".aiff", ".opus"}


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_audio_files(paths):
    """Every audio file under the given files/dirs
    (directories are walked recursively), sorted by path
    for a deterministic record."""
    out = []
    for raw in paths or []:
        p = Path(raw)
        if p.is_file():
            if p.suffix.lower() in AUDIO_EXTS:
                out.append(p)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() \
                        and f.suffix.lower() in AUDIO_EXTS:
                    out.append(f)
    return sorted(set(out))


def scan_paths(paths, banned=None):
    """Hash the audio assets and compare against the
    denylist. Returns {state, scanned, hits}: state is
    FAIL when any file matches, NO_AUDIO when nothing was
    scanned (recorded honestly — the check measured
    nothing), PASS otherwise."""
    banned = BANNED_AUDIO_SHA256 if banned is None \
        else banned
    scanned = []
    hits = []
    for f in collect_audio_files(paths):
        digest = _sha256_file(f)
        scanned.append({"file": str(f), "sha256": digest})
        if digest in banned:
            hits.append({"file": str(f), "sha256": digest,
                         "banned": banned[digest]})
    state = "FAIL" if hits else \
        "PASS" if scanned else "NO_AUDIO"
    return {"state": state, "scanned": scanned, "hits": hits}
