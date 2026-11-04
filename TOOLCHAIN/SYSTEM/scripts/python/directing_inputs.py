"""Additive directing-inputs@1 contract. No timing repair, inference of facts or rendering.

Agent authors DIRECTING_INPUTS.json; export validates it against locked sentences,
accepted word entries, ledger quantities and the supplied plate catalog. This is a
content/integrity check, not an art review, factual approval or acoustic measurement.
CLI: directing_inputs.py BUNDLE.zip (read-only; exit 2 on invalid/missing sidecar).
"""
from __future__ import annotations
import argparse
import difflib
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
import zipfile
from audioflow import tolerant, spoken

SCHEMA = 'timeledger.directing-inputs.v1'
INDEXING = 'timing/words.json.words; zero-based; [start,end)'
EP2_RUN = 'RUN-20261102-standard-oil-ig-farben-e2'
EP2_THREE = ['the money', 'the decisions', 'the public']
EP2_EXCEPTION_TEXT = 'We will follow the money, the decisions, and the cost the public was asked to bear.'


def need(ok, message):
    if not ok:
        raise ValueError('Directing inputs: ' + message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def decode(raw):
    need(len(raw) <= 16_000_000, 'JSON exceeds 16 MB')
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, 'duplicate JSON key: ' + key)
            out[key] = value
        return out
    def constant(value):
        raise ValueError('Directing inputs: nonfinite JSON: ' + value)
    def number(value):
        value = float(value)
        need(math.isfinite(value), 'nonfinite JSON')
        return value
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=constant, parse_float=number)


def tokens(text):
    return [t[0] for t in spoken.compare_tokens(text)]


def catalog_entries(raw):
    out = {}
    status = 'owner-cleared; restrictions and artwork review still apply'
    for line in raw.decode('utf-8').splitlines():
        if line.startswith('Registered but NOT owner-cleared:'):
            status = 'not owner-cleared; pending inspection/artwork review'
        if ' | ' not in line:
            continue
        name, depiction, *_ = line.split(' | ')
        need(re.fullmatch(r'[a-z][a-z0-9_]+', name) and name not in out, 'bad/duplicate plate name')
        out[name] = {'plate': name, 'depiction': depiction, 'clearance': status}
    need(out, 'empty plate catalog')
    return out


def lexical_map(shots, words):
    """Recompute lexical anchors; imported matched/shot_id cannot manufacture a match."""
    st = tolerant.script_tokens(shots, None)
    ht = tolerant.heard_tokens(words, None)
    mapping = {}
    for block in difflib.SequenceMatcher(None, [t['token'] for t in st],
                                        [t['token'] for t in ht], autojunk=False).get_matching_blocks():
        for k in range(block.size):
            mapping[block.a+k] = block.b+k
    return st, ht, mapping


def anchor_range(shots, words, shot_index, start, end, alignment=None):
    """Only contiguous, whole accepted entries with independently equal tokens qualify."""
    st, ht, mapping = alignment or lexical_map(shots, words)
    found = [i for i, t in enumerate(st) if t['shot'] == shot_index and t['start'] < end and t['end'] > start]
    narration = shots[shot_index]['narration']
    need(found and all(not any(c.isalnum() for c in narration[st[i]['start']:start] if st[i]['start'] < start)
                       and not any(c.isalnum() for c in narration[end:st[i]['end']] if st[i]['end'] > end)
                       for i in found), 'anchor splits a word')
    need(all(i in mapping for i in found), 'anchor has no independently matched word')
    hits = [mapping[i] for i in found]
    need(hits == list(range(hits[0], hits[-1]+1)), 'anchor crosses unmatched heard tokens')
    a, b = ht[hits[0]]['first_word'], ht[hits[-1]]['last_word']+1
    span = words[a:b]
    sid = shots[shot_index]['shot_id']
    # Older valid word packages may omit these optional annotations. Lexical
    # ownership is derived above; an explicit false or conflicting ID still blocks.
    need(all(w.get('matched') is not False and w.get('shot_id') in (None, sid) for w in span),
         'anchor uses unmatched or cross-shot word')
    need(tokens(' '.join(w['word'] for w in span)) == tokens(shots[shot_index]['narration'][start:end]),
         'word entry range includes different or extra words')
    return [a, b]


