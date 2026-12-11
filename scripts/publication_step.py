#!/usr/bin/env python3
"""Offline helpers for private publication drafts; never generates subtitle timing."""
import re

_TIMESTAMP = re.compile(r'^(\d{2}):(\d{2}):(\d{2}),(\d{3})$')

# Owner decision 2026-11-18 (docs/DECISIONS.md, commit b67b477): a timing
# discrepancy strictly under one-third of a second in subtitle/alignment
# timing checks passes with a recorded note instead of failing the step.
# This tolerance covers timing only; content checks (the subtitle word
# stream must equal the locked narration) are exactly as strict as before.
TIMING_TOLERANCE_MS = 333

# Batch 15 (H8(1)): the cue-vs-alignment assertion is a
# CONSTRUCTION check, not an acceptance measurement — it
# asserts each cue against the sealed build alignment at
# the ratified ±100 ms construction bound (OQ-11). It has
# its own constant: TIMING_TOLERANCE_MS above remains the
# owner's 2026-11-18 decision for overlap / duration /
# reading-floor notes, and the ±0.5 s acceptance layer
# over the final master stays a separate measurement
# (Batch 14 §7.3), not this gate. One contract with the
# builder: episode_build.make_cues writes each cue at
# its sentence's spoken bounds (cue_start/cue_end), so a
# conforming SRT sits at offset ~0 from the alignment.
CONSTRUCTION_TOLERANCE_MS = 100

# Reading-speed floor for cues (v2.6, red-team B1): before this,
# validate_srt checked the word stream and cue overlap but never
# a cue's duration against its text — an entire episode dumped
# into one 100 ms cue passed. The floor's shape is the D6 rule
# (duration >= max(min_hold_s, words / rate)); the RATE is
# calibrated for captions, not copied from D6's silent-reading
# 2.5 wps: a caption is read against speech, the narration itself
# is spoken at ~2.7 wps, and across the delivered E7-E9 corpus
# (303 cues) the fastest real cue runs 5.36 wps — a literal
# 2.5 wps floor fails roughly two-thirds of all delivered cues.
# The ceiling below (6 wps, ~2.2x the fastest delivered cue)
# binds only degeneracy: cues no viewer could read. The 1.2 s
# absolute floor IS D6's min_hold_s, and a shortfall under the
# standing timing tolerance is noted, not failed (owner decision
# 2026-11-18, same as cue overlap above).
CAPTION_MAX_WORDS_PER_SECOND = 6.0
CAPTION_MIN_CUE_MS = 1200
# v2.11 Batch 17 (B17-3, U-4): when a cue's end is
# extended toward its reading floor (see validate_srt),
# it must still stop this far short of the next cue's
# spoken start — captions hold over silence, never over
# the next sentence's first word.
CAPTION_MIN_GAP_MS = 80

def _timestamp(value):
    match = _TIMESTAMP.fullmatch(value)
    if not match:
        raise ValueError('bad timestamp: ' + value)
    hours, minutes, seconds, millis = map(int, match.groups())
    if minutes > 59 or seconds > 59:
        raise ValueError('bad timestamp: ' + value)
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis

