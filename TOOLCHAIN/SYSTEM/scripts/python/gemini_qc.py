#!/usr/bin/env python3
"""Gemini machine QC for finished episode renders (owner decision, 2026-11-20:
pre-publication content checks the agent cannot perform itself — watching the
render, listening to the narration — move to Gemini multimodal review; design
in docs/DECISIONS.md, research in the 2026-11-20 Gemini QC research report).

What this tool does, per episode, in at most --budget generate requests
(default 5; requests/day is the binding free-tier limit, not tokens):

  video  one pass over the full render (Files API upload, high media
         resolution) hunting visible defects: clipped/overflowing on-screen
         text, end-card credits running off the slide, portrait faces out of
         frame, document highlight bars overlapping or misaligned, generic
         placeholder labels where the narration names someone specific.
  audio  one pass returning a verbatim transcript of the narration, diffed
         LOCALLY against the locked script (the diff is deterministic code,
         not a model opinion). Catches dropped/substituted words as
         transcribed; by design it cannot catch mispronunciations that
         transcribe as the correct word.
  stills one batched pass over extracted stills + thumbnails (the strongest,
         cheapest modality; full resolution, unlike the 1 FPS video sweep).
         A still may carry a same-name .txt sidecar with context (shot id,
         timestamp, the narration line at that moment) which is quoted to
         the model — the generic-label check needs that context.
  text   one pass checking the locked script against the episode's PROVIDED
         sources only. No search grounding: it is not available on the free
         successor models and must not be depended on.

Local checks stay local and are NOT this tool's job: loudness/silence
(ffmpeg), duplicate-image detection (the mechanical no-repeat audit).

Hard rules baked in:
- The API key lives only in the protected location outside every repo
  (default ~/workspace/user/files/API-Gemini.txt, mode 0600). It is read
  into memory, sent only as the x-goog-api-key header to
  generativelanguage.googleapis.com, and never printed, logged or written
  to the report.
- HTTP 429 (RESOURCE_EXHAUSTED) is a hard stop: no retry, no backoff loop.
  The run aborts, a partial report is written, and the exit code says so.
- `plan` is fully offline and prints the exact requests a run would make.

Standard library only. All HTTP goes through one injectable send() so the
unit tests replay recorded responses and never touch the network or quota.
"""
import argparse
import base64
import difflib
import http.client
import json
import math
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
UPLOAD_BASE = "https://generativelanguage.googleapis.com/upload/v1beta"
MODEL_QUALITY = "gemini-3.8-flash"        # consolidated high-value passes (~20 req/day reported)
MODEL_ROUTINE = "gemini-3.5-flash-lite"   # routine passes (~500 req/day reported)
DEFAULT_BUDGET = 5  # per-run sanity bound for THIS tool only — a
# safety default against a runaway plan, not an owner policy cap:
# the owner's standing rule (docs/RULES.md [C15], restated
# 2026-11-20) is no agent-side rationing; raise --budget freely
# when a planned run needs more.
PROTECTED_DIR = Path.home() / "workspace" / "user" / "files"
DEFAULT_KEY_FILE = PROTECTED_DIR / "API-Gemini.txt"
MIME_BY_SUFFIX = {
    ".mp4": "video/mp4", ".mov": "video/quicktime", ".webm": "video/webm",
    ".mp3": "audio/mpeg", ".wav": "audio/wav", ".flac": "audio/flac",
    ".m4a": "audio/mp4", ".ogg": "audio/ogg",
    ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
    ".webp": "image/webp", ".txt": "text/plain", ".md": "text/plain",
    ".pdf": "application/pdf",
}

EXIT_OK = 0          # verdict PASS or REVIEW (findings are data, not tool failure)
EXIT_USAGE = 1
EXIT_FAIL = 2        # verdict FAIL (blocker/major findings)
EXIT_INCOMPLETE = 3  # a pass errored or the run was rate-limited


class QCError(ValueError):
    pass


class RateLimitStop(QCError):
    """HTTP 429 from Gemini. Never retried inside this tool."""


# ---------------------------------------------------------------------------
# Transport (injectable; tests replay recorded responses through it)
# ---------------------------------------------------------------------------

def http_send(method, url, headers=None, body=None, timeout=300):
    """One HTTP request. Returns (status, headers dict, body bytes).

    urllib honours the sandbox CONNECT proxy from the environment. HTTP
    error statuses are returned, not raised, so callers can apply the
    429 hard-stop rule precisely.
    """
    req = urllib.request.Request(url, data=body, method=method)
    for name, value in (headers or {}).items():
        req.add_header(name, value)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, dict(resp.headers.items()), resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, dict(exc.headers.items() if exc.headers else []), exc.read()
    except (urllib.error.URLError, http.client.HTTPException, ConnectionError,
            TimeoutError, OSError) as exc:
        # Includes RemoteDisconnected mid-upload: a dropped connection is a
        # failed pass, never a traceback (validation run C2, 2026-11-20).
        raise QCError(f"network error calling {url.split('?')[0]}: {exc}") from exc


def _header(headers, name):
    for key, value in (headers or {}).items():
        if key.lower() == name.lower():
            return value
    return None


def _json_or_error(status, body, what):
    if status == 429:
        raise RateLimitStop(f"Gemini rate limit (HTTP 429) during {what}; hard stop, no retry")
    if status >= 400:
        snippet = body[:400].decode("utf-8", "replace") if isinstance(body, bytes) else str(body)[:400]
        raise QCError(f"Gemini HTTP {status} during {what}: {snippet}")
    try:
        return json.loads(body.decode("utf-8") if isinstance(body, bytes) else body)
    except (ValueError, UnicodeDecodeError) as exc:
        raise QCError(f"unparseable Gemini response during {what}: {exc}") from exc


def read_api_key(path):
    key = Path(path).read_text(encoding="utf-8").strip()
    if not key:
        raise QCError(f"API key file is empty: {path}")
    return key


# ---------------------------------------------------------------------------
# Files API (uploads do not consume generate-request quota)
# ---------------------------------------------------------------------------

