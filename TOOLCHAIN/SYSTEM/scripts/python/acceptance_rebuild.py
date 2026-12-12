"""Rebuild the saved EP2 handoff offline in a disposable directory and compare its pinned sample hash."""
import argparse, hashlib, json, shutil, socket, sys, tempfile
from pathlib import Path
from front_common import ROOT
import front_safety as safety
import front_handoff_v2 as handoff

# Document-only baseline; entry-by-entry comparison with the original
# owner-supplied K25 archive is recorded in docs/BASELINES.md.
# Re-pinned 2026-12-02 (v2.12 item 2): the exporter's generated
# README gained the visual_intent schema explanation after the
# K25 pin; an entry-by-entry diff of the rebuilt archive against
# K25 shows only README.md and manifest.json (its README hash)
# differ — the other 34 entries are byte-identical and the size
# is unchanged. The drift is the deliberate template change, so
# the pin moves to the verified current output.
# Re-pinned again 2026-12-02 (v2.12 item 6): the voice-ceiling
# change deliberately edited producer sources (front_text.py,
# front_audio.py), which the manifest fingerprints. An
# entry-by-entry diff of the rebuilt archive against the
# item-2 output shows only manifest.json differs, and within
# it only input_fingerprint and producer/source_sha256 — the
# other 35 entries are byte-identical and the size is
# unchanged. The drift is the deliberate source change, so
# the pin moves to the verified current output.
# Re-pinned 2026-12-11 (era deletion family 3): deleting the
# legacy two-part TTS split deliberately edited producer
# sources (front_text.py, front_audio.py), which the manifest
# fingerprints. Verified entry-by-entry against K25: 34 of 36
# entries byte-identical (README.md + manifest.json differ,
# as at the item-2 pin), size unchanged, fingerprint matches.
# Re-pinned 2026-12-12 (two-part narration, owner ruling):
# producer sources changed again; manifest fingerprint only.
EXPECTED_SHA256 = 'fccab98b2970a6e95e853f60fe31f068b9bfdc6bcd7fd02fa0bdd7ea8790a648'
EXPECTED_SIZE = 19633404
OWNER_MESSAGE = 'Accept Phase 1 on evidence: the byte-identical offline handoff rebuild plus the 13 passing suites.'
OWNER_INTENT = 'https://app.notion.com/chat?t=40e1da1f5d7b80d9966200a9a9766fef'

def no_network(*args, **kwargs):
    raise RuntimeError('Acceptance rebuild is offline; network access prohibited')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Write a verified release ZIP and comparison evidence to a new directory")
    args = parser.parse_args()
    socket.socket.connect = no_network
    socket.socket.connect_ex = no_network
    socket.create_connection = no_network
    socket.getaddrinfo = no_network
    with tempfile.TemporaryDirectory(prefix='phase1-handoff-acceptance-') as td:
        base = Path(td)
        project = base/'EP2'
        # The only writes and dry-run grant are in this disposable saved-input copy.
        sys.path.insert(0, str(ROOT/'tests'))
        from fixture_support import FIXTURES, copy_project, frozen_ep2_research
        copy_project('ep2', project)
        # EP2 predates the episode-state record system; the
        # disposable copy declares that through the stage
        # gate's own legacy path (v2.12 item 2), like the
        # dry-run grant below — a write to the copy only.
        (project/'legacy-no-record.json').write_text(json.dumps(
            {'episode': 'EP2',
             'reason': 'Historical fixture episode; predates the episode-state record system.'}))
        safety.new_epoch(project)
        safety.dry_run_check_consent(project, OWNER_MESSAGE, OWNER_INTENT)
        # Reproduce the approved historical producer only, never admit this
        # historical verifier to an ordinary project or provider operation.
        with frozen_ep2_research(project):
            doctor = safety.doctor(project)
            if doctor['status'] != 'DRY_RUN_CHECK_PASS':
                raise ValueError('Offline handoff doctor blocked: ' + json.dumps(doctor['missing']))
            current = safety.project(project)
            result = handoff.export(project, base/'output', current['front_handoff_ledger']['file'])
        archive = Path(result['archive'])
        digest = hashlib.sha256()
        with archive.open('rb') as f:
            for chunk in iter(lambda: f.read(1024*1024), b''):
                digest.update(chunk)
        actual = digest.hexdigest()
        if archive.stat().st_size != EXPECTED_SIZE or actual != EXPECTED_SHA256 or result['zip_sha256'] != actual:
            raise ValueError('Offline EP2 handoff differs from the pinned document-only baseline SHA-256/size')
        from handoff_history import compare
        history = compare(FIXTURES/'handoffs/EP2_HANDOFF_K25.zip', archive,
                          current['front_handoff_ledger']['file'])
        if args.out:
            args.out.mkdir(parents=True, exist_ok=False)
            shutil.copyfile(archive, args.out/'EP2_HANDOFF_v2.zip')
            (args.out/'CHECKSUMS.sha256').write_text(actual + '  EP2_HANDOFF_v2.zip\n')
            (args.out/'K25_COMPARISON.json').write_text(json.dumps(history, indent=2) + '\n')
        print(json.dumps({'status':'PASS', 'comparison':'SHA-256 and size match the pinned document-only baseline',
                          'sha256':actual, 'bytes':EXPECTED_SIZE, 'export_status':result['status'],
                          'gap_count':result['gap_count'], 'historical_comparison':history['status'],
                          'historical_identical_entries':sum(row['byte_identical'] for row in history['entries'])}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
