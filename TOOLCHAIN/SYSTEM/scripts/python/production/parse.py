#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""parse.py - the ONE parser and the ONE word counter of Pipeline v4.2.

check.py and tts.py both import this file. If this file says a chunk is 47 words, the whole
pipeline says 47.

Script shape it understands:

    # 01_SCRIPT
    Pipeline Version: Pipeline v4.2
    Run Key: RUN-20260918-example
    Revision: 1
    Spoken SHA-256: <64 hex>
    Status: DRAFT

    ## BEAT 1 - Hook
    ### CHUNK 1
    #### TRANSCRIPT
    spoken words ... <short pause>

    ## AUDIT APPENDIX
    (free text, code fences allowed here and only here)

Rules this file owns:
- The beat header accepts an em dash, an en dash or a plain hyphen, and carries no word count.
- Code fences are an error everywhere except under '## AUDIT APPENDIX'.
- Inside a beat, every line belongs to a numbered CHUNK or its TRANSCRIPT. Anything else is an
  error, never a silent drop: text nobody counts is text nobody controls.
- The spoken fingerprint covers the words, their punctuation AND the tags, so editing a comma
  or moving a pause after stamping is visible to the gate.
"""

import hashlib
import json
import math
import os
import re

VERSION = "Pipeline v4.2"
LEGACY_VERSION = "SirPapion v4.2"  # read-only compatibility, never stamp new files with this
ACCEPTED_VERSIONS = (VERSION, LEGACY_VERSION)
COUNT_METHOD = (
    "words = len(tokens(text)) after removing approved inline vocal tags and markdown emphasis; "
    "single-hyphen forms such as S-K-U count as one word; em/en dashes and ellipses create boundaries"
)
PACING_METHOD = (
    "on-screen words = the words of every span shown under one held image, plus pause tags and "
    "human vocal bursts converted into word equivalents from LIMITS.json; seconds = those words "
    "at the configured speaking rate"
)
HERE = os.path.dirname(os.path.abspath(__file__))
DASH = r"[\u2014\u2013-]"
BEAT = re.compile(rf"^##\s+BEAT\s+(\d+)\s*{DASH}\s*(.+?)\s*$")
BEAT_LIKE = re.compile(r"^#{1,6}\s*BEAT\b", re.I)
CHUNK = re.compile(r"^###\s+CHUNK\s+(\d+)\s*$", re.I)
CHUNK_LIKE = re.compile(r"^#{1,6}\s+CHUNK\b", re.I)
TRANSCRIPT = re.compile(r"^####\s+TRANSCRIPT\s*$", re.I)
APPENDIX = re.compile(r"^##\s+AUDIT APPENDIX\s*$", re.I)
# Gemini 3.8 TTS documented point-in-time vocal events (docs checked 2026-10-13: ai.google.dev/gemini-api/docs/speech-generation). This remains a vocal-only allowlist:
# arbitrary angle-bracket text would let sound effects, scene directions and sustained style
# instructions leak into the verbatim transcript. medium pause, slow and fast are retained for
# backwards compatibility; new sustained pace changes belong in external speech_metadata.style.
PAUSE_TAG_NAMES = ("short pause", "medium pause", "long pause")
VOCAL_BURST_TAG_NAMES = (
    "argh", "breath", "heavy breath", "exhales", "cackle", "cheer", "chuckle", "chuckles",
    "cough", "cry", "gasp", "giggle", "groan", "growl", "grunt", "grr", "hiss", "laugh",
    "laughter", "moan", "pant", "pff", "phew", "scream", "shout", "shriek", "sigh",
    "sighs", "sneeze", "snicker", "snort", "sob", "throat-clearing", "tsk", "whimper",
    "whispers", "whispering", "yawn",
)
LEGACY_DELIVERY_TAG_NAMES = ("slow", "fast")
INLINE_TAG_NAMES = PAUSE_TAG_NAMES + VOCAL_BURST_TAG_NAMES + LEGACY_DELIVERY_TAG_NAMES
_TAG_PATTERN = "|".join(re.escape(name) for name in sorted(INLINE_TAG_NAMES, key=len, reverse=True))
TAGS = re.compile(rf"<(?:{_TAG_PATTERN})>")
# A pause is silence the viewer spends looking at the picture. It is not a word, so count_words
# must not see it; but it is screen time, so the pacing counter must.
PAUSE_TAG = re.compile(r"<(short pause|medium pause|long pause)>")
VOCAL_BURST_TAG = re.compile(
    r"<(" + "|".join(re.escape(name) for name in
    sorted(VOCAL_BURST_TAG_NAMES, key=len, reverse=True)) + r")>")
HTML_COMMENT = re.compile(r"<!--.*?(?:-->|$)", re.S)
INDENTED_CODE = re.compile(r"^(?: {4}|\t)")
HEADER_FIELD = re.compile(r"^([A-Za-z][A-Za-z0-9 \-]*?):\s*(.+?)\s*$")
MARKDOWN_EMPHASIS = re.compile(r"[*_`]")
CODE_FENCE = re.compile(r"^\s*(?:`{3,}|~{3,})")

# Abbreviations that end in a period without ending a sentence. Protecting them keeps the
# sentence ceiling and semantic chunk/span boundaries from splitting on 'e.g.' or 'Dr.'.
ABBREVIATIONS = (
    "mr", "mrs", "ms", "dr", "prof", "sr", "jr", "st", "vs", "etc", "e.g", "i.e", "approx",
    "fig", "inc", "ltd", "a.m", "p.m", "u.s", "u.k", "corp", "gen", "sen", "gov", "mt", "ave",
)
# "J. P. Morgan": two or more single-letter initials in a row are one name, not sentences.
INITIALS_CHAIN = re.compile(r"\b(?:[A-Z]\.\s*){2,}(?=[A-Z][a-z])")
# "No. 5" / "no. 12": a number sign, not the word "no" ending a sentence.
NUMBER_SIGN = re.compile(r"\bno\.(?=\s*\d)", re.I)


class LimitsError(Exception):
    """LIMITS.json is missing, unreadable or incomplete. Callers turn this into exit 2."""


# Where the JSON report lands. Order: explicit --report-dir, then SP_REPORT_DIR, then the
# working folder. (A report left on a Desktop from an older run is easy to mistake for the
# current one, so the default stays next to the files being checked.)
def report_dir(override=None):
    return override or os.environ.get("SP_REPORT_DIR") or os.getcwd()


def write_report(filename, payload, override=None):
    """Write the JSON report to a file so the operator can hand the file to an AI.

    The saved file is identical to what the tool prints, 'report_file' key included: the file
    the operator hands over must not differ from the terminal output.
    """
    folder = report_dir(override)
    try:
        os.makedirs(folder, exist_ok=True)
        path = os.path.join(folder, filename)
        payload["report_file"] = path
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        return path
    except OSError:
        path = os.path.join(os.getcwd(), filename)
        payload["report_file"] = path
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
        return path


def write_text_atomic(path, text):
    """Replace a file in one step, so a crash mid-write cannot truncate the script."""
    temporary = path + ".tmp"
    with open(temporary, "w", encoding="utf-8", newline="") as handle:
        handle.write(text)
    os.replace(temporary, path)


REQUIRED_LIMITS = {
    "script": ("beats_min", "beats_max", "beat_words_max", "total_words_min",
               "total_words_max", "chunk_words_max", "chunk_words_min_advisory",
               "sentence_words_max", "tags_per_chunk_max", "hook_words"),
    "storyboard": ("span_words_max", "prompt_body_words_max", "spans_per_composition_max",
                   "composition_words_max", "composition_words_advisory",
                   "speech_words_per_minute", "vocal_burst_word_equivalent",
                   "pause_word_equivalents"),
    "publishing": ("thumbnail_visible_words_max", "tags_max", "prompt_body_words_max",
                   "thumbnail_prompts_required", "titles_required", "title_chars_max", "title_chars_advisory"),
    # v4.2 anti-PowerPoint gate over src/data/cinema.json + src/scenes (percentages are whole numbers).
    "cinema": ("variety_min_windows", "layout_share_max_pct", "same_layout_run_max",
               "same_camera_run_max", "distinct_layouts_min", "distinct_shots_min",
               "distinct_cameras_min", "distinct_transitions_min", "cut_share_max_pct",
               "engine_share_min_pct", "scene_module_share_max_pct", "shot_file_lines_min"),
    # v4.2.2 render QA over a preview MP4 (check.py stills): motion probe + stills + contact sheets.
    "qa": ("alignment_min_coverage", "probe_fps", "probe_width", "static_delta_x100", "static_seconds_warn",
           "stills_per_window", "sheet_columns", "sheet_rows",
           # CHANNEL_IDENTITY: 15-20 min; testing up to 25 min only with a recorded meta.json runtime_exception.
           "runtime_seconds_min", "runtime_seconds_max", "runtime_test_seconds_max"),
}


# Cinema vocabularies (shared with check.py) so limits can be proven reachable.
CINEMA_GRADES = {"commercial", "trailer", "archive"}
CINEMA_SHOTS = {"title-card", "hero-reveal", "macro-detail", "orbit-showcase", "exploded-view", "process-flow",
                "data-sculpture", "comparison-lineup", "establishing-wide", "top-down-map", "flythrough", "impact"}
CINEMA_CAMERAS = {"orbit", "push-in", "pull-out", "crane-up", "crane-down", "truck", "dolly-zoom", "top-down",
                  "macro-slide", "reveal-rise", "locked-drift", "whip-arrive", "data-front", "coverage"}
CINEMA_LAYOUTS = {"center-slam", "lower-third", "anchored", "split-left", "split-right", "top-caption",
                  "fullbleed-number", "visual-only"}
CINEMA_TRANSITIONS = {"cut", "match-cut", "whip-left", "whip-right", "push-up", "flash", "zoom-through",
                      "light-sweep", "dip-to-black", "blur-dissolve", "glitch"}


def _reject_constant(name):
    raise LimitsError(f"LIMITS.json contains {name}; only finite numbers are allowed")


def _finite_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def limits(path=None):
    """The only place numbers come from. A broken config is a clean error, not a traceback."""
    target = path or os.path.join(HERE, "LIMITS.json")
    try:
        with open(target, encoding="utf-8-sig") as handle:
            data = json.load(handle, parse_constant=_reject_constant)
    except FileNotFoundError:
        raise LimitsError(f"LIMITS.json not found: {target!r}")
    except json.JSONDecodeError as problem:
        raise LimitsError(f"LIMITS.json is not valid JSON: {problem}")
    except OSError as problem:
        raise LimitsError(f"LIMITS.json could not be read: {problem}")

    if not isinstance(data, dict):
        raise LimitsError("LIMITS.json must contain a JSON object at the top level")
    # Optional v17 policy; original legacy fields retain strict validation.
    adaptive=data.get('adaptive_duration')
    if adaptive is not None:
        keys={'policy','reference_seconds','speaking_rate_advisory_wpm','legacy_runtime_fields'}
        if not isinstance(adaptive,dict) or set(adaptive)!=keys or adaptive.get('policy')!='adaptive-understanding.v1':raise LimitsError('LIMITS.json: invalid adaptive duration policy')
        for key in ('reference_seconds','speaking_rate_advisory_wpm'):
            pair=adaptive.get(key)
            if not isinstance(pair,list) or len(pair)!=2 or not all(_finite_number(x) and x>0 for x in pair) or pair[0]>pair[1]:raise LimitsError('LIMITS.json: invalid adaptive '+key)
        if not isinstance(adaptive['legacy_runtime_fields'],str) or not adaptive['legacy_runtime_fields'].strip():raise LimitsError('LIMITS.json: adaptive compatibility explanation required')
    allowed_top_level = {"_comment", 'adaptive_duration', *REQUIRED_LIMITS}
    unexpected_sections = sorted(set(data) - allowed_top_level)
    if unexpected_sections:
        raise LimitsError(
            "LIMITS.json has unknown top-level key(s): " + ", ".join(unexpected_sections))
    for section, keys in REQUIRED_LIMITS.items():
        if not isinstance(data.get(section), dict):
            raise LimitsError(f"LIMITS.json is missing the {section!r} section")
        unexpected_keys = sorted(set(data[section]) - set(keys))
        if unexpected_keys:
            raise LimitsError(
                f"LIMITS.json has unknown {section} key(s): " + ", ".join(unexpected_keys))
        for key in keys:
            if key not in data[section]:
                raise LimitsError(f"LIMITS.json is missing {section}.{key}")
    integer_limits = {
        (section, key)
        for section, keys in REQUIRED_LIMITS.items()
        for key in keys
        if key not in ("pause_word_equivalents", "speech_words_per_minute", "alignment_min_coverage")
    }
    for section, key in sorted(integer_limits):
        value = data[section][key]
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise LimitsError(
                f"LIMITS.json: {section}.{key} must be a positive whole number, found {value!r}")
    rate = data["storyboard"]["speech_words_per_minute"]
    if not _finite_number(rate) or rate <= 0:
        raise LimitsError(
            "LIMITS.json: storyboard.speech_words_per_minute must be a positive number")
    coverage = data["qa"]["alignment_min_coverage"]
    if (not isinstance(coverage, (int, float)) or isinstance(coverage, bool)
            or not math.isfinite(coverage) or not 0 < coverage <= 1):
        raise LimitsError("LIMITS.json: qa.alignment_min_coverage must be finite and in (0, 1]")
    pauses = data["storyboard"]["pause_word_equivalents"]
    if not isinstance(pauses, dict):
        raise LimitsError("LIMITS.json: storyboard.pause_word_equivalents must be an object")
    pause_names = {"short pause", "medium pause", "long pause"}
    unexpected_pauses = sorted(set(pauses) - pause_names)
    if unexpected_pauses:
        raise LimitsError(
            "LIMITS.json has unknown pause_word_equivalents key(s): "
            + ", ".join(unexpected_pauses))
    for tag in sorted(pause_names):
        if tag not in pauses:
            raise LimitsError(f"LIMITS.json: pause_word_equivalents is missing {tag!r}")
        value = pauses[tag]
        if not _finite_number(value) or value < 0:
            raise LimitsError(
                f"LIMITS.json: pause_word_equivalents.{tag} must be a non-negative number, "
                f"found {value!r}")
    if data["script"]["total_words_min"] > data["script"]["total_words_max"]:
        raise LimitsError("LIMITS.json: script.total_words_min is greater than total_words_max")
    if data["script"]["beats_min"] > data["script"]["beats_max"]:
        raise LimitsError("LIMITS.json: script.beats_min is greater than beats_max")
    if data["script"]["beats_max"] * data["script"]["beat_words_max"] < data["script"]["total_words_min"]:
        raise LimitsError(
            "LIMITS.json: beats_max x beat_words_max cannot reach total_words_min (no valid script exists)")
    if data["script"]["beats_min"] * data["script"]["beat_words_max"] < data["script"]["total_words_min"]:
        raise LimitsError(
            "LIMITS.json: beats_min x beat_words_max cannot reach total_words_min "
            "(the advertised beat minimum is unreachable; raise beats_min or beat_words_max)")
    script, board, cinema = data["script"], data["storyboard"], data["cinema"]
    if script["beats_min"] > script["total_words_max"]:
        raise LimitsError("LIMITS.json: beats_min exceeds total_words_max (every beat needs at least one word)")
    if script["sentence_words_max"] > board["span_words_max"]:
        raise LimitsError("LIMITS.json: sentence_words_max exceeds span_words_max (a legal sentence could not "
                          "fit one sentence-aligned span)")
    if script["sentence_words_max"] > script["chunk_words_max"]:
        raise LimitsError("LIMITS.json: sentence_words_max exceeds chunk_words_max")
    if script["chunk_words_max"] > script["beat_words_max"]:
        raise LimitsError("LIMITS.json: chunk_words_max exceeds beat_words_max")
    if script["hook_words"] > script["total_words_min"]:
        raise LimitsError("LIMITS.json: hook_words exceeds total_words_min")
    for key in ("layout_share_max_pct", "cut_share_max_pct", "engine_share_min_pct", "scene_module_share_max_pct"):
        if cinema[key] > 100:
            raise LimitsError(f"LIMITS.json: cinema.{key} is a percentage and must be <= 100")
    if cinema["layout_share_max_pct"] * len(CINEMA_LAYOUTS) < 100:
        raise LimitsError(f"LIMITS.json: cinema.layout_share_max_pct below 100/{len(CINEMA_LAYOUTS)} layouts "
                          "is unreachable")
    for key, vocab in (("distinct_layouts_min", CINEMA_LAYOUTS), ("distinct_shots_min", CINEMA_SHOTS),
                       ("distinct_cameras_min", CINEMA_CAMERAS - {"coverage"}),
                       ("distinct_transitions_min", CINEMA_TRANSITIONS)):
        if cinema[key] > len(vocab):
            raise LimitsError(f"LIMITS.json: cinema.{key}={cinema[key]} exceeds the {len(vocab)}-item vocabulary")
        if cinema[key] > cinema["variety_min_windows"]:
            raise LimitsError(f"LIMITS.json: cinema.{key} exceeds variety_min_windows (unreachable at the minimum)")
    qa = data["qa"]
    if not qa["runtime_seconds_min"] <= qa["runtime_seconds_max"] <= qa["runtime_test_seconds_max"]:
        raise LimitsError("LIMITS.json: qa runtime window must satisfy min <= max <= test max")
    if data["publishing"]["title_chars_advisory"] > data["publishing"]["title_chars_max"]:
        raise LimitsError("LIMITS.json: publishing.title_chars_advisory must not exceed title_chars_max")
    if data["script"]["chunk_words_min_advisory"] > data["script"]["chunk_words_max"]:
        raise LimitsError(
            "LIMITS.json: chunk_words_min_advisory must not exceed chunk_words_max")
    if data["storyboard"]["span_words_max"] > data["storyboard"]["composition_words_max"]:
        raise LimitsError("LIMITS.json: span_words_max must not exceed composition_words_max")
    if data["storyboard"]["composition_words_advisory"] > data["storyboard"]["composition_words_max"]:
        raise LimitsError("LIMITS.json: composition_words_advisory must not exceed composition_words_max")
    return data


def strip_markdown(text):
    """Spoken text with markdown emphasis removed and whitespace collapsed. Punctuation and
    letter case are kept: they change how the voice model reads the line."""
    return re.sub(r"\s+", " ", MARKDOWN_EMPHASIS.sub(" ", text)).strip()


def clean(text):
    """Spoken text with tags and markdown removed. Parentheses are NOT removed: nothing may
    sit in spoken text that the voice model would read but the counter would ignore."""
    return strip_markdown(TAGS.sub(" ", text))


def tokens(text):
    """Lowercase lexical tokens for sentence boundaries and publishing support checks."""
    body = clean(text).lower()
    body = re.sub(r"(?<=[^\W_])(?:--|\.\.\.|\u2026|\u2013|\u2014)(?=[^\W_])", " ", body)
    return re.findall(r"[^\W_]+(?:['\u2019-][^\W_]+)*", body)


def count_words(text):
    return len(tokens(text))


def pacing_words(text, pause_weights, vocal_burst_weight=0):
    """How much screen time this text costs, expressed in words.

    Spoken words plus pause tags and human vocal bursts weighted as word equivalents. Only pacing
    checks use this; every other count stays with count_words, so script limits, chunk sizes and
    the fingerprint do not change. Legacy <slow>/<fast> markers add no fixed time because their
    duration is not a point event.
    """
    total = count_words(text)
    for tag in PAUSE_TAG.findall(text):
        total += pause_weights.get(tag, 0)
    total += len(VOCAL_BURST_TAG.findall(text)) * vocal_burst_weight
    return total


def _protect_abbreviations(body):
    guarded = body
    for abbreviation in ABBREVIATIONS:
        guarded = re.sub(rf"\b{re.escape(abbreviation)}\.",
                         lambda hit: hit.group(0).replace(".", "\u0000"), guarded, flags=re.I)
    guarded = INITIALS_CHAIN.sub(lambda hit: hit.group(0).replace(".", "\u0000"), guarded)
    guarded = NUMBER_SIGN.sub(lambda hit: hit.group(0).replace(".", "\u0000"), guarded)
    # A conversational ellipsis before a lowercase continuation is hesitation inside one
    # sentence. Leave other ellipses intact so "He stopped... Nobody moved." creates a real
    # sentence boundary. This avoids both false splits and the old all-ellipses merge bug.
    guarded = re.sub(r"\.\.\.(?=\s+[\"\u201c\u2018']?[a-z])", "\u0001", guarded)
    return guarded


def _restore_abbreviations(text):
    return text.replace("\u0000", ".").replace("\u0001", "...")


def sentences(text):
    """Split after sentence-final . ! ? or … plus an optional closing quote and whitespace.

    No lookahead on the next character: a sentence that happens to start with a lowercase
    word is still a sentence, and the sentence ceiling must not depend on capitalisation.
    Common abbreviations and a conversational '...' before a lowercase continuation are protected;
    a terminal ellipsis followed by a new capitalized sentence remains a real boundary.
    """
    body = clean(text)
    if not body:
        return []
    guarded = _protect_abbreviations(body)
    # Some abbreviations can also end a sentence when followed by a new capitalized clause.
    # Preserve their internal periods, but expose only the final one to the sentence splitter.
    for abbreviation in ("Inc.", "Ltd.", "Corp.", "U.S.", "U.K."):
        encoded = "\u0000".join(abbreviation[:-1].split(".")) + "\u0000"
        guarded = re.sub(
            re.escape(encoded) + r"(?=\s+[A-Z])",
            lambda hit: hit.group(0).replace("\u0000", "."),
            guarded,
            flags=re.I,
        )
    # Split at the whitespace, not at an optional closing quote.  Consuming the quote here used
    # to make sentences() return text that was not actually present in the transcript
    # (for example, `He said "Go."` became `He said "Go.`).
    parts = re.split(
        r"(?:(?<=[.!?\u2026])|(?<=[.!?\u2026][\"\u201d\u2019']))\s+",
        guarded,
    )
    return [_restore_abbreviations(part).strip() for part in parts if part.strip()]


def spoken_stream(text):
    """The spoken words with their punctuation plus the tags, in order: exactly what the voice
    tool receives. This is what the fingerprint locks."""
    pieces, position = [], 0
    for hit in TAGS.finditer(text):
        pieces.append(strip_markdown(text[position:hit.start()]))
        pieces.append(hit.group(0))
        position = hit.end()
    pieces.append(strip_markdown(text[position:]))
    return " ".join(piece for piece in pieces if piece)


def spoken_units(text):
    """Verbatim reconstruction units with whitespace normalized.

    Case, punctuation and inline tags all carry Gemini 3.8 delivery information, so storyboard
    reconstruction preserves them exactly. Line wrapping and runs of whitespace remain irrelevant.
    """
    return spoken_stream(text).split()


def file_sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def header_fields(markdown):
    """Read the key: value block at the top of a deliverable.

    Stops at the first blank line or heading after the block starts, so a preamble line such
    as 'Style: dry' can never be mistaken for a header field.
    """
    fields = {}
    markdown = HTML_COMMENT.sub("", markdown)  # commented-out metadata is not metadata
    for raw in markdown.splitlines()[:40]:
        if INDENTED_CODE.match(raw.expandtabs(4)):  # " \t" reaches column 4 too (audit-4 B1)
            continue  # 4+ spaces / a tab = Markdown code block, never a header field
        line = raw.strip()
        if not line:
            if fields:
                break
            continue
        if line.startswith("#"):
            if fields:
                break
            continue
        match = HEADER_FIELD.match(line)
        if match:
            fields[match[1].strip()] = match[2].strip()
        elif fields:
            break
    return fields


class Script:
    def __init__(self):
        self.header = {}
        self.preamble = ""
        self.beats = []
        self.appendix = ""
        self.errors = []

    @property
    def chunks(self):
        """[(beat_id, index_within_beat, chunk_dict), ...] in playback order."""
        out = []
        for beat in self.beats:
            for index, chunk in enumerate(beat["chunks"], start=1):
                out.append((beat["id"], index, chunk))
        return out

    @property
    def chunk_names(self):
        """['B1_C1', 'B1_C2', ...] - the one naming scheme, used by tts.py and the media log."""
        return [f"B{beat}_C{index}" for beat, index, _ in self.chunks]


def read_script(path):
    script = Script()
    with open(path, encoding="utf-8-sig") as handle:
        lines = handle.read().splitlines()

    script.header = header_fields("\n".join(lines))

    in_appendix = False
    preamble, appendix = [], []
    beat = None
    mode = None  # None | "transcript"
    chunk = None

    for number, raw in enumerate(lines, start=1):
        line = raw.rstrip()

        if APPENDIX.match(line):
            if in_appendix:
                script.errors.append(
                    f"Line {number}: duplicate '## AUDIT APPENDIX'; "
                    "the script may contain only one appendix")
                continue
            if chunk and beat is not None:
                beat["chunks"].append(chunk)
            chunk = None
            in_appendix, mode = True, None
            continue
        if in_appendix:
            if BEAT_LIKE.match(line):
                script.errors.append(
                    f"Line {number}: a beat header appears after '## AUDIT APPENDIX'; "
                    "the appendix must be the last section")
            appendix.append(line)
            continue

        if CODE_FENCE.match(line):
            script.errors.append(f"Line {number}: a code fence is only allowed under '## AUDIT APPENDIX'")
            continue

        match = BEAT.match(line)
        if match:
            if chunk and beat is not None:
                beat["chunks"].append(chunk)
            chunk = None
            if re.search(r"words\s*:", line, re.I):
                script.errors.append(
                    f"Line {number}: beat headers must not declare a word count; the gate counts")
            beat = {"id": int(match[1]), "purpose": match[2].strip(), "chunks": []}
            script.beats.append(beat)
            mode = None
            continue
        if BEAT_LIKE.match(line):
            script.errors.append(f"Line {number}: malformed beat header: {line.strip()!r}. "
                                 "Expected '## BEAT 1 - purpose'")
            continue

        if beat is None:
            preamble.append(line)
            continue

        chunk_match = CHUNK.match(line)
        if chunk_match:
            if chunk:
                beat["chunks"].append(chunk)
            chunk = {"id": int(chunk_match[1]), "text": "", "line": number, "transcripts": 0}
            mode = None
            continue
        if CHUNK_LIKE.match(line):
            script.errors.append(
                f"Line {number}: malformed chunk header: {line.strip()!r}. "
                "Expected '### CHUNK 1'")
            mode = None
            continue
        if TRANSCRIPT.match(line):
            if chunk is None:
                script.errors.append(f"Line {number}: TRANSCRIPT without a numbered CHUNK above it")
                chunk = {"id": 0, "text": "", "line": number, "transcripts": 0}
            chunk["transcripts"] += 1
            if chunk["transcripts"] > 1:
                script.errors.append(
                    f"Line {number}: a second '#### TRANSCRIPT' under one CHUNK; "
                    "start a new chunk with '### CHUNK n'")
            mode = "transcript"
            continue
        if line.startswith("#") and not (mode == "transcript" and re.match(r"#[^#\s]", line)):
            script.errors.append(
                f"Line {number}: unexpected heading inside beat {beat['id']}: {line.strip()!r}. "
                "Inside a beat only '### CHUNK n' and '#### TRANSCRIPT' are allowed")
            mode = None
            continue
        if mode == "transcript" and chunk is not None:
            chunk["text"] = (chunk["text"] + " " + line.strip()).strip()
        elif line.strip():
            script.errors.append(
                f"Line {number}: text inside beat {beat['id']} that belongs to no chunk: "
                f"{line.strip()[:60]!r}")

    if chunk and beat is not None:
        beat["chunks"].append(chunk)

    script.preamble = "\n".join(preamble).strip()
    script.appendix = "\n".join(appendix).strip()

    if not script.beats:
        script.errors.append("No '## BEAT n - purpose' header found")
    for index, beat in enumerate(script.beats, start=1):
        if beat["id"] != index:
            script.errors.append(f"Beats must be numbered in order; found beat {beat['id']} at position {index}")
        if not beat["chunks"]:
            script.errors.append(f"Beat {beat['id']} has no chunk")
        for position, item in enumerate(beat["chunks"], start=1):
            if item["id"] != position:
                script.errors.append(
                    f"Beat {beat['id']}: chunks must be numbered in order; "
                    f"found chunk {item['id']} at position {position}")
            if not item["text"].strip():
                script.errors.append(f"Beat {beat['id']} chunk {position}: empty transcript")
            elif count_words(item["text"]) == 0:
                script.errors.append(
                    f"Beat {beat['id']} chunk {position}: the transcript has no spoken word, only tags")
    return script


def spoken_fingerprint(script):
    """SHA-256 over the spoken words, their punctuation and the tags. Structural file
    formatting is excluded; changing a comma, a word or a tag invalidates the fingerprint."""
    # The beat/chunk position is part of the lock: re-chunking or moving text between beats
    # after the stamp changes the fingerprint even when every spoken word stays the same.
    spoken = " | ".join(f"[B{beat_id}.C{index}] {spoken_stream(chunk['text'])}"
                        for beat_id, index, chunk in script.chunks)
    return hashlib.sha256(spoken.encode("utf-8")).hexdigest()