def files_upload(send, key, path, display_name=None):
    """Resumable Files API upload. Returns the file resource dict."""
    path = Path(path)
    data = path.read_bytes()
    mime = MIME_BY_SUFFIX.get(path.suffix.lower(), "application/octet-stream")
    start_headers = {
        "x-goog-api-key": key,
        "Content-Type": "application/json",
        "X-Goog-Upload-Protocol": "resumable",
        "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(len(data)),
        "X-Goog-Upload-Header-Content-Type": mime,
    }
    meta = json.dumps({"file": {"display_name": display_name or path.name}}).encode("utf-8")
    status, headers, body = send("POST", f"{UPLOAD_BASE}/files", start_headers, meta)
    if status == 429:
        raise RateLimitStop("Gemini rate limit (HTTP 429) starting a Files upload; hard stop")
    if status >= 400:
        raise QCError(f"Files upload start failed: HTTP {status}: {body[:300]!r}")
    upload_url = _header(headers, "X-Goog-Upload-URL")
    if not upload_url:
        raise QCError("Files upload start returned no X-Goog-Upload-URL header")
    up_headers = {
        "Content-Type": mime,
        "Content-Length": str(len(data)),
        "X-Goog-Upload-Offset": "0",
        "X-Goog-Upload-Command": "upload, finalize",
    }
    status, _headers, body = send("POST", upload_url, up_headers, data, timeout=1800)
    payload = _json_or_error(status, body, "Files upload transfer")
    fileinfo = payload.get("file")
    if not fileinfo or not fileinfo.get("uri"):
        raise QCError(f"Files upload returned no file uri: {str(payload)[:300]}")
    return fileinfo


def files_wait_active(send, key, fileinfo, timeout_s=900, poll_s=5, sleep=time.sleep):
    """Poll a Files resource until ACTIVE. Returns the final resource dict."""
    name = fileinfo["name"]
    deadline = time.monotonic() + timeout_s
    current = fileinfo
    while current.get("state") not in ("ACTIVE", "FAILED"):
        if time.monotonic() > deadline:
            raise QCError(f"file {name} still {current.get('state')} after {timeout_s}s")
        sleep(poll_s)
        status, _h, body = send("GET", f"{API_BASE}/{name}", {"x-goog-api-key": key}, None)
        current = _json_or_error(status, body, f"polling file {name}")
    if current.get("state") == "FAILED":
        raise QCError(f"file {name} processing FAILED: {str(current)[:300]}")
    return current


# ---------------------------------------------------------------------------
# generateContent
# ---------------------------------------------------------------------------

FINDINGS_SCHEMA = {
    "type": "object",
    "properties": {
        "findings": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "type": {"type": "string"},
                    "severity": {"type": "string", "enum": ["blocker", "major", "minor", "info"]},
                    "timestamp": {"type": "string"},
                    "location": {"type": "string"},
                    "description": {"type": "string"},
                    "evidence": {"type": "string"},
                },
                "required": ["type", "severity", "description"],
            },
        },
        "summary": {"type": "string"},
    },
    "required": ["findings"],
}

TRANSCRIPT_SCHEMA = {
    "type": "object",
    "properties": {"transcript": {"type": "string"}},
    "required": ["transcript"],
}


def _extract_text(payload):
    chunks = []
    for cand in payload.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            if "text" in part:
                chunks.append(part["text"])
    return "\n".join(chunks).strip()


def parse_model_json(text):
    """Parse a model reply that should be JSON; tolerates code fences."""
    cleaned = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", cleaned, re.DOTALL)
    if fence:
        cleaned = fence.group(1)
    try:
        return json.loads(cleaned)
    except ValueError as exc:
        raise QCError(f"model reply was not valid JSON: {exc}; first 200 chars: {cleaned[:200]!r}") from exc


def generate_json(send, key, model, parts, schema, counter, what):
    """One generateContent request expecting a JSON reply.

    counter is a one-element list incremented per request sent (the budget
    ledger). mediaResolution is sent on media parts by the callers; if the
    API rejects that field by name (HTTP 400), the request is resent once
    without it and both sends are counted — a wrong field name must not
    kill a QC run, but it is never hidden either.
    """
    def attempt(use_media_resolution):
        body = {
            "contents": [{"parts": parts if use_media_resolution else _strip_media_resolution(parts)}],
            "generationConfig": {
                "temperature": 0.1,
                "responseMimeType": "application/json",
                "responseSchema": schema,
            },
        }
        counter[0] += 1
        status, _h, raw = send(
            "POST", f"{API_BASE}/models/{model}:generateContent",
            {"x-goog-api-key": key, "Content-Type": "application/json"},
            json.dumps(body).encode("utf-8"), timeout=1200,
        )
        return status, raw

    status, raw = attempt(True)
    if status == 400 and b"mediaResolution" in raw or (status == 400 and b"media_resolution" in raw):
        status, raw = attempt(False)
    payload = _json_or_error(status, raw, what)
    text = _extract_text(payload)
    if not text:
        raise QCError(f"empty model reply during {what}: {str(payload)[:300]}")
    return parse_model_json(text), text


def _strip_media_resolution(parts):
    return [{k: v for k, v in part.items() if k != "mediaResolution"} for part in parts]


def file_part(fileinfo, media_resolution="MEDIA_RESOLUTION_HIGH", fps=None,
              start_s=None, end_s=None):
    part = {"fileData": {"mimeType": fileinfo.get("mimeType", ""), "fileUri": fileinfo["uri"]}}
    if media_resolution:
        part["mediaResolution"] = {"level": media_resolution}
    meta = {}
    if fps:
        meta["fps"] = fps
    if start_s is not None:
        # File slicing (v2.7 G1, L402): the API inspects only
        # this window of the uploaded file — focused re-reviews
        # send slices, never the whole film again.
        meta["startOffset"] = f"{start_s}s"
    if end_s is not None:
        meta["endOffset"] = f"{end_s}s"
    if meta:
        part["videoMetadata"] = meta
    return part


