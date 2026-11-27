"""Optional offline evidence utilities. No network, model calls, approvals or score changes."""
import argparse
import csv_io
import hashlib
import io
import json
import math
import re
import sys
import zipfile
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import unicodedata

# Standalone role tools share registered modules with their enclosing role root.
# Canonical sources keep their original import path; no environment/mode fallback.
_role_tools=Path(__file__).resolve().parent
if _role_tools.name=='TOOLS' and (_role_tools.parent/'kit.py').is_file() and (_role_tools.parent/'locked_setup.py').is_file():
    sys.path.insert(0,str(_role_tools.parent))

VERSION = '1.0.2'
STATES = {'NOT_REQUESTED', 'MISSING', 'UNAVAILABLE', 'INSUFFICIENT', 'UNTESTED', 'ZERO', 'FAIL', 'PASS'}
CONTRACTS = ('START_PROMPT.md', 'EPISODE_PACK_CONTRACT.md', 'CHANNEL_PROFILE.md', 'LIMITS.json')


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def validate_member_names(names, reserved=()):
    """Refuse ambiguous/nonportable archive names, never silently rewrite them."""
    seen = {unicodedata.normalize('NFC', n).casefold() for n in reserved}
    for name in names:
        if not isinstance(name, str) or not name or name.startswith('/') or '\\' in name or any(c in name for c in ':<>"|?*') or any(ord(c)<32 or ord(c)==127 for c in name):
            raise ValueError('Unsafe archive member name')
        parts = PurePosixPath(name).parts
        if '..' in parts or PurePosixPath(name).as_posix()!=name or unicodedata.normalize('NFC', name)!=name:
            raise ValueError('Unsafe noncanonical archive member: '+name)
        for part in parts:
            device_stem = part.split('.')[0].rstrip(' ')
            if part.endswith(('.', ' ')) or re.fullmatch(r'(CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|COM[1-9¹²³]|LPT[1-9¹²³])', device_stem, re.I):
                raise ValueError('Unsafe nonportable archive member: '+name)
        key = unicodedata.normalize('NFC', name).casefold()
        if key in seen:raise ValueError('Duplicate/reserved/case-Unicode-colliding archive member: '+name)
        seen.add(key)


def validate_artifact_name(name):
    validate_member_names([name])
    p = Path(name)
    forbidden = {'node_modules', '.git', '.cache', 'cache', 'runtime', 'credentials', 'secrets',
                 '.docker', '.ssh', '.gnupg', '.aws', '.azure', '.kube', '.config', '.npm',
                 'token', 'tokens', 'cookie', 'cookies', 'private_key', 'private_keys', 'private-key', 'private-keys',
                 '__pycache__', '.pytest_cache', '.mypy_cache', '.ruff_cache', '.tox', '.venv', 'venv'}
    if any(x.lower() in forbidden for x in p.parts):
        raise ValueError('Private/runtime path prohibited')
    private_names = {'.boto', '.s3cfg', '.npmrc', '.pypirc', '.netrc', '_netrc', '.git-credentials', '.dockercfg'}
    if any(x.lower() in private_names for x in p.parts):
        raise ValueError('Potential credential file prohibited')
    if re.search(r'(^\.env($|\.)|\.env$|cookie|token|credential|secret|^id_(rsa|dsa|ecdsa|ed25519)($|\.)|\.(pem|key|p12|pfx|ppk|pyc|pyo)$)', p.name, re.I):
        raise ValueError('Potential credential file prohibited')


def safe_file(root, name):
    validate_artifact_name(name)
    p = Path(name)
    if p.is_absolute() or '..' in p.parts or '\\' in name:
        raise ValueError('Unsafe relative path')
    q = root / p
    if not q.resolve().is_relative_to(root.resolve()):
        raise ValueError('Path escapes root')
    if any(x.is_symlink() for x in [q, *q.parents] if x.is_relative_to(root)):
        raise ValueError('Symlink prohibited')
    if not q.is_file():
        raise ValueError('Missing file: ' + name)
    return q


