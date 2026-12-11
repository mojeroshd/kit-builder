"""Owner-supplied audio route (channel default): export -> wait -> intake -> align -> confirm.

No synthesis, no resynthesis, no time-stretch/pad/trim of the master. Provenance is
recorded honestly as owner-supplied; no API receipt is fabricated. Every command prints
ONE short line; details go to files under the project.
"""
from __future__ import annotations
import json, math, shutil
from pathlib import Path
from .core import Blocked, pcm_wav_info, file_sha, jsround, fingerprint
from . import spoken as SP, tolerant as TOL

HANDOFF = 'AUDIO_HANDOFF'; PACKAGE = 'OWNER_AUDIO'; ACCEPTED = 'audio'
ESTIMATED_SOURCE = 'estimated_word_ratio'
TIMING_SOURCES = {'groq_whisper_word_timestamps', ESTIMATED_SOURCE}
RECORD = 'out/owner-listening/RECORD.json'


def _ws():
    import workflow_state as W
    return W

def _rel(project, p): return Path(p).resolve().relative_to(Path(project).resolve()).as_posix()

def _write(p, value):
    _ws().write_json(p, value)

def _parser():
    import importlib.util
    base = Path(__file__).resolve().parents[1]
    path = base / 'production/parse.py'
    if not path.is_file(): path = base / 'parse.py'
    spec = importlib.util.spec_from_file_location('owner_audio_parser', path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod

def _script_path(project, script):
    if script: return (Path(script) if Path(script).is_absolute() else Path(project)/script).resolve()
    pj = Path(project) / 'PROJECT.json'
    if pj.is_file():
        ref = (json.loads(pj.read_text()).get('authoritative') or {}).get('script') or {}
        if ref.get('file'): return (Path(project) / ref['file']).resolve()
    raise Blocked('Locked script binding missing. Recover the original locked script with: python -B run.py checkpoint restore CHECKPOINT.zip --into PROJECT --overwrite --audio ORIGINAL_MASTER.wav (V30.2.3 verifies checkpoint narration export and Text Lock). For audio owner-export only, --script FILE is supported. Do not hand-edit PROJECT.json or renew Text Lock.')

def _verify_text_lock(script):
    """Kit Text Lock check (unchanged). Export never writes or renews the lock."""
    P = _parser(); parsed = P.read_script(script)
    if parsed.errors or not parsed.chunks: raise Blocked('Locked script cannot be parsed without errors')
    spoken = P.spoken_fingerprint(parsed)
    import script_locks
    try: state = script_locks.text_lock(script, spoken)
    except (ValueError, OSError, KeyError) as e: raise Blocked('Text Lock missing or stale: ' + str(e)) from None
    lock = Path(script).with_suffix('.text-lock.json')
    return {'spoken_sha256': spoken, 'text_lock_file': lock.name, 'text_lock_sha256': file_sha(lock), 'state': state.get('state')}

def _chunks(script):
    P = _parser(); parsed = P.read_script(script)
    return P, [(f'B{b}_C{i}', P.spoken_stream(c['text'])) for b, i, c in parsed.chunks]

def _voice():
    here = Path(__file__).resolve().parents[1]
    for c in (here / 'CHANNEL_VOICE_POLICY.json', here.parents[2] / '../docs/archive/TOOLCHAIN-RULES/reference/shared/CHANNEL_VOICE_POLICY.json'):
        if c.is_file(): return json.loads(c.read_text())
    raise Blocked('CHANNEL_VOICE_POLICY.json not found')

def _fps(project, host):
    meta = Path(project) / host / 'src/data/meta.json'
    if meta.is_file():
        f = json.loads(meta.read_text()).get('fps')
        if isinstance(f, (int, float)) and f > 0: return f
    return 30

def _state_ok(project, allowed):
    W = _ws(); v = W.verify(project)
    if v['present'] and not v['consistent']:
        raise Blocked('STATE.json disagrees with artifacts: ' + '; '.join(m['file'] + ' ' + m['problem'] for m in v['mismatches'][:3]))
    if allowed is not None and v.get('state') not in allowed:
        raise Blocked('Command not valid in state %s (expected one of %s)' % (v.get('state'), ', '.join(sorted(allowed))))
    return v


# ---------------- export ----------------
def export(project, host='04_REMOTION_EPISODE', script=None, route=None):
    project = Path(project).resolve(); W = _ws()
    _state_ok(project, None)
    script = _script_path(project, script)
    lock = _verify_text_lock(script)
    config = json.loads((project/'PROJECT.json').read_text()) if (project/'PROJECT.json').is_file() else {}
    if config.get('front_policy')=='timeledger.front.v31':
        from front_text import owner_export
        selected = route or W.policy().get('audio_source')
        if selected not in ('gemini_tts_groq_whisper', 'owner_manual'):
            raise Blocked('Unsupported audio route; no fallback')
        result = owner_export(project,host,script,lock)
        route_path = project / HANDOFF / 'AUDIO_ROUTE.json'
        _write(route_path, {'schema':'timeledger.audio-route.v1', 'route':selected,
                            'narration_export_sha256':file_sha(project / HANDOFF / 'NARRATION_EXPORT.json')})
        if selected == 'gemini_tts_groq_whisper':
            W.transition(project,'AUDIO_PLAN_PENDING','audio export',
                         [HANDOFF+'/NARRATION_EXPORT.json',HANDOFF+'/NARRATION_SCRIPT.txt',
                          HANDOFF+'/VOICE_DIRECTION.txt',HANDOFF+'/AUDIO_ROUTE.json'])
            result['line']='EXPORT PASS: automatic audio plan is ready for consent.'
        else:
            result['line']='EXPORT PASS: explicitly selected owner-supplied audio.'
        result['route']=selected
        return result
    P, chunks = _chunks(script)
    spans_file = project / host / 'src/data/spans.json'
    if spans_file.is_file():
        spans = json.loads(spans_file.read_text())['spans']
        units = [u for s in spans for u in P.spoken_units(s['narration'])]
        if units != [u for _, t in chunks for u in t.split()]:
            raise Blocked('src/data/spans.json narration differs from the locked script; fix the storyboard, not the export')
        shots = [{'shot_id': s['shot_id'], 'narration': P.spoken_stream(s['narration'])} for s in spans]
    else:
        shots = [{'shot_id': n, 'narration': t} for n, t in chunks]
    al = W.aliases(project)
    out_shots, readings, unknown = [], [], []
    for line, s in enumerate(shots, start=1):
        r = SP.convert(s['narration'], al)
        out_shots.append({'shot_id': s['shot_id'], 'text': r['spoken']})
        readings += [{'shot_id': s['shot_id'], 'original': x['original'], 'spoken': x['spoken'], 'kind': x['kind']} for x in r['readings']]
        unknown += [{'line': line, 'shot_id': s['shot_id'], 'original': u['original'],
                     'context': TOL.excerpt(s['narration'], u['start'], u['end'], 30), 'suggested_reading': u['suggested_reading']} for u in r['unknown']]
    hand = project / HANDOFF
    if unknown:
        rep = {'schema': 'ledger.number-readings-report.v1', 'converter': SP.VERSION, 'status': 'BLOCKED_UNKNOWN_NUMBERS', 'count': len(unknown),
               'unknown': unknown,
               'resolve_once': 'Add ALL entries in one edit to the channel AUDIO_ALIASES.json (%s) under "aliases" (or project AUDIO_ALIASES.json to override), then rerun owner-export once.' % W.channel_file('AUDIO_ALIASES.json'),
               'suggested_aliases': {u['original']: u['suggested_reading'] for u in unknown}}
        _write(hand / 'NUMBER_READINGS_REPORT.json', rep)
        W.transition(project, 'NARRATION_EXPORT_BLOCKED', 'audio owner-export', [HANDOFF + '/NUMBER_READINGS_REPORT.json'])
        return {'status': 'BLOCKED', 'line': 'EXPORT BLOCKED: %d unknown number readings, all listed in %s/NUMBER_READINGS_REPORT.json' % (len(unknown), HANDOFF)}
    voice = _voice()
    text = '\n\n'.join(s['text'] for s in out_shots) + '\n'
    direction = 'Voice: %s\nStyle: %s\n' % (voice['voice'], voice['style'])
    hand.mkdir(parents=True, exist_ok=True)
    (hand / 'NARRATION_SCRIPT.txt').write_text(text, encoding='utf-8')
    (hand / 'VOICE_DIRECTION.txt').write_text(direction, encoding='utf-8')
    _write(hand / 'NARRATION_SHOTS.json', {'shots': out_shots})
    stale = hand / 'NUMBER_READINGS_REPORT.json'
    if stale.exists(): stale.unlink()
    record = {'schema': 'ledger.narration-export.v1', 'converter': SP.VERSION, 'text_lock': lock,
              'script_file': _rel(project,script), 'script_sha256':file_sha(script), 'narration_sha256': file_sha(hand / 'NARRATION_SCRIPT.txt'),
              'shots_sha256': file_sha(hand / 'NARRATION_SHOTS.json'), 'voice_direction_sha256': file_sha(hand / 'VOICE_DIRECTION.txt'),
              'aliases_sha256': fingerprint(al), 'shots': shots, 'readings': readings,
              'binding': 'Recorded alongside the Text Lock; the lock itself is not modified or renewed.'}
    _write(hand / 'NARRATION_EXPORT.json', record)
    W.transition(project, 'WAITING_OWNER_AUDIO', 'audio owner-export',
                 [HANDOFF + '/NARRATION_EXPORT.json', HANDOFF + '/NARRATION_SCRIPT.txt', HANDOFF + '/VOICE_DIRECTION.txt'])
    return {'status': 'PASS', 'line': 'EXPORT PASS: %d shots, %d number readings; files in %s/. State WAITING_OWNER_AUDIO.' % (len(out_shots), len(readings), HANDOFF)}


# ---------------- intake ----------------
def _load_json(p, name, checks):
    try: return json.loads(Path(p).read_text())
    except (OSError, ValueError) as e:
        checks.append((name, False, 'unreadable JSON')); return None

def validate_timing(t, wav_sha, wav_duration, fps, shot_ids, allow_estimated, checks):
    eps = 1e-6; ftol = 1 / fps
    need = ['fps', 'duration_seconds', 'total_frames', 'audio_sha256', 'timing_source', 'asr_model', 'listening_review_required', 'rounding_rule', 'generated_at', 'shots']
    if not isinstance(t,dict):checks.append(('timing.fields',False,'timing.json must be an object'));return
    miss = [k for k in need if k not in t]
    if miss: checks.append(('timing.fields', False, 'missing: ' + ', '.join(miss))); return
    src = t['timing_source']
    if src not in TIMING_SOURCES: checks.append(('timing.source', False, 'unknown timing_source %r' % src))
    elif src == ESTIMATED_SOURCE and not allow_estimated:
        checks.append(('timing.source', False, 'estimated_word_ratio timing rejected (pass --allow-estimated-timing to accept explicitly)'))
    else: checks.append(('timing.source', True, src + (' (explicitly allowed)' if src == ESTIMATED_SOURCE else '')))
    checks.append(('timing.audio_sha256', t['audio_sha256'] == wav_sha, 'matches master' if t['audio_sha256'] == wav_sha else 'timing.json audio_sha256 != narration_master.wav SHA-256'))
    checks.append(('timing.fps', t['fps'] == fps, 'fps %s vs project %s' % (t['fps'], fps)))
    d = t['duration_seconds']
    ok = isinstance(d, (int, float)) and abs(d - wav_duration) <= ftol + eps
    checks.append(('timing.duration', ok, 'timing %.3fs vs WAV %.3fs' % (d, wav_duration) if isinstance(d, (int, float)) else 'invalid'))
    tf = t['total_frames']
    checks.append(('timing.total_frames', isinstance(tf, int) and abs(tf - wav_duration * fps) <= 0.5 + eps, 'total_frames %s vs %.2f' % (tf, wav_duration * fps)))
    shots = t['shots']
    if not isinstance(shots, list) or not shots or not all(isinstance(s,dict) for s in shots): checks.append(('timing.shots', False, 'no shots')); return
    from shot_identity import valid as valid_shot_id
    checks.append(('timing.canonical_shot_ids', all(valid_shot_id(s.get('shot_id')) for s in shots), 'One canonical B<n>_C<n> grammar'))
    ids = [s.get('shot_id') for s in shots]
    checks.append(('timing.shot_ids', ids == shot_ids, 'shot ids match locked shots' if ids == shot_ids else 'shot ids/order differ from NARRATION_SHOTS.json'))
    problems = []
    for i, s in enumerate(shots):
        a, b, fa, fb = s.get('start_seconds'), s.get('end_seconds'), s.get('start_frame'), s.get('end_frame')
        if not all(isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x) for x in (a, b)) or not all(isinstance(x, int) for x in (fa, fb)):
            problems.append('%s: invalid values' % s.get('shot_id')); continue
        if b <= a: problems.append('%s: end <= start' % s['shot_id'])
        if i == 0 and abs(a) > eps: problems.append('first shot must start at 0')
        if i and abs(a - shots[i - 1].get('end_seconds', -1)) > eps: problems.append('%s: gap/overlap with previous shot' % s['shot_id'])
        if i and fa != shots[i - 1].get('end_frame'): problems.append('%s: start_frame != previous end_frame' % s['shot_id'])
        if abs(fa - a * fps) > 0.5 + eps or abs(fb - b * fps) > 0.5 + eps: problems.append('%s: frame rounding inconsistent with fps' % s['shot_id'])
    last = shots[-1]
    if isinstance(last.get('end_seconds'), (int, float)) and abs(last['end_seconds'] - d) > eps: problems.append('last shot must end at duration_seconds')
    if last.get('end_frame') != tf: problems.append('last end_frame must equal total_frames')
    checks.append(('timing.tiling', not problems, 'shots tile 0..duration' if not problems else '; '.join(problems[:4])))

