"""Offline v3.1 audio planning bound to actual reviewed shot content."""
from front_common import encode, publish_dir, require, safe, sha
from v31_gate_receipts import private_project, require_shot_receipt


def plan(root, max_asr_requests=10):
    """Record one exact native plan, never dispatch providers or create consent."""
    import front_audio, front_safety
    root = private_project(root)
    front_safety.require_consent(root)
    consent_sha = sha(safe(root, '.front-runtime/CONSENT.json').read_bytes())
    epoch_sha = sha(safe(root, '.front-runtime/EPOCH.json').read_bytes())
    text = require_shot_receipt(root)
    native = front_audio.auto_plan(root, max_asr_requests)
    record = {
        'schema': 'timeledger.v31-content-audio-plan.v1',
        'project_id': text['project_id'], 'run_key': text['run_key'],
        'text_receipt_sha256': sha(encode(text)),
        'text_owner_message': text['owner_message'],
        'text_intent_ref': text['intent_ref'],
        'epoch_sha256': epoch_sha, 'epoch_consent_sha256': consent_sha,
        'plan_sha256': native['consent_sha256'], 'plan': native,
        'authority': 'Offline plan only; not a listening, export or publication approval.',
    }
    require(require_shot_receipt(root) == text, 'Text receipt changed while planning')
    front_safety.require_consent(root)
    require(sha(safe(root, '.front-runtime/CONSENT.json').read_bytes()) == consent_sha
            and sha(safe(root, '.front-runtime/EPOCH.json').read_bytes()) == epoch_sha, 'Epoch consent changed while planning')
    require(front_audio.auto_plan(root, max_asr_requests) == native, 'Audio plan inputs changed while planning')
    publish_dir(root/'FRONT/v31-audio-plans'/epoch_sha, {'plan.json': encode(record)})
    return record