def preflight(root, spec):
    root = Path(root).resolve()
    expected = spec.get('contracts', {})
    if set(expected) != set(CONTRACTS):
        raise ValueError('Expected exact root contract inventory: ' + ', '.join(CONTRACTS))
    observed = {}
    for name in CONTRACTS:
        p = safe_file(root, name)
        h = expected[name]
        if not isinstance(h, str) or not re.fullmatch('[0-9a-f]{64}', h):
            raise ValueError('Explicit expected SHA256 required')
        observed[name] = digest(p)
        if h != observed[name]:
            raise ValueError('Contract identity mismatch: ' + name)
    return {'schema': 'ledger.offline-preflight.v1', 'contracts': observed, 'network_calls': 0,
            'structural_contract_match': True, 'approval': 'NOT_ASSESSED',
            'limits': 'Hashes bind supplied bytes, not reviewer identity, evidence truth or transcript completeness.'}


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def diagnostics(data):
    result = {'schema': 'ledger.evidence-diagnostics.v1', 'score_changes': False, 'network_calls': 0}
    ages = []
    for row in data.get('age_rows', []):
        a, b = row.get('target_age_days'), row.get('baseline_age_days')
        if not number(a) or a < 0 or not isinstance(b, list) or not b or not all(number(v) and v >= 0 for v in b):
            ages.append({'id': row.get('id'), 'state': 'INSUFFICIENT', 'reason': 'INVALID_OR_MISSING_AGES'})
            continue
        lo, hi = min(b), max(b)
        ages.append({'id': row.get('id'), 'state': 'PASS', 'target_age_days': a,
                     'baseline_min': lo, 'baseline_max': hi, 'n': len(b), 'bracketed': lo <= a <= hi,
                     'outside_days': max(lo-a, a-hi, 0), 'manual_review': not lo <= a <= hi,
                     'note': 'Descriptive age-range diagnostic, not reliability approval or growth evidence.'})
    result['age_rows'] = ages
    filters = data.get('sequential_filters')
    if filters is not None:
        population = filters.get('input_ids', [])
        if len(population) != len(set(population)):
            raise ValueError('Filter input IDs must be unique')
        current = set(population)
        stages = []
        for stage in filters.get('stages', []):
            kept_list = stage['retained_ids']
            kept = set(kept_list)
            if len(kept) != len(kept_list) or not kept <= current:
                raise ValueError('Invalid sequential retained IDs')
            excluded = current - kept
            reasons = stage.get('excluded_reasons', {})
            if set(reasons) != excluded or any(not isinstance(v, str) or not v.strip() for v in reasons.values()):
                raise ValueError('Every excluded ID needs one primary reason')
            stages.append({'name': stage['name'], 'input': len(current), 'retained': len(kept),
                           'excluded': len(excluded), 'excluded_ids': sorted(excluded),
                           'reasons': dict(Counter(reasons.values()))})
            current = kept
        result['filter_accounting'] = {'input_unique': len(population), 'stages': stages,
                                      'final_ids': sorted(current), 'universe': 'supplied retrieved IDs only; not whole market'}
    plan = data.get('request_plan')
    if plan is not None:
        if not isinstance(plan, list):
            raise ValueError('request_plan must be a list')
        units = 0
        for row in plan:
            if not row.get('endpoint') or any(not isinstance(row.get(k), int) or isinstance(row.get(k), bool) or row[k] < 0 for k in ['max_calls', 'units_per_call']):
                raise ValueError('Invalid explicit endpoint budget')
            units += row['max_calls'] * row['units_per_call']
        result['request_plan'] = {'configured_max_units': units, 'rows': plan, 'actual_requests': 0,
                                  'remaining_cloud_quota': 'UNKNOWN', 'limits': 'Caller-supplied unit costs; cache hits and pagination not predicted.'}
    growth = []
    pairs = data.get('snapshot_pairs', [])
    if not isinstance(pairs, list):
        raise ValueError('snapshot_pairs must be a list')
    for row in pairs:
        out = {'id': row.get('id') if isinstance(row, dict) else None,
               'state': 'INSUFFICIENT', 'reason': 'INVALID_PAIR'}
        try:
            if not isinstance(row, dict) or not all(isinstance(row.get(k), dict) for k in ['before', 'after']):
                raise ValueError('INVALID_PAIR')
            x, y = row['before'], row['after']
            if not x.get('provider') or x.get('provider') != y.get('provider'):
                raise ValueError('PROVIDER_MISMATCH')
            if not all(isinstance(z.get('observed_at'), str) and z['observed_at'].strip() for z in [x, y]):
                raise ValueError('INVALID_TIMESTAMP')
            try:
                a, b = (datetime.fromisoformat(z['observed_at'].replace('Z', '+00:00')) for z in [x, y])
            except ValueError:
                raise ValueError('INVALID_TIMESTAMP') from None
            if a.tzinfo is None or b.tzinfo is None:
                raise ValueError('TIMEZONE_REQUIRED')
            days = (b-a).total_seconds()/86400
            if days <= 0:
                raise ValueError('NONPOSITIVE_INTERVAL')
            if not all(isinstance(z.get('views'), int) and not isinstance(z.get('views'), bool) and z['views'] >= 0 for z in [x,y]):
                raise ValueError('INVALID_COUNTER')
            delta = y['views']-x['views']
            if delta < 0:
                raise ValueError('COUNTER_REVISION')
            out = {'id': row.get('id'), 'state': 'ZERO' if delta == 0 else 'PASS', 'delta_views': delta,
                   'elapsed_days': days, 'views_per_day_between_observations': delta/days,
                   'before': x, 'after': y, 'limits': 'Observed interval only; not a forecast or proof of durable demand.'}
        except (KeyError, TypeError, ValueError) as e:
            out['reason'] = str(e)
        growth.append(out)
    result['snapshot_pairs'] = growth
    return result


