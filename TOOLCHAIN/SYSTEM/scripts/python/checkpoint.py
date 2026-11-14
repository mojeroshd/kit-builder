"""Reset-resilient checkpoint bundles of irreplaceable project state.

create  : zip + CHECKPOINT_MANIFEST.json (SHA-256 of every file). Excludes rebuildable
          content (runtimes, node_modules, caches, .work, role trees and renders) and the
          legacy master WAV (only its SHA-256/duration are recorded); front projects
          include their recognized master WAVs. Keeps the latest N per episode.
restore : verifies every hash (and the master WAV if supplied), refuses on any mismatch,
          restores files and prints the compact status line.
Storage : keep the zip in the sandbox or GitHub only; local store LEDGER_CHECKPOINT_DIR.
"""
from __future__ import annotations
import argparse, contextlib, datetime, hashlib, io, json, os, re, shutil, sys, tempfile, zipfile
from pathlib import Path
import workflow_state as W
import runlog

SCHEMA = 'ledger.checkpoint.v1'
EXCLUDE_DIRS = {'node_modules', '.work', '.build', '.cache', 'cache', '__pycache__', '.pytest_cache', '.git', 'dist', 'build',
                '.runtime', 'runtime', '.remotion', 'AI1_Research_Agent', 'AI2_Pipeline_Agent', '.audioflow-cache', 'tmp', '.tmp'}
EXCLUDE_EXT = {'.pyc'}
KEEP_OUT = ('out/owner-listening/', 'out/render-receipts/', 'out/render-launch/', 'out/render-transactions/')          # receipts inside out/ that are irreplaceable
FRONT_MASTERS = ('audio/owner/narration_master.wav', 'OWNER_AUDIO/narration_master.wav', 'FRONT/AUTO_AUDIO/narration_master.wav')
STAGES = ('research', 'text-lock', 'audio', 'scenes', 'opening-sample', 'candidate', 'manual')


def store_dir():
    return Path(os.environ.get('LEDGER_CHECKPOINT_DIR', str(W.kit_workspace()/'TimeLedger_CHECKPOINTS')))

def _included(rel):
    parts = rel.split('/')
    if parts[-1].startswith('CHECKPOINT_') and parts[-1].endswith('.zip'): return False
    if any(p in EXCLUDE_DIRS for p in parts[:-1]): return False
    if Path(rel).suffix.lower() in EXCLUDE_EXT or Path(rel).name=='narration_master.wav': return False
    if '/out/' in '/' + rel or rel.startswith('out/'):
        return any(k in rel for k in KEEP_OUT) or (Path(rel).name.startswith('GATE_') and Path(rel).suffix=='.json')
    if '/public/audio/' in '/' + rel: return False
    return True

def episode_name(project):
    p = Path(project)
    for f in ('PROJECT.json',):
        if (p / f).is_file():
            try:
                d = json.loads((p / f).read_text()); k = d.get('run_key') or d.get('project_id')
                if isinstance(k, str) and k: return re.sub(r'[^A-Za-z0-9_-]+', '-', k)
            except ValueError: pass
    return re.sub(r'[^A-Za-z0-9_-]+', '-', p.name)

def collect(project):
    from checkpoint_safety import private, screen_bytes
    project = Path(project).resolve(); files = {}; skipped = []
    for p in sorted(project.rglob('*')):
        if not p.is_file() or p.is_symlink(): continue
        rel = p.relative_to(project).as_posix()
        front_master = (project / 'FRONT').is_dir() and rel in FRONT_MASTERS
        if not _included(rel) and not front_master: skipped.append(rel); continue
        if private(rel): skipped.append(rel); continue
        raw = p.read_bytes()
        screen_bytes(rel, raw)          # refuses credential fields in JSON
        files['PROJECT/' + rel] = raw
    cdir = W.channel_dir()
    if cdir.is_dir():
        for p in sorted(cdir.glob('*.json')):
            raw=p.read_bytes(); screen_bytes(p.name,raw); files['CHANNEL/' + p.name] = raw
    return files, skipped

