"""Explicit, fail-closed reuse of an original sample as design evidence only.

This does not authenticate an observer, claim pixel/audio equivalence, grant
rollout, replace an AV/muted review, or authorize execution/publication.
"""
import copy
import hashlib
import json
import math
from pathlib import Path

SCHEMA = 'ledger.limited-timing-source-transition.v1'
INSPECTION = 'ledger.scene-cut-quantity-inspection.v1'
SCOPE = 'original-sample-design-reference-only'
TIMING = 'src/data/timing.json'
PLAN = 'src/data/motion-plan.json'


def require(ok, message):
    if not ok:
        raise ValueError('Timing source transition: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def packed(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()


def _pairs(items):
    d = {}
    for k, v in items:
        require(k not in d, 'duplicate JSON key: ' + k)
        d[k] = v
    return d


def document(raw):
    d = json.loads(raw, object_pairs_hook=_pairs,
                   parse_constant=lambda x: (_ for _ in ()).throw(ValueError('Nonfinite JSON: ' + x)))
    packed(d)  # also rejects exponent overflow to infinity
    require(isinstance(d, dict), 'JSON evidence must be an object')
    return d


def safe(root, name, *, output=False):
    require(isinstance(name, str) and name and '\\' not in name, 'nonempty relative path required')
    p = Path(name)
    require(not p.is_absolute() and '..' not in p.parts and '.' not in p.parts, 'unsafe path')
    require(not output or p.parts[0] == 'out', 'transition evidence must be under out/')
    q = root / p
    require(q.resolve().is_relative_to(root) and q.is_file(), 'missing/foreign file: ' + name)
    require(not any(x.is_symlink() for x in [q, *q.parents] if x.is_relative_to(root)), 'symlink prohibited')
    return q


def ref_bytes(root, ref, reads, *, output=True):
    require(isinstance(ref, dict) and set(ref) == {'file', 'sha256'}, 'exact file/sha256 reference required')
    p = safe(root, ref['file'], output=output)
    raw = p.read_bytes()
    require(sha(raw) == ref['sha256'], 'reference hash mismatch: ' + ref['file'])
    reads[p] = sha(raw)
    return raw


def text(x):
    return isinstance(x, str) and bool(x.strip())


def number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def interval(x):
    return isinstance(x, list) and len(x) == 2 and all(number(n) for n in x) and 0 <= x[0] < x[1]


def raw_inventory(root, baseline):
    # The existing approval projection is the sole exception to raw byte hashes.
    # Its original value is bound separately, and its only allowed addition is
    # the explicit transition reference. No new metadata projection is created.
    names = set(baseline['files']) | {'render-policy.json'}
    result = {}
    for name in sorted(names):
        raw = safe(root, name).read_bytes()
        if name == PLAN:
            d = document(raw); d.pop('sample_approval', None); raw = packed(d)
        result[name] = sha(raw)
    return result


def validate_inspection(root, ref, timing, plan, reads):
    raw = ref_bytes(root, ref, reads)
    e = document(raw)
    require(e.get('schema') == INSPECTION and e.get('status') == 'VERIFIED', 'limited inspection schema/status')
    require(e.get('scope') == 'scene-cuts-and-quantity-displays-only', 'inspection scope')
    require(e.get('exact_word_boundaries_verified') is False and e.get('publication_authorized') is False, 'inspection limits')
    require(isinstance(e.get('limitations'), list) and e['limitations'] and all(isinstance(x, str) and x.strip() for x in e['limitations']), 'inspection limitations required')
    require(isinstance(e.get('checked_by'), str) and e['checked_by'].strip(), 'actual reported acoustic inspector required')
    require(e.get('run_key') == timing.get('run_key') and e.get('timing_sha256') == sha(safe(root, TIMING).read_bytes()), 'inspection clock identity')
    audio = safe(root, 'public/' + timing['audio']['file'])
    require(e.get('audio_sha256') == timing['audio']['sha256'] == sha(audio.read_bytes()), 'inspection master identity')
    reads[audio] = e['audio_sha256']
    report = document(ref_bytes(root, e.get('reported_acoustic_evidence'), reads))
    require(report.get('schema') == 'ledger.targeted-timing-review.v1' and report.get('source_master_sha256') == e['audio_sha256'], 'reported acoustic master')
    require(report.get('source_script_sha256') == sha(safe(root, '01_SCRIPT.md').read_bytes()), 'reported script identity')
    require(report.get('access_statement') and report.get('review_status') == 'COMPLETED_AUDIT', 'reported acoustic access/coverage')
    audit = document(ref_bytes(root, e.get('independent_source_audit'), reads))
    require(audit.get('verdict') == 'ACCEPT_LIMITED_TIMING_EVIDENCE' and audit.get('acoustic_report_sha256') == e['reported_acoustic_evidence']['sha256'], 'independent fit-for-use audit')
    require(text(audit.get('producer_id')) and text(audit.get('reviewer_id')) and audit['producer_id'] != audit['reviewer_id'], 'independent source auditor required')
    tasks = report.get('tasks')
    require(isinstance(tasks, list) and all(isinstance(x, dict) for x in tasks), 'reported tasks')
    by_id = {x.get('id'): x for x in tasks}
    require(len(by_id) == len(tasks) and None not in by_id, 'duplicate/empty reported task ID')
    spans = timing['spans']; ids = [x['shot_id'] for x in spans]
    require(len(ids) == len(set(ids)) and e.get('span_ids') == ids and e.get('unresolved_boundary_conflicts') == [], 'inspection span coverage/conflicts')
    for i, s in enumerate(spans):
        require(number(s.get('start_seconds')) and number(s.get('end_seconds')) and s['start_seconds'] < s['end_seconds'], 'invalid span clock')
        if i:
            require(spans[i-1]['end_seconds'] == s['start_seconds'], 'span boundary discontinuity')
            task = by_id.get('CUT-' + s['shot_id'], {})
            pause = task.get('audible_pause_interval_seconds', {}).get('master')
            require(task.get('assessment') == 'candidate-supported' and interval(pause) and pause[0] <= s['start_seconds'] <= pause[1], 'unsupported scene cut')
    opening = by_id.get('OPEN-01', {}).get('audible_range_seconds', {}).get('master')
    require(interval(opening) and abs(spans[0]['start_seconds']-opening[0]) <= .100000001, 'unsupported opening onset')
    require(spans[-1]['end_seconds'] == timing['audio']['duration_seconds'], 'master endpoint mismatch')
    cues = {}
    methods = {}
    for key, win in plan['windows'].items():
        for c in win.get('quantity_cues', []):
            label = key + '/' + c['id']; require(label not in cues, 'duplicate cue')
            t = by_id.get(c.get('provenance_task_id'), {})
            heard = t.get('audible_range_seconds', {}).get('master'); anchor = c.get('spoken_anchor_seconds')
            require(interval(heard) and number(anchor) and c.get('anchor_status') == 'VERIFIED', 'cue evidence/status missing')
            if c.get('after_phrase_not_onset') is True:
                require(t.get('assessment') in ('candidate-supported', 'uncertain'), 'unsupported after-phrase task')
                require(anchor + 1e-9 >= math.ceil((heard[1] + .10 - 1e-9)*timing['fps']) / timing['fps'], 'after-phrase margin too early')
                methods[label] = 'after-reported-phrase-not-onset'
            else:
                require(c.get('after_phrase_not_onset') is False and t.get('assessment') == 'candidate-supported' and abs(anchor-heard[0]) <= .100000001, 'unsupported onset cue')
                methods[label] = 'reported-approximate-onset'
            cues[label] = anchor
    require(packed(e.get('cue_anchors')) == packed(cues) and packed(e.get('cue_methods')) == packed(methods), 'complete cue/use coverage required')
    return e


def validate(root, approval, meta, plan, baseline):
    """Read-only validation called only for an explicit baseline mismatch."""
    root = Path(root).resolve(); reads = {}
    loc = approval.get('source_transition')
    d = document(ref_bytes(root, loc, reads))
    require(isinstance(d, dict) and set(d) == {'schema', 'scope', 'run_key', 'profile', 'producer_id', 'reviewer_id', 'method', 'limitations', 'publication_authorized', 'original', 'target'}, 'transition exact schema keys')
    require(d['schema'] == SCHEMA and d['scope'] == SCOPE and d['publication_authorized'] is False, 'transition version/scope/limits')
    require(d['run_key'] == meta.get('run_key') == plan.get('run_key') and d['profile'] == plan.get('profile'), 'transition RunKey/profile')
    require(text(d['producer_id']) and text(d['reviewer_id']) and d['producer_id'] != d['reviewer_id'], 'distinct transition source auditor required')
    require(d['method'] == 'source-contract-review-not-media-equivalence' and isinstance(d['limitations'], list) and d['limitations'] and all(isinstance(x, str) and x.strip() for x in d['limitations']), 'honest transition method/limits')
    old = d['original']; target = d['target']
    require(isinstance(old, dict) and set(old) == {'approval', 'owner_response', 'baseline', 'raw_files', 'execution_receipt', 'launch'}, 'original exact schema')
    require(isinstance(target, dict) and set(target) == {'source_baseline_sha256', 'raw_inventory_sha256', 'alignment'}, 'target exact schema')
    original_approval = document(ref_bytes(root, old['approval'], reads))
    actual_approval = copy.deepcopy(approval); actual_approval.pop('source_transition', None)
    require(packed(actual_approval) == packed(original_approval) and 'source_transition' not in original_approval, 'original approval altered/recursive')
    owner = document(ref_bytes(root, old['owner_response'], reads))
    require(owner.get('sample_sha256') == approval.get('sample_sha256') and owner.get('source_baseline_sha256') == approval.get('source_baseline_sha256'), 'original owner source/media binding')
    require(owner.get('owner_id') == approval.get('approved_by') and owner.get('scope') == approval.get('scope') and text(owner.get('owner_quote_verbatim')) and owner.get('publication_authorized') is False and owner.get('acceptance') == 'ACCEPT', 'original owner decision/scope')
    original_baseline = document(ref_bytes(root, old['baseline'], reads))
    body = {k: original_baseline[k] for k in ('binding_version', 'files', 'import_coverage')}
    require(sha(packed(body)) == original_baseline.get('sha256') == approval.get('source_baseline_sha256'), 'original baseline identity')
    require(original_baseline.get('binding_version') == baseline.get('binding_version') and packed(original_baseline.get('import_coverage')) == packed(baseline.get('import_coverage')), 'changed import graph/binding version')
    raw_refs = old['raw_files']; names = set(original_baseline['files']) | {'render-policy.json'}
    require(isinstance(raw_refs, dict) and set(raw_refs) == names and set(baseline['files']) == set(original_baseline['files']), 'complete original/current file sets required')
    from presentation_identity import project_bytes
    old_bytes = {}
    for name in sorted(names):
        safe(root, name)
        raw = ref_bytes(root, raw_refs[name], reads); old_bytes[name] = raw
        norm = project_bytes(name, raw)
        if name != 'render-policy.json':
            require(norm is not None and sha(norm) == original_baseline['files'][name], 'original snapshot hash: ' + name)
    require(document(old_bytes['render-policy.json']) == {'mode':'measured-only@1'} and safe(root, 'render-policy.json').read_bytes() == old_bytes['render-policy.json'], 'render policy changed')
    require(target['source_baseline_sha256'] == baseline['sha256'], 'stale target baseline')
    current_raw = raw_inventory(root, baseline)
    require(target['raw_inventory_sha256'] == sha(packed(current_raw)), 'stale target raw inventory')
    changed = []
    for name in sorted(names):
        current = safe(root, name).read_bytes()
        if name == PLAN:
            before = document(old_bytes[name]); before.pop('sample_approval', None)
            after = document(current); after.pop('sample_approval', None)
            expected = copy.deepcopy(before)
            require(expected.get('production_readiness', {}).get('alignment') == {}, 'original alignment must be empty')
            expected['production_readiness']['alignment'] = target['alignment']
            for key, win in expected['windows'].items():
                for cue in win.get('quantity_cues', []):
                    require(cue.get('anchor_status') == 'UNVERIFIED', 'original cue status must be UNVERIFIED')
                    cue['anchor_status'] = 'VERIFIED'
            require(packed(after) == packed(expected), 'motion plan change outside exact review-only allowlist')
            changed.append(name)
        elif name == TIMING:
            before = document(old_bytes[name]); after = document(current)
            require(before.get('estimated') is True and before.get('alignment_status') == 'UNVERIFIED', 'original diagnostic timing flags')
            before['estimated'] = False; before['alignment_status'] = 'VERIFIED'
            require(packed(after) == packed(before), 'clock change outside exact review-only allowlist')
            changed.append(name)
        else:
            require(current == old_bytes[name], 'unapproved file change: ' + name)
    timing = document(safe(root, TIMING).read_bytes())
    require(timing.get('run_key') == d['run_key'] and isinstance(timing.get('fps'), int) and not isinstance(timing['fps'], bool) and timing['fps'] > 0, 'timing RunKey/fps')
    validate_inspection(root, target['alignment'], timing, plan, reads)
    # Preserve the original terminal execution checks rather than a second
    # permissive imitation of receipt/launch/promotion validation.
    receipt_path = safe(root, old['execution_receipt']['file'], output=True)
    receipt = document(ref_bytes(root, old['execution_receipt'], reads))
    e = receipt.get('execution', {})
    require(e.get('output_file') == approval.get('sample_file') and e.get('output_sha256') == approval.get('sample_sha256') and e.get('status') == 'COMPLETED' and type(e.get('renderer_exit')) is int and e['renderer_exit'] == 0, 'original terminal sample execution')
    captured = e.get('input_scope')
    require(isinstance(captured, dict), 'original captured input body required')
    core = {'schema', 'deferred_windows', 'host_files', 'context', 'tools', 'sha256'}
    optional = {'project_inventory_sha256', 'channel_brief_content_sha256', 'project_inputs'}
    require(core.issubset(captured) and set(captured).issubset(core | optional) and captured['schema'] == 'ledger.render-inputs.v1', 'original captured input schema')
    from check_motion_approval import valid_sha
    require(valid_sha(captured['sha256']) and valid_sha(e.get('inputs_sha256')), 'original input digest must be SHA256')
    captured_body = {k:v for k,v in captured.items() if k != 'sha256'}
    require(sha(packed(captured_body)) == captured['sha256'] == e['inputs_sha256'], 'original captured input body digest mismatch')
    require(isinstance(captured['context'], dict) and isinstance(captured['deferred_windows'], list) and all(text(x) for x in captured['deferred_windows']) and len(set(captured['deferred_windows'])) == len(captured['deferred_windows']), 'original captured context/deferred coverage')
    for field in ('host_files', 'tools', 'project_inputs'):
        if field in captured:
            require(isinstance(captured[field], dict) and (bool(captured[field]) or field == 'project_inputs') and all(text(k) and valid_sha(v) for k,v in captured[field].items()), 'original captured inventory: ' + field)
    for field in ('project_inventory_sha256', 'channel_brief_content_sha256'):
        require(field not in captured or valid_sha(captured[field]), 'original captured inventory digest: ' + field)
    observed = captured['host_files']
    for name, value in original_baseline['files'].items():
        require(observed.get('host/' + name) == value, 'original execution source mismatch: ' + name)
    import project_workflow
    project_workflow.validate_render_completion(root, receipt_path, allow_locked=True)
    # The terminal consumer binds the launch digest but does not open the actual
    # independent launch file. Preserve and validate that file explicitly too.
    from production_guard import checked_launch, launch_digest, host_identity
    execution_id = e.get('execution_id')
    require(isinstance(execution_id, str) and len(execution_id) == 32 and all(c in '0123456789abcdef' for c in execution_id), 'original execution ID')
    require(old['launch'].get('file') == 'out/render-launch/' + execution_id + '.json', 'original fixed launch path')
    launch_raw = ref_bytes(root, old['launch'], reads)
    launch = checked_launch(document(launch_raw))
    require(launch['execution_id'] == execution_id and launch['host_sha256'] == host_identity(root) and launch_digest(launch) == e.get('launch_sha256'), 'original launch identity')
    # Check every read again and the actual source at the consuming boundary.
    from check_motion_approval import source_baseline
    require(source_baseline(root)['sha256'] == baseline['sha256'] and raw_inventory(root, baseline) == current_raw, 'source changed during validation')
    for p, value in reads.items():
        require(sha(safe(root, p.relative_to(root).as_posix()).read_bytes()) == value, 'evidence changed during validation')
    return {'schema': SCHEMA, 'transition_sha256': loc['sha256'],
            'original_approved_baseline_sha256': original_baseline['sha256'],
            'current_target_baseline_sha256': baseline['sha256'], 'allowed_changed_files': changed,
            'scope': SCOPE, 'audio_execution_branch_changed': True,
            'rendered_output_equivalence_claimed': False, 'media_review_created': False,
            'publication_authorized': False}
