"""Create a new full owner-review packet for an unchanged source-rebound draft.

The original draft, ledger, and review are immutable; no approval is carried.
The active front CLI must first bind the corrected research pack.
"""
from pathlib import Path
from front_common import atomic, encode, load, project, publish_dir, require, safe, sha
import front_quantities as Q
import front_text as T
from front_research import require_research


def draft(root, spec_path, old_ledger_path):
    from front_safety import finish_stage
    root = Path(root).absolute()
    require_research(root)
    c = project(root)
    old_ref = c['front_draft']
    old_folder = old_ref['directory']
    old_raw = safe(root, old_ledger_path).read_bytes()
    require(sha(old_raw) == old_ref['ledger_sha256'], 'Original draft ledger changed')
    old = Q.validate_claims(load(safe(root, old_ledger_path)))
    new = T.ledger(root, c)
    require(c['front_ledger']['sha256'] != old_ref['ledger_sha256'], 'Source rebind requires a new ledger')
    require(len(old['claims']) == len(new['claims']), 'Only claim source fields may change')
    for previous, current in zip(old['claims'], new['claims']):
        require({k:v for k,v in previous.items() if k != 'source'} ==
                {k:v for k,v in current.items() if k != 'source'}, 'Only claim source fields may change')
    spec = load(spec_path)
    require(encode(spec) == safe(root, old_folder + '/spec.json').read_bytes() and
            sha(encode(spec)) == old_ref['spec_sha256'], 'Draft spec changed; full new draft required')
    raw, rows, _ = T.render(spec, c['run_key'])
    original_script = safe(root, old_folder + '/script.md')
    require(raw == original_script.read_bytes() and sha(raw) == old_ref['script_sha256'], 'Draft script changed')
    plan = safe(root, old_folder + '/script.duration-plan.json').read_bytes()
    require(sha(plan) == old_ref['duration_plan_sha256'], 'Original duration plan changed')
    previous_report = safe(root, old_folder + '/RETENTION_REPORT.json').read_bytes()
    require(sha(previous_report) == old_ref['report_sha256'], 'Original retention report changed')
    old_packet = load(safe(root, old_folder + '/OWNER_REVIEW_PACKET.json'))
    T.validate_packet(old_packet, old_ref, spec['producer_id'])
    report = T.assess(root, c, spec, raw, rows)
    native = T.duration_preflight(original_script)
    report['native_text_lock_preflight'] = native
    require(native['status'] == 'PASS' and not report['errors'], 'Draft or duration preflight failed')
    binding = {'duration_plan_sha256': sha(plan), 'script_sha256': sha(raw),
               'ledger_sha256': c['front_ledger']['sha256'], 'spec_sha256': sha(encode(spec)),
               'report_sha256': sha(encode(report))}
    packet = {'schema':'timeledger.owner-stage-packet.v1', 'stage':'text', 'bindings':binding,
              'producer_id':spec['producer_id'], 'questions':{k:{'result':None,'reason':None} for k in T.HUMAN},
              'notes':'Judge real source/ledger/script content. No automatic PASS. Warnings require explicit review. Owner is independent of producer agent.'}
    folder = 'FRONT/draft-' + spec['revision'] + '-ledger-' + c['front_ledger']['sha256'][:16]
    files = {'script.md':raw, 'spec.json':encode(spec), 'RETENTION_REPORT.json':encode(report),
             'MECHANICAL_DIFF.json':safe(root, old_folder + '/MECHANICAL_DIFF.json').read_bytes(),
             'script.duration-plan.json':plan, 'OWNER_REVIEW_PACKET.json':encode(packet),
             'README.md':b'# Draft stage\n\nMECHANICAL_PASS_REQUIRES_OWNER_REVIEW\n\nFull new owner review required for the changed source ledger; no prior review is carried.\n'}
    action = publish_dir(root / folder, files)
    c['front_draft'] = {'directory':folder, **binding}
    atomic(root / 'PROJECT.json', encode(c))
    T.current(root)
    return finish_stage(root, 'draft', {'action':action, 'report':report, 'directory':folder,
                                       'owner_review_ready':True, 'prior_review_carried':False})