def create(project, stage, store=None):
    project = Path(project).resolve()
    if stage not in STAGES: raise ValueError('stage must be one of ' + ', '.join(STAGES))
    v = W.verify(project)
    # No consent/acceptance/stage-consistency gate: preserve discrepancies for repair.
    # Restore still verifies every archive hash and never repairs state implicitly.
    files, skipped = collect(project)
    try:st = W.read(project) or {}
    except (ValueError,OSError):st = {}  # Raw corrupt state is preserved in the archive, never repaired.
    extra = st.get('extra', {})
    episode = episode_name(project)
    manifest = {'schema': SCHEMA, 'episode': episode, 'stage': stage, 'created_at': W.now(), 'project_dir_name': project.name,
                'state': st.get('state'), 'state_consistency_at_capture': v, 'files': {n: hashlib.sha256(b).hexdigest() for n, b in sorted(files.items())},
                'master_audio': ({'sha256': extra['master_sha256'], 'duration_seconds': extra.get('master_duration_seconds'),
                                  'restore_to': ['audio/owner/narration_master.wav', extra.get('host', '04_REMOTION_EPISODE') + '/public/audio/narration.wav']}
                                 if extra.get('master_sha256') else None),
                'excluded_rebuildable_count': len(skipped)}
    if (project / 'FRONT').is_dir(): manifest['front_policy'] = True
    try: manifest['kit_release'] = json.loads((Path(__file__).resolve().parents[3] / 'RELEASE.json').read_text()).get('release')
    except (OSError, ValueError): manifest['kit_release'] = 'unknown'
    store = Path(store) if store else store_dir(); store.mkdir(parents=True, exist_ok=True)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    name = 'CHECKPOINT_%s_%s_%s.zip' % (episode, stage, stamp)
    out = store / name; tmp = store / ('.' + name + '.tmp')
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for n, b in sorted(files.items()):
            info = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED; z.writestr(info, b)
        z.writestr(zipfile.ZipInfo('CHECKPOINT_MANIFEST.json', date_time=(2026, 1, 1, 0, 0, 0)), json.dumps(manifest, indent=2, ensure_ascii=False) + '\n')
    os.replace(tmp, out)
    pol = W.policy().get('checkpoint', {}); keep = int(pol.get('keep_latest', 2)); limit = float(pol.get('attach_cap_mb',pol.get('size_warning_mb',20)))
    mine = sorted(store.glob('CHECKPOINT_%s_*.zip' % episode), key=lambda p: p.name.rsplit('_', 1)[-1])
    removed = [p.name for p in mine[:-keep]] if keep > 0 else []
    for p in mine[:-keep] if keep > 0 else []: p.unlink()
    size_mb = out.stat().st_size / 1e6
    res = {'status': 'PASS', 'zip': str(out), 'name': name, 'size_mb': round(size_mb, 2), 'files': len(files), 'removed_old': removed}
    if size_mb > limit:
        big = sorted(((len(b), n) for n, b in files.items()), reverse=True)[:8]
        res.update({'status': 'CREATED_OVERSIZE', 'attachable': False, 'sha256': hashlib.sha256(out.read_bytes()).hexdigest(), 'largest_files': [{'file': n, 'mb': round(s / 1e6, 2)} for s, n in big]})
        res['line'] = 'CHECKPOINT CREATED_OVERSIZE (%.1f MB > %.0f MB): saved and hashed; use separate handoff; largest: %s' % (size_mb, limit, ', '.join('%s %.1fMB' % (n, s / 1e6) for s, n in big[:3]))
    else:
        res['line'] = 'Checkpoint saved: %s (%.2f MB). Persist finished work in GitHub; do not store project files or handoffs elsewhere (keep latest %d locally).' % (name, size_mb, keep)
    return res

