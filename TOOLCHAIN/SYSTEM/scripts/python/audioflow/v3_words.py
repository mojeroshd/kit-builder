"""V3 alignment word authority; provider bytes remain acquisition evidence."""
from . import tolerant_v3 as tolerant


def exclude_after_end(words, duration, offset=0):
    """K26 only: exclude well-formed words strictly after the master end."""
    if not isinstance(words, list):
        return words, []
    kept, excluded = [], []
    for i, word in enumerate(words):
        if (isinstance(word, dict) and isinstance(word.get('word'), str)
                and tolerant.finite(word.get('start')) and tolerant.finite(word.get('end'))
                and word['end'] >= word['start'] and word['start'] + offset > duration):
            excluded.append({'index': i, 'word': word['word'], 'start': word['start'] + offset,
                             'end': word['end'] + offset, 'audio_duration_seconds': duration})
        else:
            kept.append(word)
    return kept, excluded


def exclude_impossible(words, duration, fps, frame_tolerance, offset=0, local_duration=None):
    """K26: preserve malformed/otherwise invalid words for the existing validator."""
    if not isinstance(words, list):
        return words, [], []
    kept, excluded, after_audio = [], [], []
    previous = None
    tol = frame_tolerance / fps
    local_duration = duration - offset if local_duration is None else local_duration
    for i, word in enumerate(words):
        if not (isinstance(word, dict) and isinstance(word.get('word'), str)
                and tolerant.finite(word.get('start')) and tolerant.finite(word.get('end'))):
            kept.append(word)
            continue
        a, b = float(word['start']), float(word['end'])
        absolute_a, absolute_b = a + offset, b + offset
        reason = None
        if absolute_a > duration and b >= a:
            reason = 'start_after_audio_end'
        elif (a >= -tol and a < local_duration and absolute_a < duration and b > 0
              and b <= local_duration + tol and absolute_b <= duration + tol and b >= a - tol
              and previous is not None and a < previous - tolerant.MAX_BACKWARD_START_SECONDS):
            reason = 'start_before_preceding_kept_over_one_third_second'
        if reason:
            base = {'index': i, 'word': word['word'], 'start': absolute_a, 'end': absolute_b,
                    'audio_duration_seconds': duration}
            excluded.append({**base, 'reason': reason})
            if reason == 'start_after_audio_end':
                after_audio.append(base)
        else:
            kept.append(word)
            # Mirror the existing validator's previous kept, valid start.
            if a >= -tol and a < local_duration and absolute_a < duration and b > 0 and b <= local_duration + tol and absolute_b <= duration + tol and b >= a - tol:
                previous = max(0.0, a)
    return kept, excluded, after_audio

def align(shots, words, duration, fps, aliases=None, policy=None, cues=None, owner_shots=None):
    policy_values = {**tolerant.DEFAULTS, **(policy or {})}
    eligible, impossible, excluded = exclude_impossible(words, duration, fps, policy_values['frame_tolerance'])
    result = tolerant.align(shots, eligible, duration, fps, aliases, policy, cues, owner_shots)
    result['in_audio_words'] = eligible
    result['excluded_after_audio'] = excluded
    result['excluded_impossible'] = impossible
    result['audio_duration_seconds'] = duration
    return result
