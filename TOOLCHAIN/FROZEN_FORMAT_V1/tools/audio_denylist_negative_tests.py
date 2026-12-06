#!/usr/bin/env python3
"""ROOT-FIX BATCH 2, ITEM 6 — horn-sting hash-ban:
planted-defect proofs (standing rule: every successful
attack becomes a standing test).

The banned two-note "gold motif" sting was banned in
prose (DECISIONS 2026-11-21; FROZEN_FORMAT_V1.md;
channel-taste) and named by SHA-256 in E6's own record —
but nothing hashed an episode's audio against it, so the
file could walk back in under any name. audio_denylist
now denies both recorded forms by content hash, wired
into still_preflight as the audio_denylist layer.

Proofs:
  PROVENANCE: the module's banned set is re-derived from
    the E6 record itself (docs/ledger/task/e6-wildcat/
    scene-sample-record.json, "audio" field) — both
    hashes, the original and the re-leveled copy that
    aired — and must equal it exactly. A denylist that
    drifts from the record fails here.
  PLANTED HIT: a fixture audio file whose hash is placed
    on a (test) denylist is flagged FAIL by the scan —
    the mechanism the production entries ride on. (A file
    cannot be fabricated to a given SHA-256, so the
    planted case plants the fixture's own hash; the
    production hashes are proven by the provenance case.)
  CLEAN PASS: an ordinary audio file scans PASS; an
    empty target set records NO_AUDIO, never a PASS.

Usage: python3 tools/audio_denylist_negative_tests.py
Exit 0 when every expectation holds.
"""
import hashlib
import json
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))

import audio_denylist as ad  # noqa: E402

FAILURES = []


def expect(name, cond, detail=""):
    print(f"{'PASS' if cond else 'FAIL'}  {name}"
          f"{' — ' + detail if detail else ''}")
    if not cond:
        FAILURES.append(name)


# --- Provenance: the denylist IS the E6 record ---------------
record = json.loads(
    (ROOT / "docs/ledger/task/e6-wildcat/"
            "scene-sample-record.json").read_text())


def _strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from _strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from _strings(v)


# The record's "audio" note (inside the pilot iteration
# block) names the sting and both of its hashes.
audio_notes = [s for s in _strings(record)
               if "motif.wav" in s and "SHA-256" in s]
recorded = set()
for note in audio_notes:
    recorded |= set(re.findall(r"\b[0-9a-f]{64}\b", note))
expect("the E6 record names exactly two sting hashes",
       len(recorded) == 2, f"found {len(recorded)}")
expect("the module's banned set equals the record's",
       set(ad.BANNED_AUDIO_SHA256) == recorded,
       f"module={sorted(ad.BANNED_AUDIO_SHA256)} "
       f"record={sorted(recorded)}")

