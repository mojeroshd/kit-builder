"""Offline, opt-in project authority diagnostics; no approvals are created.

Local consent is cooperative, not authentication. Callers must supply the actual
owner decision and still obey all existing action-specific and platform gates.
Checkpoint verification restores only into a disposable isolated directory.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import zipfile

_REPO = Path(__file__).resolve().parents[1]
_NATIVE = _REPO / 'TOOLCHAIN/SYSTEM/scripts/python'
if str(_NATIVE) not in sys.path:
    sys.path.insert(0, str(_NATIVE))
import current_consent
import front_route
import front_safety

class ProjectAuthority:
    """One fail-closed inspection of consent, checkpoint and v3.1 route targets."""
    def __init__(self, project):
        self.project = Path(project).resolve()

    def inspect(self, proof, expected, standing_decision, checkpoint, routes, *, mode='dispatch', research_db=None, stage=None):
        if stage not in (None, 'pre_audio'):
            raise ValueError('Unknown authority stage')
        root, project = current_consent.project(self.project, True)
        if root.resolve() != self.project:
            raise ValueError('Project root must be explicit')
        consent_reference = current_consent.verify(proof, expected, root, mode)
        grant = front_safety.require_consent(root)
        keys = ('owner_message', 'intent_ref', 'quota_units')
        if not isinstance(standing_decision, dict) or set(standing_decision) != set(keys) or any(type(standing_decision[k]) is not type(grant[k]) or standing_decision[k] != grant[k] for k in keys):
            raise ValueError('Standing decision does not match the existing scoped project grant; re-record only actual owner intent')
        if not isinstance(routes, list) or not routes:
            raise ValueError('At least one front route command required')
        for command in routes:
            if not isinstance(command, str) or not command.startswith('python3 -B TOOLCHAIN/run.py front '):
                raise ValueError('Expected documented front command')
            missing = front_route.resolve_command(command)
            if missing:
                raise ValueError('Invalid or unresolved route: ' + ', '.join(missing))
        # Snapshot the two archive inputs before invoking native validation. Never
        # restore to the real project or the operator's channel directory.
        with tempfile.TemporaryDirectory(prefix='project-authority-') as td:
            temp = Path(td).resolve()
            archive = temp / 'checkpoint.zip'
            shutil.copyfile(checkpoint, archive)
            db = None
            if research_db is not None:
                db = temp / 'research.zip'; shutil.copyfile(research_db, db)
            digest = hashlib.sha256(archive.read_bytes()).hexdigest()
            env = os.environ.copy()
            env['LEDGER_CHANNEL_DIR'] = str(temp / 'channel')
            env['PYTHONDONTWRITEBYTECODE'] = '1'
            program = '''import json,sys\nfrom pathlib import Path\nimport front_safety,current_consent\nr=front_safety.restore(sys.argv[1],sys.argv[2],research_db=sys.argv[3] or None)\n_,p=current_consent.project(Path(sys.argv[2]),True)\nprint(json.dumps({'restore':r,'project_id':p['authorization_origin']['project_id'],'run_key':p['run_key']}))'''
            env['PYTHONPATH'] = str(_NATIVE) + os.pathsep + env.get('PYTHONPATH', '')
            proc = subprocess.run([sys.executable, '-B', '-c', program, str(archive), str(temp/'restored'), str(db) if db else ''], env=env, text=True, capture_output=True, timeout=120)
            if proc.returncode:
                raise ValueError('Native isolated checkpoint verification failed: ' + proc.stderr[-1500:])
            try:
                result = json.loads(proc.stdout)
            except (ValueError, TypeError) as e:
                raise ValueError('Native checkpoint verifier produced invalid output') from e
            restored = result['restore']
            if result['project_id'] != project['authorization_origin']['project_id'] or result['run_key'] != project['run_key']:
                raise ValueError('Checkpoint belongs to a different project')
            if restored.get('status') != 'PASS':
                raise ValueError('Native checkpoint verification did not pass')
            master = 'verified'
            if stage == 'pre_audio':
                # Examine only the exact snapshot whose native restore verified all
                # members and hashes, plus the current project. No missing key is
                # interpreted as evidence of an absent master.
                with zipfile.ZipFile(archive) as z:
                    manifest = json.loads(z.read('CHECKPOINT_MANIFEST.json'))
                if (manifest.get('front_policy') != 'timeledger.front.v31'
                    or manifest.get('stage') not in ('init', 'research', 'draft', 'review', 'manual')
                    or 'master_audio' not in manifest or manifest['master_audio'] is not None
                    or 'embedded_master' not in manifest or manifest['embedded_master'] is not None):
                    raise ValueError('Pre-audio requires an explicit master-free early front checkpoint')
                def later_record(rel):
                    name = rel.lower(); parts = name.split('/'); base = parts[-1]
                    return (base == 'narration_master.wav' or base.endswith(('.text-lock.json', '.listen-lock.json'))
                            or base in ('audio-lock.json', 'listening_checkpoints.json', 'narration_export.json', 'narration.wav')
                            or any(x.startswith('v31-text-approval-') or x in ('v31-listening-reviews', 'v31-listening-receipts', 'owner-listening') for x in parts))
                names = [n[8:] for n in manifest['files'] if n.startswith('PROJECT/')]
                if any(later_record(n) for n in names):
                    raise ValueError('Pre-audio refused: checkpoint contains master, Text Lock or listening record')
                for p in root.rglob('*'):
                    if p.is_symlink():
                        raise ValueError('Pre-audio refused: linked project entry')
                    if p.is_file() and later_record(p.relative_to(root).as_posix()):
                        raise ValueError('Pre-audio refused: current project contains master, Text Lock or listening record')
                archived_project = current_consent.read(temp/'restored/PROJECT.json')
                for candidate in (project, archived_project):
                    authoritative = candidate.get('authoritative', {})
                    if not isinstance(authoritative, dict) or authoritative.get('script'):
                        raise ValueError('Pre-audio refused: authoritative locked script present or invalid')
                master = 'absent (pre-audio)'
            elif ', embedded master audio verified' not in restored.get('line', ''):
                raise ValueError('Checkpoint lacks a verified recognized embedded master')
            # A checkpoint may carry its recorded project-bound consent (F2), in
            # which case the isolated restore truthfully reports it retained; a
            # checkpoint without one reports that fresh consent is required.
            # Either way this diagnostic grants nothing by itself.
            if 'REQUIRED;' in restored.get('fresh_consent', ''):
                grant_status = 'required after restore'
            elif 'RETAINED;' in restored.get('fresh_consent', ''):
                grant_status = 'retained from checkpoint'
            else:
                raise ValueError('Unexpected isolated restore grant status')
        return {'project_id':project['authorization_origin']['project_id'], 'consent_reference':consent_reference, 'checkpoint':{'sha256':digest,'master':master,'research_db_files':restored['research_db_files'],'fresh_consent':grant_status}, 'routes':routes[:], 'scope':'Offline cooperative diagnostics only; no approval, provider, media acceptance or operation is granted.'}
