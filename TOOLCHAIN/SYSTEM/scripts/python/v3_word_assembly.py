"""Pass only the accepted v3 alignment word output to the frozen v2 clock gate.

The isolated module instance leaves the v2 implementation and global behavior
unchanged. Raw acquisition word files remain hash-checked evidence, not clock input.
"""
import importlib.util
from pathlib import Path


def assemble(root, ledger=None):
    path = Path(__file__).with_name('front_handoff_v2.py')
    spec = importlib.util.spec_from_file_location('_isolated_v3_v2_assembly', path)
    frozen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(frozen)
    current_readset = []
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
        # Never repeat K26 here; the original frozen gate validates all retained words.
        return original_clock(timing, owner, {'words': report['in_audio_words']}, spans, master, record)

    frozen.ReadSet = V3ReadSet
    frozen.decode = evidence_only_decode
    frozen.assert_clock = checked_clock
    return frozen._assemble(root, ledger, include_directing=False)