def restore_script_binding(data):
    """Recover only a checkpoint-proven locked script, before destination writes.
    The narration export is a locator, never a replacement for native Text Lock
    validation. Research/legacy checkpoints without this contract stay unchanged.
    """
    project_key='PROJECT/PROJECT.json';export_key='PROJECT/AUDIO_HANDOFF/NARRATION_EXPORT.json'
    if project_key not in data:return None
    def pairs(items):
        result={}
        for key,value in items:
            if key in result:raise ValueError('duplicate JSON key')
            result[key]=value
        return result
    def parsed(raw):return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda _:(_ for _ in ()).throw(ValueError('nonfinite JSON')))
    def raw(rel):
        if not isinstance(rel,str) or not rel or '\\' in rel or Path(rel).is_absolute() or any(x in ('','.','..') for x in rel.split('/')):raise ValueError('unsafe checkpoint script evidence path')
        key='PROJECT/'+rel
        if key not in data:raise ValueError('missing checkpoint script evidence: '+rel)
        return data[key]
    try:
        c=parsed(data[project_key])
        if c.get('routine_consent_policy')!='ledger.routine-consent.v1' and c.get('front_gate_model')!='v31':return None
        if export_key not in data:
            if c.get('routine_consent_policy')!='ledger.routine-consent.v1':return None  # v3.1 binding is attempted only with an export.
            if (c.get('authoritative') or {}).get('script'):raise ValueError('bound locked script needs its original narration export')
            return None  # Early research/text drafting checkpoint: no lock/export yet.
        export=parsed(data[export_key])
        if export.get('schema')!='ledger.narration-export.v1':raise ValueError('unknown narration export schema')
        rel=export['script_file'];script_raw=raw(rel);script_sha=hashlib.sha256(script_raw).hexdigest()
        if script_sha!=export['script_sha256']:raise ValueError('narration export/script hash mismatch')
        lock_rel=Path(rel).with_suffix('.text-lock.json').as_posix();lock_raw=raw(lock_rel);lock=parsed(lock_raw)
        if hashlib.sha256(lock_raw).hexdigest()!=export['text_lock']['text_lock_sha256']:raise ValueError('narration export/Text Lock hash mismatch')
        if export['text_lock'].get('state')!='TEXT_LOCKED' or export['text_lock'].get('spoken_sha256')!=lock.get('spoken_sha256') or export['text_lock'].get('text_lock_file')!=Path(lock_rel).name:raise ValueError('narration export/Text Lock identity mismatch')
        authority=c.get('authoritative',{})
        if not isinstance(authority,dict):raise ValueError('invalid authoritative object')
        expected={'file':rel,'sha256':script_sha}
        if 'script' in authority and authority['script']!=expected:raise ValueError('existing authoritative script conflicts with checkpoint-proven locked script')
        evidence={rel:script_raw,lock_rel:lock_raw}
        audit=lock['audit']['file']
        if not isinstance(audit,str) or not audit:raise ValueError('missing Text Lock audit locator')
        # Check audit itself BEFORE joining; normalizing away .. must not make it safe.
        if '\\' in audit or Path(audit).is_absolute() or any(x in ('','.','..') for x in audit.split('/')):raise ValueError('unsafe Text Lock audit locator')
        audit_rel=(Path(rel).parent/audit).as_posix();evidence[audit_rel]=raw(audit_rel)
        if 'duration_plan_sha256' in lock:
            plan_rel=Path(rel).with_suffix('.duration-plan.json').as_posix();evidence[plan_rel]=raw(plan_rel)
        from audioflow.owner_audio import _verify_text_lock
        with tempfile.TemporaryDirectory(prefix='ledger-restore-text-lock-') as td:
            for name,value in evidence.items():
                out=Path(td)/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(value)
            _verify_text_lock(Path(td)/rel)  # Full unchanged parser/audit/duration verifier; read only.
        inputs=c.get('inputs',[])
        if not isinstance(inputs,list) or any(not isinstance(x,str) for x in inputs):raise ValueError('invalid production input list')
        changed='script' not in authority or rel not in inputs
        if changed:
            c['authoritative']={**authority,'script':expected}
            c['inputs']=[*inputs,*([rel] if rel not in inputs else [])]
            data[project_key]=(json.dumps(c,ensure_ascii=False,indent=2)+'\n').encode()
        return {'status':'REESTABLISHED' if changed else 'VERIFIED_UNCHANGED','file':rel,'sha256':script_sha,'text_lock_sha256':hashlib.sha256(lock_raw).hexdigest(),'verification':'native Text Lock including original audit and bound duration plan; no renewal','declared_production_input':True}
    except (ValueError,OSError,KeyError,TypeError,AttributeError) as exc:
        raise runlog.RestoreConflict('RESTORE REFUSED: authoritative locked script cannot be verified: '+str(exc)) from exc

