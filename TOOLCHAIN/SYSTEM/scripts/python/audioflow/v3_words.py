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


def align(shots, words, duration, fps, aliases=None, policy=None, cues=None, owner_shots=None):
    eligible, excluded = exclude_after_end(words, duration)
    result = tolerant.align(shots, eligible, duration, fps, aliases, policy, cues, owner_shots)
    result['in_audio_words'] = eligible
    result['excluded_after_audio'] = excluded
    result['audio_duration_seconds'] = duration
    return result
