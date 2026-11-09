"""Scoped consent and deterministic export for v3.1; no media render or publication."""
from pathlib import Path
import re
from front_common import encode, load, project, require, safe, sha
import front_safety

SCOPE='handoff-export-v3.1'
CONSENT='.front-runtime/HANDOFF_V31_CONSENT.json'
SCHEMA='timeledger.handoff-v3.1-export-consent.v1'
BINDINGS={'script_sha256','master_sha256','timing_sha256','shots_sha256','words_sha256','quotes_sha256'}

def _bindings(value):
    require(type(value) is dict and set(value)==BINDINGS and all(type(v) is str and re.fullmatch('[0-9a-f]{64}',v) for v in value.values()), 'Exact input hashes required')
    return value

def _identity(root):
    p=project(root);pid=p.get('authorization_origin',{}).get('project_id');run=p.get('run_key')
    require(isinstance(pid,str) and pid.strip() and isinstance(run,str) and run.strip(), 'Project identity required')
    return pid,run

def require_export_consent(root,bindings):
    """Both existing general consent and this exact action/input grant are required."""
    _bindings(bindings)
    front_safety.require_consent(root)
    pid,run=_identity(root);doc=load(safe(root,CONSENT));current=sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())
    require(type(doc) is dict and set(doc)=={'schema','scope','project_id','run_key','bindings','owner_message','intent_ref','front_consent_sha256'}, 'Invalid v3.1 export consent record')
    require(doc['schema']==SCHEMA and doc['scope']==SCOPE and doc['project_id']==pid and doc['run_key']==run, 'V3.1 export consent scope or project mismatch')
    require(doc['bindings']==bindings and doc['front_consent_sha256']==current, 'V3.1 export consent input or grant mismatch')
    require(isinstance(doc['owner_message'],str) and bool(doc['owner_message'].strip()) and isinstance(doc['intent_ref'],str) and bool(doc['intent_ref'].strip()), 'Actual owner message and reference required')
    return doc

def _record_scope(root,bindings,message,intent_ref):
    _bindings(bindings);front_safety.require_consent(root);pid,run=_identity(root)
    require(isinstance(message,str) and message.strip() and isinstance(intent_ref,str) and intent_ref.strip(), 'Actual owner message and reference required')
    doc={'schema':SCHEMA,'scope':SCOPE,'project_id':pid,'run_key':run,'bindings':bindings,'owner_message':message,'intent_ref':intent_ref,'front_consent_sha256':sha(safe(root,'.front-runtime/CONSENT.json').read_bytes())}
    target=safe(root,CONSENT,False)
    require(not target.exists(), 'Export consent already exists; never overwrite')
    with target.open('xb') as f:f.write(encode(doc))
    return doc


def prepare(root, ledger=None):
    """Read accepted producer inputs and derive the exact v3.1 package inputs."""
    from front_handoff_v2 import decode
    from v3_word_assembly import assemble
    rs, source, manifest = assemble(root, ledger, project_words=True)
    original_timing = source['timing/timing.json']
    timing = decode(original_timing)
    rows = decode(source['timing/shots.json'])['shots']
    shots = [{k: row[k] for k in ('shot_id', 'narration', 'visual_intent', 'start_frame', 'end_frame')} for row in rows]
    from handoff_v31_evidence import project as quote_projection
    state = rs.obj('STATE.json')
    paths = [p for p in ('audio/ALIGNMENT_V3.json', 'audio/ALIGNMENT_REPORT.json') if p in state['evidence']]
    require(len(paths)==1, 'One state-bound v3 alignment output required')
    report = rs.obj(paths[0])
    require(sha(rs.read(paths[0]))==state['evidence'][paths[0]], 'V3 alignment evidence changed')
    record = decode(source['evidence/timing-confirmation.json'])
    precision = decode(source['episode.json'])['timing_precision']
    projected = decode(source['handoff/projected-words.json'])['words']
    word_gaps = [gap for gap in manifest['gaps'] if gap['field'].startswith('timing.words.') and gap['field'].endswith('.start')]
    words = {'words': projected, 'alignment_status': precision['alignment_status'], 'estimated': precision['estimated'], 'measured_exact_boundaries': report['measured_exact_boundaries'], 'exact_word_boundaries_verified': record['exact_word_boundaries_verified'], 'timing_acceptance': record['status'], 'accepted_precision_limits': record['accepted_precision_limits'] + [gap['reason'] for gap in word_gaps]}
    ledger = decode(source['claims/ledger.json'])
    quote_rows, quote_gaps = quote_projection(ledger, [r['shot_id'] for r in shots])
    gaps = manifest['gaps'] + quote_gaps
    files = {
        'script/locked-script.md': source['script/locked-script.md'],
        'audio/narration.wav': source['audio/narration.wav'],
        'timing/timing.json': encode({'schema': 'timeledger.studio-handoff.v3.timing', 'fps': timing['fps'], 'spans': [{k: row[k] for k in ('shot_id', 'start_frame', 'end_frame')} for row in shots]}),
        'timing/shots.json': encode({'schema': 'timeledger.studio-handoff.v3.shots', 'shots': shots}),
        'GAPS.json': encode({'schema': 'timeledger.studio-handoff.v3.gaps', 'gaps': gaps}),
        'timing/words.json': encode(words),
        'evidence/quotes.json': encode({'schema':'timeledger.studio-handoff.v3.1.quotes', 'ledger':ledger, 'shots':quote_rows}),
    }
    consent_bindings = {'script_sha256': sha(files['script/locked-script.md']), 'master_sha256': sha(files['audio/narration.wav']), 'timing_sha256': sha(original_timing), 'shots_sha256': sha(files['timing/shots.json']), 'words_sha256':sha(files['timing/words.json']), 'quotes_sha256':sha(files['evidence/quotes.json'])}
    package_bindings = {**consent_bindings, 'timing_sha256': sha(files['timing/timing.json'])}
    files['directing_inputs.json'] = encode({'schema': 'timeledger.directing-inputs.v2', 'bindings': {k:package_bindings[k] for k in ('script_sha256','master_sha256','timing_sha256','shots_sha256')}, 'shots': [{k: row[k] for k in ('shot_id', 'narration', 'visual_intent')} for row in shots]})
    files['manifest.json'] = encode({'schema': 'timeledger.studio-handoff.v3.1', 'schema_version': 3, 'expected': {'files': 9, 'shots': len(shots), 'gaps': len(gaps)}, 'gaps': gaps, 'files': {name: {'sha256': sha(raw), 'bytes': len(raw)} for name, raw in sorted(files.items())}, 'bindings': {**package_bindings, 'directing_inputs_sha256': sha(files['directing_inputs.json'])}})
    rs.recheck()
    return rs, files, consent_bindings


