import hashlib, json, re
from pathlib import Path

WORK = Path('/home/hatch/workspace/studio-work/runtime/e18/voice')
PACKET = Path('/home/hatch/workspace/studio-work/kit-wt-e18/docs/ledger/task/e18-continental-dollar')
NARR = PACKET / 'narration.md'
LOCKED_SHA = '9a53917dd0fc5632dcc1e17f3324317364cf0b8bcf5f3751f5ffe2d4b45a709d'

raw_bytes = NARR.read_bytes()
assert hashlib.sha256(raw_bytes).hexdigest() == LOCKED_SHA, 'narration.md hash != text lock digest'
raw = raw_bytes.decode('utf-8')
body_text = raw[raw.index('## Exhibit'):]
parts = re.split(r'\n## ', body_text)
sections = []
for p in parts:
    if not p.strip(): continue
    name = p.split('\n', 1)[0].strip().lstrip('# ').strip()
    body = p.split('\n', 1)[1] if '\n' in p else ''
    sections.append({'section': name, 'text': body.strip()})
assert [s['section'] for s in sections] == ['Exhibit', 'Question', 'Rules', 'Machine', 'Warning', 'Break', 'Ledger', 'Echo']
for s in sections:
    s['words'] = len([x for x in re.split(r'\s+', s['text']) if x.strip()])
    s['chars'] = len(s['text'])
    s['sentences'] = len(re.findall(r'[.!?](?=\s|$)', s['text']))
    print(s['section'], s['words'], 'words', s['chars'], 'chars', s['sentences'], 'sentences')
delivery = '\n\n'.join(s['text'] for s in sections)
total_words = sum(s['words'] for s in sections)
total_sents = sum(s['sentences'] for s in sections)
print('TOTAL', total_words, 'words', len(delivery), 'delivery chars', total_sents, 'sentences')
FORBIDDEN = {'soft_hyphen': '\u00ad', 'nbsp': '\u00a0', 'zwsp': '\u200b', 'zwnj': '\u200c', 'zwj': '\u200d', 'bom': '\ufeff', 'tab': '\t'}
findings = [name for name, ch in FORBIDDEN.items() if ch in delivery]
non_ascii = {}
for c in delivery:
    if ord(c) > 127: non_ascii[c] = non_ascii.get(c, 0) + 1
print('lint findings:', findings, 'non-ascii:', {f'U+{ord(c):04X}': n for c, n in non_ascii.items()})
assert findings == [] and set(non_ascii) <= {'\u2014'}, (findings, non_ascii)
spec = {
    'episode': 'e18-continental-dollar',
    'model': 'gemini-3.8-flash-tts',
    'voice': 'Charon',
    'provider': 'gemini_interactions_tts',
    'mode': 'single-take-owner-rule',
    'flat_style': 'Investigative, conversational',
    'locked_sha256': LOCKED_SHA,
    'lint': {'forbidden_findings': findings,
             'non_ascii_inventory': [{'char': c, 'code': f'U+{ord(c):04X}', 'count': n} for c, n in sorted(non_ascii.items())],
             'fixes_applied_to_tts_input': []},
    'max_characters_per_request': 16000,
    'sections': sections,
    'parts': [{'part': 1, 'paragraphs': [s['section'] for s in sections],
               'style': 'Investigative, conversational', 'delivery': delivery,
               'text': delivery, 'words': total_words, 'chars': len(delivery),
               'sentences': total_sents}],
}
(WORK / 'spec.json').write_text(json.dumps(spec, indent=2), encoding='utf-8')
(WORK / 'delivery.txt').write_text(delivery, encoding='utf-8')
print('spec.json sha256', hashlib.sha256((WORK / 'spec.json').read_bytes()).hexdigest())
print('delivery chars', len(delivery))
