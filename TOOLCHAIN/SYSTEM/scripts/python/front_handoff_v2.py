"""TimeLedger front-half -> independent studio. Sentence-shot handoff-v2; stdlib only.

Read project evidence, never renew locks, align, render, synthesize or fetch.
Publish an immutable directory containing one deterministic ZIP and checksums.
"""
from __future__ import annotations

import argparse
import csv_io
import hashlib
import io
import json
import math
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tempfile
import wave
import zipfile

SCHEMA = 'timeledger.studio-handoff.v2'
CONTRACT = Path(__file__).resolve().parents[2] / 'contracts' / 'handoff-v2'
MAX_JSON = 16_000_000
FIXED_ZIP_DATE = (1980, 1, 1, 0, 0, 0)
LEGACY = {
    'run_key': 'RUN-20261031-ivar-kreuger-e1',
    'script_sha256': 'c1b2073a3db57864a4d577bd205c9c53b66ab24fa11137b03ca1a83e2dbfa0b6',
    'text_lock_sha256': 'b31d8d1635a55cf23e75b7c7c7e9b035d70c5de85f2331f7474c49dde4a766b8',
    'master_sha256': '7f8c1db211624e907f903ab93336fb39ef29a8813de1506054d8ad702e47b37b',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + '\n').encode('utf-8')


def strict_pairs(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'Duplicate JSON key: ' + key)
        result[key] = value
    return result


def decode(raw):
    require(len(raw) <= MAX_JSON, 'JSON exceeds 16 MB')
    def constant(value):
        raise ValueError('Non-finite JSON: ' + value)
    def number(value):
        n = float(value)
        require(math.isfinite(n), 'Non-finite JSON number')
        return n
    return json.loads(raw, object_pairs_hook=strict_pairs, parse_constant=constant, parse_float=number)


def relative(value):
    require(isinstance(value, str) and value and '\\' not in value and '\x00' not in value,
            'Unsafe relative path')
    p = PurePosixPath(value)
    require(not p.is_absolute() and not any(x in ('..', '.') for x in value.split('/'))
            and not any(not x for x in value.split('/')), 'Unsafe relative path: ' + value)
    return value


class ReadSet:
    def __init__(self, root):
        raw = Path(root).absolute()
        require(not any(p.is_symlink() for p in (raw, *raw.parents)), 'Linked project root')
        require(raw.is_dir(), 'Project directory missing')
        self.root = raw.resolve()
        self.files = {}

    def path(self, rel):
        relative(rel)
        p = self.root / rel
        require(not any(x.is_symlink() for x in (p, *p.parents)), 'Symlink refused: ' + rel)
        require(p.is_file() and p.resolve().is_relative_to(self.root), 'Missing/unsafe file: ' + rel)
        return p

    def read(self, rel):
        raw = self.path(rel).read_bytes()
        digest = sha(raw)
        if rel in self.files:
            require(self.files[rel]['sha256'] == digest, 'Input changed during export: ' + rel)
        self.files[rel] = {'sha256': digest, 'bytes': len(raw)}
        return raw

    def obj(self, rel):
        value = decode(self.read(rel))
        require(isinstance(value, dict), 'JSON object required: ' + rel)
        return value

    def recheck(self):
        for rel, row in list(self.files.items()):
            require(sha(self.path(rel).read_bytes()) == row['sha256'], 'Input changed before commit: ' + rel)


def norm(text):
    return ' '.join(text.split())


def visual_intents(sentences, draft_raw):
    """Match unapproved draft recipes to exact locked sentence text; never infer recipes."""
    if draft_raw is None:
        return ['none'] * len(sentences)
    draft = draft_raw.decode('utf-8')
    lines = draft.splitlines()
    entries = []
    for index, line in enumerate(lines):
        match = re.fullmatch(r'\s*(.*?)\s+\[([a-z][a-z0-9_]*)\]\s*', line)
        if match:
            entries.append((index, norm(match.group(1)), match.group(2)))
    results, used, last = [], set(), -1
    for sentence in sentences:
        expected = norm(sentence['text'])
        candidates = []
        for i, line in enumerate(lines):
            if i <= last or not line.strip() or line.lstrip().startswith(('#', '-', '*')):
                continue
            m = re.fullmatch(r'\s*(.*?)\s+\[([a-z][a-z0-9_]*)\]\s*', line)
            text = norm(m.group(1) if m else line)
            if text == expected:
                candidates.append((i, m.group(2) if m else 'none'))
        require(len(candidates) == 1, 'Visual-intent draft sentence missing or ambiguous: ' + sentence['sentence_id'])
        last, intent = candidates[0]
        if intent != 'none': used.add(last)
        results.append(intent)
    require(used == {i for i, _, _ in entries}, 'Unmatched visual-intent marker in draft')
    return results