def validate_srt(data, narration, notes=None, *, duration_ms=None,
                 word_times=None):
    try:
        # v2.7 (harvest-5 F23): a UTF-8 BOM is a file signature,
        # not content — utf-8-sig strips it when present and is
        # identical to utf-8 when absent. v2.6 rejected BOM'd
        # SRTs outright ('SRT must be UTF-8' on the index line).
        text = data.decode('utf-8-sig')
    except UnicodeDecodeError as exc:
        raise ValueError('SRT must be UTF-8') from exc
    text = text.replace('\r\n', '\n')
    if '\r' in text or not text.strip():
        raise ValueError('invalid SRT structure')
    blocks = re.split(r'\n\s*\n', text.strip())
    if word_times is not None \
            and len(word_times) != len(narration.split()):
        raise ValueError(
            f'timing record carries {len(word_times)} word times '
            f'for {len(narration.split())} narration words — the '
            f'timing record does not describe this narration')
    words, previous_end = [], 0
    for expected, block in enumerate(blocks, 1):
        lines = block.split('\n')
        if len(lines) < 3 or lines[0] != str(expected):
            raise ValueError('SRT sequence/index or structure invalid')
        if len(lines[2:]) not in (1, 2) or any(not line.strip() for line in lines[2:]):
            raise ValueError('SRT cue requires one or two nonempty lines')
        parts = lines[1].split(' --> ')
        if len(parts) != 2:
            raise ValueError('bad timestamp range')
        start, end = map(_timestamp, parts)
        if start < previous_end:
            overlap_ms = previous_end - start
            # v2.7 (harvest-5 F24): the owner decision accepts a
            # discrepancy strictly under one-third of a second —
            # 333 ms IS under 333.33 ms and passes with the note;
            # 334 ms fails. v2.6 compared >= 333 and failed the
            # boundary the decision accepts.
            if overlap_ms > TIMING_TOLERANCE_MS:
                raise ValueError('SRT cue overlap or nonmonotonic time')
            if notes is not None:
                notes.append(f'cue {expected}: start is {overlap_ms} ms before the previous cue end; accepted under the {TIMING_TOLERANCE_MS} ms timing tolerance (owner decision 2026-11-18), no correction applied')
        if end <= start:
            raise ValueError('SRT cue end must follow start')
        if duration_ms is not None \
                and end > duration_ms + TIMING_TOLERANCE_MS:
            # v2.7 (harvest-5 F25): cue times are bounded by the
            # episode's own duration — v2.6 accepted a cue ending
            # at 99:59:59,999 for a ten-minute episode.
            raise ValueError(
                f'SRT cue {expected}: ends at {end / 1000:.2f}s, '
                f'past the episode duration {duration_ms / 1000:.2f}s')
        cue_words = ' '.join(lines[2:]).split()
        if word_times is not None and cue_words:
            # v2.7 (harvest-6 F-3/RT-03): cue times are checked
            # against the handoff's own word timings — v2.6
            # compared only the word stream, so an SRT shifted
            # by minutes passed every gate. The cue's words are
            # the next len(cue_words) narration words; their
            # spoken span is the cue's expected window. Words
            # moved between cues (rebalance) break the span
            # match just as a shift does.
            first = len(words)
            last = first + len(cue_words) - 1
            if last >= len(word_times):
                # v2.9 (item 22; harvest-7 audit-5 lead): an
                # SRT carrying MORE words than the narration
                # ran off the end of the timing record with an
                # uncaught IndexError — name it instead.
                raise ValueError(
                    f'SRT cue {expected}: the SRT carries more '
                    f'words than the narration\'s '
                    f'{len(word_times)} — captions desynced '
                    f'from the audio')
            exp_start, exp_end = word_times[first][0], \
                word_times[last][1]
            # v2.11 Batch 17 (B17-3, U-4): the end's
            # construction bound relaxes for a cue whose
            # spoken span is shorter than its reading
            # floor. The old pair of bounds was jointly
            # unsatisfiable there: the end had to sit
            # within ±100 ms of the spoken end AND the
            # cue had to run at least max(867 ms
            # effective, words x 1000/6) — for a span
            # under ~668 ms ZERO cues could pass. The
            # end may now extend toward the floor,
            # clamped CAPTION_MIN_GAP_MS before the next
            # cue's spoken start (the builder merges
            # back-to-back short cues and extends the
            # rest — episode_build.build_cue_spans); the
            # reading-floor checks below judge the
            # EXTENDED duration, so a cue that merely
            # claims the extension without the duration
            # still fails.
            _rate_need_ms = len(cue_words) * 1000 \
                / CAPTION_MAX_WORDS_PER_SECOND
            _floor_ms = max(CAPTION_MIN_CUE_MS,
                            _rate_need_ms)
            end_max = exp_end + CONSTRUCTION_TOLERANCE_MS
            if last + 1 < len(word_times):
                end_max = max(end_max, min(
                    start + _floor_ms,
                    word_times[last + 1][0]
                    - CAPTION_MIN_GAP_MS))
            else:
                end_max = max(end_max,
                              start + _floor_ms)
            # Overlapping spoken spans (2026-12-11, E18):
            # alignment token times can overlap the next
            # sentence's start by more than the overlap
            # tolerance + construction bound combined, so
            # NO cue end satisfied both bounds. The end may
            # clamp to next-start + overlap tolerance; the
            # lower bound follows the clamp.
            end_min = exp_end - CONSTRUCTION_TOLERANCE_MS
            if last + 1 < len(word_times):
                end_min = min(end_min,
                              word_times[last + 1][0]
                              + TIMING_TOLERANCE_MS
                              - CONSTRUCTION_TOLERANCE_MS)
            if start < exp_start - CONSTRUCTION_TOLERANCE_MS \
                    or start > exp_start + CONSTRUCTION_TOLERANCE_MS \
                    or end < end_min \
                    or end > end_max:
                raise ValueError(
                    f'SRT cue {expected}: [{start / 1000:.2f}s, '
                    f'{end / 1000:.2f}s] does not match the '
                    f'spoken span of its words '
                    f'[{exp_start / 1000:.2f}s, '
                    f'{exp_end / 1000:.2f}s] in the timing '
                    f'record within the ±100 ms construction '
                    f'bound (OQ-11) — captions desynced from '
                    f'the audio')
        # v2.7 (harvest-6 F-6): the reading-speed CEILING (words
        # per second) is a hard bound — the timing tolerance no
        # longer discounts it (an 8-word cue in 1.001 s passed
        # v2.6 at an effective ~8 wps against the documented
        # 6 wps). The 1.2 s absolute floor keeps the standing
        # tolerance note, exactly as before.
        rate_need_ms = len(cue_words) * 1000 / CAPTION_MAX_WORDS_PER_SECOND
        if (end - start) < rate_need_ms - 1e-9:
            raise ValueError(
                f'SRT cue {expected}: reading-speed violation — '
                f'{len(cue_words)} words in {(end - start) / 1000:.2f}s '
                f'needs {rate_need_ms / 1000:.2f}s at the '
                f'{CAPTION_MAX_WORDS_PER_SECOND:.0f} wps ceiling '
                f'(a cue viewers cannot read)')
        shortfall_ms = CAPTION_MIN_CUE_MS - (end - start)
        if shortfall_ms >= TIMING_TOLERANCE_MS:
            raise ValueError(
                f'SRT cue {expected}: reading-speed violation — '
                f'{len(cue_words)} words in {(end - start) / 1000:.2f}s '
                f'needs {CAPTION_MIN_CUE_MS / 1000:.2f}s (a cue '
                f'viewers cannot read)')
        if shortfall_ms > 0 and notes is not None:
            notes.append(f'cue {expected}: displays {shortfall_ms:.0f} ms under its reading-time floor; accepted under the {TIMING_TOLERANCE_MS} ms timing tolerance (owner decision 2026-11-18), no correction applied')
        previous_end = end
        words.extend(cue_words)
    if words != narration.split():
        raise ValueError('SRT text differs from locked narration')
    return len(blocks)

