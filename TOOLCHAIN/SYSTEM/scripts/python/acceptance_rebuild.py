"""Rebuild the saved EP2 handoff offline in a disposable directory and compare its pinned sample hash."""
import hashlib, json, shutil, socket, sys, tempfile
from pathlib import Path
from front_common import ROOT
import front_safety as safety
import front_handoff_v2 as handoff

# Document-only baseline; entry-by-entry comparison with the original
# owner-supplied K25 archive is recorded in docs/BASELINES.md.
EXPECTED_SHA256 = '05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4'
EXPECTED_SIZE = 19633404
OWNER_MESSAGE = 'Accept Phase 1 on evidence: the byte-identical offline handoff rebuild plus the 13 passing suites.'
OWNER_INTENT = 'https://app.notion.com/chat?t=40e1da1f5d7b80d9966200a9a9766fef'

def no_network(*args, **kwargs):
    raise RuntimeError('Acceptance rebuild is offline; network access prohibited')

def main():
    socket.socket.connect = no_network
    socket.socket.connect_ex = no_network
    socket.create_connection = no_network
    socket.getaddrinfo = no_network
    with tempfile.TemporaryDirectory(prefix='phase1-handoff-acceptance-') as td:
        base = Path(td)
        project = base/'EP2'
        # The only writes and dry-run grant are in this disposable saved-input copy.
        shutil.copytree(ROOT.parent/'EPISODE_2', project, symlinks=True,
                        ignore=shutil.ignore_patterns('.front-runtime', '__pycache__', '.pytest_cache'))
        safety.new_epoch(project)
        safety.dry_run_check_consent(project, OWNER_MESSAGE, OWNER_INTENT)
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
        print(json.dumps({'status':'PASS', 'comparison':'SHA-256 and size match the pinned document-only baseline',
                          'sha256':actual, 'bytes':EXPECTED_SIZE, 'export_status':result['status'],
                          'gap_count':result['gap_count']}))
    return 0

if __name__ == '__main__':
    sys.exit(main())