def restore(zpath, into=None, audio=None, overwrite=False):
    zpath = Path(zpath)
    archive_bytes=zpath.read_bytes()
    checkpoint_sha256=hashlib.sha256(archive_bytes).hexdigest()
    with zipfile.ZipFile(io.BytesIO(archive_bytes)) as z:
        names = z.namelist()
        if len(names) != len(set(names)): raise ValueError('RESTORE REFUSED: duplicate entries in checkpoint')
        if 'CHECKPOINT_MANIFEST.json' not in names: raise ValueError('RESTORE REFUSED: CHECKPOINT_MANIFEST.json missing')
        m = json.loads(z.read('CHECKPOINT_MANIFEST.json'))
        if m.get('schema') != SCHEMA: raise ValueError('RESTORE REFUSED: unknown checkpoint schema')
        listed = set(m['files']); present = set(names) - {'CHECKPOINT_MANIFEST.json'}
        if listed != present: raise ValueError('RESTORE REFUSED: entries differ from manifest: ' + ', '.join(sorted(listed ^ present))[:300])
        data = {}
        for n in sorted(listed):
            if '\\' in n or n.startswith('/') or '..' in n.split('/') or any(x in ('','.','..') for x in n.split('/')) or not (n.startswith('PROJECT/') or n.startswith('CHANNEL/')): raise ValueError('RESTORE REFUSED: unsafe path ' + n)
            b = z.read(n)
            if hashlib.sha256(b).hexdigest() != m['files'][n]: raise ValueError('RESTORE REFUSED: hash mismatch for ' + n + ' (checkpoint tampered or corrupted)')
            data[n] = b
    audio_bytes_sha = None
    if audio:
        if not m.get('master_audio'): raise ValueError('RESTORE REFUSED: checkpoint has no master audio binding')
        audio_bytes_sha = W.sha_file(audio)
        if audio_bytes_sha != m['master_audio']['sha256']: raise ValueError('RESTORE REFUSED: narration_master.wav SHA-256 differs from checkpoint (wrong or modified audio)')
        for rel in m['master_audio'].get('restore_to',[]):
            key = 'PROJECT/' + rel
            if key in data and m['files'][key] != audio_bytes_sha: raise ValueError('RESTORE REFUSED: supplied audio conflicts with embedded checkpoint file')
    dirname=m.get('project_dir_name')
    if not isinstance(dirname,str) or not dirname or Path(dirname).name!=dirname or dirname in ('.','..') or '\\' in dirname:raise ValueError('RESTORE REFUSED: unsafe project name')
    target = Path(into) if into else store_dir().parent / dirname
    def safe_dest(base,rel):
        if not isinstance(rel,str) or '\\' in rel or Path(rel).is_absolute() or any(x in ('','.','..') for x in rel.split('/')):raise ValueError('RESTORE REFUSED: unsafe destination')
        base=Path(base).resolve();dest=base/rel
        if any(p.is_symlink() for p in (dest,*dest.parents) if p.is_relative_to(base)):raise ValueError('RESTORE REFUSED: symlink destination')
        return dest
    guard=runlog.project_lock(target) if target.is_dir() else contextlib.nullcontext()
    with guard:
        nonempty=target.exists() and any(target.iterdir())
        for n in data:
            safe_dest(target,n[8:]) if n.startswith('PROJECT/') else safe_dest(W.channel_dir(),n[8:])
        if m.get('master_audio'):
            for rel in m['master_audio'].get('restore_to',[]):safe_dest(target,rel)
        if target.exists() and any(target.iterdir()) and not overwrite:
            raise ValueError('RESTORE REFUSED: target %s is not empty (use --overwrite to replace files from the checkpoint)' % target)
        merged=None;merge_detail=None
        log=safe_dest(target,'runlog.jsonl')
        checkpoint_log=data.get('PROJECT/runlog.jsonl',b'')
        # Validate even empty-target input; valid empty restores retain exact v30.2.1 bytes.
        runlog.restore_records(checkpoint_log)
        script_binding=restore_script_binding(data)
        if nonempty:
            try:current=log.read_bytes() if log.exists() else b''
            except OSError as exc:raise runlog.RestoreConflict('RESTORE REFUSED: unreadable existing runlog') from exc
            merged,merge_detail=runlog.merge_restore_log(checkpoint_log,current,checkpoint_sha256)
        for n, b in data.items():
            if n=='PROJECT/runlog.jsonl' and merged is not None: continue
            if n.startswith('PROJECT/'): dest = target / n[len('PROJECT/'):]
            else:
                dest = W.channel_dir() / n[len('CHANNEL/'):]
                if dest.exists() and dest.read_bytes() != b and not overwrite: continue   # keep newer channel edits
            dest.parent.mkdir(parents=True, exist_ok=True); W.atomic_write(dest, b)
        if audio:
            for rel in m['master_audio']['restore_to']:
                d = target / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(audio, d)
                if W.sha_file(d) != audio_bytes_sha: raise ValueError('Audio copy verification failed: ' + rel)
        if merged is not None:W.atomic_write(log,merged)
        # A front checkpoint can carry the master inside PROJECT, rather than
        # as the legacy external --audio input. Report only restored, manifest-
        # verified bytes; this says nothing about listening or provenance.
        audio_label = ', master audio verified' if audio else ', master audio NOT supplied'
        embedded = m.get('embedded_master')
        if not audio and m.get('front_policy'):
            candidates = FRONT_MASTERS
            found = [rel for rel in candidates if 'PROJECT/' + rel in data]
            has_candidate = bool(found)
            if m.get('master_audio'):
                found = [rel for rel in found if m['files']['PROJECT/' + rel] == m['master_audio'].get('sha256')]
            if embedded is not None:
                found = [rel for rel in found if isinstance(embedded, dict)
                         and isinstance(embedded.get('restore_to'), list)
                         and rel in embedded['restore_to']
                         and embedded.get('sha256') == m['files']['PROJECT/' + rel]]
            if found and all(W.sha_file(safe_dest(target, rel)) == m['files']['PROJECT/' + rel] for rel in found):
                audio_label = ', embedded master audio verified'
            elif embedded is not None or (has_candidate and m.get('master_audio')):
                audio_label = ', embedded master audio unverified'
        s = W.summary(target)
        return {'status': 'PASS', **({'runlog_merge':merge_detail} if merge_detail is not None else {}), **({'script_binding':script_binding} if script_binding is not None else {}), 'project': str(target), 'files': len(data), 'state': s.get('state'), 'consistent': s.get('consistent'),
                'next_safe_action': s.get('next_safe_action'),
                'line': 'RESTORED %s (%d files, all hashes verified%s). State %s. Next: %s' % (target, len(data), audio_label, s.get('state'), s.get('next_safe_action'))}

