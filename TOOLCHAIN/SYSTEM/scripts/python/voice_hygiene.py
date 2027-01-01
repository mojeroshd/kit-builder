"""Post-TTS hygiene for one narration part (Phase 2 section 5).

Three mechanical defects a Gemini TTS take can carry that the
listening check has had to catch by ear:

1. LEADING PROMPT LEAK — the provider speaks some of its
   instruction (the style line, a stray preamble) before the
   first scripted word. Detected with the ASR words the voice
   stage already acquires (groq_whisper, docs/RULES.md K07):
   the locked part text and the heard words are folded by the
   ONE comparison normaliser (audioflow.spoken.compare_tokens)
   and the first LEAK_ANCHOR_TOKENS scripted tokens are found
   in the heard stream. Every heard word before that anchor is
   leaked speech; the audio is trimmed to just before the
   anchor word (never earlier than the end of the last leaked
   word) with a short fade-in. No anchor found = the take
   cannot be bound to its script: nothing is trimmed and the
   record says NO_ANCHOR (the alignment stage then refuses
   the take on its own terms).
2. TRAILING DC / CLIPPING BURST — a take that ends on an
   offset or full-scale burst. Detected when |mean| of the
   final DC_WINDOW_S (0.5 s) exceeds DC_THRESHOLD (0.05 of
   full scale) or that window carries a clipped run; the
   burst is located window by window from the end (10 ms
   windows, bad = |mean| > DC_THRESHOLD or >= 10% clipped
   samples) and cut at its onset with a short fade-out.
3. PART 1 vs PART 2 SPEAKING-RATE PARITY — the two-part
   narration (docs/RULES.md K06) must sound like one read.
   Rate = heard tokens per minute of speech span (first word
   start to last word end), tokens folded by the same
   normaliser so digit/word forms count alike; parity holds
   when |WPM2 - WPM1| / WPM1 <= WPM_TOLERANCE (0.10, ±10%).
   ADVISORY by repo convention (docs/RULES.md C03: a new
   check is advisory by default and blocks only if made core
   evidence of a release gate): it is reported and recorded,
   never blocks; the CLI exits 0 whatever the verdict.

The input bytes are never modified in place; `clean` writes a
new WAV and a record binding input and output by SHA-256.

4. ONE LOCKED VOICE SESSION (broadcast standard, owner
   2026-12-31) -- BLOCKING. The whole episode's voiceover is
   generated with one voice configuration: every segment (part,
   take, pickup) carries the same provider, model, voice id,
   style and settings. `voice_lock` reads the TTS journal rows
   (or the planned parts) and returns FAIL naming every segment
   whose configuration differs from the episode's lock, or that
   carries no voice configuration at all.
5. ONE VO CHAIN (broadcast standard) -- the assembled
   voiceover is finished as ONE file through ONE chain: the
   fixed EQ/room-tone chain VO_CHAIN_FILTER and the channel
   loudness target VO_LOUDNESS_TARGET_LUFS / VO_TRUE_PEAK_DB.
   `apply_vo_chain` runs it on the whole assembled VO and
   writes a record whose `scope` is `whole_vo`;
   `vo_chain_problems` refuses a record that finished segments
   separately or used another chain or target.

6. TWO-PART SEAM CONTINUITY (owner 2027-01-01) -- BLOCKING from
   Episode 38: `seam_continuity` measures the last SEAM_WINDOW_S of
   Part 1's speech against the first of Part 2's (loudness, median
   pitch, spectral centroid, speaking rate) and binds both part
   hashes; `seam_record_problems` refuses a record that is not PASS
   or whose parts are not same-seed journal OK rows (the root cause
   and the fix are documented at the section below).

Usage:
  voice_hygiene.py clean --wav P1-main.wav --words P1-words.json \
      --script part1.txt --out P1-main.clean.wav [--record R.json] \
      [--words-out P1-words.clean.json]
  voice_hygiene.py parity --part1-words W1.json --part2-words W2.json \
      [--tolerance 0.10] [--record R.json]
  voice_hygiene.py lock --journal tts-journal.jsonl [--record R.json]
  voice_hygiene.py vo-chain --wav narration-assembled.wav \
      --out narration-master.wav [--record R.json]
  voice_hygiene.py seam --part1-wav P1.wav --part2-wav P2.wav \
      --part1-words W1.json --part2-words W2.json [--record vo-seam.json]
Words JSON: a list of {"word", "start", "end"} or {"words": [...]}.
"""
import argparse
import array
import hashlib
import io
import json
import sys
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audioflow import spoken  # noqa: E402