def check_claims(ids, ledger):
    if not isinstance(ids, list) or not ids or any(not isinstance(x, str) for x in ids):
        raise ValueError('claim IDs required for each factual hook')
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate claim ID')
    for claim_id in ids:
        if claim_id not in ledger or ledger[claim_id].get('evidence_status') != 'SUPPORTED':
            raise ValueError('claim is not SUPPORTED: ' + claim_id)

# Video API field limits: https://developers.google.com/youtube/v3/docs/videos
# Thumbnail guidance: https://support.google.com/youtube/answer/72431?hl=en
# Chapter requirements: https://support.google.com/youtube/answer/9884579?hl=en
# API media types and upload size: https://developers.google.com/youtube/data/reference/rest/v3/thumbnails/set

def validate_metadata(draft, claims, shots, fps):
    angles = draft.get('angles')
    if not isinstance(angles, list) or len(angles) != 3:
        raise ValueError('exactly three angles required')
    if draft.get('recommendation') not in (1, 2, 3):
        raise ValueError('recommendation must be 1, 2 or 3')
    titles, prompts, names = set(), set(), set()
    for angle in angles:
        check_claims(angle.get('claim_ids'), claims)
        title, prompt, name = (angle.get(k, '') for k in ('title', 'prompt', 'angle'))
        if not all(isinstance(x, str) and x.strip() for x in (title, prompt, name)):
            raise ValueError('angle, title and prompt required')
        if len(title) > 100 or any(c in title for c in '<>'):
            raise ValueError('title violates YouTube limits')
        if not all(x in prompt.lower() for x in ('16:9', 'no photoreal identifiable real people', 'no fake documents')):
            raise ValueError('prompt must state 16:9 and safety exclusions')
        thumbnail_text = angle.get('thumbnail_text', '')
        if not isinstance(thumbnail_text, str) or len(thumbnail_text.split()) > 3:
            raise ValueError('thumbnail text exceeds three words')
        titles.add(title.casefold()); prompts.add(prompt.casefold()); names.add(name.casefold())
    if len({angle['claim_ids'][0] for angle in angles}) != 3:
        raise ValueError('three distinct primary SUPPORTED claims required')
    if len(titles) != 3 or len(prompts) != 3 or len(names) != 3:
        raise ValueError('duplicate angle, title or prompt')
    parts = draft.get('description_parts')
    if not isinstance(parts, list) or not parts:
        raise ValueError('description parts required')
    for part in parts:
        if not isinstance(part.get('text'), str) or not part['text'].strip():
            raise ValueError('description text required')
        check_claims(part.get('claim_ids'), claims)
    question = draft.get('pinned_question', {})
    if not isinstance(question.get('text'), str) or not question['text'].strip().endswith('?'):
        raise ValueError('pinned question required')
    check_claims(question.get('claim_ids'), claims)
    sources, credits, chapters, tags = (draft.get(k) for k in ('sources', 'image_credits', 'chapters', 'tags'))
    if not isinstance(sources, list) or not sources or any(not isinstance(x, str) or not x.startswith('https://') for x in sources):
        raise ValueError('HTTPS source URLs required')
    if not isinstance(credits, list) or not credits or any(not isinstance(x, str) or not x.strip() for x in credits):
        raise ValueError('image credits required')
    if not isinstance(chapters, list) or len(chapters) < 3:
        raise ValueError('at least three chapters required')
    indexes = {x['shot_id']: x['start_frame'] for x in shots}
    starts = []
    for chapter in chapters:
        if chapter.get('shot_id') not in indexes or not isinstance(chapter.get('title'), str) or not chapter['title'].strip():
            raise ValueError('chapter must name an actual shot and title')
        # v2.7 (harvest-5 F26): chapters are validated on TRUE
        # times (frame / fps), not floored seconds — v2.6's
        # flooring let a chapter "start at zero" 0.9 s into the
        # episode and certified a true 9 s gap as 10 s. The
        # description clock still displays floored seconds.
        starts.append(indexes[chapter['shot_id']] / fps)
        check_claims(chapter.get('claim_ids'), claims)
    if starts[0] != 0 or any(b - a < 10 for a,b in zip(starts, starts[1:])) or shots[-1]['end_frame'] / fps - starts[-1] < 10:
        raise ValueError('chapters must start at zero and each last at least 10 seconds of the handoff')
    if not isinstance(tags, list) or not tags or any(not isinstance(t, str) or not t.strip() or ',' in t for t in tags):
        raise ValueError('invalid tags')
    if sum(len(t) + (2 if ' ' in t else 0) for t in tags) + len(tags) - 1 > 500:
        raise ValueError('tags exceed YouTube 500-character limit')
    def clock(n): return f'{int(n)//60}:{int(n)%60:02d}'
    desc = '\n\n'.join(x['text'] for x in parts) + '\n\nSources:\n' + '\n'.join(sources) + '\n\nImage credits:\n' + '\n'.join(credits) + '\n\nChapters:\n' + '\n'.join(clock(n) + ' ' + c['title'] for n,c in zip(starts,chapters)) + '\n\nPRIVATE TEST DRAFT: Never published. Rights and final-video and publication approval remain unverified.'
    if len(desc.encode('utf-8')) > 5000 or any(c in desc for c in '<>'):
        raise ValueError('description violates YouTube limits')
    return desc