# Window sanity bounds (v2.7 fix round 1, harvest-7 N3).
# A sliced re-review window is a span of one episode: below
# MIN_WINDOW_SPAN_S there is nothing to review, and no real
# media runs anywhere near MAX_WINDOW_END_S.
MIN_WINDOW_SPAN_S = 2.0
MAX_WINDOW_END_S = 86400.0
# shortcut: MAX_WINDOW_END_S is a parse-time stand-in for the
# media's true duration, which neither call site (build_plan,
# run_qc) knows — the tool never probes the file. Upgrade
# trigger: when gemini_qc gains a duration probe, reject
# windows ending beyond the probed duration instead.


def parse_windows(spec):
    """'12.5-40, 90-120' -> [(12.5, 40.0), (90.0, 120.0)].

    Entries are rejected at parse time (QCError) when either
    bound is non-finite, the span is under MIN_WINDOW_SPAN_S,
    or the end exceeds MAX_WINDOW_END_S — the ML.ai probes
    '0-1e12' (a trillion-second window) and '0-0.0000001'
    (a sub-microsecond window) used to sail through."""
    out = []
    for chunk in (spec or "").split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        a, _, b = chunk.partition("-")
        try:
            start, end = float(a), float(b)
        except ValueError:
            raise QCError(f"bad --windows entry {chunk!r} (want START-END in seconds)")
        if not (math.isfinite(start) and math.isfinite(end)):
            raise QCError(f"bad --windows entry {chunk!r} (bounds must be finite seconds)")
        if not (0 <= start < end):
            raise QCError(f"bad --windows entry {chunk!r} (want 0 <= start < end)")
        if end - start < MIN_WINDOW_SPAN_S:
            raise QCError(f"bad --windows entry {chunk!r} (span {end - start:g}s under the "
                          f"{MIN_WINDOW_SPAN_S:g}s minimum — nothing to review)")
        if end > MAX_WINDOW_END_S:
            raise QCError(f"bad --windows entry {chunk!r} (end {end:g}s beyond the "
                          f"{MAX_WINDOW_END_S:g}s ceiling — no episode is that long)")
        out.append((start, end))
    return out


def inline_image_part(path):
    path = Path(path)
    mime = MIME_BY_SUFFIX.get(path.suffix.lower(), "image/jpeg")
    return {
        "inlineData": {"mimeType": mime, "data": base64.b64encode(path.read_bytes()).decode("ascii")},
        "mediaResolution": {"level": "MEDIA_RESOLUTION_HIGH"},
    }


# ---------------------------------------------------------------------------
# Prompts (defect hunters, not reviewers: concrete defects or silence)
# ---------------------------------------------------------------------------

DEFECT_MENU = """Report ONLY concrete defects you can actually see/hear, each with its location. The defect classes that matter:
- text_clipped: on-screen text or a label cut off at a frame edge or cut mid-word.
- text_overflow: text running outside its card/slide/box, or credits text extending past the slide edges.
- face_out_of_frame: a portrait shot where the subject's face is not visible inside the frame.
- highlight_overlap: on a document close-up, highlight bars overlapping each other, or bars sitting across the wrong lines so the highlighted text is misaligned with the bars.
- generic_label: a chain/flow label that is a vague placeholder (e.g. "TWO SPECULATORS", "A BANK") where the narration at that moment names the specific people or institution — the label fails to name who the narration names.
- duplicate_visual: the same photo/image appearing more than once.
- other_visual: any other glaring visual defect (corrupt frame, wrong image for the narration, unreadable document shown as evidence).
Do NOT report taste, pacing, style or historical opinions. If a class is clean, do not invent a finding for it. severity: blocker = a viewer cannot read/see what the shot exists to show; major = clearly visible defect a viewer would notice; minor = borderline; info = worth a human glance."""

VIDEO_PROMPT = (
    "You are the machine QC pass for a finished history-documentary episode. Watch the whole video.\n"
    + DEFECT_MENU
    + "\nFor every finding give the timestamp (MM:SS) in 'timestamp' and quote the exact on-screen text or describe the exact visual in 'evidence'. "
      "In 'summary', state in one or two sentences what you checked and whether the episode is visually clean."
)

STILLS_INTRO = (
    "You are the machine QC pass for extracted stills and thumbnails of a finished history-documentary episode. "
    "Each image is preceded by its label line ('IMAGE n: <label>') and, where given, a context note with the narration line spoken over that shot.\n"
    + DEFECT_MENU
    + "\nFor every finding, put the image label in 'location' and quote the exact visible text or describe the exact visual in 'evidence'. "
      "Judge each image on its own: a deliberate tight crop of a photo with no text and no portrait subject is not a defect. "
      "In 'summary', state what you checked and whether the set is clean."
)

AUDIO_PROMPT = (
    "Transcribe the spoken narration in this audio verbatim, word for word, including numbers as spoken. "
    "Output only the transcript of the narration voice: no timestamps, no speaker labels, no commentary, no music or sound-effect descriptions."
)

TEXT_PROMPT_HEAD = (
    "You are the fact-check pass for a documentary script. Check EVERY factual claim in the SCRIPT "
    "(names, dates, numbers, quotations, causal claims) against the PROVIDED SOURCES ONLY. "
    "Do not use outside knowledge and do not browse. A claim is a defect only if the sources contradict it "
    "(type contradicted_claim) or no provided source supports it (type unsupported_claim). "
    "Compression and rephrasing that keep the sourced facts intact are NOT defects. "
    "For every finding, quote the script claim in 'evidence' and name the source that contradicts it, or state that none supports it, in 'description'. "
    "In 'summary', state how many claims you checked and whether the script is fully supported."
)


# ---------------------------------------------------------------------------
# Local transcript diff (deterministic; the model only transcribes)
# ---------------------------------------------------------------------------

# v2.9 (harvest-7 audit-4 F3): the money/decimal alternative
# comes FIRST. With the word alternative first, "22.6" split
# into "22" + "6" and "1,200" into "1" + "200" — a CORRECT
# transcript then diffed against the script's intact decimal
# and produced major substituted+number_mismatch findings.
_TOKEN_RE = re.compile(r"\$?\d[\d,]*(?:\.\d+)?|[a-z0-9]+(?:['’][a-z]+)?")


def _tokens(text):
    return _TOKEN_RE.findall(text.lower().replace("’", "'"))


