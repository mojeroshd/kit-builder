"""Command-written production state (STATE.json) with artifact cross-check.

STATE.json is written ONLY by kit commands through `transition()`. Compact status
never trusts it blindly: every recorded evidence hash is re-verified against the
actual files and any mismatch is reported instead of a next action.
The seal is tamper-evidence against casual edits, not authentication.
"""
from __future__ import annotations
import datetime, hashlib, json, os, tempfile
from pathlib import Path

SCHEMA = 'ledger.production-state.v1'
HERE = Path(__file__).resolve().parent

# state -> (next_safe_action, task packet)
STATES = {
    'RESEARCH_IN_PROGRESS': ('Continue research pack and claim ledger; then lock text (Text Lock).',
        {'goal': 'research pack + claim ledger', 'inputs': ['CHANNEL_BRIEF', 'research pack'], 'edit_scope': ['research/'], 'output': 'accepted research pack'}),
    'TEXT_LOCKED': ('Export narration for the owner: python run.py audio owner-export PROJECT',
        {'goal': 'NARRATION_SCRIPT.txt + VOICE_DIRECTION.txt', 'inputs': ['locked script'], 'edit_scope': [], 'output': 'AUDIO_HANDOFF/'}),
    'NARRATION_EXPORT_BLOCKED': ('Owner resolves ALL listed numbers in one edit of AUDIO_ALIASES.json (see AUDIO_HANDOFF/NUMBER_READINGS_REPORT.json); then rerun owner-export once.',
        {'goal': 'resolve unknown number readings', 'inputs': ['NUMBER_READINGS_REPORT.json'], 'edit_scope': ['AUDIO_ALIASES.json'], 'output': 'export rerun'}),
    'AUDIO_PLAN_PENDING': ('Review the automatic audio plan, then run it with its exact consent hash.', {'goal':'automatic audio plan', 'inputs':['AUDIO_HANDOFF/'], 'edit_scope':[], 'output':'listening checkpoints'}),
    'WAITING_OWNER_AUDIO': ('WAIT. Do nothing until the owner supplies OWNER_AUDIO/narration_master.wav (+ optional words.json, timing.json). No polling, no synthesis, no re-reading.',
        {'goal': 'none (waiting)', 'inputs': [], 'edit_scope': [], 'output': 'none'}),
    'AUDIO_ACCEPTED': ('Run alignment once: python run.py audio owner-align PROJECT',
        {'goal': 'tolerant alignment', 'inputs': ['audio/AUDIO_INTAKE_RECEIPT.json'], 'edit_scope': [], 'output': 'audio/ALIGNMENT_REPORT.json'}),
    'ALIGNMENT_CORRECTION_ROUND': ('One correction round allowed: owner fixes the reported FAIL locations (new audio package or aliases), then owner-intake/owner-align once more.',
        {'goal': 'single correction round', 'inputs': ['audio/ALIGNMENT_REPORT.json'], 'edit_scope': ['OWNER_AUDIO/', 'AUDIO_ALIASES.json'], 'output': 'second alignment run'}),
    'LISTENING_REVIEW_PENDING': ('Give the owner audio/LISTENING_CHECKPOINTS.json; record the answer with python run.py audio owner-confirm PROJECT --message "<verbatim owner reply>" [--results FILE].',
        {'goal': 'owner listening confirmation', 'inputs': ['audio/LISTENING_CHECKPOINTS.json'], 'edit_scope': [], 'output': 'out/owner-listening/RECORD.json'}),
    'LISTENING_SHOTS_BLOCKED': ('Review/correct ONLY blocked_shots in the timing report, preserve unchanged PASS selections, then reimport with audio owner-confirm --timing-report FILE. No full re-review.', {'goal':'affected-shot checkpoint correction','inputs':['out/owner-listening/RECORD.json'],'edit_scope':['owner timing report results'],'output':'corrected owner receipt'}),
    'TIMING_ACCEPTED': ('Author scenes against src/data/timing.json; checkpoint every few scenes (python run.py checkpoint create PROJECT --stage scenes).',
        {'goal': 'scene authoring', 'inputs': ['src/data/timing.json', 'storyboard'], 'edit_scope': ['src/'], 'output': 'scene source files'}),
    'SCENES_IN_PROGRESS': ('Continue scene authoring; when complete render the opening sample (<=60 s) through the guarded render.',
        {'goal': 'scene authoring', 'inputs': ['src/data/timing.json'], 'edit_scope': ['src/'], 'output': 'scene source files'}),
    'OPENING_SAMPLE_RENDERED': ('Show the opening sample to the owner; on acceptance: python run.py state mark PROJECT OPENING_SAMPLE_ACCEPTED --owner-message "..." then checkpoint.',
        {'goal': 'owner sample review', 'inputs': ['opening sample'], 'edit_scope': [], 'output': 'owner decision'}),
    'OPENING_SAMPLE_ACCEPTED': ('With render consent, run the full candidate render once (guarded); no automatic re-render.',
        {'goal': 'full candidate render', 'inputs': ['render consent'], 'edit_scope': [], 'output': 'candidate video + receipt'}),
    'CANDIDATE_RENDERED': ('Commit the candidate (delivery duration check), then checkpoint.',
        {'goal': 'candidate commit', 'inputs': ['candidate receipt'], 'edit_scope': [], 'output': 'committed candidate'}),
    'CANDIDATE_COMMITTED': ('Package publication assets without upload: python run.py publish ...',
        {'goal': 'publish packaging (no upload)', 'inputs': ['committed candidate'], 'edit_scope': [], 'output': 'publish package'}),
    'DELIVERY_PACKAGED': ('Episode complete. Append lessons briefly to the journal.', {'goal': 'close', 'inputs': [], 'edit_scope': [], 'output': 'journal entry'}),
}
ACCEPTANCE_STATES = {'OPENING_SAMPLE_ACCEPTED', 'CANDIDATE_COMMITTED'}


