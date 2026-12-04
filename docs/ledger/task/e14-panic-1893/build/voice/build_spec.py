import hashlib, json, re
from pathlib import Path

WORK = Path('/home/hatch/workspace/studio-work/runtime/e14/voice')
PACKET = Path('/home/hatch/workspace/studio-work/kit-wt-e14/docs/ledger/task/e14-panic-1893')
NARR = PACKET / 'narration.md'
LOCKED_SHA = 'a9e6ceae44befbd67d789bff8672e89eae4179373df641a7b2c9ed3cfcd1d192'

raw_bytes = NARR.read_bytes()
assert hashlib.sha256(raw_bytes).hexdigest() == LOCKED_SHA, 'narration.md hash != text_lock digest'
raw = raw_bytes.decode('utf-8')

# Spoken body extraction — the E13 method: the eight section
# bodies under their headings; the status header and any table /
# Ledger-card lines (screen text) excluded.
body_text = raw[raw.index('## Exhibit'):]
parts = re.split(r'\n## ', body_text)
sections = []
for p in parts:
    if not p.strip(): continue
    name = p.split('\n', 1)[0].strip().lstrip('# ').strip()
    body = p.split('\n', 1)[1] if '\n' in p else ''
    lines = [ln for ln in body.splitlines()
             if not ln.strip().startswith('|') and 'Ledger card' not in ln]
    sections.append({'section': name, 'text': '\n'.join(lines).strip()})
assert [s['section'] for s in sections] == ['Exhibit', 'Question',
    'Rules', 'Machine', 'Warning', 'Break', 'Ledger',
    'Echo'], [s['section'] for s in sections]

for s in sections:
    s['words'] = len([x for x in re.split(r'\s+', s['text']) if x.strip()])
    s['chars'] = len(s['text'])
    s['sentences'] = len(re.findall(r'[.!?](?=\s|$)', s['text']))
    print(s['section'], s['words'], 'words', s['chars'], 'chars', s['sentences'], 'sentences')

delivery = '\n\n'.join(s['text'] for s in sections)
total_words = sum(s['words'] for s in sections)
total_sents = sum(s['sentences'] for s in sections)
print('TOTAL', total_words, 'words', len(delivery), 'delivery chars', total_sents, 'sentences')
assert total_words == 1558, total_words

# Hygiene lint [L358] — findings only; the locked text is never edited.
FORBIDDEN = {'soft_hyphen': '\u00ad', 'nbsp': '\u00a0', 'zwsp': '\u200b',
             'zwnj': '\u200c', 'zwj': '\u200d', 'bom': '\ufeff', 'tab': '\t'}
findings = [name for name, ch in FORBIDDEN.items() if ch in delivery]
non_ascii = {}
for c in delivery:
    if ord(c) > 127: non_ascii[c] = non_ascii.get(c, 0) + 1
print('lint findings:', findings, 'non-ascii:', {f'U+{ord(c):04X}': n for c, n in non_ascii.items()})
assert findings == [] and set(non_ascii) <= {'\u2014'}

spec = {
    'episode': 'e14-panic-1893',
    'model': 'gemini-3.8-flash-tts',
    'voice': 'Charon',
    'provider': 'gemini_interactions_tts',
    'mode': 'single-take-owner-rule',
    'flat_style': 'Investigative, conversational',
    'locked_sha256': LOCKED_SHA,
    'lint': {'forbidden_findings': findings,
             'non_ascii_inventory': [{'char': c, 'code': f'U+{ord(c):04X}', 'count': n}
                                     for c, n in sorted(non_ascii.items())],
             'fixes_applied_to_tts_input': []},
    'max_characters_per_request': 16000,
    'sections': sections,
    'parts': [{'part': 1,
               'paragraphs': [s['section'] for s in sections],
               'style': 'Investigative, conversational',
               'delivery': delivery,
               'text': delivery,
               'words': total_words,
               'chars': len(delivery),
               'sentences': total_sents}],
}
(WORK / 'spec.json').write_text(json.dumps(spec, indent=2, ensure_ascii=False), encoding='utf-8')
(WORK / 'delivery.txt').write_text(delivery, encoding='utf-8')
print('spec.json written; spec file sha256:',
      hashlib.sha256((WORK / 'spec.json').read_bytes()).hexdigest())