def validate_visual_intents(sentences, shots, draft_raw):
    expected = visual_intents(sentences, draft_raw)
    require(len(shots) == len(expected), 'Visual-intent shot count mismatch')
    for sentence, shot, intent in zip(sentences, shots, expected):
        require('visual_intent' in shot and shot['visual_intent'] == intent,
                'Visual-intent marker missing or changed: ' + sentence['sentence_id'])
    return True


def unpack_ledger(raw, gaps):
    text = raw.decode('utf-8-sig')
    reader = csv_io.dict_reader(io.StringIO(text))
    fields = reader.fieldnames or []
    require(len(set(fields)) == len(fields), 'Duplicate CSV column')
    require({'claim_id', 'claim'}.issubset(fields), 'Ledger needs claim_id and claim columns')
    claims = []
    ids = set()
    for line, row in enumerate(reader, 2):
        require(None not in row, 'Extra CSV fields at line %d' % line)
        cid = (row.get('claim_id') or '').strip()
        require(cid and cid not in ids, 'Missing/duplicate claim_id at line %d' % line)
        ids.add(cid)
        require(bool((row.get('claim') or '').strip()), 'Claim text missing: ' + cid)
        def split(key):
            return [x.strip() for x in (row.get(key) or '').split('|') if x.strip()]
        source = {'refs': split('source_refs'), 'urls': split('source_urls'),
                  'capture_files': split('source_capture_files'),
                  'capture_sha256': split('source_capture_sha256'),
                  'locator': (row.get('source_locator') or '').strip() or None}
        limitations = (row.get('limitations') or '').strip() or None
        quantities = None
        if (row.get('quantities_json') or '').strip():
            quantities = decode(row['quantities_json'].encode())
            require(isinstance(quantities, list), 'quantities_json must be array: ' + cid)
            for q in quantities:
                require(isinstance(q, dict) and set(q) == {'kind', 'value', 'unit', 'literal'},
                        'Quantity requires kind/value/unit/literal: ' + cid)
                require(q['kind'] in ('amount', 'date', 'year', 'count', 'percentage', 'other')
                        and isinstance(q['value'], str) and q['value']
                        and (q['unit'] is None or isinstance(q['unit'], str))
                        and isinstance(q['literal'], str) and q['literal'], 'Invalid quantity: ' + cid)
        def gap(field, reason):
            gaps.append({'claim_id': cid, 'field': field, 'reason': reason})
        if not source['refs'] and not source['urls']:
            gap('source', 'No source references or URLs in source ledger')
        if not source['urls']:
            gap('source.urls', 'No source URLs in source ledger; refs are not resolved or invented')
        if source['locator'] is None:
            gap('source.locator', 'No source locator in source ledger')
        if limitations is None:
            gap('limitations', 'Missing in source ledger; absence does not mean no limitations')
        if quantities is None:
            gap('quantities', 'No explicit structured quantities; not inferred from prose or narration')
        claims.append({'claim_id': cid, 'text': row['claim'], 'source': source,
                       'limitations': limitations, 'quantities': quantities,
                       'evidence_status': row.get('evidence_status') or None,
                       'scope_basis': row.get('scope_basis') or None,
                       'contradictions': row.get('contradictions') or None,
                       'sentence_id': row.get('narration_sentence_id') or None,
                       'sentence_text': row.get('narration_sentence') or None,
                       'source_row': line, 'original_fields': row})
    require(bool(claims), 'Empty claim ledger')
    return claims