def review_summary(text):
    rows = list(csv_io.dict_reader(io.StringIO(text)))
    reader = csv_io.dict_reader(io.StringIO(text))
    if not {'review_status', 'video_id', 'query'} <= set(reader.fieldnames or []):
        raise ValueError('review_status, video_id and query are required')
    approved = [r for r in rows if r['review_status'].strip().lower() == 'approved' and
                ('topic_relevance' not in r or r['topic_relevance'].strip().lower() == 'relevant')]
    if any(not r['video_id'].strip() or not r['query'].strip() for r in approved):
        raise ValueError('Approved row missing identity/query')
    videos = {}
    for row in approved:
        v = videos.setdefault(row['video_id'], {'queries': set(), 'origins': set()})
        v['queries'].add(row['query'])
        origin = row.get('editorial_origin_id', '').strip()
        if origin:
            v['origins'].add(origin)
    if any(len(v['origins']) > 1 for v in videos.values()):
        raise ValueError('Conflicting editorial origins for one video')
    return {'schema': 'ledger.approved-query-summary.v1', 'input_rows': len(rows), 'approved_rows': len(approved),
            'approved_unique_videos': len(videos), 'population': 'full supplied CSV, approved+relevant before grouping; input completeness not authenticated',
            'videos': {k: {'approved_query_recurrence': len(v['queries']), 'queries': sorted(v['queries']),
                          'editorial_origin_id': next(iter(v['origins']), None)} for k, v in sorted(videos.items())},
            'known_origin_count': len(set().union(*(v['origins'] for v in videos.values()))) if videos else 0,
            'unknown_origin_videos': sum(not v['origins'] for v in videos.values()),
            'limits': 'Query recurrence is not independent-origin replication. No raw score or opportunity metric recomputed; no automatic approval.'}