SCHEMA = 'timeledger.voice-hygiene.v1'
LEAK_ANCHOR_TOKENS = 3
LEAK_SEARCH_TOKENS = 60
LEAK_PAD_S = 0.08
EDGE_FADE_S = 0.005
DC_WINDOW_S = 0.5
DC_THRESHOLD = 0.05
DC_SCAN_WINDOW_S = 0.01
DC_MAX_SCAN_S = 2.0
DC_CLEAN_RUN = 3
CLIP_LEVEL = 0.999
CLIP_SHARE = 0.10
WPM_TOLERANCE = 0.10


class HygieneError(ValueError):
    """The input cannot be judged (malformed audio or words)."""


# ---------- audio ----------

def _read(raw):
    try:
        with wave.open(io.BytesIO(raw), 'rb') as w:
            params = (w.getnchannels(), w.getsampwidth(),
                      w.getframerate())
            frames = w.readframes(w.getnframes())
    except (wave.Error, EOFError) as exc:
        raise HygieneError('not a PCM WAV: ' + str(exc))
    if params[1] != 2:
        raise HygieneError('only 16-bit PCM is supported')
    samples = array.array('h')
    samples.frombytes(frames)
    if sys.byteorder == 'big':
        samples.byteswap()
    return params, samples


def _write(params, samples):
    channels, width, rate = params
    out = array.array('h', samples)
    if sys.byteorder == 'big':
        out.byteswap()
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as w:
        w.setnchannels(channels)
        w.setsampwidth(width)
        w.setframerate(rate)
        w.writeframes(out.tobytes())
    return buf.getvalue()


def _fade(samples, channels, rate, head):
    n = len(samples) // channels
    span = min(n, max(1, int(round(EDGE_FADE_S * rate))))
    for f in range(span):
        g = (f + 1) / span
        idx = f if head else n - 1 - f
        for c in range(channels):
            k = idx * channels + c
            samples[k] = int(round(samples[k] * g))


def _mono(samples, channels, start, end):
    """Mono floats in [-1, 1] for frames [start, end)."""
    out = []
    for f in range(start, end):
        base = f * channels
        out.append(sum(samples[base:base + channels])
                   / (channels * 32768.0))
    return out


def _clipped(xs):
    return bool(xs) and sum(
        1 for x in xs if abs(x) >= CLIP_LEVEL) >= CLIP_SHARE * len(xs)


def _bad_window(xs):
    if not xs:
        return False
    return abs(sum(xs) / len(xs)) > DC_THRESHOLD or _clipped(xs)


def trailing_burst(params, samples):
    """Frame index where a trailing DC/clipping burst starts,
    or None when the final DC_WINDOW_S is clean."""
    channels, _width, rate = params
    n = len(samples) // channels
    tail0 = max(0, n - int(round(DC_WINDOW_S * rate)))
    tail = _mono(samples, channels, tail0, n)
    if not tail:
        return None
    win = max(1, int(round(DC_SCAN_WINDOW_S * rate)))
    clipped_tail = any(_clipped(tail[i:i + win])
                       for i in range(0, len(tail), win))
    if abs(sum(tail) / len(tail)) <= DC_THRESHOLD and not clipped_tail:
        return None
    floor = max(0, n - int(round(DC_MAX_SCAN_S * rate)))
    cut = None
    clean_run = 0
    end = n
    while end > floor:
        start = max(floor, end - win)
        if _bad_window(_mono(samples, channels, start, end)):
            cut = start
            clean_run = 0
        else:
            clean_run += 1
            if cut is not None and clean_run >= DC_CLEAN_RUN:
                break
        end = start
    return cut


# ---------- words ----------

def load_words(path_or_obj):
    data = path_or_obj
    if isinstance(path_or_obj, (str, Path)):
        data = json.loads(Path(path_or_obj).read_text(encoding='utf-8'))
    if isinstance(data, dict):
        data = data.get('words')
    if not isinstance(data, list) or not data:
        raise HygieneError('words must be a nonempty list')
    prev = 0.0
    for w in data:
        if not isinstance(w, dict) or not isinstance(w.get('word'), str):
            raise HygieneError('each word needs a string "word"')
        a, b = w.get('start'), w.get('end')
        if not all(isinstance(v, (int, float)) and not isinstance(v, bool)
                   for v in (a, b)) or b < a or a < prev - 1e-6:
            raise HygieneError('word timestamps must be ordered numbers')
        prev = a
    return data


def _heard_tokens(words):
    out = []
    for i, w in enumerate(words):
        for tok in spoken.compare_tokens(w['word']):
            out.append((tok[0], i))
    return out