def assert_clock(timing, owner, words, spans, master, record):
    fps = timing.get('fps')
    require(type(fps) in (int, float) and math.isfinite(fps) and 0 < fps <= 120, 'Invalid fps')
    require(owner.get('fps') == fps, 'Owner/accepted timing fps mismatch')
    rows = timing.get('spans')
    require(isinstance(rows, list) and rows and isinstance(owner.get('shots'), list), 'Missing timing shots')
    require(len(rows) == len(owner['shots']), 'Owner/accepted shot count mismatch')
    require(isinstance(spans.get('spans'), list) and len(spans['spans']) == len(rows), 'Span count mismatch')
    require(isinstance(words.get('words'), list) and words['words'], 'Missing word timestamps')
    out, seen = [], set()
    end = 0
    for index, (r, o, s) in enumerate(zip(rows, owner['shots'], spans['spans'])):
        sid = r.get('shot_id')
        require(isinstance(sid, str) and sid and sid not in seen, 'Missing/duplicate shot ID')
        seen.add(sid)
        for key in ('shot_id', 'start_frame', 'end_frame', 'start_seconds', 'end_seconds', 'narration'):
            require(r.get(key) == o.get(key), 'Owner/accepted timing mismatch: ' + sid + '/' + key)
        require(s.get('shot_id') == sid and norm(s.get('narration', '')) == norm(r.get('narration', '')),
                'Spans/accepted timing narration mismatch: ' + sid)
        a, b = r.get('start_frame'), r.get('end_frame')
        require(type(a) is int and type(b) is int and a == end and b > a, 'Non-contiguous frame window: ' + sid)
        for key in ('start_seconds', 'end_seconds'):
            value = r.get(key)
            require(type(value) in (int, float) and math.isfinite(value) and value >= 0, 'Invalid seconds')
        require(r['end_seconds'] > r['start_seconds'], 'Invalid seconds interval')
        from decimal import Decimal
        require(Decimal(str(r['end_seconds'])) - Decimal(str(r['start_seconds'])) <= Decimal('30'),
                'Span exceeds 30 seconds: ' + sid)
        require(abs(a-r['start_seconds']*fps) <= .500001 and abs(b-r['end_seconds']*fps) <= .500001,
                'Frame rounding mismatch: ' + sid)
        if index:
            require(r['start_seconds'] == rows[index-1]['end_seconds'], 'Seconds gap/overlap')
        else:
            require(r['start_seconds'] == 0, 'Timeline must start at zero')
        end = b
        out.append({k: r[k] for k in ('shot_id', 'start_frame', 'end_frame', 'start_seconds', 'end_seconds', 'narration')})
    require(end == owner.get('total_frames'), 'Total frames mismatch')
    require(abs(owner['duration_seconds']-end/fps) <= 1/fps, 'Duration mismatch')
    require(timing.get('audio', {}).get('mode') == 'master', 'Expected existing accepted master timing')
    require(owner.get('audio_sha256') == sha(master) == record.get('audio_sha256'), 'Master hash mismatch')
    try:
        with wave.open(io.BytesIO(master), 'rb') as w:
            require(w.getcomptype() == 'NONE', 'Compressed WAV refused')
            frames, rate, channels, width = w.getnframes(), w.getframerate(), w.getnchannels(), w.getsampwidth()
            pcm = w.readframes(frames)
            require(len(pcm) == frames*channels*width, 'Truncated WAV')
    except (wave.Error, EOFError) as exc:
        raise ValueError('Invalid PCM WAV: ' + str(exc)) from None
    duration = frames/rate
    require(abs(duration-owner['duration_seconds']) <= 1/fps, 'WAV/accepted timing duration mismatch')
    last_start = -1
    for word in words['words']:
        require(isinstance(word, dict) and isinstance(word.get('word'), str) and word['word'], 'Invalid word')
        a, b = word.get('start'), word.get('end')
        require(all(type(v) in (int, float) and math.isfinite(v) for v in (a, b))
                and 0 <= a < b <= duration+1/fps and a >= last_start, 'Invalid/non-monotonic word timestamp')
        if word.get('shot_id') is not None:
            require(word['shot_id'] in seen, 'Word references unknown shot')
        last_start = a
    return out, {'fps': fps, 'total_frames': end, 'duration_seconds': duration,
                 'sample_rate': rate, 'channels': channels, 'sample_width_bytes': width}