def inspect_bindings(root, ledger=None):
    """Preview exact accepted inputs; does not grant consent or write files."""
    front_safety.require_consent(root)
    _, _, bindings = prepare(root, ledger)
    return bindings


def record_consent(root, bindings, message, intent_ref, ledger=None):
    """Record an actual owner grant only for the previously displayed hashes."""
    expected = inspect_bindings(root, ledger)
    require(_bindings(bindings) == expected, 'Approved hashes differ from current inputs')
    return _record_scope(root, expected, message, intent_ref)


def export(root, out, ledger=None, *, listening_receipt=None):
    import io, tempfile, zipfile
    from front_common import publish_dir
    from front_handoff_v2 import FIXED_ZIP_DATE
    from front_handoff_v31 import verify_bundle
    front_safety.require_consent(root)
    rs, files, bindings = prepare(root, ledger)
    if listening_receipt:
        from v31_listening import require_export
        require_export(root, listening_receipt, rs, bindings)
    else:
        require(project(root).get('front_gate_model')!='v31' and not list((Path(root)/'FRONT').glob('v31-text-approval-*')), 'V3.1 witnessed projects require listening-bound export')
        require_export_consent(root, bindings)
    target = Path(out).absolute()
    require(not target.resolve().is_relative_to(rs.root), 'Output must be outside project')
    require(not any(p.is_symlink() for p in (target, *target.parents)), 'Linked output path')
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        for name, raw in sorted(files.items()):
            info = zipfile.ZipInfo(name, FIXED_ZIP_DATE)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, raw)
    data = buf.getvalue()
    with tempfile.TemporaryDirectory(prefix='v31-verify-') as tmp:
        archive = Path(tmp) / 'HANDOFF_V31.zip'
        archive.write_bytes(data)
        result = verify_bundle(archive)
    checksums = (sha(data) + '  HANDOFF_V31.zip\n').encode('ascii')
    rs.recheck()
    if listening_receipt:
        require_export(root, listening_receipt, rs, bindings)
    else:
        require_export_consent(root, bindings)
    action = publish_dir(target, {'HANDOFF_V31.zip': data, 'CHECKSUMS.sha256': checksums})
    return {**result, 'action': action, 'directory': str(target), 'archive': str(target / 'HANDOFF_V31.zip')}


def main(argv=None):
    import argparse, json, sys
    from front_common import decode
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for name in ('inspect', 'consent', 'export'):
        cmd = sub.add_parser(name)
        cmd.add_argument('--project', required=True)
        cmd.add_argument('--ledger')
        if name == 'consent':
            cmd.add_argument('--bindings', required=True, help='Exact JSON object returned by inspect')
            cmd.add_argument('--message', required=True, help='Actual owner approval message')
            cmd.add_argument('--intent-ref', required=True, help='Reference to actual owner approval')
        if name == 'export':
            cmd.add_argument('--out', required=True)
    args = parser.parse_args(argv)
    try:
        if args.action == 'inspect': result = inspect_bindings(args.project, args.ledger)
        elif args.action == 'consent': result = record_consent(args.project, decode(args.bindings.encode()), args.message, args.intent_ref, args.ledger)
        else: result = export(args.project, args.out, args.ledger)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'FAIL', 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