def find_leading_leak(words, script_text, anchor=LEAK_ANCHOR_TOKENS):
    """{'status': CLEAN|LEAK|NO_ANCHOR, ...}: where the locked
    part's opening tokens start in the heard words."""
    script = [t[0] for t in spoken.compare_tokens(script_text)]
    if not script:
        raise HygieneError('the part script has no words')
    want = script[:anchor]
    heard = _heard_tokens(words)
    limit = min(len(heard), LEAK_SEARCH_TOKENS)
    for j in range(0, limit):
        if [t for t, _ in heard[j:j + len(want)]] == want:
            first = heard[j][1]
            # a leaked word whose tail tokens precede the anchor
            # inside the same ASR word is not separable; the
            # anchor must start a heard word
            if j and heard[j - 1][1] == first:
                continue
            if first == 0:
                return {'status': 'CLEAN', 'anchor_word': 0}
            leak = words[:first]
            trim = max(leak[-1]['end'],
                       words[first]['start'] - LEAK_PAD_S)
            return {'status': 'LEAK', 'anchor_word': first,
                    'leak_words': [w['word'] for w in leak],
                    'leak_text': ' '.join(w['word'].strip() for w in leak),
                    'trim_at_s': round(trim, 4)}
    return {'status': 'NO_ANCHOR', 'expected_opening': want}


def clean(raw, words, script_text):
    """(cleaned WAV bytes, shifted words, record) for one part."""
    params, samples = _read(raw)
    channels, _width, rate = params
    n_in = len(samples) // channels
    words = load_words(words)
    leak = find_leading_leak(words, script_text)
    head = 0
    out_words = [dict(w) for w in words]
    if leak['status'] == 'LEAK':
        head = min(n_in - 1, int(round(leak['trim_at_s'] * rate)))
        shift = head / rate
        out_words = [{**w, 'start': round(w['start'] - shift, 4),
                      'end': round(w['end'] - shift, 4)}
                     for w in words[leak['anchor_word']:]]
        samples = samples[head * channels:]
        _fade(samples, channels, rate, head=True)
    burst = trailing_burst(params, samples)
    tail_cut_s = 0.0
    if burst is not None and burst > 0:
        n_now = len(samples) // channels
        tail_cut_s = (n_now - burst) / rate
        samples = samples[:burst * channels]
        _fade(samples, channels, rate, head=False)
        end_s = burst / rate
        out_words = [w for w in out_words if w['start'] < end_s]
        for w in out_words:
            w['end'] = round(min(w['end'], end_s), 4)
    out = _write(params, samples)
    record = {
        'schema': SCHEMA,
        'input_sha256': hashlib.sha256(raw).hexdigest(),
        'output_sha256': hashlib.sha256(out).hexdigest(),
        'input_duration_s': round(n_in / rate, 4),
        'output_duration_s': round(len(samples) / channels / rate, 4),
        'leading_leak': leak,
        'head_trim_s': round(head / rate, 4),
        'trailing_burst': {
            'detected': burst is not None,
            'rule': f'|mean| > {DC_THRESHOLD} or clipped run in the '
                    f'final {DC_WINDOW_S} s',
            'tail_cut_s': round(tail_cut_s, 4)},
        'changed': head > 0 or tail_cut_s > 0}
    return out, out_words, record


# ---------- speaking-rate parity ----------

def speaking_rate(words):
    """Heard tokens per minute over the speech span."""
    words = load_words(words)
    tokens = sum(len(spoken.compare_tokens(w['word'])) for w in words)
    span = words[-1]['end'] - words[0]['start']
    if span <= 0:
        raise HygieneError('speech span is not positive')
    return {'tokens': tokens, 'span_s': round(span, 4),
            'wpm': tokens / (span / 60.0)}


def rate_parity(part1_words, part2_words, tolerance=WPM_TOLERANCE):
    """ADVISORY Part 1 vs Part 2 speaking-rate parity."""
    r1, r2 = speaking_rate(part1_words), speaking_rate(part2_words)
    dev = (r2['wpm'] - r1['wpm']) / r1['wpm']
    ok = abs(dev) <= tolerance
    return {'schema': SCHEMA + '.rate-parity',
            'part1': {**r1, 'wpm': round(r1['wpm'], 2)},
            'part2': {**r2, 'wpm': round(r2['wpm'], 2)},
            'deviation': round(dev, 4),
            'tolerance': tolerance,
            'verdict': 'PASS' if ok else 'ADVISORY_FAIL',
            'blocking': False,
            'rule': '|WPM2 - WPM1| / WPM1 <= tolerance; advisory '
                    '(docs/RULES.md C03), never blocks'}


# ---------- one locked voice session (broadcast standard) ----------

#: The keys that together ARE the voice: a segment whose value for
#: any of them differs from the episode lock is another voice.
VOICE_LOCK_KEYS = ('provider', 'model', 'voice', 'style', 'settings')
#: Journal statuses that describe a synthesized or dispatched
#: segment (a FAIL row is an attempt with no audio).
VOICE_LOCK_STATUSES = ('DISPATCH', 'OK')