def validate_owner_image(path):
    from pathlib import Path
    from PIL import Image
    path = Path(path)
    if not path.is_file() or path.is_symlink():
        raise ValueError('unsafe or missing image')
    size = path.stat().st_size
    if size > 2_000_000:
        raise ValueError('image exceeds owner maximum of 2 MB')
    with Image.open(path) as image:
        image.verify()
    with Image.open(path) as image:
        fmt, width, height = image.format, image.width, image.height
        exif = image.getexif()
        # EXIF PixelX/YDimension can be stale after editing. Smaller declared
        # pixel dimensions are a detectable discrepancy, not proof of origin.
        dimensions = [exif]
        if 0x8769 in exif:
            dimensions.append(exif.get_ifd(0x8769))
        for tags in dimensions:
            x, y = tags.get(40962), tags.get(40963)
            if isinstance(x, int) and isinstance(y, int) and x > 0 and y > 0 and (x < width or y < height):
                raise ValueError('smaller EXIF pixel dimensions: possible enlargement or stale metadata')
    if fmt not in ('JPEG', 'PNG') or width < 1280 or height < 720 or abs(width * 9 - height * 16) > height * 16 * .01:
        raise ValueError('image must be JPEG/PNG, at least 1280x720 and 16:9 within 1%')
    return {'format': fmt, 'width': width, 'height': height, 'bytes': size,
            'native_not_upscaled': 'unverified: image pixels and metadata cannot prove provenance'}


