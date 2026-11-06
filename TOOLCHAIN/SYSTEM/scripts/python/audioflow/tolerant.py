"""Tolerant, anchor-based alignment policy (owner-audio channel default).

Measures "is the narration complete and in sync", not "does ASR spelling equal
script spelling". Every tolerance decision is written to the report with its
reason; nothing is silently skipped, filled or shifted. Precision unit: frames.
"""
from __future__ import annotations
import difflib, math, re
from .spoken import compare_tokens, NUMBER_KINDS, VERSION as SPOKEN_VERSION

POLICY_VERSION = 'tolerant-anchor@1'
DEFAULTS = {'coverage_min_percent': 95.0, 'max_missing_run_words': 5, 'frame_tolerance': 1,
            'max_correction_rounds': 1, 'checkpoints_min': 10, 'checkpoints_max': 15,
            'gap_checkpoint_seconds': 2.0}
NAME_STOP = {'I', 'The', 'A', 'An', 'And', 'But', 'Or', 'So', 'In', 'On', 'At', 'Of', 'To', 'It', 'This', 'That'}


def jsround(x):
    n = math.floor(x); return n + int(x - n >= .5)


def finite(x): return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def exclude_after_end(words, duration, offset=0):
    """K26: retain raw input, excluding only well-formed words starting after the master."""
    if not isinstance(words, list): return words, []
    kept, excluded = [], []
    for i, w in enumerate(words):
        if (isinstance(w, dict) and isinstance(w.get('word'), str)
                and finite(w.get('start')) and finite(w.get('end'))
                and w['end'] >= w['start'] and w['start'] + offset > duration):
            excluded.append({'index': i, 'word': w['word'], 'start': w['start'] + offset,
                             'end': w['end'] + offset, 'audio_duration_seconds': duration})
        else:
            kept.append(w)
    return kept, excluded


def validate_words(words, duration, fps, frame_tolerance, decisions, errors):
    """Return sanitized copies. Clamp only within the configured frame tolerance."""
    tol = frame_tolerance / fps
    out = []
    if not isinstance(words, list) or not words:
        errors.append({'code': 'NO_WORDS', 'message': 'words.json has no word timestamps'}); return out
    prev_start = 0.0
    for i, w in enumerate(words):
        if not isinstance(w, dict) or not isinstance(w.get('word'), str) or not finite(w.get('start')) or not finite(w.get('end')):
            errors.append({'code': 'INVALID_WORD', 'index': i, 'message': 'word needs text and finite start/end'}); continue
        a, b = float(w['start']), float(w['end'])
        if a < -tol or a >= duration or b <= 0 or b > duration + tol or b < a - tol:
            errors.append({'code': 'WORD_OUTSIDE_AUDIO', 'index': i, 'word': w['word'], 'start': a, 'end': b,
                           'message': 'word lies outside the master audio (beyond %d frame tolerance)' % frame_tolerance}); continue
        if a < 0:
            decisions.append({'type': 'clamp_start', 'index': i, 'from': a, 'to': 0.0, 'reason': 'start before 0 within frame tolerance'}); a = 0.0
        if b > duration:
            decisions.append({'type': 'clamp_end', 'severity': 'warning', 'index': i, 'word': w['word'], 'from': b, 'to': duration,
                              'reason': 'end past audio end by %.3fs (<= %d frame); clamped to audio end' % (b - duration, frame_tolerance)}); b = duration
        if b <= a:
            decisions.append({'type': 'zero_length_word', 'severity': 'warning', 'index': i, 'word': w['word'], 'start': a,
                              'reason': 'ASR reported zero/negative length; kept at its start time'}); b = a
        if a < prev_start - tol:
            errors.append({'code': 'WORDS_OUT_OF_ORDER', 'index': i, 'message': 'word starts before the previous word beyond tolerance'}); continue
        if out and a < out[-1]['end']:
            decisions.append({'type': 'overlap', 'index': i, 'reason': 'word overlaps previous by %.3fs; accepted (ASR boundary jitter)' % (out[-1]['end'] - a)})
        prev_start = max(prev_start, a)
        out.append({'word': w['word'], 'start': a, 'end': b, 'index': i})
    return out


