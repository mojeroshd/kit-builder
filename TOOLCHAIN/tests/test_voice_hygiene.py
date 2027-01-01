"""Phase 2 section 5, item 3: post-TTS hygiene — leading
prompt-leak auto-trim from ASR words, trailing DC/clipping
burst strip, and the advisory Part 1 vs Part 2 speaking-rate
parity check. Synthetic PCM only; no provider is called."""
import array, io, json, math, sys, tempfile, unittest, wave
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'tests'),
                str(ROOT / 'SYSTEM/scripts/python')]
import voice_hygiene as H

RATE = 24000


def tone(seconds, freq=220.0, amp=0.3, dc=0.0):
    n = int(seconds * RATE)
    return [amp * math.sin(2 * math.pi * freq * i / RATE) + dc
            for i in range(n)]


def to_wav(xs):
    a = array.array('h', (max(-32768, min(32767, int(round(x * 32767))))
                          for x in xs))
    b = io.BytesIO()
    with wave.open(b, 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
        w.writeframes(a.tobytes())
    return b.getvalue()


def frames(raw):
    with wave.open(io.BytesIO(raw), 'rb') as w:
        a = array.array('h'); a.frombytes(w.readframes(w.getnframes()))
    return [x / 32768.0 for x in a]


SCRIPT = 'In the spring of 1893, the reserve fell below its floor.'
CLEAN_WORDS = [
    {'word': 'In', 'start': 0.20, 'end': 0.30},
    {'word': 'the', 'start': 0.30, 'end': 0.40},
    {'word': 'spring', 'start': 0.40, 'end': 0.80},
    {'word': 'of', 'start': 0.80, 'end': 0.90},
    {'word': '1893,', 'start': 0.90, 'end': 1.70},
    {'word': 'the', 'start': 1.70, 'end': 1.80},
    {'word': 'reserve', 'start': 1.80, 'end': 2.20},
    {'word': 'fell', 'start': 2.20, 'end': 2.50},
]
LEAK = [{'word': 'Investigative,', 'start': 0.10, 'end': 0.70},
        {'word': 'conversational.', 'start': 0.75, 'end': 1.40}]


def shifted(words, by):
    return [{**w, 'start': w['start'] + by, 'end': w['end'] + by}
            for w in words]


class LeadingLeak(unittest.TestCase):
    def test_clean_take_is_untouched(self):
        raw = to_wav(tone(3.0))
        out, words, rec = H.clean(raw, CLEAN_WORDS, SCRIPT)
        self.assertEqual(rec['leading_leak']['status'], 'CLEAN')
        self.assertEqual(rec['head_trim_s'], 0.0)
        self.assertFalse(rec['changed'])
        self.assertEqual(out, raw)

    def test_leaked_style_line_is_trimmed_before_first_word(self):
        words = LEAK + shifted(CLEAN_WORDS, 1.5)
        raw = to_wav(tone(4.5))
        out, out_words, rec = H.clean(raw, words, SCRIPT)
        leak = rec['leading_leak']
        self.assertEqual(leak['status'], 'LEAK')
        self.assertEqual(leak['leak_words'],
                         ['Investigative,', 'conversational.'])
        # trimmed to just before 'In' (1.70 s) minus the pad,
        # never earlier than the end of the leaked words
        self.assertAlmostEqual(rec['head_trim_s'], 1.70 - H.LEAK_PAD_S,
                               places=3)
        self.assertGreaterEqual(rec['head_trim_s'], 1.40)
        self.assertAlmostEqual(rec['output_duration_s'],
                               4.5 - rec['head_trim_s'], places=3)
        self.assertEqual(out_words[0]['word'], 'In')
        self.assertAlmostEqual(out_words[0]['start'], H.LEAK_PAD_S,
                               places=3)
        # a short fade-in, no click at the new head
        self.assertLess(abs(frames(out)[0]), 0.01)
        self.assertTrue(rec['changed'])
        self.assertNotEqual(rec['input_sha256'], rec['output_sha256'])

    def test_trim_never_cuts_into_the_leak_tail(self):
        leak = [{'word': 'Read', 'start': 0.0, 'end': 0.3},
                {'word': 'this.', 'start': 0.3, 'end': 1.66}]
        words = leak + shifted(CLEAN_WORDS, 1.5)
        _out, _w, rec = H.clean(to_wav(tone(4.5)), words, SCRIPT)
        self.assertAlmostEqual(rec['head_trim_s'], 1.66, places=3)

    def test_digit_and_word_forms_anchor_alike(self):
        script = '1893 began quietly enough.'
        words = LEAK + [{'word': 'Eighteen', 'start': 1.6, 'end': 1.9},
                        {'word': 'ninety-three', 'start': 1.9, 'end': 2.4},
                        {'word': 'began', 'start': 2.4, 'end': 2.7}]
        leak = H.find_leading_leak(words, script)
        self.assertEqual(leak['status'], 'LEAK')
        self.assertEqual(leak['anchor_word'], 2)

    def test_no_anchor_trims_nothing(self):
        words = [{'word': 'Completely', 'start': 0.1, 'end': 0.5},
                 {'word': 'different', 'start': 0.5, 'end': 0.9},
                 {'word': 'speech.', 'start': 0.9, 'end': 1.3}]
        raw = to_wav(tone(2.0))
        out, _w, rec = H.clean(raw, words, SCRIPT)
        self.assertEqual(rec['leading_leak']['status'], 'NO_ANCHOR')
        self.assertEqual(rec['head_trim_s'], 0.0)
        self.assertEqual(out, raw)


class TrailingBurst(unittest.TestCase):
    def test_dc_burst_in_final_half_second_is_stripped(self):
        speech = tone(2.0)
        burst = [0.4] * int(0.3 * RATE)          # |mean| 0.4 > 0.05
        out, _w, rec = H.clean(to_wav(speech + burst), CLEAN_WORDS,
                               SCRIPT)
        self.assertTrue(rec['trailing_burst']['detected'])
        self.assertAlmostEqual(rec['trailing_burst']['tail_cut_s'], 0.3,
                               delta=0.011)
        tail = frames(out)[-int(0.5 * RATE):]
        self.assertLessEqual(abs(sum(tail) / len(tail)), H.DC_THRESHOLD)
        self.assertLess(abs(frames(out)[-1]), 0.01)  # faded edge

    def test_clipping_burst_is_stripped(self):
        speech = tone(2.0)
        clip = [1.0 if i % 2 else -1.0 for i in range(int(0.2 * RATE))]
        out, _w, rec = H.clean(to_wav(speech + clip), CLEAN_WORDS,
                               SCRIPT)
        self.assertTrue(rec['trailing_burst']['detected'])
        self.assertAlmostEqual(rec['output_duration_s'], 2.0, delta=0.011)
        self.assertFalse(any(abs(x) >= H.CLIP_LEVEL
                             for x in frames(out)[-int(0.5 * RATE):]))

    def test_small_offset_under_threshold_is_kept(self):
        raw = to_wav(tone(2.5, dc=0.03))
        out, _w, rec = H.clean(raw, CLEAN_WORDS, SCRIPT)
        self.assertFalse(rec['trailing_burst']['detected'])
        self.assertEqual(out, raw)


class RateParity(unittest.TestCase):
    @staticmethod
    def words(n, wpm, start=0.5):
        step = 60.0 / wpm
        return [{'word': 'word', 'start': start + i * step,
                 'end': start + i * step + step * 0.8}
                for i in range(n)]

    def test_matching_rates_pass(self):
        r = H.rate_parity(self.words(300, 150), self.words(310, 155))
        self.assertEqual(r['verdict'], 'PASS')
        self.assertFalse(r['blocking'])
        self.assertEqual(r['tolerance'], 0.10)

    def test_ten_percent_drift_is_advisory_fail_never_blocking(self):
        r = H.rate_parity(self.words(300, 150), self.words(300, 170))
        self.assertEqual(r['verdict'], 'ADVISORY_FAIL')
        self.assertFalse(r['blocking'])
        self.assertGreater(abs(r['deviation']), 0.10)

    def test_digit_forms_count_as_spoken_tokens(self):
        w = [{'word': '1893', 'start': 0.0, 'end': 0.5},
             {'word': 'ended.', 'start': 0.5, 'end': 1.0}]
        self.assertEqual(H.speaking_rate(w)['tokens'], 4)

    def test_cli_parity_exits_zero_on_advisory_fail(self):
        with tempfile.TemporaryDirectory() as td:
            a, b = Path(td) / 'a.json', Path(td) / 'b.json'
            a.write_text(json.dumps(self.words(200, 150)))
            b.write_text(json.dumps({'words': self.words(200, 190)}))
            rec = Path(td) / 'r.json'
            self.assertEqual(H.main(['parity', '--part1-words', str(a),
                                     '--part2-words', str(b),
                                     '--record', str(rec)]), 0)
            self.assertEqual(json.loads(rec.read_text())['verdict'],
                             'ADVISORY_FAIL')
            self.assertEqual(H.main(['parity', '--part1-words',
                                     str(Path(td) / 'missing.json'),
                                     '--part2-words', str(b)]), 2)

    def test_cli_clean_writes_new_file_and_record(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            (td / 'in.wav').write_bytes(to_wav(tone(4.5)))
            (td / 'w.json').write_text(json.dumps(
                LEAK + shifted(CLEAN_WORDS, 1.5)))
            (td / 's.txt').write_text(SCRIPT)
            rc = H.main(['clean', '--wav', str(td / 'in.wav'),
                         '--words', str(td / 'w.json'),
                         '--script', str(td / 's.txt'),
                         '--out', str(td / 'out.wav'),
                         '--record', str(td / 'r.json'),
                         '--words-out', str(td / 'wo.json')])
            self.assertEqual(rc, 0)
            rec = json.loads((td / 'r.json').read_text())
            self.assertEqual(rec['leading_leak']['status'], 'LEAK')
            self.assertEqual(json.loads((td / 'wo.json').read_text())[0]
                             ['word'], 'In')
            self.assertEqual(H.main(['clean', '--wav', str(td / 'in.wav'),
                                     '--words', str(td / 'w.json'),
                                     '--script', str(td / 's.txt'),
                                     '--out', str(td / 'in.wav')]), 2)


class VoiceLockAndChain(unittest.TestCase):
    """Broadcast standard (owner 2026-12-31): one locked voice
    session, one VO chain over the whole voiceover."""
    SEG = {'status': 'DISPATCH', 'model': 'm', 'voice': 'Charon',
           'style': 'Investigative, conversational'}

    def test_same_voice_passes(self):
        r = H.voice_lock([dict(self.SEG, part=1), dict(self.SEG, part=2)])
        self.assertEqual(r['verdict'], 'PASS')

    def test_other_voice_or_model_fails(self):
        for k, v in (('voice', 'Puck'), ('model', 'other'),
                     ('style', 'Urgent'), ('settings', {'speed': 1.1})):
            r = H.voice_lock([dict(self.SEG, part=1),
                              dict(self.SEG, part=2, **{k: v})])
            self.assertEqual(r['verdict'], 'FAIL', k)

    def test_lock_cli_exit_code(self):
        with tempfile.TemporaryDirectory() as td:
            j = Path(td) / 'j.jsonl'
            j.write_text(json.dumps(dict(self.SEG, part=1)) + '\n'
                         + json.dumps(dict(self.SEG, part=2, voice='Kore'))
                         + '\n')
            self.assertEqual(H.main(['lock', '--journal', str(j)]), 1)

    def test_vo_chain_record_rules(self):
        good = {'scope': 'whole_vo', 'chain_id': H.VO_CHAIN_ID,
                'loudness_target_lufs': H.VO_LOUDNESS_TARGET_LUFS}
        self.assertEqual(H.vo_chain_problems(good), [])
        self.assertTrue(H.vo_chain_problems(dict(good, scope='segment')))
        self.assertTrue(H.vo_chain_problems(dict(good, chain_id='x')))
        self.assertTrue(H.vo_chain_problems(None))


if __name__ == '__main__':
    unittest.main()