def calibration_pack(text, per_reason=2):
    """Deterministic stored-data examples, not a new collector/scorer or approval."""
    reader = csv_io.dict_reader(io.StringIO(text))
    fields = reader.fieldnames or []  # reads header only, before any row dictionary
    if len(fields) != len(set(fields)):
        raise ValueError('Duplicate CSV headers are ambiguous; no judgments interpreted')
    if not {'video_id', 'query', 'review_status'} <= set(fields):
        raise ValueError('video_id, query and review_status required')
    if isinstance(per_reason, bool) or not isinstance(per_reason, int) or not 1 <= per_reason <= 20:
        raise ValueError('per_reason must be an integer from 1 to 20')
    rows = list(reader)
    records = []
    buckets = {}
    lanes = {'exact_topic', 'analogous_mechanism', 'packaging_form'}
    for i, row in enumerate(rows):
        if None in row or any(row.get(k) is None or not row[k].strip() for k in ['video_id', 'query', 'review_status']):
            raise ValueError('Malformed row or missing stable identity/judgment')
        uses = [x.strip() for x in (row.get('evidence_uses') or '').split('|') if x.strip()]
        if len(uses) != len(set(uses)) or set(uses) - lanes:
            raise ValueError('Invalid/duplicate evidence-use lane')
        status = row['review_status'].strip().lower()
        group = 'accepted' if status in {'approved', 'accepted'} else 'rejected' if status == 'rejected' else 'needs_review'
        reason = row.get('rejection_reason') or row.get('review_reason') or 'UNKNOWN'
        # Index disambiguates repeated query/video observations without rewriting IDs.
        ref = {'video_id': row['video_id'], 'query': row['query'], 'source_row': i + 2}
        card = {'identity': ref, 'source_link': row.get('source_url') or row.get('url') or None,
                'evidence_uses': uses, 'summary': row.get('summary') or None,
                'summary_is_quotation': False, 'exact_excerpt': row.get('exact_excerpt') or None,
                'timestamp_as_supplied': row.get('timestamp') or None,
                'transcript_source': row.get('transcript_source') or None,
                'language': row.get('transcript_language') or None,
                'coverage': row.get('transcript_coverage') or None,
                'review_status': row['review_status'], 'truncation': row.get('truncation') or None,
                'context_limits': row.get('context_limits') or None,
                'underlying_evidence': row.get('evidence_file') or None,
                'verification': 'DECLARED_NOT_AUTHENTICATED'}
        record = {'identity': ref, 'prior_judgment': dict(row), 'group': group, 'reason': reason, 'card': card}
        records.append(record)
        buckets.setdefault((group, reason), []).append(record)
    samples = []
    for (group, reason), entries in sorted(buckets.items()):
        chosen = sorted(entries, key=lambda r: (r['identity']['video_id'], r['identity']['query'], r['identity']['source_row']))[:per_reason]
        samples.append({'group': group, 'reason': reason, 'population': len(entries), 'examples': [r['identity'] for r in chosen]})
    return {'schema': 'time-and-ledger.calibration.v1', 'input_sha256': hashlib.sha256(text.encode()).hexdigest(),
            'sampling': 'lexical video_id/query/source_row, first per_reason within each disposition/reason; not representative',
            'per_reason': per_reason, 'records': records, 'samples': samples,
            'unique_video_count': len({r['video_id'] for r in rows}), 'network_calls': 0,
            'approval': False, 'thresholds_changed': False,
            'limits': 'Evidence use is orthogonal to relevance. Missing lanes remain unknown. Summaries/excerpts/timestamps are supplied declarations, not verification. No adjacent demand, CTR, retention or creator-independence inference.'}


def caption_receipt(root, spec):
    records, hashes = [], {}
    for row in spec.get('tracks', []):
        vid = row.get('video_id', '')
        if not re.fullmatch('[A-Za-z0-9_-]{11}', vid):
            raise ValueError('Invalid video ID')
        p = safe_file(Path(root).resolve(), row['path'])
        if p.suffix.lower() not in ['.srt', '.vtt']:
            raise ValueError('Only SRT/VTT supplied tracks')
        raw = p.read_bytes(); h = hashlib.sha256(raw).hexdigest()
        # Conservative structural timing receipt, NOT native import or independent parser equivalence.
        ts = re.findall(r'(?m)^\s*((?:\d+:)?\d{2}:\d{2}[.,]\d{3})\s*-->\s*((?:\d+:)?\d{2}:\d{2}[.,]\d{3})[^\n]*', raw.decode('utf-8-sig'))
        def sec(t):
            parts = t.replace(',', '.').split(':')
            if any(float(v) >= 60 for v in parts[-2:]):
                raise ValueError('Invalid timestamp field')
            return sum(float(v)*60**i for i,v in enumerate(reversed(parts)))
        cues = [(sec(a), sec(b)) for a,b in ts]
        valid = bool(cues) and all(b > a for a,b in cues) and all(cues[i][0] >= cues[i-1][0] for i in range(1,len(cues)))
        hashes.setdefault(h, set()).add(vid)
        records.append({'video_id': vid, 'path': row['path'], 'sha256': h, 'bytes': len(raw),
                        'cue_count': len(cues), 'first_start': cues[0][0] if cues else None, 'last_end': cues[-1][1] if cues else None,
                        'structural_timing': 'PASS' if valid else 'FAIL', 'language_provenance': row.get('language_provenance', 'UNKNOWN'),
                        'mapping_evidence': row.get('mapping_evidence', 'UNKNOWN'), 'native_import': 'NOT_RUN',
                        'av_identity': 'UNVERIFIED', 'speech_completeness': 'UNKNOWN'})
    duplicates = {h: sorted(ids) for h,ids in hashes.items() if len(ids)>1}
    requested = spec.get('requested_video_ids', [])
    if any(not re.fullmatch('[A-Za-z0-9_-]{11}', v) for v in requested):
        raise ValueError('Invalid requested video ID')
    missing = sorted(set(requested)-{r['video_id'] for r in records})
    return {'schema':'ledger.caption-receipt.v1','tracks':records,'identical_payload_different_ids':duplicates,
            'missing_requests':[{'video_id':v,'url':'https://www.youtube.com/watch?v='+v,'preferred_filename':v+'.en.srt'} for v in missing],
            'limits':'Timing receipt only; no native run resumed, flags cleared, coverage percentage or authenticity claimed.'}