def _segment_label(row, i):
    part = row.get('part')
    take = row.get('take')
    bits = ['segment %d' % i]
    if part is not None:
        bits.append('part %s' % part)
    if take is not None:
        bits.append('take %s' % take)
    return ' / '.join(bits)


def voice_config(row):
    """The lock tuple of one journal row or planned part."""
    return {k: row.get(k) for k in VOICE_LOCK_KEYS}


def voice_lock(rows):
    """BLOCKING: every voiceover segment uses the same voice.

    `rows` are TTS journal rows (dicts; rows whose status is not
    DISPATCH/OK are ignored when a status is present) or planned
    parts. The lock is the first segment's configuration; every
    other segment must equal it on VOICE_LOCK_KEYS. A segment with
    no model or no voice id cannot be bound to the lock and fails.
    """
    segs = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        st = row.get('status')
        if st is not None and st not in VOICE_LOCK_STATUSES:
            continue
        if st == 'OK' and not row.get('model') and not row.get('voice'):
            continue  # a bare OK row is described by its DISPATCH row
        segs.append(row)
    problems = []
    if not segs:
        problems.append('no voiceover segment carries a voice '
                        'configuration -- the voice lock cannot be '
                        'established')
        return {'schema': SCHEMA + '.voice-lock', 'verdict': 'FAIL',
                'lock': None, 'segments': 0, 'problems': problems}
    lock = voice_config(segs[0])
    for i, row in enumerate(segs):
        cfg = voice_config(row)
        label = _segment_label(row, i)
        if not cfg.get('voice') or not cfg.get('model'):
            problems.append(label + ' carries no model/voice id')
            continue
        diff = [k for k in VOICE_LOCK_KEYS if cfg.get(k) != lock.get(k)]
        if diff:
            problems.append(label + ' differs from the episode voice '
                            'lock on ' + ', '.join(
                                '%s (%r != %r)' % (k, cfg.get(k),
                                                   lock.get(k))
                                for k in diff))
    return {'schema': SCHEMA + '.voice-lock',
            'verdict': 'FAIL' if problems else 'PASS',
            'lock': lock, 'segments': len(segs),
            'problems': problems,
            'rule': 'one voice id, model, style and settings for '
                    'every segment of the episode voiceover'}


def read_journal(path):
    rows = []
    for ln in Path(path).read_text(encoding='utf-8',
                                   errors='replace').splitlines():
        if ln.strip():
            try:
                rows.append(json.loads(ln))
            except ValueError:
                raise HygieneError('journal line is not JSON: '
                                   + ln[:80])
    return rows


# ---------- one VO chain (broadcast standard) ----------

#: The one EQ chain the whole voiceover passes through: rumble
#: high-pass, gentle low-mid cleanup, presence lift, air roll-off
#: and a light 2:1 leveller.
VO_EQ_FILTER = ('highpass=f=70,lowpass=f=16000,'
                'equalizer=f=220:t=q:w=1.0:g=-1.5,'
                'equalizer=f=3200:t=q:w=1.4:g=1.5,'
                'acompressor=threshold=-20dB:ratio=2:attack=15:'
                'release=200:makeup=1')
#: One continuous room tone under the whole VO (seeded pink noise
#: at about -64 dBFS), so every pause between segments carries the
#: same air instead of digital silence.
VO_ROOM_TONE = 'anoisesrc=color=pink:amplitude=0.0006:seed=7'
#: The channel loudness target for the finished voiceover stem.
VO_LOUDNESS_TARGET_LUFS = -16.0
VO_TRUE_PEAK_DB = -1.5
VO_LRA = 11
VO_SAMPLE_RATE = 48000
VO_CHAIN_FILTER = (VO_EQ_FILTER + ' | room tone ' + VO_ROOM_TONE
                   + ' | loudnorm I=%s TP=%s LRA=%s' % (
                       VO_LOUDNESS_TARGET_LUFS, VO_TRUE_PEAK_DB,
                       VO_LRA))
VO_CHAIN_ID = hashlib.sha256(VO_CHAIN_FILTER.encode('utf-8')) \
    .hexdigest()[:16]