# --- ASR normalization (v2.7 G2 — the parked class new_2, vetted
# in runtime/external-llm-vetting-new-20261120.md). The E7 shots
# E7_46/E7_51/E7_53 parked 17 violations on number/currency forms
# the naive tokenizer could not equate ("2026" heard as "twenty
# twenty-six", "$8 million" vs "eight million"). The rules below
# are the vetted subset: R3's guarded abbreviation, R5
# contractions, R6 typed number tokens with strict readings, and
# the T1/T2 tripwires. R10's exclusions bind throughout: no
# homophone merges, no fuzzy name matching — the must-catch
# classes (wrong word / dropped negation / wrong name / wrong
# number) stay catchable, and the tripwires cannot be normalized
# away.

_UNITS = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4,
          "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
          "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13,
          "fourteen": 14, "fifteen": 15, "sixteen": 16,
          "seventeen": 17, "eighteen": 18, "nineteen": 19}
_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50,
         "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000,
           "billion": 1000000000}
_NEGATIONS = {"not", "no", "never", "none", "nor", "cannot"}


def _small(tokens, j):
    """A sub-100 number word group at j: (value, length)."""
    n = len(tokens)
    if j < n and tokens[j] in _TENS:
        v = _TENS[tokens[j]]
        if j + 1 < n and tokens[j + 1] in _UNITS \
                and _UNITS[tokens[j + 1]] < 10:
            return v + _UNITS[tokens[j + 1]], 2
        return v, 1
    if j < n and tokens[j] in _UNITS:
        return _UNITS[tokens[j]], 1
    return None, 0


def _number_run_all(tokens, i):
    """All readings of a number phrase at tokens[i], as a set of
    (value, length). Strict readings (R6): a cardinal parse
    (digit-headed runs consume following scale words) and, for
    word runs, a year parse (1100-2099 as two pairs). A phrase
    whose readings disagree is ambiguous — the caller resolves
    it against the other side or leaves it as words."""
    n = len(tokens)
    out = set()
    if re.fullmatch(r"\$?\d[\d,]*(?:\.\d+)?", tokens[i]):
        raw = tokens[i].lstrip("$").replace(",", "")
        value = float(raw) if "." in raw else int(raw)
        j = i + 1
        # v2.10 (harvest-8 F2): the spoken decimal — a digit
        # token with NO decimal part followed by "point" and a
        # digit-by-digit fraction ("3 point 5", "10 point
        # eight zero") is the same number as the script's
        # "3.5" / "10.80". The word-headed branch below has
        # always read "point"; the digit-headed branch stopped
        # at the integer, so a CORRECT transcript diffed as
        # num<3> + "point" + num<5> against num<3.5> and raised
        # substituted_words + number_mismatch majors. Fraction
        # tokens are single digits, as digits or unit words.
        if "." not in raw and j < n and tokens[j] == "point":
            frac, k = "", j + 1
            while k < n:
                t = tokens[k]
                if re.fullmatch(r"\d", t):
                    frac += t
                elif t in _UNITS and _UNITS[t] < 10:
                    frac += str(_UNITS[t])
                else:
                    break
                k += 1
            if frac:
                value = float(f"{value}.{frac}")
                j = k
        # Digit-headed scale continuation: "$8 million".
        while j < n and tokens[j] in _SCALES:
            value *= _SCALES[tokens[j]]
            j += 1
        out.add((value, j - i))
        return out
    if tokens[i] not in _UNITS and tokens[i] not in _TENS:
        return out
    a, la = _small(tokens, i)
    if a is not None and 11 <= a <= 99:
        b, lb = _small(tokens, i + la)
        if b is not None and 1100 <= a * 100 + b <= 2099:
            out.add((a * 100 + b, la + lb))
    total, cur, j, seen = 0, 0, i, False
    while j < n:
        t = tokens[j]
        if t in _UNITS:
            cur += _UNITS[t]
            j += 1
            seen = True
        elif t in _TENS:
            cur += _TENS[t]
            j += 1
            seen = True
        elif t == "hundred":
            cur = (cur or 1) * 100
            j += 1
            seen = True
        elif t in _SCALES:
            total += (cur or 1) * _SCALES[t]
            cur = 0
            j += 1
            seen = True
        elif t == "and" and seen and j + 1 < n \
                and (tokens[j + 1] in _UNITS or tokens[j + 1] in _TENS):
            j += 1  # 'and' inside a number, after a scale word
        elif t == "point" and seen and j + 1 < n \
                and tokens[j + 1] in _UNITS and _UNITS[tokens[j + 1]] < 10:
            frac, k = "", j + 1
            while k < n and tokens[k] in _UNITS \
                    and _UNITS[tokens[k]] < 10:
                frac += str(_UNITS[tokens[k]])
                k += 1
            value = float(f"{total + cur}.{frac}")
            # v2.9 (audit-4 F3): a scale word after the decimal
            # belongs to the number ("two point four billion"
            # is 2.4e9) — this branch used to return before
            # consuming it, so the word form read 2.4 with a
            # stray "billion" while the script's "$2.4 billion"
            # folded the scale: a major on a correct transcript.
            while k < n and tokens[k] in _SCALES:
                value *= _SCALES[tokens[k]]
                k += 1
            out.add((value, k - i))
            return out
        else:
            break
    if seen:
        out.add((total + cur, j - i))
    return out