def numeric_mentions(text):
    """Digit forms use the shared converter; spelled-out English numbers stay literal.

    Conservative: even standalone 'one', 'half' or 'decade' requires a quantity.
    Unknown numeric forms fail closed instead of borrowing an unrelated quantity.
    """
    parsed = spoken.convert(text)
    need(not parsed['unknown'], 'unclassified numeric label; select a supported exact phrase')
    mentions = [(r['start'], r['end'], r['original']) for r in parsed['readings'] if r['kind'] in spoken.NUMBER_KINDS]
    number_words = spoken.ONES + [w for w in spoken.TENS if w] + ['hundred','thousand','million','billion','trillion',
                    'first','second','third','fourth','fifth','sixth','seventh','eighth','ninth','tenth',
                    'half','quarter','dozen','decade']
    rx = r'\b(?:' + '|'.join(sorted(number_words, key=len, reverse=True)) + r')\b'
    for m in re.finditer(rx, text, re.I):
        if not any(a <= m.start() and m.end() <= b for a, b, _ in mentions):
            mentions.append((m.start(), m.end(), m[0]))
    return sorted(mentions)


def quantity_covers(text, quantity, mention):
    """A numeric mention must lie in the exact or spoken-equivalent quantity literal.

    Checking the whole literal preserves units/scales: '20 dollars' cannot support
    '20 percent'. No prose-to-ledger inference or ledger mutation is performed.
    """
    qt = tokens(quantity['literal'])
    if not qt:
        return False
    lt = spoken.compare_tokens(text)
    for i in range(len(lt)-len(qt)+1):
        if [x[0] for x in lt[i:i+len(qt)]] == qt:
            a, b = lt[i][1], lt[i+len(qt)-1][2]
            # A shared-source numeric expansion is indivisible: the 'twenty'
            # token inside 20% or $20 million is not a bare count of twenty.
            if i and lt[i-1][1:3] == lt[i][1:3]:
                continue
            after = i+len(qt)
            if after < len(lt) and lt[after][1:3] == lt[after-1][1:3]:
                continue
            if a <= mention[0] and mention[1] <= b:
                # A bare count cannot back an explicitly different numeric unit.
                tail = text[b:].lstrip().casefold()
                if quantity['kind'] != 'percentage' and re.match(r'(?:%|percent\b)', tail):
                    continue
                if quantity['kind'] not in ('amount',) and re.match(r'(?:dollars?|euros?|pounds?|million|billion|thousand)\b', tail):
                    continue
                return True
    return False


