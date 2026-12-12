#!/usr/bin/env python3
"""Fast, offline station-specific friction checks. Not consent, a gate, or a sandbox.

Stations are the ONE canonical production-line list
(docs/PRODUCTION-LINE.md, episode_state stage names):
topic, comparison, text_lock, voice, scene_sample,
full_render, final_package. Legacy spellings text/scene/
render/publish and --gate <1-5> parse as aliases for old
records only; new work uses the canonical --station names.
Lesson routing keeps its five historical route sets,
mapped from stations by STATION_ROUTE.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
JOURNAL = ROOT / 'docs/experience-journal.jsonl'
NATIVE = ROOT / 'TOOLCHAIN/SYSTEM/scripts/python'
STATIONS = ('topic', 'comparison', 'text_lock', 'voice',
            'scene_sample', 'full_render', 'final_package')
STATION_ALIASES = {'text': 'text_lock', 'scene': 'scene_sample',
                   'render': 'full_render', 'publish': 'final_package'}
# Station -> historical lesson-route set. Comparison shares the
# topic/research route; render shares the scene/visual route.
STATION_ROUTE = {'topic': 1, 'comparison': 1, 'text_lock': 2,
                 'voice': 3, 'scene_sample': 4, 'full_render': 4,
                 'final_package': 5}
# Legacy --gate numbers -> station (old records only).
LEGACY_GATE_STATION = {1: 'topic', 2: 'text_lock', 3: 'voice',
                       4: 'scene_sample', 5: 'final_package'}
LESSONS = {
    1: (307, 310, 312, 319, 320, 321, 322, 323),
    2: (310, 312, 318, 320, 321, 324, 325, 326),
    3: (310, 312, 318, 321, 365),
    4: (304, 305, 306, 308, 309, 310, 311, 312, 313, 314, 315, 316, 317, 318, 321,
        364, 365, 366),
    5: (310, 312, 318, 321),
}
sys.path.insert(0, str(NATIVE))
from authored_draft_policy import PLACEHOLDERS, validate_authored_policy
from front_test_environment import child_test_environment, probe_python_dependencies

# New lessons beyond the explicit reviewed routing are always surfaced by their
# stage tags. Unknown/ambiguous tags go to every route rather than being lost.
GATE_TAGS = {
    1: {'topic','research','comments','transcript','provenance','claims','quantities','discovery'},
    2: {'script','text','text-lock','gate2','editorial','duration','spoken-numbers','writing'},
    3: {'audio','asr','listening','handoff','timing','alignment','voice'},
    4: {'studio','render','graphics','visual','visual-review','document','pdf','crop','captions','camera','text-fit','motion'},
    5: {'publication','package','release','thumbnail','delivery','handoff'},
}
# 'advisor' remains a routing key only because ~90 immutable journal entries
# carry it as their stage tag and the journal's append-only bytes cannot be
# renamed. New lessons use 'main-agent' (single-main-agent model, 2026-11-18).
COMMON_TAGS = {'restore','consent','checkpoint','route','sandbox','dependencies','setup','testing','tests','git','documentation','advisor','main-agent'}
IGNORED_TAGS = {'phase1'}

def future_routes(entry):
    tags={s.strip().lower() for s in entry.get('stage','').split(',') if s.strip()}
    known=set().union(*GATE_TAGS.values(),COMMON_TAGS,IGNORED_TAGS)
    if not tags or tags & COMMON_TAGS or tags-known:
        return set(LESSONS)  # preserve visibility when scope is uncertain
    gates={g for g,vals in GATE_TAGS.items() if tags & vals}
    return gates or set(LESSONS)

def fail(message):
    raise ValueError(message)

def local_file(p):
    p = Path(p).absolute()
    if any(q.is_symlink() for q in (p, *p.parents)) or not p.is_file():
        fail('Missing or linked file: ' + str(p))
    return p

def digest(b):
    return hashlib.sha256(b).hexdigest()

def encode(d):
    return (json.dumps(d, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode()

def read(p):
    raw = local_file(p).read_bytes()
    if len(raw) > 2_000_000: fail('Oversized JSON evidence: ' + str(p))
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result: fail('Duplicate JSON key: ' + k)
            result[k] = v
        return result
    return json.loads(raw, object_pairs_hook=pairs)

# --- preserved competitor material: source types ----------
# Programme item (j) (F20): the comparison guard used to call
# every preserved file in transcripts/ a "transcript" — E14's
# preflight reported "3 transcripts" bound when all three
# files were public descriptions, and E13's comparison had to
# be re-recorded at Gate 2 for the same mislabel. The type of
# a preserved item is now a recorded, machine-checked
# property, fixed at preservation time by the provenance
# sidecar (transcripts/manifest.json), the recorded -<type>
# file-name marker, or — for a timed-caption file — the
# format itself. Anything else is UNTYPED and the guard
# refuses it as INCOMPLETE: an untyped file is never read
# as a transcript.
SOURCE_TYPES = ('transcript', 'description', 'summary',
                'notes')
PRESERVED_SCHEMA = 'timeledger.preserved-material.v1'
_NUMBER_WORDS = {'one': 1, 'two': 2, 'three': 3, 'four': 4,
                 'five': 5, 'six': 6, 'seven': 7, 'eight': 8,
                 'nine': 9, 'ten': 10, 'eleven': 11,
                 'twelve': 12}
_NEGATION = re.compile(r"\b(not|never|none|no)\b|n't",
                       re.IGNORECASE)


def _preserved_files(root):
    transcripts = root / 'transcripts'
    if transcripts.is_dir() and not transcripts.is_symlink():
        return sorted(
            p for p in transcripts.iterdir()
            if p.is_file() and not p.is_symlink()
            and p.suffix.lower() in ('.srt', '.vtt', '.txt'))
    return []


def _type_from_name(path):
    """The recorded -<type> (or .<type>) name marker, or
    None. The sealed packets already carry it
    (c1-old-ledger-description.txt); the marker is the
    file's own recorded declaration, never an inference."""
    stem = path.stem.lower()
    for t in SOURCE_TYPES:
        if stem == t or stem.endswith('-' + t) \
                or stem.endswith('.' + t):
            return t
    return None