def _normalize_tokens(text):
    """(tokens, ambiguous): contractions expanded (R5), the
    guarded 'No.' -> 'number' rewrite (R3), and number phrases
    collapsed to typed NUM tokens (R6). Money runs combine:
    NUM dollars [and NUM cents] becomes one decimal NUM.
    Ambiguous runs (cardinal vs year readings) stay as a
    placeholder plus their reading set, for joint resolution
    against the other side in diff_transcript."""
    text = text.lower().replace("’", "'")
    # v2.9 (harvest-7 audit-4 F4): the irregular contractions
    # first — the generic n't rule below turns "can't" into
    # "ca" + "not" and "won't" into "wo" + "not", stems that
    # match nothing and manufactured major negation_mismatch
    # findings on correct narration.
    text = re.sub(r"\bcan't\b", "cannot", text)
    text = re.sub(r"\bwon't\b", "will not", text)
    text = re.sub(r"\bshan't\b", "shall not", text)
    # v2.10 (harvest-8 F3): the subject+'s family — the rules
    # below expand n't/'re/'ve/'ll but left 's untouched, so
    # "It's" against the script's "It is" raised a
    # substituted_words major on a correct transcript. The map
    # is a fixed subject list, applied to the text before
    # tokenization; possessives ("Nixon's") are NOT in it and
    # stay single tokens on both sides, so a possessive can
    # never be normalized into (or out of) an equivalence.
    for _contr, _exp in (("it's", "it is"), ("that's", "that is"),
                         ("there's", "there is"),
                         ("here's", "here is"),
                         ("what's", "what is"),
                         ("who's", "who is"), ("he's", "he is"),
                         ("she's", "she is"), ("let's", "let us")):
        text = re.sub(rf"\b{_contr}\b", _exp, text)
    text = re.sub(r"n't\b", " not", text)
    text = re.sub(r"'re\b", " are", text)
    text = re.sub(r"'ve\b", " have", text)
    text = re.sub(r"'ll\b", " will", text)
    raw = _TOKEN_RE.findall(text)
    # R3: 'no' is 'number' only when a digit follows — an
    # unguarded expansion would delete a negation.
    raw = ["number" if t == "no" and k + 1 < len(raw)
           and re.fullmatch(r"\$?\d[\d,]*", raw[k + 1]) else t
           for k, t in enumerate(raw)]
    out, ambiguous = [], []
    # v2.9 (harvest-7 audit-3 #8): currency units are tracked
    # per side. The money combine below CONSUMES the unit
    # word into the NUM token, so "five dollars" and "five
    # pounds" used to normalize identically — a unit swap
    # was invisible. A leading $ is the dollar unit.
    units = {}
    i = 0
    while i < len(raw):
        readings = _number_run_all(raw, i)
        if not readings:
            out.append(raw[i])
            i += 1
            continue
        lengths = {ln for _, ln in readings}
        length = max(lengths)
        values = {v for v, ln in readings if ln == length}
        j = i + length
        dollar_sign = raw[i].startswith("$")
        if dollar_sign:
            units["dollars"] = units.get("dollars", 0) + 1
        # Money: NUM dollars [and NUM cents] -> one decimal NUM.
        if len(values) == 1 and j < len(raw) \
                and raw[j] in ("dollars", "pounds", "euros"):
            if not dollar_sign:
                units[raw[j]] = units.get(raw[j], 0) + 1
            value = next(iter(values))
            k = j + 1
            if k + 2 < len(raw) and raw[k] == "and":
                r2 = _number_run_all(raw, k + 1)
                r2 = {(v, ln) for v, ln in r2
                      if k + 1 + ln < len(raw)
                      and raw[k + 1 + ln] == "cents"}
                if r2:
                    cents, ln2 = next(iter(r2))
                    value = value + cents / 100.0
                    k = k + 1 + ln2 + 1
            out.append(f"num<{value:g}>")
            i = k
            continue
        if len(values) == 1:
            out.append(f"num<{next(iter(values)):g}>")
        else:
            ambiguous.append((len(out), values))
            out.append(f"num<?{len(ambiguous) - 1}>")
        i = j
    return out, ambiguous, units


