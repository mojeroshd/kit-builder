"""Studio per-gate status record (workflow audit 01, F7).

The kit route view cannot observe Studio's side of the path (samples, renders,
owner video review, publication package). Studio-side completion is therefore
recorded in STUDIO_STATUS.json inside the kit project: a sealed record bound to
the project's run_key, written by scripts/studio_status.py when a Studio step
actually completes. The route view trusts only a record whose seal verifies,
whose run_key matches the project, and (for the draft-bound visual-coverage
step) whose recorded draft hash still matches the project's locked script.
This record is status evidence only; it is not consent and infers no approval.
"""
import hashlib, json, time
SCHEMA = 'studio-status.v1'
STEPS = ('visual_coverage', 'storyboard', 'render', 'video_review', 'publication')


def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def seal(record):
    return hashlib.sha256(canonical({k: v for k, v in record.items() if k != 'seal'})).hexdigest()


def empty(run_key):
    return {'schema': SCHEMA, 'run_key': run_key, 'steps': {}}


def record_step(record, step, evidence, sha256='', draft_sha256=''):
    if step not in STEPS:
        raise ValueError('Unknown Studio status step: ' + step)
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError('Status step requires an evidence reference (release tag, URL or ledger path)')
    entry = {'status': 'done', 'evidence': evidence, 'recorded_at': int(time.time())}
    if sha256:
        entry['sha256'] = sha256
    if draft_sha256:
        entry['draft_sha256'] = draft_sha256
    record['steps'][step] = entry
    record['seal'] = seal(record)
    return record


def verify_record(record, run_key, draft_sha256=None):
    """Return {step: bool}; every doubt resolves to False (fail closed)."""
    out = {step: False for step in STEPS}
    if not isinstance(record, dict) or record.get('schema') != SCHEMA:
        return out
    if record.get('run_key') != run_key or record.get('seal') != seal(record):
        return out
    steps = record.get('steps')
    if not isinstance(steps, dict):
        return out
    for step in STEPS:
        entry = steps.get(step)
        if not isinstance(entry, dict) or entry.get('status') != 'done' or not entry.get('evidence'):
            continue
        if step == 'visual_coverage':
            # Draft-bound step: the recorded check must name the current draft.
            if not entry.get('draft_sha256') or entry['draft_sha256'] != draft_sha256:
                continue
        out[step] = True
    return out