def _is_timed_caption(path):
    """A .srt/.vtt carrying cue timings is a transcript by
    construction — the format has no other use."""
    if path.suffix.lower() not in ('.srt', '.vtt'):
        return False
    try:
        return '-->' in path.read_text(
            encoding='utf-8', errors='ignore')
    except OSError:
        return False


def _preserved_manifest(root):
    """The transcripts/ provenance sidecar, validated:
    {file name: item}, or None when no sidecar exists. A
    malformed or unsafe sidecar fails closed — it is the
    record the type system stands on."""
    mp = root / 'transcripts' / 'manifest.json'
    if not mp.exists() and not mp.is_symlink():
        return None
    d = read(mp)
    if not isinstance(d, dict) \
            or not isinstance(d.get('items'), list):
        fail('Preserved-material manifest is malformed '
             '(expected an object with an items list): '
             + str(mp))
    if d.get('schema') not in (None, PRESERVED_SCHEMA):
        fail('Preserved-material manifest carries an '
             'unknown schema: ' + str(mp))
    out = {}
    for item in d['items']:
        if not isinstance(item, dict):
            fail('Preserved-material manifest item is not '
                 'an object: ' + str(mp))
        name, sha, typ = item.get('file'), \
            item.get('sha256'), item.get('type')
        if not isinstance(name, str) or not name \
                or '/' in name or '\\' in name \
                or name in ('.', '..'):
            fail('Preserved-material manifest item has an '
                 'unsafe file name: ' + str(mp))
        if not isinstance(sha, str) \
                or not re.fullmatch('[0-9a-f]{64}', sha):
            fail('Preserved-material manifest item for '
                 + name + ' has no valid SHA-256: '
                 + str(mp))
        if typ not in SOURCE_TYPES:
            fail('Preserved-material manifest item for '
                 + name + ' has no valid source type '
                 '(transcript/description/summary/notes): '
                 + str(mp))
        if name in out:
            fail('Preserved-material manifest lists '
                 + name + ' twice: ' + str(mp))
        out[name] = item
    return out