# --- Planted hit + clean pass --------------------------------
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    sting = td / "innocent-name.wav"
    sting.write_bytes(b"fixture sting bytes")
    sting_hash = hashlib.sha256(
        b"fixture sting bytes").hexdigest()
    clean = td / "music-bed.mp3"
    clean.write_bytes(b"ordinary music bytes")

    out = ad.scan_paths([td], banned={sting_hash: "planted"})
    expect("a file whose hash is denied is flagged FAIL",
           out["state"] == "FAIL"
           and out["hits"][0]["sha256"] == sting_hash
           and out["hits"][0]["file"].endswith(
               "innocent-name.wav"), str(out["hits"]))

    out = ad.scan_paths([clean])
    expect("an ordinary audio file scans PASS",
           out["state"] == "PASS"
           and len(out["scanned"]) == 1
           and not out["hits"], str(out))

    out = ad.scan_paths([td / "empty-dir"])
    expect("no audio assets record NO_AUDIO, never a PASS",
           out["state"] == "NO_AUDIO"
           and not out["scanned"], str(out))

    # --- ROUND-3 P7: selection by role/content -----------
    # The banned bytes under a non-audio suffix, in a
    # walked directory: the extension gate let them pass
    # unhashed (NO_AUDIO). Each renamed form must FAIL.
    for suffix in (".wma", ".caf", ".mp4"):
        renamed = td / f"renamed{suffix}"
        renamed.write_bytes(b"fixture sting bytes")
        out = ad.scan_paths([td],
                            banned={sting_hash: "planted"})
        expect(f"P7: banned bytes renamed '{suffix}' in "
               f"a walked dir FAIL",
               out["state"] == "FAIL"
               and any(h["file"].endswith(f"renamed{suffix}")
                       for h in out["hits"]), str(out["hits"]))
        renamed.unlink()

    # WAV-magic bytes under a text suffix: the magic
    # sniff, not the name, decides.
    wav_bytes = (b"RIFF" + (36).to_bytes(4, "little")
                 + b"WAVE" + b"fmt fixture sting")
    wav_hash = hashlib.sha256(wav_bytes).hexdigest()
    disguised = td / "notes.txt"
    disguised.write_bytes(wav_bytes)
    out = ad.scan_paths([td], banned={wav_hash: "planted"})
    expect("P7: RIFF/WAVE bytes named '.txt' are hashed "
           "and FAIL when banned",
           out["state"] == "FAIL"
           and out["hits"][0]["file"].endswith("notes.txt"),
           str(out["hits"]))
    disguised.unlink()

    # A benign text file is not audio and is not scanned.
    plain = td / "readme.txt"
    plain.write_bytes(b"just production notes\n")
    out = ad.scan_paths([td / "readme.txt"],
                        banned={sting_hash: "planted"})
    expect("P7 control: an explicitly passed file is "
           "hashed by designation (role), and benign "
           "content passes",
           out["state"] == "PASS"
           and len(out["scanned"]) == 1, str(out))
    plain.unlink()

    # A walked directory holding only a benign text file
    # scans nothing: the sniff does not invent audio.
    walk_dir = td / "walk"
    walk_dir.mkdir()
    (walk_dir / "notes.txt").write_bytes(
        b"just production notes\n")
    out = ad.scan_paths([walk_dir],
                        banned={sting_hash: "planted"})
    expect("P7 control: a benign text file in a walked "
           "dir is not scanned (NO_AUDIO)",
           out["state"] == "NO_AUDIO"
           and not out["scanned"], str(out))

    # An explicitly passed banned file under ANY suffix
    # is hashed (audio role by designation).
    explicit = td / "sting.bin"
    explicit.write_bytes(b"fixture sting bytes")
    out = ad.scan_paths([explicit],
                        banned={sting_hash: "planted"})
    expect("P7: an explicitly passed banned file FAILs "
           "whatever its suffix",
           out["state"] == "FAIL"
           and out["hits"][0]["file"].endswith("sting.bin"),
           str(out["hits"]))

    # --- Verification round 2, item 10: a symlinked
    # directory inside a walked tree. Path.rglob never
    # descended into it, so audio behind a directory
    # symlink was never hashed. The walk now REFUSES a
    # symlinked audio directory outright (fail closed):
    # the scan reports FAIL and names the refused dir,
    # even when every reachable file is benign.
    import os as _os
    link_root = td / "linked"
    link_root.mkdir()
    real_dir = td / "real-audio"
    real_dir.mkdir()
    (real_dir / "sting.wav").write_bytes(
        b"fixture sting bytes")
    _os.symlink(real_dir, link_root / "audio")
    out = ad.scan_paths([link_root],
                        banned={sting_hash: "planted"})
    expect("item 10: a symlinked audio directory is "
           "REFUSED (state FAIL, the dir named) — the "
           "banned bytes behind it are never silently "
           "unscanned",
           out["state"] == "FAIL"
           and out["refused"]
           and out["refused"][0].endswith("audio"),
           str(out))
    out = ad.scan_paths([real_dir],
                        banned={sting_hash: "planted"})
    expect("item 10 control: the same directory walked "
           "directly still FAILs on the banned hash "
           "itself", out["state"] == "FAIL"
           and len(out["hits"]) == 1, str(out["hits"]))

    # --- Round 6 (re-attack A class 8): a banned file
    # inside an UNREADABLE directory. os.walk's default
    # error handling discarded the failed listing, so
    # the scan recorded PASS over the visible files
    # alone. The walk now reports the entry as refused
    # and the scan FAILs. Permissions do not bind root,
    # so when this suite runs as root the scan is
    # executed as the unprivileged nobody user through
    # setpriv; where neither is possible the case is
    # skipped with a printed note (CI runs unprivileged
    # and exercises it directly).
    import os as _os2
    import subprocess as _sp
    hidden_root = td / "perm-tree"
    hidden = hidden_root / "hidden"
    hidden.mkdir(parents=True)
    (hidden / "sting.wav").write_bytes(
        b"fixture sting bytes")
    (hidden_root / "ok.wav").write_bytes(
        b"ordinary music bytes")
    _os2.chmod(hidden_root, 0o755)
    _os2.chmod(hidden, 0o000)
    try:
        if _os2.geteuid() != 0:
            out = ad.scan_paths(
                [hidden_root],
                banned={sting_hash: "planted"})
            expect("round 6: a banned file inside an "
                   "unreadable directory FAILs the scan "
                   "(never a silent PASS)",
                   out["state"] == "FAIL"
                   and bool(out["refused"]), str(out))
        elif Path("/usr/bin/setpriv").is_file():
            # nobody cannot traverse the home tree, so
            # the whole fixture (tree, runner, and a copy
            # of the module under test) is built under
            # /tmp for this branch.
            import tempfile as _tf
            with _tf.TemporaryDirectory(dir="/tmp") as wd:
                wd = Path(wd)
                _os2.chmod(wd, 0o755)
                tree = wd / "perm-tree"
                hid = tree / "hidden"
                hid.mkdir(parents=True)
                (hid / "sting.wav").write_bytes(
                    b"fixture sting bytes")
                (tree / "ok.wav").write_bytes(
                    b"ordinary music bytes")
                _os2.chmod(tree, 0o755)
                _os2.chmod(hid, 0o000)
                mod_copy = wd / "ad_copy.py"
                mod_copy.write_bytes(
                    Path(ad.__file__).read_bytes())
                _os2.chmod(mod_copy, 0o644)
                runner = wd / "r6_runner.py"
                runner.write_text(
                    "import sys\n"
                    "sys.path.insert(0, sys.argv[3])\n"
                    "import ad_copy as ad\n"
                    "out = ad.scan_paths([sys.argv[1]], "
                    "banned={sys.argv[2]: 'planted'})\n"
                    "print(out['state'], "
                    "len(out['refused']))\n")
                _os2.chmod(runner, 0o644)
                try:
                    proc = _sp.run(
                        ["/usr/bin/setpriv",
                         "--reuid=nobody",
                         "--regid=nogroup",
                         "--clear-groups",
                         sys.executable, "-B",
                         str(runner), str(tree),
                         sting_hash, str(wd)],
                        capture_output=True, text=True)
                    expect("round 6: a banned file inside "
                           "an unreadable directory FAILs "
                           "the scan (run as nobody; "
                           "never a silent PASS)",
                           proc.stdout.startswith("FAIL"),
                           proc.stdout
                           + proc.stderr[:200])
                finally:
                    _os2.chmod(hid, 0o755)
        else:
            print("SKIP  round 6 unreadable-directory "
                  "case: running as root without setpriv "
                  "— permissions cannot be exercised "
                  "here; CI (unprivileged) runs it")
    finally:
        _os2.chmod(hidden, 0o755)