def audio_origin(project, master):
    """Classify a master by the actual, immutable kit synthesis lock, not the package name."""
    project = Path(project).resolve(); master = Path(master)
    lock_path = project / 'FRONT/auto-work/audio-lock.json'
    if not lock_path.is_file() or not master.is_file(): return 'owner_supplied'
    lock = json.loads(lock_path.read_text())
    if lock.get('origin') != 'tts': raise Blocked('Invalid automatic synthesis lock')
    from .core import local
    frozen = local(lock_path.parent, lock.get('file'))
    if not frozen.is_file() or file_sha(frozen) != lock.get('audio_sha256'):
        raise Blocked('Automatic synthesis master changed; no intake')
    return 'kit_synthesis' if file_sha(master) == lock['audio_sha256'] else 'owner_supplied'

def intake(project, host='04_REMOTION_EPISODE', package=PACKAGE, allow_estimated=False):
    project = Path(project).resolve(); W = _ws()
    _state_ok(project, {'WAITING_OWNER_AUDIO', 'AUDIO_PLAN_PENDING', 'AUDIO_ACCEPTED', 'ALIGNMENT_CORRECTION_ROUND'})
    import routine_consent as RC
    RC.optional(project,'audio-intake')
    pkg = (project / package).resolve(); checks = []
    master = pkg / 'narration_master.wav'
    shots_doc = json.loads((project / HANDOFF / 'NARRATION_SHOTS.json').read_text())
    shot_ids = [s['shot_id'] for s in shots_doc['shots']]
    fps = _fps(project, host)
    if not master.is_file() or master.is_symlink():
        checks.append(('wav', False, 'narration_master.wav missing')); info = None; wav_sha = None
    else:
        try:
            info = pcm_wav_info(master); checks.append(('wav', True, 'PCM %d Hz %d ch %.3fs' % (info['sample_rate'], info['channels'], info['duration_seconds'])))
        except Blocked as e: info = None; checks.append(('wav', False, str(e)))
        wav_sha = file_sha(master)
    present = {n: (pkg / n).is_file() for n in ('words.json', 'timing.json', 'timing_report.json', 'groq_raw.json')}
    if info and present['timing.json']:
        t = _load_json(pkg / 'timing.json', 'timing.json', checks)
        if t is not None: validate_timing(t, wav_sha, info['duration_seconds'], fps, shot_ids, allow_estimated, checks)
    if info and present['words.json']:
        w = _load_json(pkg / 'words.json', 'words.json', checks)
        words = w.get('words') if isinstance(w, dict) else None
        ok = isinstance(words, list) and words and all(isinstance(x, dict) and isinstance(x.get('word'), str) and isinstance(x.get('start'), (int, float)) and isinstance(x.get('end'), (int, float)) for x in words)
        checks.append(('words.json', bool(ok), '%d words' % len(words) if ok else 'words[] with word/start/end required'))
    failed = [c for c in checks if not c[1]]
    report = {'schema': 'ledger.owner-audio-intake.v1', 'status': 'FAIL' if failed else 'PASS',
              'checks': [{'check': n, 'ok': o, 'detail': d} for n, o, d in checks], 'master_sha256': wav_sha,
              'duration_seconds': info and info['duration_seconds'], 'package_files': {n: v for n, v in present.items()}}
    acc = project / ACCEPTED
    _write(acc / 'AUDIO_INTAKE_REPORT.json', report)
    if failed:
        return {'status': 'FAIL', 'line': 'AUDIO INTAKE FAIL: ' + '; '.join('%s: %s' % (n, d) for n, _, d in failed[:4])}
    dest = acc / 'owner'; dest.mkdir(parents=True, exist_ok=True)
    copied = {}
    for n in ['narration_master.wav'] + [n for n, v in present.items() if v]:
        shutil.copyfile(pkg / n, dest / n); copied[n] = file_sha(dest / n)
        if copied[n] != file_sha(pkg / n): raise Blocked('Copy verification failed: ' + n)
    public = project / host / 'public/audio/narration.wav'; public.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(master, public)
    if file_sha(public) != wav_sha: raise Blocked('Master copy to public/ changed bytes')
    prev = W.read(project) or {}
    origin = audio_origin(project, master)
    receipt = {'schema': 'ledger.owner-audio-receipt.v1', 'origin': origin,
               'provenance': ('Kit synthesis; bound to the immutable audioflow TTS master and request journal.' if origin == 'kit_synthesis' else 'Narration supplied by the channel owner; no kit synthesis receipt is claimed.'),
               'voice_direction_requested': (project / HANDOFF / 'VOICE_DIRECTION.txt').read_text(),
               'master': {'file': ACCEPTED + '/owner/narration_master.wav', 'public_copy': host + '/public/audio/narration.wav', 'sha256': wav_sha,
                          'duration_seconds': info['duration_seconds'], 'sample_rate': info['sample_rate'], 'channels': info['channels']},
               'files_sha256': copied, 'narration_export_sha256': file_sha(project / HANDOFF / 'NARRATION_EXPORT.json'),
               'previous_master_sha256': (prev.get('extra') or {}).get('master_sha256'),
               'master_policy': 'immutable: no resynthesis, time-stretch, pad, trim or crossfade'}
    _write(acc / 'AUDIO_INTAKE_RECEIPT.json', receipt)
    ev = [ACCEPTED + '/AUDIO_INTAKE_RECEIPT.json', ACCEPTED + '/owner/narration_master.wav'] + [ACCEPTED + '/owner/' + n for n in copied if n != 'narration_master.wav']
    W.transition(project, 'AUDIO_ACCEPTED', 'audio owner-intake', ev,
                 extra={'master_sha256': wav_sha, 'master_duration_seconds': info['duration_seconds'], 'host': host, 'fps': fps})
    return {'status': 'PASS', 'line': 'AUDIO INTAKE PASS: %.2fs master sha256 %s…; %d checks passed. State AUDIO_ACCEPTED.' % (info['duration_seconds'], wav_sha[:12], len(checks))}