def _preserved_inventory(root, files):
    """Type every preserved file: (items, untyped names).
    Resolution order: the manifest sidecar (hash-bound) ->
    the recorded name marker -> the timed-caption format.
    A manifest whose hash no longer matches its file is a
    stale binding and fails; a manifest type that
    contradicts the file's own name marker is a mislabel
    at preservation time and fails."""
    manifest = _preserved_manifest(root)
    if manifest is not None:
        known = {p.name for p in files}
        stale = sorted(n for n in manifest if n not in known)
        if stale:
            fail('Preserved-material manifest lists files '
                 'not preserved in transcripts/: '
                 + ', '.join(stale))
    items, untyped = [], []
    for p in files:
        sha = digest(p.read_bytes())
        entry = manifest.get(p.name) \
            if manifest is not None else None
        name_type = _type_from_name(p)
        if entry is not None:
            if entry['sha256'] != sha:
                fail('Preserved-material manifest binding '
                     'is stale for ' + p.name
                     + ' (SHA-256 mismatch)')
            if name_type is not None \
                    and name_type != entry['type']:
                fail('Preserved-material type conflict for '
                     + p.name + ': the manifest records '
                     + entry['type'] + ' but the file name '
                     'records ' + name_type)
            items.append({'file': p.name, 'sha256': sha,
                          'type': entry['type'],
                          'via': 'manifest'})
        elif name_type is not None:
            items.append({'file': p.name, 'sha256': sha,
                          'type': name_type, 'via': 'name'})
        elif _is_timed_caption(p):
            items.append({'file': p.name, 'sha256': sha,
                          'type': 'transcript',
                          'via': 'format'})
        else:
            untyped.append(p.name)
    return items, untyped


def _comparison_transcript_claims(text, typed_transcripts):
    """Refusal lines for a comparison record claiming more
    transcript coverage than the packet preserves. Two
    mechanical shapes, read per sentence and both disarmed
    by a negation anywhere in the same sentence — the
    honest records say "transcripts were not retrieved"
    and "no transcript was retrieved", and a claim scan
    that cannot hear the negation would refuse the truth:
    (1) a numeric claim ("3 transcripts", "three
    transcripts") above the typed transcript count; (2)
    when the packet preserves no transcript at all, an
    unnegated assertion that transcripts were retrieved /
    bound / preserved / used / fetched / obtained. The
    numeric pattern refuses digits glued to a longer
    alphanumeric token: a binding line's SHA-256 ends in
    digits and sits directly before the preserved path
    ("<hex>  transcripts/c1-..."), and the hash is not a
    count. The
    recorded limit of the sentence-level rule: a compound
    sentence that asserts retrieval AND carries an
    unrelated negation is outside the mechanical claim —
    the comparison record is hash-bound into the stage
    record and read at Gate 2, so the scan's job is the
    plain mislabel, not adversarial prose."""
    errors = []
    sentences = re.split(r'(?<=[.!?])\s+|\n+', text)
    numeric = re.compile(
        r'(?<![0-9A-Za-z])'
        r'(\d+|one|two|three|four|five|six|seven|eight|'
        r'nine|ten|eleven|twelve)\s+transcripts?\b',
        re.IGNORECASE)
    assertion = re.compile(
        r'\btranscripts?\b[^.!?]*\b(retrieved|bound|'
        r'preserved|used|fetched|obtained)\b',
        re.IGNORECASE)
    for sent in sentences:
        if _NEGATION.search(sent):
            continue
        for m in numeric.finditer(sent):
            raw = m.group(1).lower()
            claimed = int(raw) if raw.isdigit() \
                else _NUMBER_WORDS[raw]
            if claimed > typed_transcripts:
                errors.append(
                    'Comparison record claims '
                    + str(claimed) + ' competitor '
                    'transcript(s) but the packet preserves '
                    + str(typed_transcripts)
                    + ' item(s) typed transcript — a '
                    'preserved description is not a '
                    'transcript (programme item (j))')
        if typed_transcripts == 0 \
                and assertion.search(sent):
            errors.append(
                'Comparison record asserts competitor '
                'transcripts were retrieved/bound/used '
                'but the packet preserves no item typed '
                'transcript — a preserved description is '
                'not a transcript (programme item (j))')
    return errors