def validate(data, shots, words, claims, catalog_raw, bindings):
    """Return reproducible counts/warnings; raise ValueError on the first hard defect."""
    need(isinstance(data, dict) and data.get('schema') == SCHEMA, 'unsupported sidecar schema')
    need(data.get('word_indexing') == INDEXING, 'word indexing convention missing/changed')
    need(data.get('bindings') == bindings, 'locked input/catalog bindings differ')
    need(data.get('run_key') == bindings['run_key'], 'run key mismatch')
    plates = catalog_entries(catalog_raw)
    vocabulary = data.get('entities')
    need(isinstance(vocabulary, list) and vocabulary, 'episode entity vocabulary required')
    entities = {}
    for entity in vocabulary:
        need(isinstance(entity, dict) and set(entity) == {'entity_id','literal','plate','description','clearance'}, 'invalid canonical entity fields')
        eid = entity['entity_id']
        need(isinstance(eid, str) and re.fullmatch(r'[a-z][a-z0-9_]*', eid) and eid not in entities, 'duplicate/invalid entity id')
        need(isinstance(entity['literal'], str) and entity['literal'].strip(), 'literal entity missing')
        plate = entity['plate']
        need(plate == 'MISSING' or plate in plates, 'unknown plate: ' + str(plate))
        if plate == 'MISSING':
            need(isinstance(entity['description'], str) and entity['description'].strip() and '\n' not in entity['description'], 'MISSING needs a one-line description')
            need(entity['clearance'] == 'missing; no artwork supplied', 'MISSING clearance changed')
        else:
            need(entity['clearance'] == plates[plate]['clearance'], 'plate clearance overstated')
            need(entity['description'] == plates[plate]['depiction'], 'plate depiction changed')
        entities[eid] = entity
    need(len({e['literal'].casefold() for e in vocabulary}) == len(vocabulary), 'duplicate literal entities')
    expected_needs = [{'entity_id': e['entity_id'], 'literal': e['literal'], 'description': e['description']}
                      for e in vocabulary if e['plate'] == 'MISSING']
    need(data.get('plate_needs') == expected_needs, 'plate_needs differs from MISSING vocabulary')
    rows = data.get('shots')
    need(isinstance(rows, list) and len(rows) == len(shots), 'every shot must have one sidecar row')
    need([r.get('shot_id') for r in rows] == [s['shot_id'] for s in shots], 'shot order/identity mismatch')
    claim_map = {c['claim_id']: c for c in claims}
    need(len(claim_map) == len(claims), 'duplicate claim id')
    alignment = lexical_map(shots, words)
    used_entities = set(); boards = []; warnings = []; labels_count = 0
    for si, (row, shot) in enumerate(zip(rows, shots)):
        sid = shot['shot_id']
        need(set(row) == {'shot_id','board_id','labels','entities','numbers','visual_intent'}, sid + ': invalid shot fields')
        bid = row['board_id']
        need(isinstance(bid, str) and re.fullmatch(r'BOARD_[0-9]{3}', bid), sid + ': invalid board id')
        if not boards or bid != boards[-1][0]:
            need(bid not in {b[0] for b in boards}, 'nonconsecutive board reuse')
            boards.append([bid, 0])
        boards[-1][1] += 1
        need(row['visual_intent'] == shot.get('visual_intent') and row['visual_intent'] not in (None, '', 'none'), sid + ': visual_intent absent/changed')
        labels = row['labels']
        need(isinstance(labels, list), sid + ': labels must be a list')
        exception = (data['run_key'] == EP2_RUN and sid == 'B1_C5' and shot['narration'] == EP2_EXCEPTION_TEXT
                     and [l.get('text') for l in labels] == EP2_THREE)
        need(1 <= len(labels) <= 2 or exception, sid + ': needs 1-2 labels')
        if exception:
            warnings.append('B1_C5: three labels explicitly requested by owner; sole label-count exception')
        lids = set(); label_map = {}
        for label in labels:
            need(set(label) == {'label_id','text','source','anchor','word_index_range'}, sid + ': invalid label fields')
            lid, text = label['label_id'], label['text']
            need(isinstance(lid, str) and lid and lid not in lids, sid + ': duplicate/invalid label id')
            lids.add(lid); label_map[lid] = label
            need(isinstance(text, str) and 2 <= len(text.split()) <= 5, sid + ': label must have 2-5 words')
            source = label['source']; kind = source.get('kind'); cr = source.get('char_range')
            if kind == 'narration':
                need(set(source) == {'kind','char_range'}, sid + ': invalid narration source')
                original = shot['narration']
            else:
                cid = source.get('claim_id')
                need(kind == 'ledger' and set(source) == {'kind','claim_id','char_range'} and cid in shot['claim_ids'] and cid in claim_map, sid + ': invalid ledger source/claim')
                original = claim_map[cid]['text']
            need(isinstance(cr, list) and len(cr) == 2 and all(type(x) is int for x in cr)
                 and 0 <= cr[0] < cr[1] <= len(original) and original[cr[0]:cr[1]] == text, sid + ': label not exact source substring')
            need((cr[0] == 0 or not original[cr[0]-1].isalnum()) and (cr[1] == len(original) or not original[cr[1]].isalnum()), sid + ': label cuts a source word')
            anchor = label['anchor']
            need(isinstance(anchor, dict) and set(anchor) == {'text','char_range'}, sid + ': invalid anchor')
            ar = anchor['char_range']
            need(isinstance(ar, list) and len(ar) == 2 and all(type(x) is int for x in ar)
                 and 0 <= ar[0] < ar[1] <= len(shot['narration']) and shot['narration'][ar[0]:ar[1]] == anchor['text'], sid + ': anchor not exact locked narration')
            need(tokens(text) == tokens(anchor['text']), sid + ': label and spoken anchor differ')
            if kind == 'narration':
                need(cr == ar and text == anchor['text'], sid + ': narration label reanchored')
            wr = label['word_index_range']
            need(isinstance(wr, list) and len(wr) == 2 and all(type(x) is int for x in wr), sid + ': invalid word index range')
            need(wr == anchor_range(shots, words, si, *ar, alignment), sid + ': word range mismatch')
            labels_count += 1
        need(len({l['text'] for l in labels}) == len(labels), sid + ': duplicate label text')
        links = row['entities']
        need(isinstance(links, list) and len(links) == len(labels), sid + ': one entity per label required')
        need({e.get('label_id') for e in links} == lids, sid + ': entity label links differ')
        for link in links:
            eid = link.get('entity_id')
            need(eid in entities, sid + ': unknown entity')
            need(link == {'label_id': link['label_id'], **{k: entities[eid][k] for k in ('entity_id','literal','plate')}}, sid + ': inconsistent entity-to-plate mapping')
            used_entities.add(eid)
        nums = row['numbers']
        need(isinstance(nums, list), sid + ': numbers must be a list')
        by_label = {lid: [] for lid in lids}
        for number in nums:
            need(set(number) == {'label_id','claim_id','quantity'}, sid + ': invalid number fields')
            lid, cid, q = number['label_id'], number['claim_id'], number['quantity']
            need(lid in lids and cid in shot['claim_ids'] and cid in claim_map, sid + ': number has unknown/unmapped claim')
            need(isinstance(q, dict) and set(q) == {'kind','value','unit','literal'} and q.get('value') not in (None, '')
                 and isinstance(q.get('literal'), str) and q['literal'] and q in (claim_map[cid].get('quantities') or []), sid + ': number quantity not in ledger')
            if label_map[lid]['source']['kind'] == 'ledger':
                need(cid == label_map[lid]['source']['claim_id'], sid + ': number belongs to another ledger label')
            mentions = numeric_mentions(label_map[lid]['text'])
            need(any(quantity_covers(label_map[lid]['text'], q, m) for m in mentions), sid + ': irrelevant quantity')
            by_label[lid].append(q)
        need(len({json.dumps(n, sort_keys=True) for n in nums}) == len(nums), sid + ': duplicate number links')
        for lid, label in label_map.items():
            for mention in numeric_mentions(label['text']):
                need(any(quantity_covers(label['text'], q, mention) for q in by_label[lid]), sid + ': number lacks backing quantity: ' + mention[2])
    need(used_entities == set(entities), 'unused episode entity')
    for bid, size in boards:
        if not 3 <= size <= 5:
            warnings.append('%s: %d sentences; expected 3-5 (topic boundary review)' % (bid, size))
    return {'status':'PASS','schema':SCHEMA,'shots':len(rows),'boards':len(boards),'labels':labels_count,
            'entities':len(entities),'missing_plates':len(expected_needs),'warnings':warnings,
            'unmatched_word_entries':sum(w.get('matched') is False for w in words),
            'limits':'Board topics and literal-to-artwork semantics are agent-authored; source checks do not prove artistic or factual approval.'}


