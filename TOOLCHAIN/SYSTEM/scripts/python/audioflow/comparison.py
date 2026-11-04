"""Opt-in numeric comparison. No acoustic inference, source rewriting or time repair."""
from __future__ import annotations
import re
import unicodedata
from .core import Blocked, norm

MODE = 'token_decimal_v1'
# Formatting is deliberately not converted to numeric values: locale, currency,
# ratio, precision and range differences cannot disappear via float parsing.
# One optional sign, before OR after one currency symbol. Keep its spelling and
# position; no implicit equivalence of ASCII/Unicode or prefix/suffix forms.
CURRENCY_PREFIX = re.compile(r'(?:[+\-−]?[$€£¥]|[$€£¥][+\-−]?)')
FINANCIAL_PREFIX = re.compile(r'[+\-−$€£¥][+\-−$€£¥\s]*(?=(?:\d|[.,]\d))')
NUMBER = re.compile(r'(?:[+\-−][$€£¥]?|[$€£¥][+\-−]?|)(?:\d+(?:[.,]\d+)*|[.,]\d+)(?:[/–\-:]\d+(?:[.,]\d+)*)?[%¢]?')


def _normalized(raw, origins):
    chars, owners = [], []
    for char, owner in zip(raw, origins):
        out = unicodedata.normalize('NFKC', char).casefold()
        chars.extend(out); owners.extend([owner] * len(out))
    return ''.join(chars), owners


def _stream(raw, origins):
    text, owners = _normalized(raw, origins)
    # Fail closed for ambiguous currency prefixes. In particular, do not let
    # ordinary punctuation normalization erase a sign in - $1, -$ 1, --$1 or
    # $-+1. Token fragments are joined explicitly below before reaching here.
    for prefix in FINANCIAL_PREFIX.finditer(text):
        if any(symbol in prefix.group() for symbol in '$€£¥') and not CURRENCY_PREFIX.fullmatch(prefix.group()):
            raise Blocked('Unsupported or ambiguous currency sign prefix; signs cannot be erased')
    result, mapped = [], []
    i = 0
    while i < len(text):
        match = NUMBER.match(text, i)
        if match:
            # Typed numeric atom delimiters prevent 1 + 4 becoming 14. They are
            # comparison-only, never tokens, times or additions to the narration.
            atom = match.group()
            result.extend('\x1e' + atom + '\x1f')
            mapped.extend([owners[i], *owners[i:match.end()], owners[match.end()-1]])
            i = match.end()
        else:
            char = norm(text[i])
            result.extend(char); mapped.extend([owners[i]] * len(char)); i += 1
    return ''.join(result), mapped


def source_numeric_stream(rows, aliases):
    raw, origins = [], []
    for si, row in enumerate(rows):
        text = row['narration']; matches = []
        for key, value in aliases.items():
            for m in re.finditer(r'(?<!\w)' + re.escape(key) + r'(?!\w)', text, flags=re.I):
                matches.append((m.start(), m.end(), value))
        matches.sort(); last = 0
        for start, end, value in matches:
            if start < last: raise Blocked('Overlapping comparison aliases need explicit disambiguation')
            if not norm(value): raise Blocked('Comparison alias cannot erase source content')
            raw.extend(text[last:start]); origins.extend((si,p,p+1) for p in range(last,start))
            raw.extend(value); origins.extend([(si,start,end)] * len(value)); last=end
        raw.extend(text[last:]); origins.extend((si,p,p+1) for p in range(last,len(text)))
        raw.append(' '); origins.append((si,len(text),len(text)))
    return _stream(''.join(raw), origins)


def heard_numeric_stream(words):
    raw, owners, joins = [], [], []
    previous = ''
    for wi, word in enumerate(words):
        text = word['word'].strip()
        left = unicodedata.normalize('NFKC', previous).casefold()
        right = unicodedata.normalize('NFKC', text).casefold()
        # A right-leading separator carries actual observed punctuation. Never
        # infer a decimal point between two bare digit tokens.
        join = bool(left and left[-1].isdigit() and re.match(r'^[.,]\d', right))
        if CURRENCY_PREFIX.fullmatch(left) and re.match(r'^[+\-−]?(?:\d|[.,]\d)', right):
            join = True
        if left and re.search(r'\d[.,]$',left) and re.match(r'^\d',right):
            raise Blocked('Ambiguous trailing numeric punctuation across tokens; no decimal guess')
        if raw and not join:
            raw.append(' '); owners.append(wi)
        if join: joins.append({'left_token':wi-1,'right_token':wi,'basis':'explicit leading numeric punctuation or currency fragment'})
        raw.extend(text); owners.extend([wi]*len(text)); previous=text
    stream, which = _stream(''.join(raw), owners)
    missing = sorted(set(range(len(words))) - set(which))
    if missing: raise Blocked('Unmapped punctuation-only acoustic token; no silent token omission')
    return stream, which, joins


def comparison_record(rows, words, aliases):
    script, origins = source_numeric_stream(rows, aliases)
    heard, which, joins = heard_numeric_stream(words)
    return {'schema_version':'audioflow.comparison.token-decimal.v1','mode':MODE,
            'source_stream':script,'source_origins':origins,
            'heard_stream':heard,'heard_token_indices':which,'boundary_joins':joins,
            'exact_equal':bool(script) and script==heard,
            'original_observations':words,'comparison_aliases':aliases,
            'numeric_policy':'No float/locale/value conversion; typed atoms preserve money, ratios, ranges, percent and separate numbers.',
            'alignment_status':'UNVERIFIED','production_ready':False,'publish_ready':False}