def check_comment(root, confirm):
    p = local_file(root / 'FRONT/COMMENTS_PLAN.json'); d = read(p)
    expected = d.get('consent_sha256')
    if d.get('schema') not in ('timeledger.comments-plan.v1','timeledger.comments-plan.v2') or not re.fullmatch('[0-9a-f]{64}', str(expected)) or digest(encode({k:v for k,v in d.items() if k != 'consent_sha256'})) != expected:
        fail('Invalid or changed comments plan; inspect and preserve evidence')
    project = read(root / 'PROJECT.json')
    if d.get('project_id') != project.get('authorization_origin',{}).get('project_id'):
        fail('Comments plan belongs to a different project')
    print('Comments plan file SHA-256:', digest(p.read_bytes()))
    print('comments run --confirm-plan requires nested consent_sha256:', expected)
    if confirm is not None:
        if confirm != expected: fail('Wrong --confirm-plan: use nested consent_sha256, not outer file hash')
        attempts = root / 'FRONT/COMMENT_ATTEMPTS.json'
        if attempts.exists() and any(a.get('plan_sha256') == expected for a in read(attempts).get('attempts', [])):
            fail('Plan already attempted; preserve result, do not retry')
        out=d.get('output')
        if not isinstance(out,str) or not out or Path(out).is_absolute() or any(x in ('','.','..') for x in out.split('/')): fail('Unsafe comment output path')
        target=root/out
        if any(q.is_symlink() for q in (target,*target.parents)): fail('Linked comment output path')
        if target.exists(): fail('Comment output already exists; do not repeat')

def check_draft(root, c, review_ready=False):
    ref = c.get('front_draft')
    if not ref:
        if review_ready: fail('No draft available for review')
        # v2.11 (Class M1, F-47): this print is a DIAGNOSTIC
        # ONLY — the draft checks did not run. It says so
        # loudly and names what was skipped; at v2.10 the
        # quiet "checks pending" line let a diagnostic pass
        # be misread as a checked pass.
        print('DIAGNOSTIC-ONLY — draft checks SKIPPED (draft '
              'bindings, authored-plan structure, spoken-number '
              'forms): no draft yet; rerun this preflight '
              'before the text station seals. This output is '
              'not a station result.')
        return
    folder = root / ref['directory']
    if not folder.resolve().is_relative_to(root.resolve()): fail('Draft escapes project')
    spec = read(folder / 'spec.json'); plan = read(folder / 'script.duration-plan.json')
    packet = read(folder / 'OWNER_REVIEW_PACKET.json')
    for name, key in [('spec.json','spec_sha256'),('script.md','script_sha256'),('script.duration-plan.json','duration_plan_sha256'),('RETENTION_REPORT.json','report_sha256')]:
        if digest(local_file(folder / name).read_bytes()) != ref.get(key): fail('Stale draft binding: '+name)
    if any(packet.get('bindings',{}).get(k) != ref.get(k) for k in ('spec_sha256','script_sha256','duration_plan_sha256','report_sha256','ledger_sha256')):
        fail('Owner packet does not bind current draft and plan')
    rows = [r for b in spec.get('beats',[]) for chunk in b.get('chunks',[]) for r in chunk]
    paid = spec.get('editorial',{}).get('spine',{}).get('who_paid',{}).get('sentence_id')
    validate_authored_policy(rows, paid, plan)
    target = next((r.get('text','') for r in rows if r.get('sentence_id') == paid), '')
    sys.path.insert(0, str(NATIVE))
    import adaptive_duration, front_text
    native = adaptive_duration.validate(folder / 'script.md')
    _, _, _, _, native_rows = front_text.current(root)
    if review_ready and c.get('front_gate_model') == 'v31':
        from v31_gate_receipts import _shot_content, number_readings
        visual = local_file(root/'DRAFT_SCRIPT_v2.md').read_bytes()
        shots = _shot_content(native_rows, visual)
        epoch = digest(local_file(root/'.front-runtime/EPOCH.json').read_bytes())
        if (packet.get('v31_shots') != shots or packet.get('v31_shots_sha256') != digest(encode(shots))
            or packet.get('v31_visual_draft_sha256') != digest(visual)
            or packet.get('v31_number_readings') != number_readings(native_rows)
            or packet.get('v31_review_epoch_sha256') != epoch
            or packet.get('v31_actions') != ['text-lock','free-tier-synthesis','free-tier-asr']):
            fail('Missing or stale v3.1 shot packet; prepare and verify current review packet')
    from audioflow.spoken import convert
    unresolved = [(r['sentence_id'],convert(r['text'])['unknown']) for r in rows if convert(r['text'])['unknown']]
    if unresolved: fail('Unresolved spoken-number/date forms: '+str(unresolved[:3]))
    print('Draft bindings and authored-plan structural checks pass; semantic/independent review remains required.')
    print('who_paid:',paid,'—',target)
    print('Duration plan SHA-256:',native['plan_sha256'])

