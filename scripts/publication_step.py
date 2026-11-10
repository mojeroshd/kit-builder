#!/usr/bin/env python3
"""Offline helpers for private publication drafts; never generates subtitle timing."""
import re

_TIMESTAMP = re.compile(r'^(\d{2}):(\d{2}):(\d{2}),(\d{3})$')

def _timestamp(value):
    match = _TIMESTAMP.fullmatch(value)
    if not match:
        raise ValueError('bad timestamp: ' + value)
    hours, minutes, seconds, millis = map(int, match.groups())
    if minutes > 59 or seconds > 59:
        raise ValueError('bad timestamp: ' + value)
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis

def validate_srt(data, narration):
    try:
        text = data.decode('utf-8')
    except UnicodeDecodeError as exc:
        raise ValueError('SRT must be UTF-8') from exc
    text = text.replace('\r\n', '\n')
    if '\r' in text or not text.strip():
        raise ValueError('invalid SRT structure')
    blocks = re.split(r'\n\s*\n', text.strip())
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
            raise ValueError('SRT cue overlap or nonmonotonic time')
        if end <= start:
            raise ValueError('SRT cue end must follow start')
        previous_end = end
        words.extend(' '.join(lines[2:]).split())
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