def heard_tokens(words, aliases):
    text, owners = [], []
    for wi, w in enumerate(words):
        if text: text.append(' '); owners.append(wi)
        t = w['word'].strip(); text.append(t); owners.extend([wi] * len(t))
    joined = ''.join(text)
    out = []
    for tok, a, b, kind in compare_tokens(joined, aliases):
        first = owners[a] if a < len(owners) else len(words) - 1
        last = owners[max(a, b - 1)] if b - 1 < len(owners) else len(words) - 1
        out.append({'token': tok, 'first_word': first, 'last_word': last})
    return out


def script_tokens(shots, aliases):
    out = []
    for si, s in enumerate(shots):
        for tok, a, b, kind in compare_tokens(s['narration'], aliases):
            out.append({'token': tok, 'shot': si, 'start': a, 'end': b, 'kind': kind})
    return out


def excerpt(text, a, b, pad=40):
    lo = max(0, a - pad); hi = min(len(text), b + pad)
    return ('…' if lo else '') + text[lo:hi].strip() + ('…' if hi < len(text) else '')


def align(shots, words, duration, fps, aliases=None, policy=None, cues=None, owner_shots=None):
    """shots: [{'shot_id','narration'}]; words: [{'word','start','end'}]; owner_shots optional
    [{'shot_id','start_seconds','end_seconds'}] (authoritative times, never shifted)."""
    p = {**DEFAULTS, **(policy or {})}
    tol_frames = p['frame_tolerance']; tol = tol_frames / fps
    decisions, errors, warnings, notes = [], [], [], []
    decisions.append({'type':'comparison_normalization','version':'spoken-comparison@2',
                      'rules':['case/punctuation/apostrophes/hyphens/tags','configured channel/project aliases','deterministic numeric spoken forms','WWI = World War I','a/one hundred = 100','H:MM = H.MM only with AM/PM','decimal dollars below one = cents'],
                      'aliases':dict(aliases or {}),'reason':'Lexical equivalences only; source spans preserved, no times filled or shifted; narration export retains stop-on-unknown'})
    eligible, excluded = exclude_after_end(words, duration)
    clean = validate_words(eligible, duration, fps, tol_frames, decisions, errors)
    warnings.extend(d for d in decisions if d.get('severity') == 'warning')
    st = script_tokens(shots, aliases)
    ht = heard_tokens(clean, aliases) if clean else []
    matched = [None] * len(st)   # script token -> heard token index
    sm = difflib.SequenceMatcher(None, [t['token'] for t in st], [t['token'] for t in ht], autojunk=False)
    opcodes = sm.get_opcodes()
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal':
            for k in range(i2 - i1): matched[i1 + k] = j1 + k
    def loc(i):
        t = st[min(i, len(st) - 1)]; s = shots[t['shot']]
        return {'shot_id': s['shot_id'], 'text': excerpt(s['narration'], t['start'], t['end'])}
    def heard_time(i1):
        # approximate time from the nearest matched neighbour before i1
        for k in range(i1 - 1, -1, -1):
            if matched[k] is not None: return clean[ht[matched[k]]['last_word']]['end']
        return 0.0
    run_limit = p['max_missing_run_words']
    for tag, i1, i2, j1, j2 in opcodes:
        if tag == 'equal': continue
        n_script, n_heard = i2 - i1, j2 - j1
        if tag in ('delete', 'replace') and n_script >= run_limit:
            errors.append({'code': 'MISSING_SCRIPT_RUN' if tag == 'delete' else 'MISMATCHED_SCRIPT_RUN', 'words': n_script,
                           'approx_time_seconds': round(heard_time(i1), 2), **loc(i1),
                           'heard': ' '.join(t['token'] for t in ht[j1:j2])[:120],
                           'message': '%d consecutive script words not heard (limit %d)' % (n_script, run_limit)})
        elif tag in ('delete', 'replace'):
            warnings.append({'code': 'MISHEARD' if tag == 'replace' else 'MISSING_WORDS', 'words': n_script,
                             'script': ' '.join(t['token'] for t in st[i1:i2]), 'heard': ' '.join(t['token'] for t in ht[j1:j2]),
                             'approx_time_seconds': round(heard_time(i1), 2), **loc(i1)})
            decisions.append({'type': 'tolerated_difference', 'script_tokens': n_script, 'heard_tokens': n_heard, **loc(i1),
                              'reason': 'below missing-run limit %d; coverage rule applies' % run_limit})
        elif tag == 'insert' and n_heard >= run_limit:
            warnings.append({'code': 'EXTRA_HEARD_RUN', 'words': n_heard, 'heard': ' '.join(t['token'] for t in ht[j1:j2])[:120],
                             'approx_time_seconds': round(clean[ht[j1]['first_word']]['start'], 2), **loc(i1),
                             'message': 'heard words not in script (repeated take or wrong audio?)'})
    extras=[]
    for tag,i1,i2,j1,j2 in opcodes:
        if tag=='insert':
            for j in range(j1,j2):
                wi=ht[j]['first_word'];w=clean[wi];location=loc(i1)
                item={'word':w['word'].strip('.,;:!?'), 'start':w['start'],'end':w['end'],'nearest_shot_id':location['shot_id']}
                if item not in extras:extras.append(item)
            if j2-j1<run_limit:warnings.append({'code':'EXTRA_HEARD_WORD','heard':' '.join(ht[j]['token'] for j in range(j1,j2)),**loc(i1)})
    original_total=original_hit=0
    for si,shot in enumerate(shots):
        for word in re.finditer(r'\S+',shot['narration']):
            indexes=[i for i,t in enumerate(st) if t['shot']==si and t['start']<word.end() and t['end']>word.start()]
            original_total+=1;original_hit+=int(bool(indexes) and all(matched[i] is not None for i in indexes))
    total = len(st); hit = sum(m is not None for m in matched)
    coverage = 100.0 * hit / total if total else 0.0
    if total and coverage < p['coverage_min_percent']:
        errors.append({'code': 'LOW_COVERAGE', 'coverage_percent': round(coverage, 2),
                       'message': 'script coverage %.2f%% below %.1f%% (wrong or incomplete audio?)' % (coverage, p['coverage_min_percent'])})
    # Anchors: first token of each shot + number/cue tokens.
    by_shot = {}
    for i, t in enumerate(st): by_shot.setdefault(t['shot'], []).append(i)
    anchor_warnings, starts = [], []
    for si, s in enumerate(shots):
        idx = by_shot.get(si, [])
        hits = [i for i in idx if matched[i] is not None]
        if not idx or not hits:
            if idx and len(idx) < run_limit:   # short shot not heard at all: still a skipped phrase
                errors.append({'code': 'SHOT_NOT_HEARD', 'shot_id': s['shot_id'], 'text': excerpt(s['narration'], 0, 0, 80),
                               'message': 'no word of this shot was heard'})
            starts.append(None); continue
        first = idx[0]
        if matched[first] is not None:
            starts.append(clean[ht[matched[first]]['first_word']]['start'])
        else:
            est = clean[ht[matched[hits[0]]]['first_word']]['start']
            starts.append(est)
            anchor_warnings.append({'code': 'SHOT_START_ANCHOR_UNMATCHED', 'shot_id': s['shot_id'], 'time_seconds': round(est, 2),
                                    'text': excerpt(s['narration'], 0, 0, 60),
                                    'reason': 'first word of shot not matched exactly; start taken from first matched word (listening checkpoint)'})
    # Number / cue anchors.
    cue_spans = []
    for c in cues or []:
        si = next((k for k, s in enumerate(shots) if s['shot_id'] == c.get('shot_id')), None)
        if si is None: continue
        pos = shots[si]['narration'].find(c.get('quote', '\0'))
        if pos >= 0: cue_spans.append((si, pos, pos + len(c['quote']), c.get('id')))
    number_items = []
    for i, t in enumerate(st):
        if t['kind'] in NUMBER_KINDS and (i == 0 or st[i - 1]['start'] != t['start'] or st[i - 1]['shot'] != t['shot']):
            group = [k for k in range(i, len(st)) if st[k]['shot'] == t['shot'] and st[k]['start'] == t['start']]
            ok = all(matched[k] is not None for k in group)
            when = clean[ht[matched[group[0]]]['first_word']]['start'] if matched[group[0]] is not None else heard_time(i)
            original = shots[t['shot']]['narration'][t['start']:t['end']]
            number_items.append({'shot': t['shot'], 'time': when, 'text': original, 'matched': ok})
            if not ok:
                anchor_warnings.append({'code': 'NUMBER_ANCHOR_UNMATCHED', 'shot_id': shots[t['shot']]['shot_id'], 'time_seconds': round(when, 2),
                                        'text': original, 'reason': 'number/date/currency not matched exactly; verify by listening'})
    for si, a, b, cid in cue_spans:
        group = [k for k in by_shot.get(si, []) if st[k]['start'] < b and st[k]['end'] > a]
        if group and not all(matched[k] is not None for k in group):
            when = heard_time(group[0])
            anchor_warnings.append({'code': 'CUE_ANCHOR_UNMATCHED', 'cue_id': cid, 'shot_id': shots[si]['shot_id'], 'time_seconds': round(when, 2),
                                    'text': shots[si]['narration'][a:b], 'reason': 'visual cue phrase not matched exactly'})
    # Shot timing: owner times are authoritative when supplied; otherwise snap to first word.
    timed = []
    if owner_shots is not None:
        basis = 'owner_timing_json'
        for si, (s, o) in enumerate(zip(shots, owner_shots)):
            timed.append({'shot_id': s['shot_id'], 'narration': s['narration'], 'start_seconds': o['start_seconds'], 'end_seconds': o['end_seconds']})
            if starts[si] is not None and si > 0:
                diff = (o['start_seconds'] - starts[si]) * fps
                if abs(diff) > tol_frames:
                    anchor_warnings.append({'code': 'OWNER_TIMING_ANCHOR_DISAGREES', 'shot_id': s['shot_id'], 'time_seconds': round(o['start_seconds'], 2),
                                            'frames': round(diff, 1), 'text': excerpt(s['narration'], 0, 0, 60),
                                            'reason': 'owner shot start and first heard word differ by %.1f frames (> %d); times NOT shifted' % (diff, tol_frames)})
    elif not errors:
        basis = 'snapped_first_word'
        known = [x for x in starts]
        for si in range(len(shots)):
            if known[si] is None:
                errors.append({'code': 'SHOT_START_UNKNOWN', 'shot_id': shots[si]['shot_id'], 'message': 'cannot place shot start without heard words'})
        if not errors:
            bounds = [0.0] + known[1:] + [duration]
            for si in range(1, len(shots)):
                if bounds[si] <= bounds[si - 1] + 1e-9:
                    errors.append({'code': 'NON_MONOTONIC_SHOT_START', 'shot_id': shots[si]['shot_id'], 'message': 'shot start does not advance; check audio order'})
            if not errors:
                for si, s in enumerate(shots):
                    timed.append({'shot_id': s['shot_id'], 'narration': s['narration'], 'start_seconds': bounds[si], 'end_seconds': bounds[si + 1]})
                if known[0] is not None and known[0] > 0:
                    decisions.append({'type': 'leading_silence', 'seconds': round(known[0], 3), 'reason': 'first shot starts at 0 to tile the master; leading silence kept'})
    else:
        basis = 'not_computed'
    # Boundary crossing is an info note in tolerant mode (shot owns the word by its tokens).
    if timed:
        for i, t in enumerate(st):
            if matched[i] is None or t['shot'] + 1 >= len(timed): continue
            w = clean[ht[matched[i]]['last_word']]
            nxt = timed[t['shot'] + 1]['start_seconds']
            if w['end'] > nxt + 1e-9 and (i + 1 == len(st) or st[i + 1]['shot'] != t['shot']):
                notes.append({'code': 'WORD_CROSSES_SHOT_BOUNDARY', 'shot_id': timed[t['shot']]['shot_id'], 'word': w['word'],
                              'overlap_seconds': round(w['end'] - nxt, 3), 'reason': 'word belongs to exactly one shot (its tokens); boundary snapped to next shot first word'})
        for s in timed:
            s['start_frame'] = jsround(s['start_seconds'] * fps); s['end_frame'] = jsround(s['end_seconds'] * fps)
    gaps = []
    for a, b in zip(clean, clean[1:]):
        if b['start'] - a['end'] > p['gap_checkpoint_seconds']:
            gaps.append({'time': a['end'], 'seconds': round(b['start'] - a['end'], 2)})
    warnings.extend(anchor_warnings)
    checkpoints, dropped = make_checkpoints(shots, st, timed or None, duration, errors, warnings, gaps, number_items, p)
    status = 'FAIL' if errors else ('PASS_WITH_WARNINGS' if warnings else 'PASS')
    return {'schema': 'ledger.tolerant-alignment.v1', 'policy': POLICY_VERSION, 'converter': SPOKEN_VERSION, 'thresholds': p,
            'status': status, 'coverage_percent': round(coverage, 2), 'script_tokens': total, 'matched_tokens': hit,
            'total_script_words':original_total,'matched_script_words':original_hit,'extra_heard_words':extras,
            'excluded_after_audio': excluded,
            'errors': errors, 'warnings': warnings, 'anchor_warnings': anchor_warnings, 'notes': notes, 'decisions': decisions,
            'gaps_over_threshold': gaps, 'timing_basis': basis, 'shots': timed, 'checkpoints': checkpoints,
            'shots_with_items_not_checkpointed': dropped,
            'precision_unit': 'frame', 'frame_tolerance': tol_frames, 'measured_exact_boundaries': False}