def packet_root(packet):
    raw = Path(packet).absolute()
    if any(q.is_symlink() for q in (raw, *raw.parents)) or not raw.is_dir():
        fail('Missing or linked packet path: ' + str(raw))
    return raw.resolve()

def check_packet_comparison(root):
    # Gate 2 presentation guard for ledger packets (owner decision, 2026-11-19):
    # a narration may not be presented for owner text approval unless the
    # competitor comparison record exists in the packet, binding every
    # preserved competitor item by its exact SHA-256, or a recorded owner waiver
    # of the comparison exists instead.
    waiver = root / 'comparison-waiver.md'
    if waiver.is_file() and not waiver.is_symlink():
        if not re.search(r'20\d\d-\d\d-\d\d', waiver.read_text(encoding='utf-8')):
            fail('Comparison waiver does not cite an owner decision date: ' + str(waiver))
        print('Competitor comparison waived by recorded owner decision:', waiver)
        return
    comp = None
    for name in ('comparison.md', 'comparison.json'):
        candidate = root / name
        if candidate.is_file() and not candidate.is_symlink(): comp = candidate; break
    if comp is None:
        fail('No competitor comparison record in packet (comparison.md/comparison.json) and no comparison-waiver.md; run the research-story comparison before presenting narration for owner text approval')
    # Programme item (j): the preserved material is typed
    # (transcript/description/summary/notes) at preservation
    # time and the guard reports the types separately — the
    # pre-(j) guard lumped three descriptions into "3
    # transcripts" on E14 and let E13's comparison be
    # recorded against material it misnamed.
    files = _preserved_files(root)
    if not files:
        fail('No preserved competitor material in packet transcripts/; nothing for the comparison to bind')
    items, untyped = _preserved_inventory(root, files)
    if untyped:
        fail('Preserved competitor material carries no recorded source type (INCOMPLETE): '
             + ', '.join(untyped) + ' — type every preserved item at preservation time in '
             'transcripts/manifest.json (schema ' + PRESERVED_SCHEMA + ': file, sha256, type) '
             'or with a -<type> file-name marker (transcript/description/summary/notes); an '
             'untyped item is never read as a transcript')
    text = comp.read_text(encoding='utf-8')
    missing = [it['file'] for it in items if it['sha256'] not in text]
    if missing:
        fail('Comparison record does not bind these preserved items by SHA-256: ' + ', '.join(missing))
    counts = {t: 0 for t in SOURCE_TYPES}
    for it in items:
        counts[it['type']] += 1
    claims = _comparison_transcript_claims(text, counts['transcript'])
    if claims:
        fail(claims[0])
    print('Competitor comparison record binds',
          counts['transcript'], 'transcript(s),',
          counts['description'], 'description(s),',
          counts['summary'], 'summary(ies),',
          counts['notes'], 'note(s) by SHA-256:', comp)