def vo_chain_command(src, dst, duration_s):
    """The single ffmpeg command that finishes the WHOLE assembled
    voiceover: EQ chain, one room tone under its full length, one
    loudness normalisation to the channel target."""
    graph = ('[0:a]aformat=sample_rates=%d:channel_layouts=mono,%s[v];'
             '%s:duration=%.6f:sample_rate=%d[n];'
             '[v][n]amix=inputs=2:normalize=0:duration=first,'
             'loudnorm=I=%s:TP=%s:LRA=%s[out]') % (
                 VO_SAMPLE_RATE, VO_EQ_FILTER, VO_ROOM_TONE,
                 float(duration_s), VO_SAMPLE_RATE,
                 VO_LOUDNESS_TARGET_LUFS, VO_TRUE_PEAK_DB, VO_LRA)
    return ['ffmpeg', '-y', '-v', 'error', '-i', str(src),
            '-filter_complex', graph, '-map', '[out]',
            '-ar', str(VO_SAMPLE_RATE), '-ac', '1',
            '-c:a', 'pcm_s16le', str(dst)]


def _wav_duration(path):
    with wave.open(str(path), 'rb') as w:
        return w.getnframes() / float(w.getframerate())


def apply_vo_chain(src, dst):
    """Run the one VO chain over the whole assembled voiceover and
    return its record (scope whole_vo, chain id, target, hashes)."""
    import subprocess
    src, dst = Path(src), Path(dst)
    if src.resolve() == dst.resolve():
        raise HygieneError('--out must not overwrite --wav')
    dur = _wav_duration(src)
    proc = subprocess.run(vo_chain_command(src, dst, dur),
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise HygieneError('VO chain failed: ' + proc.stderr[-600:])
    return {'schema': SCHEMA + '.vo-chain', 'scope': 'whole_vo',
            'chain_id': VO_CHAIN_ID, 'chain': VO_CHAIN_FILTER,
            'loudness_target_lufs': VO_LOUDNESS_TARGET_LUFS,
            'true_peak_db': VO_TRUE_PEAK_DB,
            'input_sha256': hashlib.sha256(src.read_bytes()).hexdigest(),
            'output_sha256': hashlib.sha256(dst.read_bytes()).hexdigest(),
            'duration_s': round(dur, 3)}


def vo_chain_problems(record):
    """BLOCKING: the voiceover master went through the ONE chain,
    once, over the whole VO, at the channel target."""
    if not isinstance(record, dict):
        return ['no VO chain record -- the voiceover master carries '
                'no proof of the one EQ/room-tone/loudness chain']
    out = []
    if record.get('scope') != 'whole_vo':
        out.append('VO chain scope is %r -- the chain runs once over '
                   'the whole assembled voiceover (scope whole_vo), '
                   'never per segment' % record.get('scope'))
    if record.get('chain_id') != VO_CHAIN_ID:
        out.append('VO chain id %r is not the channel chain %s' % (
            record.get('chain_id'), VO_CHAIN_ID))
    if record.get('loudness_target_lufs') != VO_LOUDNESS_TARGET_LUFS:
        out.append('VO loudness target %r is not the channel target '
                   '%s LUFS' % (record.get('loudness_target_lufs'),
                                VO_LOUDNESS_TARGET_LUFS))
    return out


# ---------- two-part seam continuity (owner 2027-01-01) ----------
#
# ROOT CAUSE this closes (E38 Render #3, audible voice shift at
# 04:59 = 299.30 s, the first word of Part 2 after the 297.88-299.30 s
# seam): the owner-mandated two-part narration (RULES K06) is two
# independent, stateless TTS requests. audioflow/providers.gemini_tts
# sent no decoding seed, so Part 2 re-sampled its whole performance
# (pitch baseline, energy, pace) from scratch; the only joins were
# the one-voice LOCK (config strings: model/voice/style -- E38's
# record even carried provider null, settings null) and a WHOLE-PART
# integrated-LUFS gain in the episode's master builder, neither of
# which measures what the listener hears at the join; rate parity was
# advisory. A cached part from another session (an existing P2.wav
# kept when only P1 was regenerated) could also be joined unseen.
#
# The fix, end to end:
#   * every part is generated with ONE episode decoding seed
#     (voice_dispatch requires spec.seed; providers sends
#     generation_config.seed; the journal records it per row);
#   * `seam_continuity` is BLOCKING: it measures the last SEAM_WINDOW_S
#     of Part 1's speech against the first SEAM_WINDOW_S of Part 2's
#     -- loudness, median pitch, spectral centroid and speaking rate
#     -- and binds both part hashes; a shift over the tolerances
#     fails, so the fix for a shifted seam is a part regeneration
#     (K06 attempts), never a cover-up in the mix;
#   * `seam_gain_db` is the Part 2 gain that matches the two seam
#     windows' loudness (replacing a whole-part integrated-LUFS match,
#     which lets the join itself jump);
#   * the validator (from Episode 38) requires the PASS record and
#     that both parts' journal rows carry the same seed.
SEAM_WINDOW_S = 15.0
SEAM_FRAME_S = 0.040
SEAM_MAX_LOUDNESS_DB = 1.5
SEAM_MAX_PITCH_PCT = 6.0       # about one semitone
SEAM_MAX_CENTROID_PCT = 10.0
SEAM_MAX_RATE_PCT = 10.0
SEAM_PITCH_HZ = (60.0, 320.0)
SEAM_VOICED_CORR = 0.45
SEAM_SILENCE_DB = 30.0         # frames this far under the window peak are pauses


def _np():
    try:
        import numpy
    except ImportError:  # pragma: no cover - CI installs numpy
        raise HygieneError('seam continuity needs numpy (pip install '
                           'numpy); an unmeasured seam is not a pass')
    return numpy


def _mono_array(raw):
    np = _np()
    params, samples = _read(raw)
    channels, _width, rate = params
    x = np.frombuffer(samples.tobytes(), dtype='<i2').astype(np.float64)
    if channels > 1:
        x = x.reshape(-1, channels).mean(axis=1)
    return x / 32768.0, rate


def _window_features(x, rate, t0, t1):
    """Loudness (dBFS, energy mean of the non-pause frames), median F0
    (Hz), median spectral centroid (Hz) over [t0, t1) seconds."""
    np = _np()
    a = max(0, int(round(t0 * rate)))
    b = min(len(x), int(round(t1 * rate)))
    seg = x[a:b]
    n = int(round(SEAM_FRAME_S * rate))
    if n < 64 or len(seg) < 4 * n:
        raise HygieneError('seam window holds too little audio to measure')
    frames = seg[:len(seg) // n * n].reshape(-1, n)
    rms = np.sqrt((frames ** 2).mean(axis=1)) + 1e-12
    db = 20 * np.log10(rms)
    speech = db > db.max() - SEAM_SILENCE_DB
    if speech.sum() < 4:
        raise HygieneError('seam window holds no speech to measure')
    loud = 10 * np.log10((rms[speech] ** 2).mean())
    win = np.hanning(n)
    lo = int(rate / SEAM_PITCH_HZ[1])
    hi = min(n - 1, int(rate / SEAM_PITCH_HZ[0]))
    f0s, cents = [], []
    freqs = np.fft.rfftfreq(2 * n, 1.0 / rate)
    for fr in frames[speech]:
        fr = fr - fr.mean()
        spec = np.fft.rfft(fr * win, 2 * n)
        mag = np.abs(spec)
        if mag.sum() > 0:
            cents.append(float((freqs * mag).sum() / mag.sum()))
        ac = np.fft.irfft(np.abs(np.fft.rfft(fr, 2 * n)) ** 2)[:n]
        if ac[0] <= 0 or hi <= lo:
            continue
        ac = ac / ac[0]
        k = lo + int(np.argmax(ac[lo:hi]))
        if ac[k] >= SEAM_VOICED_CORR:
            # parabolic refinement of the lag
            if 0 < k < n - 1:
                y0, y1, y2 = ac[k - 1], ac[k], ac[k + 1]
                den = y0 - 2 * y1 + y2
                k = k + (0.5 * (y0 - y2) / den if den else 0.0)
            f0s.append(rate / k)
    if len(f0s) < 4:
        raise HygieneError('seam window holds too few voiced frames to '
                           'measure pitch')
    return {'loudness_dbfs': round(float(loud), 3),
            'pitch_hz': round(float(np.median(f0s)), 3),
            'centroid_hz': round(float(np.median(cents)), 3),
            'voiced_frames': len(f0s)}


def _window_rate(words, t0, t1):
    ws = [w for w in words if w['start'] >= t0 - 1e-6 and w['end'] <= t1 + 1e-6]
    if len(ws) < 3:
        raise HygieneError('seam window holds fewer than 3 heard words')
    tokens = sum(len(spoken.compare_tokens(w['word'])) for w in ws)
    span = ws[-1]['end'] - ws[0]['start']
    if span <= 0:
        raise HygieneError('seam window speech span is not positive')
    return round(tokens / (span / 60.0), 3)


def _pct(a, b):
    return abs(b - a) / abs(a) * 100.0 if a else float('inf')


def seam_continuity(p1_raw, p2_raw, p1_words, p2_words,
                    window_s=SEAM_WINDOW_S):
    """BLOCKING: Part 2 sounds like the same read as Part 1 across the
    seam. Measures the last `window_s` of Part 1's speech (from its
    heard words) against the first `window_s` of Part 2's and returns
    a record binding both part hashes, every measurement, the
    tolerances, the Part 2 gain that matches the seam loudness, and
    verdict PASS/FAIL with the problems named."""
    w1, w2 = load_words(p1_words), load_words(p2_words)
    x1, r1 = _mono_array(p1_raw)
    x2, r2 = _mono_array(p2_raw)
    e1 = w1[-1]['end']
    a1 = max(w1[0]['start'], e1 - window_s)
    s2 = w2[0]['start']
    b2 = min(w2[-1]['end'], s2 + window_s)
    f1 = _window_features(x1, r1, a1, e1)
    f2 = _window_features(x2, r2, s2, b2)
    f1['wpm'] = _window_rate(w1, a1, e1)
    f2['wpm'] = _window_rate(w2, s2, b2)
    gain = round(f1['loudness_dbfs'] - f2['loudness_dbfs'], 3)
    checks = {
        'loudness_db': (abs(gain), SEAM_MAX_LOUDNESS_DB),
        'pitch_pct': (_pct(f1['pitch_hz'], f2['pitch_hz']), SEAM_MAX_PITCH_PCT),
        'centroid_pct': (_pct(f1['centroid_hz'], f2['centroid_hz']),
                         SEAM_MAX_CENTROID_PCT),
        'rate_pct': (_pct(f1['wpm'], f2['wpm']), SEAM_MAX_RATE_PCT),
    }
    problems = []
    names = {'loudness_db': 'loudness', 'pitch_pct': 'median pitch',
             'centroid_pct': 'spectral centroid (timbre)',
             'rate_pct': 'speaking rate'}
    for k, (got, tol) in checks.items():
        if got > tol + 1e-9:
            unit = 'dB' if k == 'loudness_db' else '%'
            problems.append('%s shifts %.2f %s across the seam (limit '
                            '%.2f %s) -- regenerate the part with the '
                            'episode seed; never patch the join in the mix'
                            % (names[k], got, unit, tol, unit))
    return {'schema': SCHEMA + '.vo-seam',
            'verdict': 'FAIL' if problems else 'PASS',
            'blocking': True,
            'parts': [{'part': 1, 'sha256': hashlib.sha256(p1_raw).hexdigest(),
                       'window_s': [round(a1, 3), round(e1, 3)], **f1},
                      {'part': 2, 'sha256': hashlib.sha256(p2_raw).hexdigest(),
                       'window_s': [round(s2, 3), round(b2, 3)], **f2}],
            'deltas': {k: round(v[0], 3) for k, v in checks.items()},
            'tolerances': {k: v[1] for k, v in checks.items()},
            'part2_gain_db': gain,
            'problems': problems,
            'rule': 'the last %.0f s of Part 1 and the first %.0f s of '
                    'Part 2 match in loudness, pitch, timbre and rate'
                    % (window_s, window_s)}


def seam_gain_db(p1_raw, p2_raw, p1_words, p2_words,
                 window_s=SEAM_WINDOW_S):
    """The gain (dB) to apply to Part 2 so its opening speech matches
    the loudness of Part 1's closing speech -- the seam windows, not
    whole-part integrated loudness."""
    return seam_continuity(p1_raw, p2_raw, p1_words, p2_words,
                           window_s)['part2_gain_db']


def _seam_session_rows(journal_rows):
    """sha256 -> the sampling session (seed, temperature) of each OK
    journal row. An OK row that does not carry the session itself
    inherits it from the latest DISPATCH row of the same part and
    take before it (older journals log the session on DISPATCH)."""
    last, out = {}, {}
    for r in journal_rows or []:
        if not isinstance(r, dict):
            continue
        key = (r.get('part'), r.get('take'))
        if r.get('status') == 'DISPATCH':
            last[key] = r
        elif r.get('status') == 'OK' and r.get('sha256'):
            d = last.get(key) or {}
            out[r['sha256']] = {
                'part': r.get('part'),
                'seed': r['seed'] if 'seed' in r else d.get('seed'),
                'temperature': (r['temperature'] if 'temperature' in r
                                else d.get('temperature'))}
    return out


def seam_record_problems(record, journal_rows):
    """BLOCKING: the packet's vo-seam.json is a PASS seam record, and
    both part hashes it binds are journal OK rows generated in one
    sampling session: the same episode decoding seed and, when either
    part carries one, the same temperature."""
    if not isinstance(record, dict):
        return ['no seam record (build/vo-seam.json) -- the two-part '
                'join carries no measured continuity (voice_hygiene.py '
                'seam)']
    out = []
    if record.get('schema') != SCHEMA + '.vo-seam':
        out.append('seam record schema is %r' % record.get('schema'))
    if record.get('verdict') != 'PASS':
        out.append('seam record verdict is %r: %s' % (
            record.get('verdict'), '; '.join(record.get('problems') or [])))
    parts = record.get('parts') if isinstance(record.get('parts'), list) else []
    if len(parts) != 2:
        out.append('seam record binds %d parts, not 2' % len(parts))
        return out
    rows = _seam_session_rows(journal_rows)
    seeds, temps = [], []
    for p in parts:
        row = rows.get(p.get('sha256'))
        if row is None:
            out.append('seam part %s (sha256 %s) is no OK row of the TTS '
                       'journal -- a part from another session or cache '
                       'cannot be joined' % (p.get('part'),
                                             str(p.get('sha256'))[:12]))
            continue
        sd = row.get('seed')
        if not isinstance(sd, int) or isinstance(sd, bool):
            out.append('seam part %s was generated with no decoding seed '
                       '-- every part carries the one episode seed '
                       '(voice_dispatch spec.seed)' % p.get('part'))
        seeds.append(sd)
        temps.append(row.get('temperature'))
    if len(seeds) == 2 and seeds[0] != seeds[1]:
        out.append('seam parts were generated with different seeds '
                   '(%r != %r) -- one seed per episode' % tuple(seeds))
    if len(temps) == 2 and temps[0] != temps[1]:
        out.append('seam parts were generated with different temperatures '
                   '(%r != %r) -- one sampling session per episode'
                   % tuple(temps))
    return out


# ---------- CLI ----------

def main(argv=None):
    ap = argparse.ArgumentParser(prog='voice_hygiene',
                                 description='Post-TTS hygiene for '
                                 'a narration part (Phase 2 section 5).')
    sub = ap.add_subparsers(dest='cmd', required=True)
    c = sub.add_parser('clean', help='trim a leading prompt leak and '
                       'strip a trailing DC/clipping burst')
    c.add_argument('--wav', required=True)
    c.add_argument('--words', required=True)
    c.add_argument('--script', required=True,
                   help='the locked text of this part')
    c.add_argument('--out', required=True)
    c.add_argument('--record')
    c.add_argument('--words-out')
    r = sub.add_parser('parity', help='advisory Part 1 vs Part 2 '
                       'speaking-rate parity')
    r.add_argument('--part1-words', required=True)
    r.add_argument('--part2-words', required=True)
    r.add_argument('--tolerance', type=float, default=WPM_TOLERANCE)
    r.add_argument('--record')
    lk = sub.add_parser('lock', help='BLOCKING one-voice-session '
                        'check over the TTS journal')
    lk.add_argument('--journal', required=True)
    lk.add_argument('--record')
    sm = sub.add_parser('seam', help='BLOCKING two-part seam '
                        'continuity (loudness, pitch, timbre, rate)')
    sm.add_argument('--part1-wav', required=True)
    sm.add_argument('--part2-wav', required=True)
    sm.add_argument('--part1-words', required=True)
    sm.add_argument('--part2-words', required=True)
    sm.add_argument('--record')
    vc = sub.add_parser('vo-chain', help='finish the whole assembled '
                        'VO through the one EQ/room-tone/loudness chain')
    vc.add_argument('--wav', required=True)
    vc.add_argument('--out', required=True)
    vc.add_argument('--record')
    a = ap.parse_args(argv)
    try:
        if a.cmd == 'clean':
            raw = Path(a.wav).read_bytes()
            script = Path(a.script).read_text(encoding='utf-8')
            out, words, record = clean(raw, a.words, script)
            if Path(a.out).resolve() == Path(a.wav).resolve():
                raise HygieneError('--out must not overwrite --wav')
            Path(a.out).write_bytes(out)
            if a.words_out:
                Path(a.words_out).write_text(
                    json.dumps(words, indent=1) + '\n', encoding='utf-8')
        elif a.cmd == 'lock':
            record = voice_lock(read_journal(a.journal))
        elif a.cmd == 'vo-chain':
            record = apply_vo_chain(a.wav, a.out)
        elif a.cmd == 'seam':
            record = seam_continuity(
                Path(a.part1_wav).read_bytes(),
                Path(a.part2_wav).read_bytes(),
                a.part1_words, a.part2_words)
        else:
            record = rate_parity(a.part1_words, a.part2_words, a.tolerance)
    except (OSError, HygieneError, wave.Error) as exc:
        print('VOICE HYGIENE COULD NOT RUN: ' + str(exc))
        return 2
    text = json.dumps(record, indent=1, ensure_ascii=False) + '\n'
    if a.record:
        Path(a.record).write_text(text, encoding='utf-8')
    print(text, end='')
    if a.cmd == 'parity':
        print('rate parity: ' + record['verdict'] + ' (advisory)')
    if a.cmd == 'lock':
        print('voice lock: ' + record['verdict'])
        return 0 if record['verdict'] == 'PASS' else 1
    if a.cmd == 'seam':
        print('seam continuity: ' + record['verdict'])
        return 0 if record['verdict'] == 'PASS' else 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