def latest(store=None):
    s = Path(store) if store else store_dir()
    z = sorted(s.glob('CHECKPOINT_*.zip'), key=lambda p: p.name.rsplit('_', 1)[-1]) if s.is_dir() else []
    return z[-1] if z else None

RESUME = """RESUME PROCEDURE (fixed; do not re-read kit docs or rediscover the repository)
1. Restore latest checkpoint: python run.py checkpoint restore {zip} [--audio narration_master.wav]
   (after a fresh chat: locate the newest checkpoint in the sandbox or GitHub)
2. Quiet setup:              python run.py setup --quiet
3. Compact status:           python run.py workflow start PROJECT --compact
4. Continue from next_safe_action only."""

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='cmd', required=True)
    q = sub.add_parser('create'); q.add_argument('project'); q.add_argument('--stage', required=True, choices=STAGES); q.add_argument('--store')
    q = sub.add_parser('restore'); q.add_argument('zip'); q.add_argument('--audio'); q.add_argument('--into'); q.add_argument('--overwrite', action='store_true')
    q = sub.add_parser('list'); q.add_argument('--store')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'create': r = create(a.project, a.stage, a.store)
        elif a.cmd == 'restore': r = restore(a.zip, a.into, a.audio, a.overwrite)
        else:
            s = Path(a.store) if a.store else store_dir()
            r = {'line': ' '.join(p.name for p in sorted(s.glob('CHECKPOINT_*.zip'))) if s.is_dir() else 'no checkpoints'}
        print(r['line']); return 0 if r.get('status', 'PASS') in ('PASS','CREATED_OVERSIZE') else 3
    except runlog.RestoreConflict:
        raise
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as e:
        print(str(e) if str(e).startswith('RESTORE REFUSED') else 'ERROR: ' + str(e)); return 1

def resume_main(argv=None):
    import build_identity
    print('BUILD IDENTITY: '+json.dumps(build_identity.status(),ensure_ascii=False))
    z = latest(); print(RESUME.format(zip=z.name if z else 'CHECKPOINT_<episode>_<stage>_<time>.zip')); return 0