# ---------------- align ----------------
def align(project, host=None, override_reason=None):
    project = Path(project).resolve(); W = _ws()
    import routine_consent as RC
    RC.optional(project,'timing-import')
    v = _state_ok(project, {'AUDIO_ACCEPTED', 'ALIGNMENT_CORRECTION_ROUND'})
    st = W.read(project); extra = st.get('extra', {}); host = host or extra.get('host', '04_REMOTION_EPISODE')
    pol = W.policy(); ap = {k: pol['alignment'][k] for k in TOL.DEFAULTS if k in pol['alignment']}
    runs = st.get('counters', {}).get('alignment_runs', 0)
    limit = 1 + int(ap.get('max_correction_rounds', 1)) + int(extra.get('owner_rejections', 0))
    if runs >= limit and not override_reason:
        raise Blocked('Stop rule: %d alignment run(s) already used (limit %d). Use listening checkpoints; a further run needs --override-reason.' % (runs, limit))
    acc = project / ACCEPTED / 'owner'
    if not (acc / 'words.json').is_file(): raise Blocked('words.json required for content verification (skipped-phrase detection)')
    words = json.loads((acc / 'words.json').read_text())['words']
    export_doc = json.loads((project / HANDOFF / 'NARRATION_EXPORT.json').read_text())
    shots = export_doc['shots']
    receipt = json.loads((project / ACCEPTED / 'AUDIO_INTAKE_RECEIPT.json').read_text())
    duration = receipt['master']['duration_seconds']; fps = extra.get('fps', 30)
    owner_shots = json.loads((acc / 'timing.json').read_text())['shots'] if (acc / 'timing.json').is_file() else None
    cues = []
    cfg = project / host / 'audio.project.json'
    if cfg.is_file(): cues = json.loads(cfg.read_text()).get('cues', [])
    # Active front projects produce v3 handoffs; the legacy tolerant module stays byte-frozen.
    pj = json.loads((project / 'PROJECT.json').read_text()) if (project / 'PROJECT.json').is_file() else {}
    if pj.get('front_policy') == 'timeledger.front.v31':
        from . import v3_words
        rep = v3_words.align(shots, words, duration, fps, W.aliases(project), ap, cues, owner_shots)
    else:
        rep = TOL.align(shots, words, duration, fps, W.aliases(project), ap, cues, owner_shots)
    report_path=acc/'timing_report.json'
    if report_path.is_file() and (acc/'timing.json').is_file():
        from .web_package import validate_report
        imported=validate_report(json.loads(report_path.read_text()),file_sha(acc/'timing.json'),receipt['master']['sha256'],[s['shot_id'] for s in shots])
        rep['checkpoints']=imported['checkpoints'];rep['web_report_status']=imported['status']
        rep['decisions'].append({'type':'web_checkpoint_mapping','reason':'Preserved actual web-app checkpoints; coverage/matched flags independently recomputed'})
    runs += 1
    rep.update({'run': runs, 'run_limit': limit, 'override_reason': override_reason, 'master_sha256': receipt['master']['sha256'], 'audio_origin': receipt.get('origin', 'owner_supplied')})
    final = runs >= limit or rep['status'] != 'FAIL'
    if rep['status'] == 'FAIL' and final:
        rep['status'] = 'FAIL_ESCALATED_TO_LISTENING'
        rep['decisions'].append({'type': 'stop_rule', 'reason': 'correction round used; remaining FAIL locations become owner listening checkpoints (owner confirmation is final)'})
    a = project / ACCEPTED
    _write(a / 'ALIGNMENT_REPORT.json', rep)
    _write(a / 'LISTENING_CHECKPOINTS.json', {'schema': 'ledger.listening-checkpoints.v1', 'master_sha256': receipt['master']['sha256'],
                                              'instructions': 'Listen at each time; set owner_result to PASS or FAIL (with a note).', 'checkpoints': rep['checkpoints']})
    head = '; '.join('%s %s' % (e['code'], e.get('shot_id', '')) for e in rep['errors'][:3])
    if not final:
        W.transition(project, 'ALIGNMENT_CORRECTION_ROUND', 'audio owner-align', [ACCEPTED + '/ALIGNMENT_REPORT.json'], counters={'alignment_runs': runs})
        return {'status': 'FAIL', 'line': 'ALIGN FAIL (run %d/%d, coverage %.1f%%): %s. One correction round allowed; details audio/ALIGNMENT_REPORT.json' % (runs, limit, rep['coverage_percent'], head)}
    if not rep['shots']:
        W.transition(project, 'ALIGNMENT_CORRECTION_ROUND', 'audio owner-align', [ACCEPTED + '/ALIGNMENT_REPORT.json'], counters={'alignment_runs': runs})
        return {'status': 'BLOCKED', 'line': 'ALIGN STOP: no shot timing can be derived (%s). Owner decision required; see audio/ALIGNMENT_REPORT.json' % head}
    # The active front's frozen handoff needs a source timing file. For kit audio
    # materialize the already-gated alignment result, not a second alignment.
    if receipt.get('origin') == 'kit_synthesis' and not (acc / 'timing.json').exists():
        pj = json.loads((project / 'PROJECT.json').read_text())
        if pj.get('front_policy') == 'timeledger.front.v31':
            source = {'fps': fps, 'duration_seconds': duration, 'total_frames': jsround(duration * fps),
                      'audio_sha256': receipt['master']['sha256'], 'timing_source': 'groq_whisper_word_timestamps',
                      'asr_model': 'whisper-large-v3', 'listening_review_required': True,
                      'rounding_rule': 'nearest', 'generated_at': W.now(), 'origin': 'kit_synthesis',
                      'shots': [{k: row[k] for k in ('shot_id','narration','start_seconds','end_seconds','start_frame','end_frame')} for row in rep['shots']]}
            checks = []
            validate_timing(source, receipt['master']['sha256'], duration, fps, [s['shot_id'] for s in shots], False, checks)
            if any(not ok for _, ok, _ in checks): raise Blocked('Derived timing failed existing intake validation: ' + '; '.join(detail for _, ok, detail in checks if not ok))
            from front_audio import validate_span_shots
            spans = json.loads((project / HANDOFF / 'spans.json').read_text())['spans']
            exported = json.loads((project / HANDOFF / 'NARRATION_SHOTS.json').read_text())['shots']
            validate_span_shots(spans, exported, source['shots'])
            _write(acc / 'timing.json', source)
            receipt['files_sha256']['timing.json'] = file_sha(acc / 'timing.json')
            _write(project / ACCEPTED / 'AUDIO_INTAKE_RECEIPT.json', receipt)
    host_root = project / host
    meta = json.loads((host_root / 'src/data/meta.json').read_text()) if (host_root / 'src/data/meta.json').is_file() else {}
    timing = {'schema_version': '1.0', 'run_key': meta.get('run_key'), 'fps': fps, 'estimated': True, 'alignment_status': 'UNVERIFIED',
              'timing_basis': ('kit-synthesis/' if receipt.get('origin') == 'kit_synthesis' else 'owner-audio/') + rep['timing_basis'], 'timing_policy': rep['policy'], 'stitch_gap_ms': 0,
              'audio': {'mode': 'master', 'file': 'audio/narration.wav', 'duration_seconds': duration},
              'spans': [{k: s[k] for k in ('shot_id', 'narration', 'start_seconds', 'end_seconds', 'start_frame', 'end_frame')} for s in rep['shots']],
              'audio_origin': receipt.get('origin', 'owner_supplied'),
              'notes': ('Kit-synthesized master' if receipt.get('origin') == 'kit_synthesis' else 'Owner-supplied master') + '; ASR word timestamps checked by %s (coverage %.2f%%). Estimated; listening review required, not measured.' % (rep['policy'], rep['coverage_percent'])}
    source_timing=acc/'timing.json'
    timing['owner_package_timing_sha256']=file_sha(source_timing) if source_timing.is_file() else None
    _write(host_root / 'src/data/timing.json', timing)
    import importlib.util
    helper=Path(__file__).resolve().parents[1]/"production/owner_timing.py"
    if not helper.exists():helper=Path(__file__).resolve().parents[1]/"owner_timing.py"
    spec=importlib.util.spec_from_file_location("owner_timing_cache",helper);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    materialize=module.materialize
    materialize(host_root)
    # Front-half acceptance ends at verified timing/listening evidence. The
    # unreleased render-host binding producer remains legacy, not an intake hook.
    pol_file = host_root / 'render-policy.json'
    _write(pol_file, {'mode': 'reviewed-estimate@1', 'record_file': RECORD})
    W.transition(project, 'LISTENING_REVIEW_PENDING', 'audio owner-align',
                 [ACCEPTED + '/ALIGNMENT_REPORT.json', ACCEPTED + '/LISTENING_CHECKPOINTS.json', host + '/src/data/timing.json', host + '/public/audio/narration.wav'],
                 counters={'alignment_runs': runs})
    n = len(rep['checkpoints'])
    return {'status': rep['status'], 'line': 'ALIGN %s (run %d/%d, coverage %.1f%%, %d warnings): %d listening checkpoints in audio/LISTENING_CHECKPOINTS.json. State LISTENING_REVIEW_PENDING.'
            % (rep['status'], runs, limit, rep['coverage_percent'], len(rep['warnings']), n)}