print()
if FAILURES:
    print(f"{len(FAILURES)} expectation(s) FAILED")
    sys.exit(1)
# Round 8 (re-attack 3, NV-7): the walk classifies by
# content, not name, and an entry it cannot classify is
# refused — never skipped. Two shapes: (a) a dangling
# symlink (an entry that is not a file and cannot be
# opened) escaped because the walk only collected
# is_file() entries; (b) an UNREADABLE file with a
# non-media extension escaped because _sniffs_audio
# swallowed the read error into False. Controls: a
# readable non-audio file with a non-media name still
# skips cleanly, and the real-tree scans above stay
# clean.
import os as _os_r8
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    _r8_wav = (b'RIFF' + (36).to_bytes(4, 'little')
               + b'WAVEfmt ' + b'\x00' * 16)
    (td / 'ok.txt').write_text('a readable note')
    (td / 'voice.wav').write_bytes(_r8_wav)
    _os_r8.symlink(td / 'missing-target.bin',
                   td / 'dangling.txt')
    out = ad.scan_paths([td])
    expect('a dangling symlink in the tree is refused, '
           'not skipped (round 8 NV-7)',
           out['state'] != 'PASS'
           and any('dangling' in r
                   for r in out['refused']), str(out))
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    (td / 'ok.txt').write_text('a readable note')
    out = ad.scan_paths([td])
    expect('a readable non-audio tree still scans '
           'clean (round 8 control)',
           out['refused'] == [], str(out))
if hasattr(_os_r8, 'geteuid') and _os_r8.geteuid() != 0:
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        bad = td / 'hidden.txt'
        bad.write_bytes(_r8_wav)
        bad.chmod(0)
        try:
            out = ad.scan_paths([td])
            expect('an unreadable non-media file is '
                   'refused, never skipped (round 8 '
                   'NV-7)',
                   out['state'] != 'PASS'
                   and out['refused'], str(out))
        finally:
            bad.chmod(0o644)

print("all audio-denylist expectations hold")