def diff_transcript(script_text, transcript_text):
    """Word-level diff of the locked script vs the model's transcript.

    Both sides pass through the new_2 normalization first
    (v2.7 G2), so pure form differences (number words vs
    digits, year readings, contractions, currency units) no
    longer surface as substitutions. What remains is content:
    dropped/added/substituted words, plus the unsuppressible
    T1/T2 tripwires — a negation-count or number-multiset
    difference is a major finding even when the diff itself
    aligns. This is a flagger feeding review, not a judge —
    the pipeline's ASR word-match remains the strict gate.
    """
    script_tokens, s_amb, s_units = _normalize_tokens(script_text)
    heard_tokens, h_amb, h_units = _normalize_tokens(transcript_text)
    # Joint resolution of ambiguous number readings (R6's
    # hunk-level equivalence): a reading survives only when the
    # other side can mean the same value — as a definite number
    # or through one of its own ambiguous readings. Exactly one
    # shared reading pins the token; anything else stays a
    # placeholder and surfaces in the diff on its own.
    def _resolve(tokens, amb, other_tokens, other_amb):
        other_values = {t for t in other_tokens
                        if t.startswith("num<") and "?" not in t}
        other_readings = set()
        for _, vals in other_amb:
            other_readings |= vals
        for idx, values in amb:
            shared = {v for v in values
                      if f"num<{v:g}>" in other_values
                      or v in other_readings}
            if len(shared) == 1:
                tokens[idx] = f"num<{next(iter(shared)):g}>"
    _resolve(script_tokens, s_amb, heard_tokens, h_amb)
    _resolve(heard_tokens, h_amb, script_tokens, s_amb)
    findings = []
    matcher = difflib.SequenceMatcher(a=script_tokens, b=heard_tokens, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        script_span = " ".join(script_tokens[i1:i2])
        heard_span = " ".join(heard_tokens[j1:j2])
        context = " ".join(script_tokens[max(0, i1 - 6):i1])
        if tag == "delete":
            kind, desc = "dropped_words", f"Script words missing from the narration: '{script_span}' (after '…{context}')"
        elif tag == "insert":
            kind, desc = "added_words", f"Narration adds words not in the script: '{heard_span}' (after '…{context}')"
        else:
            kind, desc = "substituted_words", f"Script '{script_span}' is heard as '{heard_span}' (after '…{context}')"
        severity = "major" if max(i2 - i1, j2 - j1) >= 2 else "minor"
        findings.append({
            "type": kind, "severity": severity, "timestamp": "", "location": "audio",
            "description": desc, "evidence": f"script: '{script_span}' | heard: '{heard_span}'",
        })
    # Tripwires (new_2 T1/T2): unsuppressible — they run on the
    # normalized streams and fire even if the diff above aligned
    # everything, so no normalization rule can hide a dropped
    # negation or a changed number.
    from collections import Counter
    s_neg = Counter(t for t in script_tokens if t in _NEGATIONS)
    h_neg = Counter(t for t in heard_tokens if t in _NEGATIONS)
    if s_neg != h_neg:
        findings.append({
            "type": "negation_mismatch", "severity": "major", "timestamp": "",
            "location": "audio",
            "description": f"Negation counts differ — script {dict(s_neg)} vs heard {dict(h_neg)}; a dropped or added negation changes the claim",
            "evidence": f"script negations: {dict(s_neg)} | heard: {dict(h_neg)}",
        })
    s_num = Counter(t for t in script_tokens
                    if t.startswith("num<") and "?" not in t)
    h_num = Counter(t for t in heard_tokens
                    if t.startswith("num<") and "?" not in t)
    if s_num != h_num:
        findings.append({
            "type": "number_mismatch", "severity": "major", "timestamp": "",
            "location": "audio",
            "description": f"Number values differ — script {sorted(s_num)} vs heard {sorted(h_num)}",
            "evidence": f"script numbers: {sorted(s_num.elements())} | heard: {sorted(h_num.elements())}",
        })
    # v2.9 (audit-3 #8): the two erasures the definite-number
    # tripwire cannot see. (a) Currency units: consumed into
    # the NUM token, so they are compared as their own
    # multiset — "five dollars" vs "five pounds" differs.
    # (b) Ambiguous numbers: year-style phrases ("nineteen
    # seventy-one" vs "nineteen seventy-two") stay unresolved
    # placeholders on BOTH sides and were excluded above; the
    # multiset of their reading-set signatures is compared,
    # so a changed year trips even though neither side ever
    # resolved to a definite value.
    if s_units != h_units:
        findings.append({
            "type": "currency_mismatch", "severity": "major", "timestamp": "",
            "location": "audio",
            "description": f"Currency units differ — script {s_units} vs heard {h_units}; a swapped unit changes the claim",
            "evidence": f"script units: {s_units} | heard: {h_units}",
        })

    def _amb_sigs(tokens, amb):
        return Counter(frozenset(vals) for idx, vals in amb
                       if tokens[idx].startswith("num<?"))
    s_sig, h_sig = _amb_sigs(script_tokens, s_amb), \
        _amb_sigs(heard_tokens, h_amb)
    if s_sig != h_sig:
        findings.append({
            "type": "number_mismatch", "severity": "major", "timestamp": "",
            "location": "audio",
            "description": "Ambiguous (year-style) number readings differ between script and narration",
            "evidence": f"script readings: {[sorted(s) for s in s_sig.elements()]} | heard: {[sorted(s) for s in h_sig.elements()]}",
        })
    return findings


# ---------------------------------------------------------------------------
# Passes. Each returns a pass record dict; each spends exactly 1 request.
# ---------------------------------------------------------------------------

def _findings_pass(send, key, model, parts, counter, what):
    result, _raw = generate_json(send, key, model, parts, FINDINGS_SCHEMA, counter, what)
    # v2.9 (harvest-7 audit-5 G1/G2/G3): a reply with no
    # "findings" key used to default to an empty list — a
    # PASS manufactured from silence; findings: null crashed
    # with an uncaught TypeError and no report; and a
    # severity spelled "critical" or "Major" matched nothing
    # in verdict_for and passed. All three are now QCError
    # (the pass records INCOMPLETE, exit 3), and severities
    # are normalized to the canonical lowercase vocabulary.
    if not isinstance(result, dict) \
            or not isinstance(result.get("findings"), list):
        raise QCError(
            f"{what}: the model's reply carries no findings "
            f"list — a reply without findings is a failed "
            f"pass, not a clean one (v2.9, audit-5 G1/G3)")
    findings = []
    for item in result["findings"]:
        if not isinstance(item, dict):
            raise QCError(
                f"{what}: a finding is not an object: "
                f"{item!r} (v2.9, audit-5 G3)")
        severity = str(item.get("severity", "info")) \
            .strip().lower()
        if severity not in ("blocker", "major", "minor", "info"):
            raise QCError(
                f"{what}: unknown severity "
                f"{item.get('severity')!r} — not in the "
                f"canonical vocabulary (blocker/major/minor/"
                f"info); refusing to guess its weight "
                f"(v2.9, audit-5 G2)")
        findings.append({
            "type": str(item.get("type", "other")),
            "severity": severity,
            "timestamp": str(item.get("timestamp", "")),
            "location": str(item.get("location", "")),
            "description": str(item.get("description", "")),
            "evidence": str(item.get("evidence", "")),
        })
    return findings, str(result.get("summary", ""))


def _shift_timestamp(ts, offset_s):
    """Shift an 'M:SS' / 'MM:SS' / '123s' timestamp by the
    window offset; anything else is returned unchanged.
    A bare number is seconds and shifts too (v2.7 fix round 1,
    harvest-7 N4): '59' with offset 30 is '1:29' — leaving it
    unshifted planted the finding at the wrong episode time."""
    m = re.fullmatch(r"(\d+):(\d{2})", ts or "")
    if m:
        total = int(m.group(1)) * 60 + int(m.group(2)) + offset_s
        return f"{int(total // 60)}:{int(total % 60):02d}"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)s", ts or "")
    if m:
        return f"{float(m.group(1)) + offset_s:g}s"
    m = re.fullmatch(r"(\d+(?:\.\d+)?)", ts or "")
    if m:
        total = float(m.group(1)) + offset_s
        return f"{int(total // 60)}:{int(total % 60):02d}"
    return ts