# ---------------- owner confirmation ----------------
def confirm(project, message=None, results=None, all_pass=False, timing_report=None):
    import routine_consent as RC
    RC.optional(project,'receipt-import')
    project=Path(project).resolve();W=_ws()
    _state_ok(project, {'LISTENING_REVIEW_PENDING','LISTENING_SHOTS_BLOCKED','TIMING_ACCEPTED'})
    st=W.read(project);host=st['extra'].get('host','04_REMOTION_EPISODE');h=project/host
    export_file=project/HANDOFF/'NARRATION_EXPORT.json';ex=json.loads(export_file.read_text())
    script=project/ex['script_file'];lock=_verify_text_lock(script)
    if file_sha(script)!=ex.get('script_sha256') or lock!=ex['text_lock']:raise Blocked('Script/Text Lock changed since narration export; receipt invalid')
    narration=project/HANDOFF/'NARRATION_SCRIPT.txt'
    if file_sha(narration)!=ex['narration_sha256']:raise Blocked('NARRATION_SCRIPT.txt changed since export')
    timing_file=h/'src/data/timing.json';timing=json.loads(timing_file.read_text())
    master=project/ACCEPTED/'owner/narration_master.wav';public=h/'public'/timing['audio']['file']
    intake_doc=json.loads((project/ACCEPTED/'AUDIO_INTAKE_RECEIPT.json').read_text())
    master_sha=file_sha(master)
    if master_sha!=file_sha(public) or master_sha!=intake_doc['master']['sha256']:raise Blocked('Master audio binding changed')
    out=h/'out/owner-listening';out.mkdir(parents=True,exist_ok=True)
    source_report=None
    default_report=project/ACCEPTED/'owner/timing_report.json'
    if timing_report is None and not results and not all_pass and default_report.is_file():timing_report=default_report
    if timing_report:
        from .web_package import validate_report
        path=Path(timing_report);doc=json.loads(path.read_text())
        raw_timing=project/ACCEPTED/'owner/timing.json'
        source_sha=file_sha(raw_timing)
        if source_sha!=timing.get('owner_package_timing_sha256') or source_sha!=intake_doc['files_sha256'].get('timing.json'):raise Blocked('Owner package timing changed; run adapter under current authority')
        imported=validate_report(doc,source_sha,master_sha,[s['shot_id'] for s in timing['spans']])
        cps={'schema':'ledger.listening-checkpoints.v1','master_sha256':master_sha,'checkpoints':imported['checkpoints']}
        res=imported['results'];blocked=imported['blocked_shots'];origin='web-timing-report@1'
        report_copy=out/'timing_report.imported.json';W.atomic_write(report_copy,path.read_bytes())
        source_report={'file':'out/owner-listening/timing_report.imported.json','sha256':file_sha(report_copy),'owner_timing_json_sha256':source_sha}
    else:
        if not isinstance(message,str) or not message.strip():raise Blocked('Verbatim owner message required on the manual route')
        cps=json.loads((project/ACCEPTED/'LISTENING_CHECKPOINTS.json').read_text());ids=[c['id'] for c in cps['checkpoints']]
        if all_pass:res={i:{'result':'PASS'} for i in ids}
        else:
            raw=json.loads(Path(results).read_text()) if results else None
            if raw is None:raise Blocked('Provide timing_report.json, --results FILE or --all-pass')
            res={k:(v if isinstance(v,dict) else {'result':v}) for k,v in raw.items()}
        if set(res)!=set(ids) or any(r.get('result') not in ('PASS','FAIL') for r in res.values()):raise Blocked('Every checkpoint must have PASS/FAIL')
        blocked=sorted({c['shot_id'] for c in cps['checkpoints'] if res[c['id']]['result']!='PASS'});origin='verbatim-owner-message@1'
    cp_copy=out/'LISTENING_CHECKPOINTS.json';_write(cp_copy,cps)
    bindings={}
    for name,path in [('script',script),('narration_script',narration),('text_lock',script.with_suffix('.text-lock.json')),('narration_export',export_file)]:
        bindings[name]={'file':_rel(project,path),'sha256':file_sha(path)}
    rec={'schema':'reviewed-estimate@1','evidence_basis':'owner-listening-checkpoints@1','status':'SHOTS_BLOCKED' if blocked else 'CONFIRMED',
         'run_key':timing.get('run_key'),'project_relative_host':_rel(project,h),'bindings':bindings,'spoken_sha256':lock['spoken_sha256'],
         'narration_script_sha256':file_sha(narration),'audio_sha256':master_sha,'master_binding':{'file':_rel(project,master),'sha256':master_sha},'timing_sha256':file_sha(timing_file),
         'checkpoints':{'file':'out/owner-listening/LISTENING_CHECKPOINTS.json','sha256':file_sha(cp_copy)},'results':res,'results_sha256':fingerprint(res),
         'blocked_shots':blocked,'passed_shots':[s['shot_id'] for s in timing['spans'] if s['shot_id'] not in blocked],
         'owner_confirmation_source':origin,'source_report':source_report,'verbatim_user_message':message,'recorded_at':W.now(),
         'exact_word_boundaries_verified':False,'current_source_produced_reviewed_video':False,'publish_ready':False,
         'accepted_precision_limits':['Estimated / UNVERIFIED, perceptually reviewed by the owner, not measured','Checkpoint listening, not a claimed full-script human review'],
         'authentication':'Owner selections/message declared and hash-bound, not cryptographically authenticated'}
    _write(out/'RECORD.json',rec)
    evidence=[host+'/'+RECORD,host+'/src/data/timing.json',host+'/public/audio/narration.wav',host+'/out/owner-listening/LISTENING_CHECKPOINTS.json']
    # Bind the v3 alignment output to the actual checkpoint confirmation.
    align_report=project/ACCEPTED/'ALIGNMENT_REPORT.json'
    if align_report.is_file() and 'in_audio_words' in json.loads(align_report.read_text()):
        evidence.append(ACCEPTED+'/ALIGNMENT_REPORT.json')
    evidence += [b['file'] for b in bindings.values()]+[_rel(project,master)]
    if source_report:evidence.append(host+'/'+source_report['file'])
    W.transition(project,'LISTENING_SHOTS_BLOCKED' if blocked else 'TIMING_ACCEPTED','audio owner-confirm',evidence,extra={'blocked_shots':blocked})
    return {'status':'SHOTS_BLOCKED' if blocked else 'CONFIRMED','blocked_shots':blocked,
            'line':('OWNER CHECKPOINTS BLOCKED only shots '+', '.join(blocked)+'; unchanged PASS results retained, no full re-review.' if blocked else 'OWNER CHECKPOINTS CONFIRMED: %d checkpoints; exact script/narration/master/timing/results bindings.' % len(res))}
