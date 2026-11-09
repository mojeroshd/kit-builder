"""Pass only the accepted v3 alignment word output to the frozen v2 clock gate.

The isolated module instance leaves the v2 implementation and global behavior
unchanged. Raw acquisition word files remain hash-checked evidence, not clock input.
"""
import importlib.util
import math
from audioflow.tolerant_v3 import MAX_BACKWARD_START_SECONDS
from pathlib import Path


def project_bounded_word_starts(words, fps):
    """Project approved bounded reversals onto the preceding end, in frames.

    Original alignment words are never mutated. Strict clock checks still run on
    the projected copy; a resulting reversal, bad interval or excess is fatal.
    """
    from front_handoff_v2 import require
    require(type(words) is list and bool(words), 'Missing word timestamps')
    require(type(fps) in (int, float) and math.isfinite(fps) and 0 < fps <= 120, 'Invalid fps')
    projected, gaps = [], []
    for index, word in enumerate(words):
        require(type(word) is dict and type(word.get('word')) is str and bool(word['word']), 'Invalid word')
        a, b = word.get('start'), word.get('end')
        require(all(type(x) in (int, float) and math.isfinite(x) for x in (a,b)) and 0 <= a < b, 'Invalid word interval')
        item = dict(word)
        if index and a < words[index - 1]['start']:
            prev = words[index - 1]
            require(a >= prev['start'] - MAX_BACKWARD_START_SECONDS, 'Word start reversal beyond approved bound')
            adjusted = math.floor(prev['end'] * fps + 0.5) / fps
            require(adjusted < b, 'Projected word start reaches its end')
            item['start'] = adjusted
            reason = (f"Owner-approved frame-quantized handoff-only adjustment: word {index} "
                      f"{word['word']!r}, original start {a}, previous word {prev['word']!r} "
                      f"start {prev['start']} end {prev['end']}, projected start {adjusted}, "
                      f"own end {b}, fps {fps}; raw response and accepted timing unchanged; "
                      "reviewed estimate, not measured exact word boundaries.")
            gaps.append({'claim_id': None, 'field': f'timing.words.{index}.start', 'reason': reason})
        if projected:
            require(item['start'] >= projected[-1]['start'], 'Projection leaves non-monotonic word starts')
        projected.append(item)
    return projected, gaps


def require_word_adjustment_grant(rs, alignment_raw, master, fps):
    """Require the actual project, epoch and source-bound owner decision."""
    from front_handoff_v2 import require, sha
    grant = rs.obj('.front-runtime/HANDOFF_WORD_ADJUSTMENT.json')
    pj = rs.obj('PROJECT.json')
    required = {'schema','project_id','run_key','epoch_sha256','alignment_sha256',
                'master_sha256','fps','approval_file','approval_sha256','intent_ref'}
    require(set(grant) == required and grant['schema'] == 'timeledger.handoff-word-adjustment.v1', 'Invalid word adjustment grant')
    require(grant['project_id'] == pj['authorization_origin']['project_id']
            and grant['run_key'] == pj['run_key']
            and grant['epoch_sha256'] == sha(rs.read('.front-runtime/EPOCH.json'))
            and grant['alignment_sha256'] == sha(alignment_raw)
            and grant['master_sha256'] == sha(master)
            and grant['fps'] == fps, 'Word adjustment grant binding mismatch')
    approval = rs.read(grant['approval_file'])
    require(bool(approval.strip()) and sha(approval) == grant['approval_sha256']
            and isinstance(grant['intent_ref'], str) and bool(grant['intent_ref'].strip()),
            'Actual word adjustment approval required')


def assemble(root, ledger=None, *, project_words=False):
    path = Path(__file__).with_name('front_handoff_v2.py')
    spec = importlib.util.spec_from_file_location('_isolated_v3_v2_assembly', path)
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    current_readset = []
    projection = []
    evidence_word_bytes = []
    original_readset = frozen.ReadSet
    original_clock = frozen.assert_clock
    original_decode = frozen.decode

    class V3ReadSet(original_readset):
        def __init__(self, project):
            super().__init__(project)
            current_readset.append(self)
        def read(self, rel):
            raw = super().read(rel)
            if rel.endswith('/src/data/words.json'):
                evidence_word_bytes.append(raw)
            return raw

    def evidence_only_decode(raw):
        # The shared assembler hashes this legacy evidence; do not parse its word
        # values on v3. Its clock receives the accepted alignment output instead.
        if any(raw is item for item in evidence_word_bytes):
            return {'evidence_only': True}
        return original_decode(raw)

    def checked_clock(timing, owner, _source_words, spans, master, record):
        rs = current_readset[-1]
        state = rs.obj('STATE.json')
        candidates = [x for x in ('audio/ALIGNMENT_V3.json', 'audio/ALIGNMENT_REPORT.json')
                      if x in state.get('evidence', {})]
        frozen.require(len(candidates) == 1, 'One state-bound v3 alignment output required')
        rel = candidates[0]
        raw = rs.read(rel)
        frozen.require(frozen.sha(raw) == state['evidence'][rel], 'V3 alignment evidence changed')
        report = frozen.decode(raw)
        frozen.require(isinstance(report,dict) and isinstance(report.get('in_audio_words'),list)
                       and isinstance(report.get('excluded_after_audio'),list), 'V3 alignment words missing')
        frozen.require(report.get('master_sha256') == frozen.sha(master)
                       and report.get('audio_duration_seconds') == owner.get('duration_seconds'),
                       'V3 alignment/master binding mismatch')
        frozen.require(report.get('shots') == timing.get('spans'), 'V3 alignment/timing mismatch')
        cps = rs.obj(record['project_relative_host'] + '/' + record['checkpoints']['file'])
        fields = ('id','time','shot_id','text','reasons')
        frozen.require([{k: q.get(k) for k in fields} for q in report['checkpoints']]
                       == [{k: q.get(k) for k in fields} for q in cps['checkpoints']],
                       'V3 alignment/listening checkpoints mismatch')
        # Never repeat K26: use only the state-bound retained alignment words.
        words = report['in_audio_words']
        if project_words:
            words, gaps = project_bounded_word_starts(words, timing.get('fps'))
            if gaps:
                require_word_adjustment_grant(rs, raw, master, timing['fps'])
            projection.append((words, gaps))
        # The unchanged frozen clock independently checks the projected copy.
        return original_clock(timing, owner, {'words': words}, spans, master, record)

    frozen.ReadSet = V3ReadSet
    frozen.decode = evidence_only_decode
    frozen.assert_clock = checked_clock
    rs, source, manifest = frozen._assemble(root, ledger, include_directing=False)
    if project_words:
        frozen.require(len(projection) == 1, 'One checked word projection required')
        words, gaps = projection[0]
        source['handoff/projected-words.json'] = frozen.canonical({'words': words})
        manifest['gaps'] = manifest['gaps'] + gaps
    return rs, source, manifest