def check_packet_state(root):
    state_file = root / 'episode-state.json'
    if not state_file.is_file():
        print('Episode state: no episode-state.json in packet.')
        return
    import episode_state as E
    try:
        stages = E.status(state_file)
    except ValueError as exc:
        fail('Episode state record invalid: ' + str(exc))
    stale = [name for name, value in stages.items() if value == 'STALE']
    if stale:
        fail('Episode state record has stale stage(s) whose artifacts changed: ' +
             ', '.join(stale))
    print('Episode state: ' + ', '.join(k + '=' + v for k, v in stages.items()) + '.')

def check_packet_review(packet):
    root = packet_root(packet)
    check_packet_comparison(root)
    check_packet_state(root)

def check_packet_state_only(packet):
    # --packet without --review-ready (2026-12-05): the honest
    # split — the competitor-comparison guard is a text_lock-station
    # presentation check and runs only there; the episode-state
    # staleness report is station-independent and runs at any
    # station. This mode says loudly that the comparison guard
    # did NOT run, in the same diagnostic-only vocabulary as
    # the draft checks.
    root = packet_root(packet)
    print('DIAGNOSTIC-ONLY — competitor-comparison guard NOT '
          'RUN: it is a text_lock-station presentation check and runs '
          'only with --packet --review-ready at the text '
          'station. This run reports the packet episode state '
          'only.')
    check_packet_state(root)