def make_pack(root, spec, dest):
    result = preflight(root, spec)
    names = list(CONTRACTS) + spec.get('artifacts', [])
    if len(names) != len(set(names)) or 'PACK_MANIFEST.json' in names:
        raise ValueError('Duplicate/reserved artifact name')
    validate_member_names(names, reserved=['PACK_MANIFEST.json'])
    payload = {name: safe_file(Path(root).resolve(), name).read_bytes() for name in names}
    if Path(dest).exists():
        raise ValueError('Output exists; no overwrite')
    manifest = {'schema':'ledger.offline-analysis-pack.v1','files':{n:hashlib.sha256(b).hexdigest() for n,b in payload.items()},
                'preflight':result,'limits':'Untrusted evidence bytes. Not a transcript-gate/waiver/reviewer/production approval. Honor original retention deadlines; this pack does not extend them.'}
    with zipfile.ZipFile(dest, 'x', zipfile.ZIP_DEFLATED) as z:
        for n,b in payload.items():
            z.writestr(n,b)
        z.writestr('PACK_MANIFEST.json', json.dumps(manifest,indent=2))
    return {'path':str(dest),'files':len(payload),'network_calls':0}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('command', choices=['preflight','diagnostics','review-summary','review-pack','caption-receipt','pack','story-check','episode-check'])
    p.add_argument('input');p.add_argument('--root',default='.');p.add_argument('--out');p.add_argument('--project',help='Explicit fresh-project context for episode-check; --root remains the evidence directory')
    a=p.parse_args(argv)
    try:
        if a.command in ('story-check', 'episode-check'):
            import research_bridge as bridge
            if a.command == 'episode-check':
                r = bridge.inspect_pack(a.input,project_root=a.project)
            else:
                root = Path(a.root).resolve()
                validate_artifact_name(a.input)
                if 'thumbnails' in Path(a.input).parts:
                    raise ValueError('Early concepts must stay outside final thumbnails/')
                record = bridge.section(safe_file(root, a.input).read_bytes(), 'RESEARCH TO STORY')
                names = {record['claim_ledger']} | {x['evidence_file'] for x in record['sources'] if x.get('accessed') in ('full','excerpt')}
                files = {n: safe_file(root,n).read_bytes() for n in names}
                r = bridge.validate_story(record, files[record['claim_ledger']], files, draft=True)
        elif a.command=='review-pack': r=calibration_pack(Path(a.input).read_bytes().decode('utf-8'))
        elif a.command=='review-summary': r=review_summary(Path(a.input).read_text())
        else:
            s=json.loads(Path(a.input).read_text())
            if a.command=='preflight': r=preflight(a.root,s)
            elif a.command=='diagnostics':r=diagnostics(s)
            elif a.command=='caption-receipt':r=caption_receipt(a.root,s)
            else:
                if not a.out:raise ValueError('pack requires --out')
                r=make_pack(a.root,s,a.out)
        out=json.dumps(r,indent=2,ensure_ascii=False)+'\n'
        if a.out and a.command!='pack':
            with open(a.out,'x') as f:f.write(out)
        else:print(out,end='')
        return 0
    except (OSError,ValueError,KeyError,TypeError,AttributeError,zipfile.BadZipFile,UnicodeError) as e:
        print('ERROR: '+str(e),file=sys.stderr);return 2

if __name__=='__main__':raise SystemExit(main())