def bundle_bindings(payload):
    e = decode(payload['episode.json'])
    return {'run_key': e['run_key'], **{key: sha(payload[name]) for key, name in (
        ('locked_script_sha256','script/locked-script.md'),('shots_sha256','timing/shots.json'),
        ('words_sha256','timing/words.json'),('ledger_sha256','claims/ledger.json'),
        ('plate_catalog_sha256','directing/PLATE_CATALOG.txt'))}}


def validate_payload(payload):
    return validate(decode(payload['directing_inputs.json']), decode(payload['timing/shots.json'])['shots'],
                    decode(payload['timing/words.json'])['words'], decode(payload['claims/ledger.json'])['claims'],
                    payload['directing/PLATE_CATALOG.txt'], bundle_bindings(payload))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__); ap.add_argument('bundle', type=Path); args = ap.parse_args(argv)
    try:
        with zipfile.ZipFile(args.bundle) as z:
            needed = ['directing_inputs.json','timing/shots.json','timing/words.json','claims/ledger.json',
                      'episode.json','script/locked-script.md','directing/PLATE_CATALOG.txt']
            need(len(z.namelist()) == len(set(z.namelist())), 'duplicate ZIP member')
            result = validate_payload({n:z.read(n) for n in needed})
        print(json.dumps(result, ensure_ascii=False, sort_keys=True)); return 0
    except (ValueError, KeyError, TypeError, OSError, zipfile.BadZipFile) as exc:
        print(json.dumps({'status':'FAIL','error':str(exc)})); return 2

if __name__ == '__main__':
    raise SystemExit(main())