def check_test_environment(check_tests):
    # Test documentation scans untracked root files as well as tracked markdown.
    log = ROOT / 'FRONT_FAILURES.jsonl'
    if log.exists() or log.is_symlink():
        tracked = subprocess.run(['git', 'ls-files', '--error-unmatch', '--', 'FRONT_FAILURES.jsonl'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if tracked.returncode == 1:
            fail('Untracked FRONT_FAILURES.jsonl: preserve it, then move it outside the checkout before running test_rules_docs.py; do not delete evidence')
        if tracked.returncode != 0: fail('Cannot verify whether FRONT_FAILURES.jsonl is tracked; inspect Git status before tests')
    if not check_tests: return
    deps = ROOT / 'test-deps'
    if deps.is_symlink() and not deps.is_dir(): fail('broken test-deps symlink; restore the sandbox dependency binding before tests')
    if deps.exists() and not deps.is_dir(): fail('test-deps is not a directory; inspect and preserve it before tests')
    print('test-deps:', ('symlink to '+str(deps.resolve()) if deps.is_symlink() else 'directory' if deps.is_dir() else 'absent; checking installed packages'))
    toolchain=ROOT/'TOOLCHAIN'
    with tempfile.TemporaryDirectory(prefix='front-test-probe-') as td:
        r=probe_python_dependencies(toolchain, Path(td), python=sys.executable)
    if r.returncode: fail('Test dependencies missing in default test runner environment; restore test-deps or install required packages and pytest in the active interpreter before tests: '+r.stderr.strip().split('\n')[-1])
    print(r.stdout.strip())

def resolve_station(a):
    station = getattr(a, 'station', None)
    if station:
        station = STATION_ALIASES.get(station, station)
        if station not in STATION_ROUTE:
            fail('Unknown station: ' + str(station))
        return station
    gate = getattr(a, 'gate', None)
    if gate in LEGACY_GATE_STATION:
        return LEGACY_GATE_STATION[gate]
    fail('A station is required (--station ' +
         '|'.join(STATIONS) + ')')


def run(a):
    station = resolve_station(a)
    a.station = station
    a.gate = STATION_ROUTE[station]
    check_test_environment(a.check_tests)
    print('Station', station, '| repository:', ROOT, '| cwd:', Path.cwd().resolve())
    print('Workspace /data resolves to:', Path('/data').resolve())
    base = os.environ.get('PYTHONUSERBASE')
    if base and not Path(base).is_dir(): fail('PYTHONUSERBASE directory missing: '+base)
    print('PYTHONUSERBASE:',base or '(unset; use /data/journal-python if already installed and applicable)')
    print('Current interpreter: typer='+str(bool(importlib.util.find_spec('typer')))+', langdetect='+str(bool(importlib.util.find_spec('langdetect'))))
    if a.confirm_plan and (station not in ('topic', 'comparison') or not a.project): fail('--confirm-plan requires the topic/comparison station and --project')
    if (a.run_key or a.project_id) and not a.project: fail('Expected project identity requires --project')
    packet = getattr(a, 'packet', None)
    if packet and a.review_ready and station != 'text_lock': fail('--packet with --review-ready requires the text station (the competitor-comparison guard is a text_lock-station presentation check); drop --review-ready for the station-independent packet state report')
    if a.review_ready and (station != 'text_lock' or not (a.project or packet)): fail('--review-ready requires the text station and --project (or --packet for a ledger packet)')
    if a.release_target:
        if not re.fullmatch('[0-9a-f]{40}', a.release_target): fail('Release target must be a full lowercase 40-character commit SHA')
        v = subprocess.run(['git','cat-file','-e',a.release_target+'^{commit}'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        if v.returncode: fail('Release target is not a locally present commit')
        print('Local release target exists; separately verify exact remote commit, privacy and absent release before creation.')
    if a.project:
        raw = Path(a.project).absolute()
        if any(q.is_symlink() for q in (raw,*raw.parents)) or not raw.is_dir(): fail('Missing or linked project path: '+str(raw))
        root = raw.resolve(); print('Project:',root)
        c = read(root/'PROJECT.json')
        if a.run_key and c.get('run_key') != a.run_key: fail('Project run key does not match expected identity')
        if a.project_id and c.get('authorization_origin',{}).get('project_id') != a.project_id: fail('Project ID does not match expected identity')
        print('Run key:',c.get('run_key','UNKNOWN'),'| project ID:',c.get('authorization_origin',{}).get('project_id','UNKNOWN'))
        if station in ('topic', 'comparison') and (root/'FRONT/COMMENTS_PLAN.json').is_file(): check_comment(root,a.confirm_plan)
        elif a.confirm_plan: fail('Active comment plan is missing')
        if station == 'text_lock': check_draft(root,c,a.review_ready)
    else: print('Project-specific checks NOT RUN; supply --project before project operations.')
    if packet:
        if a.review_ready: check_packet_review(packet)
        else: check_packet_state_only(packet)
    ids = set(LESSONS[a.gate]); found = set()
    with JOURNAL.open(encoding='utf-8') as f:
        for line in f:
            d=json.loads(line); m=re.fullmatch(r'L(\d+)',str(d.get('id','')))
            number=int(m.group(1)) if m else -1
            if number in ids or (number > 326 and a.gate in future_routes(d)):
                if number in ids: found.add(number)
                print(d['id']+': '+d['symptom']+' Remedy: '+d['tested_remedy'])
    if found != ids: fail('Required journal lessons missing: '+str(sorted(ids-found)))
    print('Standing: production-line stations are internal checks (docs/RULES.md C16); the only owner act is the final viewing; no fabricated approvals.')
    if station in ('topic', 'comparison'): print('Competitor transcripts: the agent fetches them directly (K25) and records origin agent_fetched with method, date and SHA-256. A retrieval failure is recorded and work continues — never an owner wait; files the owner volunteers are origin owner_supplied.')
    if station == 'text_lock': print('For spoken converter use month-day-year dates when ISO produces unresolved forms; retain and review date-style advisories. Author and bind plan; independent story review remains required.')
    if station in ('voice', 'scene_sample', 'full_render', 'final_package'): print('Private releases: --target needs the full 40-character SHA; verify remote target and downloads. Existing rights and hash-bound receipts still apply; render privacy is docs/RULES.md K09.')
    print('Preflight is diagnostic only: it neither authorizes nor intercepts later commands.')

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--station',choices=STATIONS+tuple(STATION_ALIASES));g.add_argument('--gate',type=int,choices=range(1,6),help='legacy alias for old records; new work uses --station');p.add_argument('--project');p.add_argument('--packet');p.add_argument('--run-key');p.add_argument('--project-id');p.add_argument('--confirm-plan');p.add_argument('--release-target');p.add_argument('--check-tests',action='store_true');p.add_argument('--review-ready',action='store_true');a=p.parse_args(argv)
    try: run(a);return 0
    except (ValueError,OSError,KeyError,TypeError,json.JSONDecodeError) as e: print('BLOCKED:',str(e),file=sys.stderr);return 2
if __name__=='__main__': sys.exit(main())