def run_video_pass(send, key, video_fileinfo, model, media_resolution="MEDIA_RESOLUTION_HIGH",
                   window=None):
    counter = [0]
    if window is None:
        parts = [file_part(video_fileinfo, media_resolution=media_resolution, fps=1),
                 {"text": VIDEO_PROMPT}]
        findings, summary = _findings_pass(send, key, model, parts, counter, "video pass")
        return {"name": "video", "model": model, "status": "ok", "requests": counter[0],
                "findings": findings, "summary": summary}
    # Sliced re-review (v2.7 G1): one request per window, the
    # file part carries the slice offsets, and every finding is
    # bound to its window (location prefix + shifted timestamp).
    start_s, end_s = window
    prompt = (f"You are reviewing ONLY the slice from {start_s}s to {end_s}s "
              f"of the episode (the file part is sliced to it). Report "
              f"timestamps within the slice; they are shifted to episode "
              f"time for you.\n\n" + VIDEO_PROMPT)
    parts = [file_part(video_fileinfo, media_resolution=media_resolution, fps=1,
                       start_s=start_s, end_s=end_s),
             {"text": prompt}]
    findings, summary = _findings_pass(send, key, model, parts, counter,
                                       f"video pass slice {start_s}-{end_s}")
    for f in findings:
        f["timestamp"] = _shift_timestamp(f.get("timestamp", ""), start_s)
        f["location"] = f"window {start_s}s-{end_s}s" + (
            f" · {f['location']}" if f.get("location") else "")
    return {"name": "video", "model": model, "status": "ok", "requests": counter[0],
            "window": {"start_s": start_s, "end_s": end_s},
            "findings": findings, "summary": summary}


def run_audio_pass(send, key, audio_fileinfo, script_text, model):
    counter = [0]
    parts = [file_part(audio_fileinfo, media_resolution=None), {"text": AUDIO_PROMPT}]
    result, _raw = generate_json(send, key, model, parts, TRANSCRIPT_SCHEMA, counter, "audio pass")
    transcript = str(result.get("transcript", ""))
    heard_count, script_count = len(_tokens(transcript)), len(_tokens(script_text))
    if heard_count < 10 and heard_count * 4 < script_count:
        raise QCError(
            f"audio pass returned a near-empty transcript ({heard_count} tokens vs script {script_count}); "
            "treating the pass as failed")
    findings = diff_transcript(script_text, transcript)
    summary = (f"Model transcript: {len(_tokens(transcript))} tokens vs script {len(_tokens(script_text))} tokens; "
               f"local diff produced {len(findings)} finding(s).")
    return {"name": "audio", "model": model, "status": "ok", "requests": counter[0],
            "findings": findings, "summary": summary}


def run_stills_pass(send, key, stills, model):
    """stills: list of (label, path, context_note). One batched request."""
    counter = [0]
    parts = [{"text": STILLS_INTRO}]
    for idx, (label, path, note) in enumerate(stills, start=1):
        header = f"IMAGE {idx}: {label}"
        if note:
            header += f"\nContext: {note}"
        parts.append({"text": header})
        parts.append(inline_image_part(path))
    parts.append({"text": "Now report the findings for all images above as one JSON object."})
    findings, summary = _findings_pass(send, key, model, parts, counter, "stills pass")
    return {"name": "stills", "model": model, "status": "ok", "requests": counter[0],
            "findings": findings, "summary": summary}


def run_text_pass(send, key, script_text, sources, model):
    """sources: list of (label, text). Closed corpus only — no grounding."""
    counter = [0]
    chunks = [TEXT_PROMPT_HEAD, "\n\n=== SCRIPT ===\n" + script_text]
    for label, text in sources:
        chunks.append(f"\n\n=== SOURCE: {label} ===\n" + text)
    parts = [{"text": "".join(chunks)}]
    findings, summary = _findings_pass(send, key, model, parts, counter, "text pass")
    return {"name": "text", "model": model, "status": "ok", "requests": counter[0],
            "findings": findings, "summary": summary}


# ---------------------------------------------------------------------------
# Plan / orchestration
# ---------------------------------------------------------------------------

def collect_stills(still_paths, thumbnail_paths):
    stills = []
    for raw in list(still_paths) + list(thumbnail_paths):
        path = Path(raw)
        note = ""
        sidecar = path.with_suffix(".txt")
        if sidecar.exists():
            note = sidecar.read_text(encoding="utf-8").strip()
        kind = "thumbnail" if raw in thumbnail_paths else "still"
        stills.append((f"{kind}:{path.name}", path, note))
    return stills


def build_plan(args):
    """The exact passes a run would execute. One generate request each."""
    plan = []
    if args.video:
        windows = parse_windows(getattr(args, "windows", ""))
        plan.append({"name": "video", "model": args.model_video,
                     "requests": len(windows) if windows else 1,
                     "input": f"Files API upload of {args.video}"
                              + (f" — sliced re-review over windows {windows}" if windows else "")})
        plan.append({"name": "audio", "model": args.model_routine, "requests": 1,
                     "input": f"narration transcript vs locked script ({args.script})"})
    elif args.audio:
        plan.append({"name": "audio", "model": args.model_routine, "requests": 1,
                     "input": f"Files API upload of {args.audio} vs locked script ({args.script})"})
    stills = collect_stills(args.stills or [], args.thumbnails or [])
    if stills:
        plan.append({"name": "stills", "model": args.model_routine, "requests": 1,
                     "input": f"{len(stills)} image(s) inline in one request"})
    if args.sources:
        plan.append({"name": "text", "model": args.model_routine, "requests": 1,
                     "input": f"script vs {len(args.sources)} provided source(s), closed corpus"})
    selected = set(args.passes.split(",")) if args.passes else None
    if selected:
        plan = [p for p in plan if p["name"] in selected]
    return plan


def verdict_for(pass_records):
    if any(p["status"] in ("error", "rate_limited") for p in pass_records):
        return "INCOMPLETE"
    severities = {f["severity"] for p in pass_records for f in p.get("findings", [])}
    if severities & {"blocker", "major"}:
        return "FAIL"
    if severities & {"minor", "info"}:
        return "REVIEW"
    # v2.9 (harvest-7 audit-2 F6): a windowed (sliced) run
    # used to return a plain PASS, indistinguishable from a
    # full-film review. A clean windowed run is PARTIAL —
    # the windows were clean; the film was not reviewed.
    if any("window" in p for p in pass_records):
        return "PARTIAL"
    return "PASS"


