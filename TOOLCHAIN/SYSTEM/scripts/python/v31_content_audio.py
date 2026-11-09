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


def fresh_audio_consent_sentence(text_receipt_sha256):
    """Suggested exact fresh-epoch consent; this is not an owner response."""
    return ('I approve free-tier synthesis and ASR for Text Lock receipt '
            + text_receipt_sha256 + ', within code caps and without automatic retry.')


def _require_audio_authority(root, text):
    import front_safety
    grant = front_safety.require_consent(root)
    epoch = sha(safe(root, '.front-runtime/EPOCH.json').read_bytes())
    normalized = text['owner_message'].casefold().strip().rstrip('.!！。').strip()
    require(normalized in {'approve', 'approved', 'تایید', 'تأیید', 'تایید میکنم',
                           'تأیید می‌کنم', 'تایید می‌کنم', 'تأیید میکنم'},
            'Explicit positive Text Lock approval required')
    if epoch == text['review_epoch_sha256']:
        require(grant['owner_message'] == text['owner_message'] and grant['intent_ref'] == text['intent_ref'],
                'Current epoch needs the action-scoped Text Lock message and reference')
    else:
        require(grant['owner_message'] == fresh_audio_consent_sentence(sha(encode(text))),
                'Fresh action-scoped audio consent required after restore')
    return grant


def require_verified_free_tier_capacity(root, record):
    # No account-specific authoritative verifier has been implemented. A plan's
    # free_only flag and request ceiling cannot establish actual account limits.
    raise ValueError('No verified provider/account free-tier capacity; no provider request sent')


def run(root, max_asr_requests=10, send=None):
    """Run the native route only with a witnessed, unchanged plan and action scope."""
    import front_audio
    from audioflow import providers
    root = private_project(root)
    text = require_shot_receipt(root)
    _require_audio_authority(root, text)
    record = plan(root, max_asr_requests)
    require_verified_free_tier_capacity(root, record)
    def guarded_send(url, headers, body):
        require(require_shot_receipt(root) == text, 'Text receipt changed before provider request')
        _require_audio_authority(root, text)
        require(plan(root, max_asr_requests) == record, 'Audio plan changed before provider request')
        require_verified_free_tier_capacity(root, record)
        return (send or providers.request)(url, headers, body)
    return front_audio.auto_run(root, record['plan_sha256'], max_asr_requests, send=guarded_send)
