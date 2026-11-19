"""One hash-bound stage record per episode (owner decision, 2026-11-19).

The record (``episode-state.json``) lives with the episode's packet
or project state so it survives checkpoint/restore. Each stage
entry binds an artifact by SHA-256; an entry is valid only while
the artifact on disk still matches. The hard transitions verify
the previous stage before running:

    text_lock     requires comparison
    voice         requires text_lock
    full_render   requires scene_sample (enforced on the Studio side)
    final_package requires full_render

Gates check existence and integrity of evidence only, never
quality. Discovery walks up from a starting path; when no record
exists the episode predates the system and gates stay inactive
(kit AGENTS.md forbids presenting off-pipeline work for new
episodes). Canonical form: the record without ``state_sha256``,
JSON with sorted keys, two-space indent, UTF-8, trailing newline;
``state_sha256`` is the SHA-256 of that encoding. Artifact paths
are relative to the record's directory and must stay inside it.
"""
import hashlib
import json
from datetime import date
from pathlib import Path

SCHEMA = 'timeledger.episode-state.v1'
STATE_NAME = 'episode-state.json'
STAGES = ('topic', 'comparison', 'text_lock', 'voice', 'scene_sample',
          'full_render', 'final_package')
PREVIOUS = {'comparison': 'topic', 'text_lock': 'comparison',
            'voice': 'text_lock', 'scene_sample': 'voice',
            'full_render': 'scene_sample', 'final_package': 'full_render'}
TRANSITIONS = ('text_lock', 'voice', 'full_render', 'final_package')
MAX_WALK = 6


def _digest(b):
    return hashlib.sha256(b).hexdigest()


def _encode(d):
    return (json.dumps(d, sort_keys=True, ensure_ascii=False, indent=2,
                        allow_nan=False) + '\n').encode()


def _seal(record):
    return _digest(_encode({k: v for k, v in record.items()
                             if k != 'state_sha256'}))


def load(path):
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError('Episode state record missing or unsafe: ' + str(path))
    try:
        record = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError) as exc:
        raise ValueError('Episode state record unreadable: ' + str(path) + ': ' + str(exc))
    if not isinstance(record, dict) or record.get('schema') != SCHEMA:
        raise ValueError('Unknown episode state schema: ' + str(path))
    if record.get('state_sha256') != _seal(record):
        raise ValueError('Episode state record has been altered since it was sealed: ' + str(path))
    return record


def _artifact_path(base, rel):
    p = (Path(base) / rel).resolve()
    if not p.is_relative_to(Path(base).resolve()):
        raise ValueError('Stage artifact escapes the episode directory: ' + str(rel))
    return p


def stage_valid(record, base, stage):
    entry = record.get('stages', {}).get(stage)
    if not entry:
        return False
    p = _artifact_path(base, entry['artifact'])
    return p.is_file() and _digest(p.read_bytes()) == entry['sha256']


def status(path):
    record = load(path)
    base = Path(path).parent
    out = {}
    for stage in STAGES:
        if stage not in record.get('stages', {}):
            out[stage] = 'missing'
        else:
            out[stage] = 'recorded' if stage_valid(record, base, stage) else 'STALE'
    return out


def verify_previous(path, transition):
    """Raise ValueError unless the stage before `transition` is recorded and intact."""
    if transition not in PREVIOUS:
        raise ValueError('Unknown gated transition: ' + str(transition))
    record = load(path)
    base = Path(path).parent
    prev = PREVIOUS[transition]
    entry = record.get('stages', {}).get(prev)
    if not entry:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the previous stage '" + prev +
            "' is not recorded in the episode state record (" + str(path) +
            '). Record it first; off-pipeline work is invalid (AGENTS.md).')
    p = _artifact_path(base, entry['artifact'])
    if not p.is_file():
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded " + prev +
            ' artifact is missing: ' + str(p))
    if _digest(p.read_bytes()) != entry['sha256']:
        raise ValueError(
            "Stage gate: cannot run " + transition + " - the recorded " + prev +
            ' artifact has changed since it was recorded (SHA-256 mismatch): ' + str(p))
    return prev


def record_stage(path, stage, artifact, recorded_by, on=None):
    if stage not in STAGES:
        raise ValueError('Unknown episode stage: ' + str(stage))
    path = Path(path)
    base = path.parent
    if path.exists():
        record = load(path)
    else:
        record = {'schema': SCHEMA, 'episode': base.name, 'stages': {}}
    art = _artifact_path(base, artifact)
    if not art.is_file():
        raise ValueError('Stage artifact missing: ' + str(art))
    prev = PREVIOUS.get(stage)
    if prev and not stage_valid(record, base, prev):
        raise ValueError(
            "Cannot record stage '" + stage + "': the previous stage '" + prev +
            "' is missing or its artifact no longer matches its recorded SHA-256.")
    record.setdefault('stages', {})[stage] = {
        'artifact': artifact,
        'sha256': _digest(art.read_bytes()),
        'date': on or date.today().isoformat(),
        'recorded_by': recorded_by}
    record['state_sha256'] = _seal(record)
    path.write_bytes(_encode(record))
    return record


def discover(start):
    p = Path(start)
    if p.is_file():
        p = p.parent
    for depth, candidate in enumerate((p, *p.parents)):
        if depth > MAX_WALK:
            break
        f = candidate / STATE_NAME
        if f.is_file():
            return f
    return None


def enforce_near(starts, transition):
    """Verify `transition`'s gate against the first state record found near
    any start path. Returns the record path, or None when no record exists
    nearby (legacy episode; gates inactive)."""
    for start in starts:
        found = discover(start)
        if found is not None:
            verify_previous(found, transition)
            return found
    return None