REAL_RELEASE_PREFIX = 'https://github.com/mojeroshd/kit-builder/releases/tag/'

def validate_fixture_claim(fixture, studio_release, srt_name):
    """--fixture is self-cancelling (audit 2026-11-22, item S).

    Fixture mode exists to label a SYNTHETIC subtitle fixture. If
    the inputs claim real release provenance — a real kit-builder
    release URL, or the release asset name captions.srt — the
    fixture label would be a lie about real inputs, so the step
    refuses instead of quietly skipping the provenance checks.
    Returns the provenance mode for the manifest.

    The prefix named the Studio repo until 2026-12-05; episode
    releases live on kit-builder now (the Studio repo is a retired
    archive), so the real-release shape is the kit-builder one.
    """
    if fixture:
        if isinstance(studio_release, str) and \
                studio_release.startswith(REAL_RELEASE_PREFIX):
            raise ValueError(
                'fixture mode refuses a real kit-builder release URL: a '
                'fixture label on real inputs is self-cancelling — '
                'rerun without --fixture to verify the release '
                'provenance for real')
        if srt_name == 'captions.srt':
            raise ValueError(
                'fixture mode refuses an SRT named captions.srt (the '
                'release asset name): a fixture label on real inputs '
                'is self-cancelling — rerun without --fixture')
        return 'fixture'
    if not (isinstance(studio_release, str)
            and studio_release.startswith(REAL_RELEASE_PREFIX)):
        raise ValueError('verified kit-builder release URL required')
    if srt_name != 'captions.srt':
        raise ValueError('release subtitle asset must be captions.srt')
    return 'release'


def reject_fixture_manifest(path):
    """A PRIVATE_FIXTURE manifest is load-bearing (item S): nothing
    may consume a fixture draft — or any file inside one — as the
    input of a later run. Raises ValueError when `path` is a
    fixture manifest or lives in a fixture draft directory."""
    import json as _json
    from pathlib import Path as _Path
    candidate = _Path(path)
    manifests = []
    if candidate.name == 'manifest.json':
        manifests.append(candidate)
    manifests.append(candidate.parent / 'manifest.json')
    for manifest in manifests:
        if manifest.is_file():
            try:
                data = _json.loads(manifest.read_text(encoding='utf-8'))
            except ValueError:
                continue
            if isinstance(data, dict) \
                    and data.get('status') == 'PRIVATE_FIXTURE':
                raise ValueError(
                    'input is a PRIVATE_FIXTURE draft (or inside one): '
                    + str(candidate) + ' — a fixture draft can never be '
                    'consumed as a real publication input')