def run_qc(args, send, key):
    plan = build_plan(args)
    total = sum(p["requests"] for p in plan)
    if total > args.budget:
        raise QCError(f"plan needs {total} generate requests but --budget is {args.budget}; refusing before any request")
    if not plan:
        raise QCError("nothing to do: provide --video and/or --stills/--thumbnails and/or --sources")
    names = {p["name"] for p in plan}
    if ("audio" in names or "text" in names) and not args.script:
        raise QCError("--script (the locked narration) is required for the audio/text passes")
    if "audio" in names and not (args.video or args.audio):
        raise QCError("the audio pass needs --video or --audio")

    script_text = ""
    if names & {"audio", "text"}:
        try:
            script_text = Path(args.script).read_text(encoding="utf-8")
        except OSError as exc:
            raise QCError(f"cannot read the locked script {args.script}: {exc}") from exc
    records = []
    uploads = {}

    def get_fileinfo(path):
        path = Path(path)
        if path not in uploads:
            info = files_upload(send, key, path)
            uploads[path] = files_wait_active(send, key, info)
        return uploads[path]

    runners = {}
    if "video" in names:
        resolution = None if args.media_resolution == "default" else "MEDIA_RESOLUTION_HIGH"
        windows = parse_windows(getattr(args, "windows", ""))
        if windows:
            runners["video"] = lambda: [
                run_video_pass(send, key, get_fileinfo(args.video),
                               args.model_video, media_resolution=resolution,
                               window=w)
                for w in windows]
        else:
            runners["video"] = lambda: run_video_pass(
                send, key, get_fileinfo(args.video), args.model_video, media_resolution=resolution)
    if "audio" in names:
        audio_source = args.audio or args.video
        runners["audio"] = lambda: run_audio_pass(send, key, get_fileinfo(audio_source), script_text, args.model_routine)
    if "stills" in names:
        stills = collect_stills(args.stills or [], args.thumbnails or [])
        runners["stills"] = lambda: run_stills_pass(send, key, stills, args.model_routine)
    if "text" in names:
        sources = [(str(Path(s).name), Path(s).read_text(encoding="utf-8")) for s in args.sources]
        runners["text"] = lambda: run_text_pass(send, key, script_text, sources, args.model_routine)

    for entry in plan:
        name = entry["name"]
        try:
            result = runners[name]()
            records.extend(result if isinstance(result, list) else [result])
        except RateLimitStop as exc:
            records.append({"name": name, "model": entry["model"], "status": "rate_limited",
                            "requests": 0, "findings": [], "summary": str(exc)})
            break
        except (QCError, OSError) as exc:
            records.append({"name": name, "model": entry["model"], "status": "error",
                            "requests": 0, "findings": [], "summary": str(exc)})

    report = {
        "tool": "gemini_qc",
        "episode": args.episode or "",
        "budget": {"planned_requests": total, "budget": args.budget,
                   "used_requests": sum(p.get("requests", 0) for p in records)},
        "passes": records,
        "verdict": verdict_for(records),
    }
    return report


def exit_code_for(report):
    if report["verdict"] == "FAIL":
        return EXIT_FAIL
    if report["verdict"] == "INCOMPLETE":
        return EXIT_INCOMPLETE
    return EXIT_OK


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def build_parser():
    parser = argparse.ArgumentParser(
        prog="gemini_qc",
        description="Gemini machine QC for a finished episode (see module docstring).")
    sub = parser.add_subparsers(dest="command", required=True)

    def add_common(p):
        p.add_argument("--episode", default="", help="episode label written into the report")
        p.add_argument("--video", default="", help="episode video file (video + audio passes)")
        p.add_argument("--audio", default="", help="narration audio file (audio pass; overrides the video's audio)")
        p.add_argument("--script", default="", help="locked narration script (audio + text passes)")
        p.add_argument("--sources", nargs="*", default=[], help="provided source files for the text pass (closed corpus)")
        p.add_argument("--stills", nargs="*", default=[], help="extracted still images for the stills pass (.txt sidecar = context note)")
        p.add_argument("--thumbnails", nargs="*", default=[], help="thumbnail images, batched into the stills pass")
        p.add_argument("--passes", default="", help="comma list to run only some passes: video,audio,stills,text")
        p.add_argument("--windows", default="", help="video pass only: comma list of START-END second ranges (e.g. '12.5-40,90-120') — a sliced re-review over the changed windows (v2.7 G1); each window is one request against the budget; first full reviews omit it and stay whole-file")
        p.add_argument("--model-video", default=MODEL_QUALITY, help=f"video pass model (default {MODEL_QUALITY})")
        p.add_argument("--media-resolution", choices=["high", "default"], default="high",
                       help="video pass media resolution (default high; 'default' omits the field, "
                            "~1/3 the tokens, weaker on fine text)")
        p.add_argument("--model-routine", default=MODEL_ROUTINE, help=f"routine passes model (default {MODEL_ROUTINE})")
        p.add_argument("--budget", type=int, default=DEFAULT_BUDGET,
                       help=f"max generate requests this run may send (default {DEFAULT_BUDGET})")

    p = sub.add_parser("plan", help="offline: print the requests a run would make (no key, no network)")
    add_common(p)

    p = sub.add_parser("run", help="execute the QC passes and emit the JSON report")
    add_common(p)
    p.add_argument("--key-file", default=str(DEFAULT_KEY_FILE), help="protected API key file (never printed)")
    p.add_argument("--out", default="", help="also write the JSON report to this path")
    return parser


def main(argv=None, send=None):
    args = build_parser().parse_args(argv)
    if args.command == "plan":
        plan = build_plan(args)
        total = sum(p["requests"] for p in plan)
        for entry in plan:
            print(f"{entry['name']:7s} {entry['model']:22s} {entry['requests']} request  <- {entry['input']}")
        print(f"total: {total} generate request(s); budget: {args.budget}")
        if total > args.budget:
            print("OVER BUDGET: a run would refuse before sending anything", file=sys.stderr)
            return EXIT_USAGE
        return EXIT_OK
    # run
    send = send or http_send
    try:
        key = read_api_key(args.key_file)
        report = run_qc(args, send, key)
    except QCError as exc:
        print(f"gemini_qc: {exc}", file=sys.stderr)
        return EXIT_USAGE
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return exit_code_for(report)


if __name__ == "__main__":
    raise SystemExit(main())