def sha_file(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''): h.update(chunk)
    return h.hexdigest()

def canonical(v): return json.dumps(v, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
def now(): return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def atomic_write(path, raw):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.state-', dir=path.parent)
    try:
        with os.fdopen(fd, 'wb') as f: f.write(raw)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)

def write_json(path, value): atomic_write(path, (json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())

# ---------- channel-level files ----------
def kit_config(name):
    for c in (HERE / name, HERE.parents[1] / 'config/shared' / name):
        if c.is_file(): return c
    raise ValueError('Kit default missing: ' + name)

def kit_workspace():
    for p in Path(__file__).resolve().parents:
        if (p/'SYSTEM/front_build.py').is_file(): return p.parent
    return Path.cwd()

def channel_dir():
    return Path(os.environ.get('LEDGER_CHANNEL_DIR', str(kit_workspace()/'TimeLedger_CHANNEL')))

def channel_file(name):
    """Channel working copy; seeded once from the kit default (never overwritten)."""
    d = channel_dir(); p = d / name
    if not p.exists():
        d.mkdir(parents=True, exist_ok=True); atomic_write(p, kit_config(name).read_bytes())
    return p

def policy():
    base = json.loads(kit_config('AUDIO_POLICY.json').read_text())
    over = json.loads(channel_file('AUDIO_POLICY.json').read_text())
    for k, v in over.items():
        base[k] = {**base[k], **v} if isinstance(v, dict) and isinstance(base.get(k), dict) else v
    return base

def aliases(project=None):
    from audioflow.spoken import load_aliases
    docs = [json.loads(kit_config('AUDIO_ALIASES.json').read_text()), json.loads(channel_file('AUDIO_ALIASES.json').read_text())]
    if project is not None and (Path(project) / 'AUDIO_ALIASES.json').is_file():
        docs.append(json.loads((Path(project) / 'AUDIO_ALIASES.json').read_text()))
    return load_aliases(*docs)

# ---------- STATE.json ----------
def state_path(project): return Path(project) / 'STATE.json'

def _seal(d): return hashlib.sha256(canonical({k: v for k, v in d.items() if k != 'seal'})).hexdigest()

def read(project):
    p = state_path(project)
    if not p.is_file(): return None
    return json.loads(p.read_text())

def transition(project, state, command, evidence=(), counters=None, extra=None):
    if state not in STATES: raise ValueError('Unknown production state: ' + state)
    project = Path(project).resolve()
    old = read(project) or {}
    ev = {}
    for rel in evidence:
        p = project / rel
        if not p.is_file(): raise ValueError('State evidence missing: ' + rel)
        ev[rel] = sha_file(p)
    hist = (old.get('history') or [])[-19:] + [{'at': now(), 'state': state, 'command': command}]
    d = {'schema': SCHEMA, 'state': state, 'updated_at': now(), 'writer': command, 'evidence': ev,
         'counters': {**old.get('counters', {}), **(counters or {})}, 'extra': {**old.get('extra', {}), **(extra or {})}, 'history': hist}
    d['seal'] = _seal(d)
    write_json(state_path(project), d)
    import runlog
    decision='rejected' if state in ('NARRATION_EXPORT_BLOCKED','ALIGNMENT_CORRECTION_ROUND','LISTENING_SHOTS_BLOCKED') else 'accepted'
    runlog.append_step(project,command,decision,detail={'state':state})
    if state in ACCEPTANCE_STATES:
        import checkpoint
        result=checkpoint.create(project,'opening-sample' if state=='OPENING_SAMPLE_ACCEPTED' else 'candidate')
        write_json(Path(project)/'CHECKPOINT_STATUS.json',result)
        if result['status']!='PASS':raise ValueError(result['line'])
    return d

def verify(project):
    """Cross-check STATE.json against actual artifacts. Never trusts it blindly."""
    try:d = read(project)
    except (ValueError,OSError):return {'present':True,'consistent':False,'state':None,'mismatches':[{'file':'STATE.json','problem':'unreadable/invalid JSON'}]}
    if d is None: return {'present': False, 'consistent': None, 'mismatches': []}
    if not isinstance(d,dict):return {'present':True,'consistent':False,'state':None,'mismatches':[{'file':'STATE.json','problem':'state must be an object'}]}
    mism = []
    if d.get('schema') != SCHEMA or d.get('seal') != _seal(d): mism.append({'file': 'STATE.json', 'problem': 'seal/schema invalid (edited by hand?)'})
    if d.get('state') not in STATES: mism.append({'file': 'STATE.json', 'problem': 'unknown state'})
    for rel, digest in (d.get('evidence') or {}).items():
        p = Path(project) / rel
        if not p.is_file(): mism.append({'file': rel, 'problem': 'missing'})
        elif sha_file(p) != digest: mism.append({'file': rel, 'problem': 'changed since state was written'})
    return {'present': True, 'consistent': not mism, 'mismatches': mism, 'state': d.get('state'), 'counters': d.get('counters', {})}

def summary(project):
    v = verify(project)
    if not v['present']: return {'state': None, 'consistent': None, 'next_safe_action': None}
    if not v['consistent']:
        return {'state': v['state'], 'consistent': False, 'mismatches': v['mismatches'],
                'next_safe_action': 'STATE_MISMATCH: STATE.json disagrees with artifacts (' + ', '.join(m['file'] + ' ' + m['problem'] for m in v['mismatches'][:5]) +
                                    '). Stop; repair mode: restore latest checkpoint or rerun the command that produced the changed file. Do not continue from STATE.json.'}
    action, packet = STATES[v['state']]
    packet={**packet,'relevant_rules':['OWNER_AUDIO.md' if v['state'] in ('TEXT_LOCKED','NARRATION_EXPORT_BLOCKED','WAITING_OWNER_AUDIO','AUDIO_ACCEPTED','ALIGNMENT_CORRECTION_ROUND','LISTENING_REVIEW_PENDING','LISTENING_SHOTS_BLOCKED','TIMING_ACCEPTED') else 'workflow.json current stage','SINGLE_CHAT_OPERATOR.md']}
    return {'state': v['state'], 'consistent': True, 'next_safe_action': action, 'task_packet': packet,
            'waiting_for_owner': v['state'] in ('WAITING_OWNER_AUDIO', 'NARRATION_EXPORT_BLOCKED', 'LISTENING_REVIEW_PENDING', 'LISTENING_SHOTS_BLOCKED', 'OPENING_SAMPLE_RENDERED'),
            'counters': v['counters']}

def main(argv=None):
    import argparse, sys
    ap = argparse.ArgumentParser(description='Command-written production state')
    sub = ap.add_subparsers(dest='cmd', required=True)
    q = sub.add_parser('show'); q.add_argument('project')
    q = sub.add_parser('mark'); q.add_argument('project'); q.add_argument('state', choices=sorted(STATES))
    q.add_argument('--evidence', action='append', default=[]); q.add_argument('--owner-message')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'show': r = summary(a.project)
        else:
            if a.state in ACCEPTANCE_STATES and not a.evidence:raise ValueError('Acceptance state requires actual --evidence receipt; state is not media approval')
            if a.state in ACCEPTANCE_STATES and not (a.owner_message or '').strip():
                raise ValueError('Acceptance states require --owner-message with the verbatim owner reply')
            v = verify(a.project)
            if v['present'] and not v['consistent']: raise ValueError('STATE.json mismatch; repair before marking a new state')
            d = transition(a.project, a.state, 'state mark', a.evidence, extra={'owner_message_' + a.state: a.owner_message} if a.owner_message else None)
            r = {'state': d['state'], 'next_safe_action': STATES[d['state']][0]}
        print(json.dumps(r, ensure_ascii=False)); return 0
    except (ValueError, OSError) as e:
        print('ERROR: ' + str(e), file=sys.stderr); return 1