def locked_narration(script_bytes, shots):
    """Use the producer's native parser and reject divergence from the verified shots."""
    import importlib.util, tempfile
    from pathlib import Path
    parser_path = Path(__file__).resolve().parents[1] / 'TOOLCHAIN/SYSTEM/scripts/python/production/parse.py'
    spec = importlib.util.spec_from_file_location('publication_native_parser', parser_path)
    parser = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(parser)
    with tempfile.NamedTemporaryFile() as handle:
        handle.write(script_bytes)
        handle.flush()
        parsed = parser.read_script(handle.name)
    if parsed.errors or not parsed.chunks:
        raise ValueError('locked-script parser rejected input')
    narration = ' '.join(parser.spoken_stream(chunk['text']) for _, _, chunk in parsed.chunks)
    if narration.split() != ' '.join(x['narration'] for x in shots).split():
        raise ValueError('verified shot text differs from locked narration')
    return narration

def run():
    import argparse, hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile
    from pathlib import Path
    parser = argparse.ArgumentParser(description='Build an offline private publication draft; never generate subtitle timing or publish.')
    parser.add_argument('--handoff', required=True); parser.add_argument('--ledger', required=True)
    parser.add_argument('--authored-json', required=True); parser.add_argument('--srt', required=True)
    parser.add_argument('--srt-sha256', required=True); parser.add_argument('--studio-release', required=True)
    parser.add_argument('--studio-checksums', required=True); parser.add_argument('--checksums-sha256', required=True)
    parser.add_argument('--fixture', action='store_true', help='Label a synthetic SRT fixture; never imply release provenance')
    parser.add_argument('--owner-image', help='Optionally inspect one owner-supplied image; never generates an image')
    parser.add_argument('--out', required=True)
    args = parser.parse_args()
    # Stage gate (owner decision, 2026-11-19): a state-managed episode may
    # not build its final package before the full render is recorded intact.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'TOOLCHAIN/SYSTEM/scripts/python'))
    from episode_state import enforce_near
    enforce_near([Path(args.handoff), Path(args.ledger), Path(args.out)], 'final_package')
    for input_path in (args.handoff, args.ledger, args.authored_json,
                       args.srt, args.studio_checksums):
        reject_fixture_manifest(input_path)
    def read_regular(name):
        path = Path(name)
        if not path.is_file() or path.is_symlink(): raise ValueError('missing or unsafe file: ' + name)
        return path.read_bytes()
    h = lambda b: hashlib.sha256(b).hexdigest()
    handoff = read_regular(args.handoff)
    ledger = json.loads(read_regular(args.ledger))
    authored = json.loads(read_regular(args.authored_json))
    srt, sums = read_regular(args.srt), read_regular(args.studio_checksums)
    if h(srt) != args.srt_sha256 or h(sums) != args.checksums_sha256:
        raise ValueError('SRT or checksum manifest SHA-256 mismatch')
    name = Path(args.srt).name
    validate_fixture_claim(args.fixture, args.studio_release, name)
    entries = [line for line in sums.decode('utf-8').splitlines() if re.fullmatch(r'[0-9a-f]{64}  \*?' + re.escape(name), line)]
    if len(entries) != 1 or entries[0][:64] != args.srt_sha256:
        raise ValueError('SRT not uniquely bound by checksum manifest')
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run([sys.executable, '-B', str(root/'TOOLCHAIN/SYSTEM/scripts/python/front_handoff_verify.py'), 'verify', args.handoff], capture_output=True, text=True, check=False)
    if result.returncode:
        raise ValueError('handoff verifier failed: ' + result.stderr.strip())
    checked = json.loads(result.stdout)
    if checked.get('zip_sha256') != h(handoff) or checked.get('status') not in ('EXPORTED', 'EXPORTED_WITH_GAPS'):
        raise ValueError('handoff verification result is not bound to input')
    with zipfile.ZipFile(args.handoff) as z:
        actual = json.loads(z.read('evidence/quotes.json'))['ledger']
        shots = json.loads(z.read('timing/shots.json'))['shots']
        fps = json.loads(z.read('timing/timing.json'))['fps']
        script_bytes = z.read('script/locked-script.md')
        # v2.7 (harvest-5 F25, harvest-6 F-3): the SRT is checked
        # against the handoff's own timing — the episode duration
        # bounds every cue, and each cue must match the spoken
        # span of its words in timing/words.json.
        try:
            words_doc = json.loads(z.read('timing/words.json'))
        except KeyError:
            raise ValueError('handoff carries no timing/words.json — '
                             'caption timing cannot be verified')
    if ledger != actual:
        raise ValueError('claim ledger differs from verified handoff')
    claims = {x['claim_id']: x for x in ledger['claims']}
    if len(claims) != len(ledger['claims']): raise ValueError('duplicate claim IDs')
    timing_notes = []
    word_times = [(round(w['start'] * 1000), round(w['end'] * 1000))
                  for w in words_doc['words']]
    duration_ms = round(max(x['end_frame'] for x in shots) / fps * 1000)
    n = validate_srt(srt, locked_narration(script_bytes, shots),
                     timing_notes, duration_ms=duration_ms,
                     word_times=word_times)
    desc = validate_metadata(authored, claims, shots, fps)
    image_result = validate_owner_image(args.owner_image) if args.owner_image else None
    out = Path(args.out)
    if out.exists() or out.is_symlink(): raise ValueError('output already exists')
    if not out.parent.is_dir(): raise ValueError('output parent missing')
    temp = Path(tempfile.mkdtemp(prefix='.publication-', dir=out.parent))
    try:
        mode = 'FULL-EPISODE SRT IS A SYNTHETIC FIXTURE — NOT A RELEASE SUBTITLE' if args.fixture else 'Studio release provenance must be independently verified against the downloaded release and checksum manifest.'
        lines = ['# Private publication draft', '', 'NEVER PUBLISHED. ' + mode, '']
        for i,a in enumerate(authored['angles'], 1):
            lines += [f'## {i}. {a["angle"]}' + (' — recommended' if i == authored['recommendation'] else ''), '', '**Title:** ' + a['title'], '', '**Nano Banana prompt:** ' + a['prompt'], '', '**Optional thumbnail text:** ' + (a.get('thumbnail_text') or '(none)'), '', '**Primary supported claim:** ' + a['claim_ids'][0] + '; **all supported claim IDs:** ' + ', '.join(a['claim_ids']), '']
        lines += ['## Description', '', desc, '', '## Tags', '', ', '.join(authored['tags']), '', '## Pinned-comment question', '', authored['pinned_question']['text'], '', 'Structural claim-ID checks do not prove editorial truth, image-title complementarity, visual quality, rights, video acceptance or public approval.', '']
        (temp/'draft.md').write_bytes(('\n'.join(lines)).encode("utf-8"))
        (temp/'captions.srt').write_bytes(srt)
        manifest = {'status':'PRIVATE_FIXTURE' if args.fixture else 'PRIVATE_DRAFT', 'handoff_sha256':h(handoff), 'ledger_sha256':h(read_regular(args.ledger)), 'authored_json_sha256':h(read_regular(args.authored_json)), 'subtitle_path':'captions.srt', 'subtitle_sha256':h(srt), 'studio_release':args.studio_release, 'studio_asset_path':name, 'studio_checksums_path':Path(args.studio_checksums).name, 'studio_checksums_sha256':h(sums), 'subtitle_cues':n, 'timing_tolerance_notes':timing_notes, 'handoff_status':checked['status'], 'source_provenance':'fixture' if args.fixture else 'caller-supplied; independently verify release and checksums', 'not_approved_for_publication':True, 'owner_image_check': image_result}
        (temp/'manifest.json').write_bytes((json.dumps(manifest, indent=2, ensure_ascii=False)+'\n').encode("utf-8"))
        os.rename(temp, out)
    except Exception:
        shutil.rmtree(temp)
        raise
    for note in timing_notes:
        print('TIMING NOTE:', note)
    print('PRIVATE DRAFT written:', out, '(subtitle cues:', n, ')')

if __name__ == '__main__':
    try:
        run()
    except (ValueError, OSError, KeyError, TypeError) as exc:
        import sys
        print('FAIL:', exc, file=sys.stderr)
        raise SystemExit(2)