def _assemble(project, ledger=None, *, include_directing=True):
    rs = ReadSet(project)
    pj = rs.obj('PROJECT.json')
    state = rs.obj('STATE.json')
    require(state.get('schema') == 'ledger.production-state.v1', 'Unknown timing acceptance schema')
    require(state.get('state') == 'TIMING_ACCEPTED', 'Accepted timing state required')
    unsigned = {k: v for k, v in state.items() if k != 'seal'}
    seal = hashlib.sha256(json.dumps(unsigned, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    require(seal == state.get('seal'), 'STATE seal mismatch')
    evidence = state.get('evidence')
    require(isinstance(evidence, dict) and evidence, 'Missing acceptance evidence')
    for rel, digest in evidence.items():
        require(sha(rs.read(rel)) == digest, 'Acceptance evidence changed: ' + rel)
    export = rs.obj('AUDIO_HANDOFF/NARRATION_EXPORT.json')
    require(export.get('schema') == 'ledger.narration-export.v1', 'Unknown narration export')
    script_rel = relative(export.get('script_file'))
    script = rs.read(script_rel)
    require(sha(script) == export.get('script_sha256'), 'Script differs from narration export')
    lock_rel = str(PurePosixPath(script_rel).with_suffix('.text-lock.json'))
    lock = rs.obj(lock_rel)
    require(sha(rs.read(lock_rel)) == export.get('text_lock', {}).get('text_lock_sha256'), 'Text Lock changed')
    require(lock.get('state') == 'TEXT_LOCKED', 'TEXT_LOCKED required')
    # Existing native parser and Text Lock validation, never a replacement algorithm.
    import importlib.util
    parser_path = Path(__file__).with_name('production') / 'parse.py'
    spec = importlib.util.spec_from_file_location('front_handoff_native_parser', parser_path)
    parser = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    parsed = parser.read_script(rs.path(script_rel))
    require(not parsed.errors and bool(parsed.chunks), 'Native locked-script parse failed')
    spoken = parser.spoken_fingerprint(parsed)
    require(spoken == lock.get('spoken_sha256') == export.get('text_lock', {}).get('spoken_sha256'), 'Spoken Text Lock mismatch')
    audit_rel = relative((PurePosixPath(script_rel).parent / lock['audit']['file']).as_posix())
    rs.read(audit_rel)
    plan_rel = str(PurePosixPath(script_rel).with_suffix('.duration-plan.json'))
    rs.read(plan_rel)
    import script_locks
    script_locks.text_lock(rs.path(script_rel), spoken)
    host = relative(pj.get('host'))
    record_rel = host + '/out/owner-listening/RECORD.json'
    record = rs.obj(record_rel)
    require(record.get('schema') == 'reviewed-estimate@1' and record.get('status') == 'CONFIRMED'
            and record.get('evidence_basis') == 'owner-listening-checkpoints@1'
            and record.get('blocked_shots') == [], 'Confirmed owner timing record required')
    for key in ('script', 'text_lock', 'narration_script', 'narration_export'):
        ref = record.get('bindings', {}).get(key, {})
        require(sha(rs.read(relative(ref.get('file')))) == ref.get('sha256'), 'Timing binding changed: ' + key)
    require(record.get('spoken_sha256') == spoken, 'Timing record/script mismatch')
    master_rel = relative(record.get('master_binding', {}).get('file'))
    master = rs.read(master_rel)
    require(sha(master) == record['master_binding'].get('sha256'), 'Master binding changed')
    timing_rel, words_rel = host + '/src/data/timing.json', host + '/src/data/words.json'
    timing_raw, words_raw = rs.read(timing_rel), rs.read(words_rel)
    timing, words = decode(timing_raw), decode(words_raw)
    require(sha(timing_raw) == record.get('timing_sha256'), 'Accepted timing hash mismatch')
    owner_rel = 'audio/owner/timing.json'
    owner_raw = rs.read(owner_rel)
    owner = decode(owner_raw)
    require(sha(owner_raw) == timing.get('owner_package_timing_sha256')
            == record.get('source_report', {}).get('owner_timing_json_sha256'), 'Owner timing hash mismatch')
    report_rel = relative(host + '/' + record.get('source_report', {}).get('file', ''))
    require(sha(rs.read(report_rel)) == record['source_report'].get('sha256'), 'Source timing report changed')
    intake = rs.obj('audio/AUDIO_INTAKE_RECEIPT.json')
    require(intake.get('master', {}).get('sha256') == sha(master)
            and intake.get('files_sha256', {}).get('words.json') == sha(words_raw)
            and intake.get('files_sha256', {}).get('timing.json') == sha(owner_raw), 'Intake identities mismatch')
    spans_raw = rs.read('AUDIO_HANDOFF/spans.json')
    spans = decode(spans_raw)
    from front_audio import validate_span_shots
    validate_span_shots(spans.get('spans'), rs.obj('AUDIO_HANDOFF/NARRATION_SHOTS.json').get('shots'),
                        owner.get('shots'))
    rows, clock = assert_clock(timing, owner, words, spans, master, record)
    import front_text
    sentence_spec_rel = relative(pj['front_draft']['directory'] + '/spec.json')
    sentence_spec_raw = rs.read(sentence_spec_rel)
    sentence_spec = decode(sentence_spec_raw)
    rendered, sentence_rows, _ = front_text.render(sentence_spec, pj['run_key'])
    require(rendered == script and sha(sentence_spec_raw) == pj['front_draft']['spec_sha256'], 'Sentence spec is not the reviewed locked script')
    derived = front_text.short_spans(rs.root, rs.path(script_rel))['spans']
    chunks = {x['shot_id']: x['narration'] for x in derived}
    require(list(chunks) == [x['shot_id'] for x in rows], 'Sentence/timing shot identities differ')
    for row in rows:
        require(norm(chunks[row['shot_id']]) == norm(row['narration']), 'Script/timing narration mismatch')
    gaps = []
    if ledger is None:
        candidates = sorted(rs.root.glob('Episode_Claim_Ledger*.csv'))
        require(len(candidates) == 1, 'Specify --ledger explicitly; no latest-ledger guessing')
        ledger = candidates[0].relative_to(rs.root).as_posix()
    ledger_raw = rs.read(relative(ledger))
    claims = unpack_ledger(ledger_raw, gaps)
    require(len(sentence_rows) == len(rows), 'Sentence/shot count mismatch')
    for claim in claims:
        expected_mappings = [{'sentence_id': s['sentence_id'], 'shot_id': s['shot_id'], 'text': s['text']}
                             for s in sentence_rows if claim['claim_id'] in s['claim_ids']]
        raw_mapping = claim['original_fields'].get('narration_mappings_json')
        require(raw_mapping and decode(raw_mapping.encode()) == expected_mappings,
                'Ledger projection/sentence claim mappings differ: ' + claim['claim_id'])
        claim['shot_ids'] = [r['shot_id'] for s, r in zip(sentence_rows, rows)
                             if claim['claim_id'] in s['claim_ids']]
    # The recipe-bearing draft is separate from the text lock: exact sentence matching
    # proves alignment, not editorial approval of the visual choices.
    visual_rel = 'DRAFT_SCRIPT_v2.md'
    visual_path = rs.root / visual_rel
    visual_raw = rs.read(visual_rel) if visual_path.exists() else None
    intents = visual_intents(sentence_rows, visual_raw)
    for sentence, row, intent in zip(sentence_rows, rows, intents):
        row['claim_ids'] = list(sentence['claim_ids'])
        row['visual_intent'] = intent
    validate_visual_intents(sentence_rows, rows, visual_raw)
    legacy = (pj.get('run_key') == LEGACY['run_key'] and sha(script) == LEGACY['script_sha256']
              and sha(rs.read(lock_rel)) == LEGACY['text_lock_sha256'] and sha(master) == LEGACY['master_sha256'])
    identity = {'run_key': pj.get('run_key'), 'project_id': pj.get('authorization_origin', {}).get('project_id'),
                'title': pj.get('title'), 'language': pj.get('language'), 'clock': clock,
                'script_sha256': sha(script), 'text_lock_sha256': sha(rs.read(lock_rel)),
                'master_sha256': sha(master), 'timing_sha256': sha(timing_raw), 'words_sha256': sha(words_raw),
                'kreuger_legacy_exception': legacy,
                'timing_precision': {k: timing.get(k) for k in ('estimated', 'alignment_status', 'timing_basis', 'timing_policy')},
                'timing_acceptance': 'Owner-confirmed, hash-bound; not cryptographic authentication or measured word accuracy',
                'render_approval': False, 'publication_approval': False}
    for field in ('title', 'language'):
        if identity[field] is None:
            gaps.append({'claim_id': None, 'field': 'episode.' + field, 'reason': 'Not explicitly present in PROJECT.json'})
    payload = {
        'script/locked-script.md': script,
        'script/text-lock.json': rs.read(lock_rel),
        'script/sentence-spec.json': sentence_spec_raw,
        'script/narration-script.txt': rs.read('AUDIO_HANDOFF/NARRATION_SCRIPT.txt'),
        'claims/ledger.json': canonical({'schema': SCHEMA + '.ledger', 'claims': claims}),
        'claims/source-ledger.csv': ledger_raw,
        'audio/narration.wav': master,
        'timing/timing.json': timing_raw,
        'timing/owner-timing.json': owner_raw,
        'timing/words.json': words_raw,
        'timing/spans.json': spans_raw,
        'timing/shots.json': canonical({'schema': SCHEMA + '.shots', 'frame_interval': '[start_frame,end_frame)', 'clock': clock, 'shots': rows}),
        'episode.json': canonical({'schema': SCHEMA + '.episode', **identity}),
        'evidence/timing-state.json': rs.read('STATE.json'),
        'evidence/timing-confirmation.json': rs.read(record_rel),
        'evidence/audio-intake-receipt.json': rs.read('audio/AUDIO_INTAKE_RECEIPT.json'),
        'evidence/narration-export.json': rs.read('AUDIO_HANDOFF/NARRATION_EXPORT.json'),
        'evidence/text-audit.json': rs.read(audit_rel),
        'evidence/duration-plan.json': rs.read(plan_rel),
        'schema/manifest.schema.json': (CONTRACT/'manifest.schema.json').read_bytes(),
        'schema/ledger.schema.json': (CONTRACT/'ledger.schema.json').read_bytes(),
        'schema/shots.schema.json': (CONTRACT/'shots.schema.json').read_bytes(),
        'schema/episode.schema.json': (CONTRACT/'episode.schema.json').read_bytes(),
        'README.md': (CONTRACT/'README.md').read_bytes(),
    }
    if visual_raw is not None:
        payload['script/visual-intent-draft.md'] = visual_raw
    if include_directing:
        from directing_inputs import validate_payload
        payload['directing_inputs.json'] = rs.read('DIRECTING_INPUTS.json')
        payload['directing/PLATE_CATALOG.txt'] = rs.read('PLATE_CATALOG.txt')
        # Strict decode first (duplicate keys and nonfinite numbers are errors).
        decode(payload['directing_inputs.json'])
        report = validate_payload(payload)
        payload['directing/validation.json'] = canonical(report)
        if (rs.root/'K25_OWNER_REQUEST.txt').is_file():
            payload['directing/owner-request.txt'] = rs.read('K25_OWNER_REQUEST.txt')
    for name in ('words', 'spans', 'accepted-timing', 'owner-timing'):
        payload['schema/' + name + '.schema.json'] = (CONTRACT/(name + '.schema.json')).read_bytes()
    gaps = sorted(gaps, key=lambda g: (g['claim_id'] or '', g['field'], g['reason']))
    # The CSV supplies references; capture files are not silently bundled or fetched.
    payload['GAPS.json'] = canonical({'schema': SCHEMA + '.gaps', 'gaps': gaps})
    payload['GAPS.md'] = ('# Explicit handoff gaps\n\nNo values were inferred to fill these gaps. They do not block this export.\n\n' +
                          '\n'.join('- `%s` / `%s`: %s' % (g['claim_id'] or 'episode', g['field'], g['reason']) for g in gaps) + '\n').encode()
    payload['README.md'] += b'\n## Package-specific explicit gaps\n\n' + payload['GAPS.md']
    code_root = Path(__file__).resolve().parents[3]
    code_names = ['SYSTEM/scripts/python/' + name for name in
                  ('front_handoff_v2.py', 'directing_inputs.py', 'audioflow/spoken.py', 'audioflow/tolerant.py', 'front_text.py', 'handoff_contract.py', 'script_locks.py', 'adaptive_duration.py', 'production/parse.py')]
    producer = {'name': 'TimeLedger front-half handoff exporter', 'version': 'sentence-spans-v2-directing-inputs-v1',
                'source_sha256': sha(canonical({name: sha((code_root/name).read_bytes()) for name in code_names})),
                'base_checkpoint_sha256': 'e1644000976b07e4a61aaaeda7ecff64aee0f6f66d7b8b56bcb0a0be21654a81'}
    schema_digests = {k: sha(v) for k, v in payload.items() if k.startswith('schema/')}
    fingerprint = sha(canonical({'schema': SCHEMA, 'inputs': rs.files, 'schemas': schema_digests,
                                 'readme': sha(payload['README.md']), 'producer': producer, 'ledger_path': ledger}))
    manifest = {'schema': SCHEMA, 'schema_version': 2, 'status': 'EXPORTED_WITH_GAPS' if gaps else 'EXPORTED',
                'input_fingerprint': fingerprint, 'producer': producer, 'episode': identity,
                'inputs': dict(sorted(rs.files.items())),
                'files': {k: {'sha256': sha(v), 'bytes': len(v)} for k, v in sorted(payload.items())},
                'gaps': gaps, 'gap_count': len(gaps),
                'source_captures': 'Reference metadata only; not bundled, fetched or independently verified',
                'authority': 'No render, review, factual-truth or publication approval is created',
                'self_hash_policy': 'Payload hashes in manifest; manifest and ZIP hashes in external CHECKSUMS.sha256'}
    payload['manifest.json'] = canonical(manifest)
    rs.recheck()
    return rs, payload, manifest


def assemble(project, ledger=None):
    # There is no export opt-out. Historical archives can still be verified.
    return _assemble(project, ledger, include_directing=True)


def directing_context(project, out, ledger=None):
    """Authoring inputs only; no bundle or approval. Never modifies the project."""
    rs, payload, _ = _assemble(project, ledger, include_directing=False)
    target = Path(out).absolute()
    require(not target.exists() and not target.resolve().is_relative_to(rs.root), 'Context output must be new and outside project')
    require(not any(p.is_symlink() for p in (target, *target.parents)), 'Linked context path')
    names = ['episode.json','script/locked-script.md','timing/shots.json','timing/words.json','claims/ledger.json']
    target.mkdir(parents=True)
    for name in names:
        p = target/name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(payload[name])
    rs.recheck()
    return {'status':'AUTHORING_CONTEXT_ONLY','directory':str(target),'files':names,'exported':False}


def write_zip(path, payload):
    # Stored entries avoid compression-library differences and costly repeated WAV compression.
    with zipfile.ZipFile(path, 'w', compression=zipfile.ZIP_STORED, allowZip64=True) as z:
        for name, raw in sorted(payload.items()):
            info = zipfile.ZipInfo(name, FIXED_ZIP_DATE)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            info.compress_type = zipfile.ZIP_STORED
            z.writestr(info, raw)


def verify_bundle(archive):
    """Portable verification of exact members, bytes, schema identity and clock bindings."""
    path = Path(archive)
    require(path.is_file() and not path.is_symlink(), 'Unsafe/missing ZIP')
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)), 'Duplicate ZIP member')
        for name in names:
            relative(name)
            info = z.getinfo(name)
            require((info.external_attr >> 16) & 0o170000 != 0o120000 and not (info.flag_bits & 1), 'Unsafe ZIP entry')
            require(info.file_size <= 600_000_000, 'Oversized ZIP member')
        m = decode(z.read('manifest.json'))
        require(m.get('schema') == SCHEMA and m.get('schema_version') == 2, 'Unsupported handoff schema')
        require(set(names) == set(m['files']) | {'manifest.json'}, 'ZIP membership mismatch')
        for name, row in m['files'].items():
            raw = z.read(name)
            require(len(raw) == row['bytes'] and sha(raw) == row['sha256'], 'Payload hash mismatch: ' + name)
        require(m['gap_count'] == len(m['gaps']) and decode(z.read('GAPS.json'))['gaps'] == m['gaps'], 'Gap list mismatch')
        require(m['status'] == ('EXPORTED_WITH_GAPS' if m['gaps'] else 'EXPORTED'), 'Gap status mismatch')
        from handoff_contract import validate
        for member, contract in [('manifest.json', 'manifest'), ('claims/ledger.json', 'ledger'),
                                  ('timing/shots.json', 'shots'), ('episode.json', 'episode'),
                                  ('timing/words.json', 'words'), ('timing/spans.json', 'spans'),
                                  ('timing/timing.json', 'accepted-timing'), ('timing/owner-timing.json', 'owner-timing')]:
            embedded = z.read('schema/' + contract + '.schema.json')
            current = (CONTRACT/(contract + '.schema.json')).read_bytes()
            legacy_shots = (contract == 'shots' and sha(embedded) ==
                            '7ac4fad4f7d44ab6f089cd99742ad8accbb0d1b0e2b528bb2b15608525c4a09e')
            require(embedded == current or legacy_shots, 'V2 schema changed')
            validate(decode(z.read(member)), decode(embedded))
        suffix = b'\n## Package-specific explicit gaps\n\n' + z.read('GAPS.md')
        readme = z.read('README.md')
        historical_readme = (readme.endswith(suffix) and
            sha(readme[:-len(suffix)]) == '2638243246bc0445ec40ffc2be9470ae1cb178cabd158aec008ca08afda8acb9')
        current_readme = readme == (CONTRACT/'README.md').read_bytes() + suffix
        require(current_readme or historical_readme, 'V2 README or gap appendix changed')
        directing_names = {'directing_inputs.json','directing/PLATE_CATALOG.txt','directing/validation.json'}
        has_directing = bool(set(names) & directing_names)
        # Only the pinned pre-K25 contract may omit this additive sidecar.
        require(has_directing or (historical_readme and m.get('producer', {}).get('version') == 'sentence-spans-v2-development'), 'Missing directing_inputs.json')
        if has_directing:
            require(directing_names <= set(names) and current_readme, 'Incomplete directing sidecar contract')
            from directing_inputs import validate_payload
            decode(z.read('directing_inputs.json'))
            directing_report = validate_payload({n:z.read(n) for n in (
                'directing_inputs.json','directing/PLATE_CATALOG.txt','episode.json',
                'script/locked-script.md','timing/shots.json','timing/words.json','claims/ledger.json')})
            require(decode(z.read('directing/validation.json')) == directing_report, 'Directing validation report differs')
            for member, source in [('directing_inputs.json','DIRECTING_INPUTS.json'),
                                   ('directing/PLATE_CATALOG.txt','PLATE_CATALOG.txt')]:
                raw = z.read(member)
                require(m['inputs'].get(source) == {'sha256':sha(raw),'bytes':len(raw)}, 'Directing input binding mismatch')
        e = decode(z.read('episode.json'))
        require({k: v for k, v in e.items() if k != 'schema'} == m['episode'], 'Episode identity mismatch')
        for name, field in [('audio/narration.wav', 'master_sha256'), ('script/locked-script.md', 'script_sha256'),
                            ('script/text-lock.json', 'text_lock_sha256'), ('timing/timing.json', 'timing_sha256'),
                            ('timing/words.json', 'words_sha256')]:
            require(sha(z.read(name)) == e[field], 'Episode/payload mismatch')
        require(e['render_approval'] is False and e['publication_approval'] is False, 'Export must not create approval')
        import front_text
        spec = decode(z.read('script/sentence-spec.json'))
        rendered, sentences, _ = front_text.render(spec, e['run_key'])
        require(rendered == z.read('script/locked-script.md'), 'Sentence spec / locked script mismatch')
        counters = {}; expected = []
        for sentence in sentences:
            require(len(front_text.parser().sentences(sentence['text'])) == 1,
                    'Each span must contain exactly one sentence: ' + sentence['sentence_id'])
            beat=sentence['beat']; counters[beat]=counters.get(beat, 0)+1
            expected.append({'shot_id':f'B{beat}_C{counters[beat]}','narration':sentence['text']})
        require(decode(z.read('timing/spans.json'))['spans'] == expected, 'Sentence spec / spans mismatch')
        shots, clock = assert_clock(decode(z.read('timing/timing.json')), decode(z.read('timing/owner-timing.json')),
                                    decode(z.read('timing/words.json')), decode(z.read('timing/spans.json')),
                                    z.read('audio/narration.wav'), decode(z.read('evidence/timing-confirmation.json')))
        saved = decode(z.read('timing/shots.json'))
        require(saved['clock'] == clock == e['clock'], 'Clock mismatch')
        require(len(shots) == len(saved['shots']), 'Normalized shot count mismatch')
        shot_schema = z.read('schema/shots.schema.json')
        if shot_schema == (CONTRACT/'shots.schema.json').read_bytes():
            draft = z.read('script/visual-intent-draft.md') if 'script/visual-intent-draft.md' in names else None
            draft_ref = m['inputs'].get('DRAFT_SCRIPT_v2.md')
            require((draft is None) == (draft_ref is None), 'Visual-intent draft input/payload mismatch')
            if draft is not None:
                require(sha(draft) == draft_ref['sha256'] and len(draft) == draft_ref['bytes'],
                        'Visual-intent draft input binding changed')
            validate_visual_intents(sentences, saved['shots'], draft)
        claims = decode(z.read('claims/ledger.json'))['claims']
        ids = {c['claim_id'] for c in claims}
        require(len(ids) == len(claims), 'Duplicate claim identity')
        for sentence, original, saved_row in zip(sentences, shots, saved['shots']):
            require(all(saved_row.get(k) == v for k, v in original.items()), 'Normalized shot modified')
            require(saved_row['claim_ids'] == sentence['claim_ids'] and set(saved_row['claim_ids']) <= ids,
                    'Shot/approved sentence claim mapping differs')
        for claim in claims:
            expected_ids = [r['shot_id'] for s, r in zip(sentences, saved['shots']) if claim['claim_id'] in s['claim_ids']]
            require(claim['shot_ids'] == expected_ids, 'Claim/approved sentence shot mapping differs')
        return {'schema': SCHEMA, 'status': m['status'], 'zip_sha256': sha(path.read_bytes()),
                'manifest_sha256': sha(z.read('manifest.json')), 'files': len(names),
                'claims': len(claims), 'shots': len(shots), 'gap_count': len(m['gaps']), 'clock': clock,
                'master_sha256': e['master_sha256'], 'input_fingerprint': m['input_fingerprint'],
                'directing_inputs': directing_report if has_directing else 'HISTORICAL_PRE_K25_NOT_INCLUDED'}