def make_checkpoints(shots, st, timed, duration, errors, warnings, gaps, numbers, p):
    def shot_at(t):
        if timed:
            for k, s in enumerate(timed):
                if s['start_seconds'] <= t < s['end_seconds']: return k
            return len(timed) - 1
        return 0
    def sid(k): return shots[k]['shot_id']
    items = []   # (priority, time, shot_index, reason, text)
    for e in errors:
        t = e.get('approx_time_seconds', e.get('time_seconds', 0.0)) or 0.0
        k = next((i for i, s in enumerate(shots) if s['shot_id'] == e.get('shot_id')), shot_at(t))
        items.append((0, t, k, 'ERROR ' + e['code'], e.get('text', e.get('message', ''))))
    for w in warnings:
        t = w.get('approx_time_seconds', w.get('time_seconds', w.get('to', w.get('start', 0.0)))) or 0.0
        k = next((i for i, s in enumerate(shots) if s['shot_id'] == w.get('shot_id')), shot_at(t))
        items.append((1, t, k, w.get('code', w.get('type', 'WARNING')).upper(), w.get('text', w.get('script', w.get('word', '')))))
    for g in gaps: items.append((2, g['time'], shot_at(g['time']), 'GAP_%.1fs' % g['seconds'], 'silence before next word'))
    for n in numbers: items.append((3 if n['matched'] else 1, n['time'], n['shot'], 'NUMBER', n['text']))
    seen = set()
    for i, t in enumerate(st):
        if t['kind'] != 'text' or t['shot'] in seen: continue
        text = shots[t['shot']]['narration']; word = text[t['start']:t['end']].strip('.,;:!?"\'()')
        before = text[:t['start']].rstrip()
        if word[:1].isupper() and word not in NAME_STOP and before and before[-1] not in '.!?':
            seen.add(t['shot'])
            start = timed[t['shot']]['start_seconds'] if timed else 0.0
            items.append((4, start, t['shot'], 'PROPER_NAME', word))
    fixed = [(5, 0.0, 0, 'START', ''), (5, duration / 2, shot_at(duration / 2), 'MIDDLE', ''), (5, max(0.0, duration - 5), shot_at(max(0.0, duration - 5)), 'END', '')]
    by_shot = {}
    for pr, t, k, reason, text in sorted(items, key=lambda x: (x[0], x[1])):
        c = by_shot.setdefault(k, {'priority': pr, 'time': t, 'reasons': [], 'texts': []})
        c['priority'] = min(c['priority'], pr); c['time'] = min(c['time'], t)
        c['reasons'].append(reason)
        if text: c['texts'].append(text)
    chosen = {}
    for pr, t, k, reason, _ in fixed:
        c = chosen.get(k) or dict(by_shot.get(k, {'priority': pr, 'time': t, 'reasons': [], 'texts': []}))
        c['reasons'] = c['reasons'] + [reason]
        chosen[k] = c
    for k, c in sorted(by_shot.items(), key=lambda kv: (kv[1]['priority'], kv[1]['time'])):
        if len(chosen) >= p['checkpoints_max']: break
        chosen.setdefault(k, c)
    if len(chosen) < p['checkpoints_min'] and len(shots) > len(chosen):
        step = max(1, len(shots) // (p['checkpoints_min'] + 1))
        for k in range(0, len(shots), step):
            if len(chosen) >= p['checkpoints_min']: break
            chosen.setdefault(k, {'priority': 6, 'time': timed[k]['start_seconds'] if timed else 0.0, 'reasons': ['COVERAGE_SAMPLE'], 'texts': []})
    out = []
    for n, (k, c) in enumerate(sorted(chosen.items(), key=lambda kv: kv[1]['time'])):
        t = max(0.0, c['time'] - 1.0)   # start listening 1 s early
        out.append({'id': 'CP%02d' % (n + 1), 'time': round(t, 1), 'shot_id': sid(k),
                    'text': (' | '.join(dict.fromkeys(c['texts'])) or excerpt(shots[k]['narration'], 0, 0, 80))[:200],
                    'reasons': list(dict.fromkeys(c['reasons'])), 'owner_result': None})
    dropped = len(by_shot) - len(set(by_shot) & set(chosen))
    return out, dropped
