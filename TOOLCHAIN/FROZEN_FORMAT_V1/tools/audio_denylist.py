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

ROUND-3 P7: selection is by role and content, not by
extension — the batch-2 scan gated on the suffix, so the
banned bytes renamed .wma/.caf/.mp4 were never hashed
and the layer recorded NO_AUDIO over them. An explicitly
passed file is hashed by designation; a walked file is
hashed on a media suffix or an audio magic-byte sniff
(collect_audio_files).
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

#: Directory-walk media suffixes (round-3 P7): the walk
#: also hashes files whose suffix names a media container
#: or a less-common audio format — a banned file renamed
#: .wma/.caf/.mp4 used to fall outside AUDIO_EXTS and the
#: scan recorded NO_AUDIO over the banned bytes.
MEDIA_EXTS = AUDIO_EXTS | {".mp4", ".m4v", ".mov",
                           ".wma", ".caf", ".aifc",
                           ".snd", ".au"}


def _sniff_head(head):
    """Magic-byte verdict on a file's first bytes: RIFF/
    WAVE, FLAC, Ogg, ID3, MP3 frame sync, FORM/AIFF, CAF,
    and ISO-BMFF (ftyp) containers. Factored out of
    _sniffs_audio (round 8) so the directory walk can
    classify from bytes it opened itself — and can tell
    an unreadable file from a non-audio one."""
    if head.startswith(b"RIFF") and head[8:12] == b"WAVE":
        return True
    if head.startswith((b"fLaC", b"OggS", b"ID3", b"caff")):
        return True
    if len(head) >= 2 and head[0] == 0xFF \
            and (head[1] & 0xE0) == 0xE0:
        return True
    if head.startswith(b"FORM") \
            and head[8:12] in (b"AIFF", b"AIFC"):
        return True
    if head[4:8] == b"ftyp":
        return True
    return False


def _sniffs_audio(path):
    """Magic-byte audio/container sniff for the directory
    walk: a file whose bytes are an audio form is hashed
    whatever its name says. An unreadable file sniffs
    False here — callers that must distinguish 'not
    audio' from 'could not read' (the walk) open the
    file themselves and use _sniff_head."""
    try:
        with open(path, "rb") as fh:
            head = fh.read(16)
    except OSError:
        return False
    return _sniff_head(head)


def _sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_audio_files_checked(paths):
    """(audio files, refused symlinked directories).

    The walk is os.walk-based, NOT Path.rglob
    (verification round 2, item 10): rglob does not
    descend into a symlinked directory, so audio placed
    behind a directory symlink was never hashed and the
    layer recorded NO_AUDIO or PASS over it. The chosen
    form is FAIL-CLOSED: a symlinked directory inside a
    walked tree is REFUSED outright (named in the second
    return value) rather than followed — a packet's audio
    tree has no legitimate reason to route through a
    symlink, and refusing keeps the scan's coverage
    exactly the tree that was presented.

    Round 6 (re-attack A class 8): the refusal now also
    covers entries the walk cannot READ — a directory
    whose listing fails (os.walk's error hook, previously
    discarded by default) and a file whose bytes cannot
    be opened. A sting inside a chmod 000 folder produced
    a clean PASS over the visible files before this
    round; an unreadable entry is a refused entry, and
    the scan FAILs."""
    import os
    out = []
    refused = []

    def _onerror(err):
        # Round 6 (re-attack A class 8): os.walk's
        # default error handling DISCARDS a failed
        # directory listing, so a sting inside an
        # unreadable folder produced a clean PASS over
        # the files that happened to be visible. A scan
        # that cannot read a tree cannot certify it:
        # the entry is refused, and scan_paths FAILs.
        refused.append(str(getattr(err, "filename", None)
                           or err))

    for raw in paths or []:
        p = Path(raw)
        if p.is_file():
            out.append(p)
        elif p.is_dir():
            for root, dirnames, filenames in os.walk(
                    p, onerror=_onerror):
                for d in dirnames:
                    if (Path(root) / d).is_symlink():
                        refused.append(str(Path(root) / d))
                for name in filenames:
                    f = Path(root) / name
                    try:
                        if not f.is_file():
                            # Round 8 (re-attack 3,
                            # NV-7): an entry the walk
                            # cannot classify — a
                            # dangling symlink above all
                            # — is refused, never
                            # skipped: a scan that cannot
                            # say what a file IS cannot
                            # certify the tree it stands
                            # in.
                            if f.is_symlink() or f.exists():
                                refused.append(str(f))
                            continue
                        if f.suffix.lower() in MEDIA_EXTS:
                            out.append(f)
                            continue
                        # A non-media suffix is cleared
                        # only by CONTENT (round-3 P7),
                        # and the classification must
                        # OPEN the file: an open that
                        # fails lands the file in
                        # refused whatever its name
                        # (round 8, NV-7 — _sniffs_audio
                        # swallowed the read error into
                        # False, so an unreadable file
                        # with a non-media extension was
                        # skipped silently and the scan
                        # recorded PASS over bytes it
                        # never read).
                        try:
                            with open(f, "rb") as fh:
                                head = fh.read(16)
                        except OSError:
                            refused.append(str(f))
                            continue
                        if _sniff_head(head):
                            out.append(f)
                    except OSError:
                        refused.append(str(f))
    return sorted(set(out)), sorted(set(refused))


def collect_audio_files(paths):
    """Every audio file under the given files/dirs,
    sorted by path for a deterministic record.

    ROUND-3 P7 — selection is by ROLE and CONTENT, not
    by suffix alone: a file passed EXPLICITLY (an
    --audio-file path: the audio role by designation) is
    always hashed, whatever its suffix; a directory walk
    hashes a file when its suffix names a media format
    (MEDIA_EXTS) or its magic bytes sniff as audio. The
    pre-fix gate keyed everything on AUDIO_EXTS, so the
    banned bytes renamed .wma/.caf/.mp4 were never hashed
    and the layer recorded NO_AUDIO — a pass shape — over
    them."""
    files, _refused = collect_audio_files_checked(paths)
    return files


def scan_paths(paths, banned=None):
    """Hash the audio assets and compare against the
    denylist. Returns {state, scanned, hits, refused}:
    state is FAIL when any file matches OR a symlinked
    directory was refused (item 10 — the scan cannot
    certify a tree it declined to enter), NO_AUDIO when
    nothing was scanned (recorded honestly — the check
    measured nothing), PASS otherwise."""
    banned = BANNED_AUDIO_SHA256 if banned is None \
        else banned
    files, refused = collect_audio_files_checked(paths)
    scanned = []
    hits = []
    unreadable = []
    for f in files:
        try:
            digest = _sha256_file(f)
        except OSError:
            # Round 6: a file the scan cannot read is
            # not a file the scan has cleared — it joins
            # `refused` and the scan FAILs.
            unreadable.append(str(f))
            continue
        scanned.append({"file": str(f), "sha256": digest})
        if digest in banned:
            hits.append({"file": str(f), "sha256": digest,
                         "banned": banned[digest]})
    refused = refused + unreadable
    state = "FAIL" if hits or refused else \
        "PASS" if scanned else "NO_AUDIO"
    return {"state": state, "scanned": scanned,
            "hits": hits, "refused": refused}