def no_replace_rename(source, target):
    """Linux atomic directory publication; never replace even an empty directory."""
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    require(hasattr(libc, 'renameat2'), 'Atomic no-replace rename unavailable; no publication')
    fn = libc.renameat2
    fn.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    fn.restype = ctypes.c_int
    if fn(-100, os.fsencode(source), -100, os.fsencode(target), 1) != 0:
        code = ctypes.get_errno()
        raise OSError(code, os.strerror(code), str(target))


def export(project, out, ledger=None, before_commit=None):
    rs, payload, m = assemble(project, ledger)
    out = Path(out).absolute()
    require(not out.resolve().is_relative_to(rs.root), 'Output must be outside source project')
    require(not any(p.is_symlink() for p in (out, *out.parents)), 'Linked output path')
    name = 'HANDOFF_' + re.sub(r'[^A-Za-z0-9_.-]', '-', m['episode']['run_key'] or 'episode') + '_' + m['input_fingerprint'][:16]
    target = out/name
    out.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix='.' + name + '.partial-', dir=out))
    try:
        archive = staging/(name + '.zip')
        write_zip(archive, payload)
        checked = verify_bundle(archive)
        checks = '%s  %s\n%s  manifest.json\n' % (checked['zip_sha256'], archive.name, checked['manifest_sha256'])
        (staging/'CHECKSUMS.sha256').write_text(checks, encoding='ascii')
        for rel in ('manifest.json', 'README.md', 'GAPS.md'):
            (staging/rel).write_bytes(payload[rel])
        shutil.copytree(CONTRACT, staging/'schema')
        if before_commit:
            before_commit()
        rs.recheck()
        if target.exists():
            require(target.is_dir() and not target.is_symlink(), 'Conflicting output')
            old = {p.relative_to(target).as_posix(): p for p in target.rglob('*') if p.is_file()}
            new = {p.relative_to(staging).as_posix(): p for p in staging.rglob('*') if p.is_file()}
            require(set(old) == set(new) and not any(p.is_symlink() for p in target.rglob('*')),
                    'Conflicting output members; no overwrite')
            require(all(old[k].read_bytes() == new[k].read_bytes() for k in new), 'Conflicting output bytes; no overwrite')
            return {**checked, 'action': 'NOOP', 'directory': str(target), 'archive': str(target/archive.name)}
        # Persist file contents before publishing the complete directory in one rename.
        for p in staging.rglob('*'):
            if p.is_file():
                with p.open('rb') as f:
                    os.fsync(f.fileno())
        try:
            no_replace_rename(staging, target)
        except FileExistsError:
            raise ValueError('Concurrent output publication; rerun to verify NOOP') from None
        fd = os.open(out, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        return {**checked, 'action': 'CREATED', 'directory': str(target), 'archive': str(target/archive.name)}
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    ex = sub.add_parser('export')
    ex.add_argument('--project', required=True)
    ex.add_argument('--out', required=True)
    ex.add_argument('--ledger', help='Explicit project-relative ledger CSV; required when ambiguous')
    cx = sub.add_parser('context', help='Read-only authoring context, not an export')
    cx.add_argument('--project', required=True)
    cx.add_argument('--out', required=True)
    cx.add_argument('--ledger')
    ve = sub.add_parser('verify')
    ve.add_argument('archive')
    args = parser.parse_args(argv)
    try:
        if args.action == 'context':
            result = directing_context(args.project, args.out, args.ledger)
        elif args.action == 'export':
            result = export(args.project, args.out, args.ledger)
        else:
            result = verify_bundle(args.archive)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print(json.dumps({'status': 'FAIL', 'exit_code': 2, 'error': str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
