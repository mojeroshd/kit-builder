#!/usr/bin/env python3
"""sample_windows — the ONE implementation of the D12 sample
windows (programme items (e)+(m), 2026-12-05).

Until this module the window calculation existed twice: every
episode's sample builder carried a hand-written window plan
(E14's was a frame table typed into build_samples_e14.py,
cured once by a refused seal — 7 D12 violations), and the
seal (episode_state._d12_machine_errors) re-checked the
declared windows against its own inline property code. The
two could disagree, and did: the first E14 cut's middle
window did not cover the episode midpoint and its end window
did not end at the episode end.

This module is the single source both sides call:

- the sample builder (build_samples.py) cuts exactly
  ``compute_windows``' output;
- the seal recomputes the windows from the cue spans the
  completion manifest records and compares them against the
  manifest's and the record's declared windows
  (``validate_windows`` with spans).

The rule (docs/STAGE_RULES.md, D12): three 20-second
excerpts at 960x540, 30 fps — the first 20 seconds of the
episode; one window inside the middle third, its edges
snapped to measured cue boundaries, covering the episode
midpoint, no sentence cut at either seam; the final window
ending at the episode end and including the EndCard. The
beginning and end windows are frame-exact by construction
(the first / last 20 seconds); only the middle window needs
the cue snap, because it is the one a hand plan can place
mid-sentence (the E14 cure, recorded in its builder: both
edges snapped to cue boundaries, the start the first frame
of the shot carrying the first whole cue, the end that cue
run's last frame).

Exit vocabulary (for the CLI wrappers): 0 OK, 1 FAIL,
3 INCOMPLETE — this module itself only raises ValueError on
malformed inputs and returns error lists from validate.
"""

import hashlib
import json
import subprocess
from pathlib import Path

# The D12 sample shape (docs/STAGE_RULES.md, D12). episode_state
# re-exports these as its D12_SAMPLE_* constants so the seal and
# the builder can never carry two copies of the numbers.
SAMPLE_WIDTH = 960
SAMPLE_HEIGHT = 540
SAMPLE_FPS = 30
EXCERPT_S = 20.0
WINDOW_COUNT = 3
LABELS = ('beginning', 'middle', 'end')
# The seal's standing tolerance for every window comparison
# (frame quantisation at 30 fps is 0.033 s; E14's sealed
# windows sit within 0.01 s of the cue boundaries they name).
TOLERANCE_S = 0.6

MANIFEST_SCHEMA = 'timeledger.samples-completion-manifest.v1'


def sha256_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def probe_media(path):
    """ffprobe a media file: dict with width, height, fps,
    frames (video stream) and duration_s (format), or None
    when the probe cannot run. The one probe implementation:
    episode_state's D12 measurement delegates here."""
    try:
        r = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0',
             '-show_entries',
             'stream=width,height,avg_frame_rate,nb_frames',
             '-show_entries', 'format=duration',
             '-of', 'json', str(path)],
            capture_output=True, text=True, timeout=60)
        doc = json.loads(r.stdout)
        streams = doc.get('streams') or []
        st = streams[0]
        num, _, den = str(st['avg_frame_rate']).partition('/')
        fps = float(num) / float(den or 1)
        frames = st.get('nb_frames')
        return {'width': int(st['width']),
                'height': int(st['height']),
                'fps': fps,
                'frames': int(frames) if frames is not None
                else None,
                'duration_s': float(doc['format']['duration'])}
    except (OSError, ValueError, KeyError, IndexError,
            subprocess.SubprocessError):
        return None


def cue_boundaries(spans):
    """The sorted unique boundary times of a cue-span list
    (each span a dict with numeric span_start < span_end —
    the shape episode_build.build_cue_spans emits and the
    per-episode cues.json files carry). Raises ValueError on
    a malformed span: a window computed from bad cues is a
    wrong window, never a default."""
    out = set()
    for span in spans:
        if not isinstance(span, dict):
            raise ValueError('cue span is not an object: '
                             + repr(span)[:80])
        start, end = span.get('span_start'), span.get('span_end')
        if not isinstance(start, (int, float)) \
                or not isinstance(end, (int, float)) \
                or isinstance(start, bool) or isinstance(end, bool) \
                or not end > start:
            raise ValueError('cue span carries no numeric '
                             'span_start < span_end: '
                             + repr(span)[:80])
        out.add(float(start))
        out.add(float(end))
    return sorted(out)


def compute_windows(episode_duration_s, spans,
                    excerpt_s=EXCERPT_S):
    """The three D12 windows for an episode of
    `episode_duration_s` seconds whose narration cue spans
    are `spans` ([{span_start, span_end, ...}]).

    Returns [{'label', 'start_s', 'end_s'} x3] in rule
    order. Raises ValueError when the episode is too short
    for three excerpts or the spans are malformed — the
    builder fails closed rather than inventing a window.
    """
    total = float(episode_duration_s)
    if not total > 3 * excerpt_s:
        raise ValueError(
            f'episode duration {total:.3f}s cannot carry '
            f'three {excerpt_s:.0f}-second samples')
    bounds = cue_boundaries(spans)
    mid = total / 2.0
    # Middle window: the start is the largest cue boundary at
    # or before (midpoint - half the excerpt) — the window
    # then runs forward over whole cues; the end is the
    # smallest cue boundary at or after start + excerpt.
    # With no boundary on a side (a single unbroken cue), the
    # unsnapped midpoint-centred edge stands.
    start_target = mid - excerpt_s / 2.0
    start = max((b for b in bounds if b <= start_target),
                default=start_target)
    end = min((b for b in bounds if b >= start + excerpt_s),
              default=start + excerpt_s)
    return [
        {'label': 'beginning', 'start_s': 0.0,
         'end_s': float(excerpt_s)},
        {'label': 'middle', 'start_s': float(start),
         'end_s': float(end)},
        {'label': 'end', 'start_s': total - excerpt_s,
         'end_s': total},
    ]


def _close(a, b, tol=TOLERANCE_S):
    return abs(a - b) <= tol


def validate_windows(windows, episode_duration_s, spans=None):
    """Judge declared `windows` against the D12 rule for an
    episode of `episode_duration_s` seconds. Returns a list
    of error strings (empty = the windows stand).

    With `spans` given, the windows are judged against the
    BUILDER'S contract and nothing else: a window stands
    iff it equals what compute_windows derives from the
    same cue spans (edges within TOLERANCE_S). The shape
    properties are NOT re-judged on this path — the middle
    window's length FOLLOWS from the cue snap (a long
    unbroken cue straddling its end makes it longer than
    EXCERPT_S; E15's middle window is 28.71 s over cue
    E15_069), so demanding exactly EXCERPT_S here made the
    seal refuse the builder's own sanctioned output, a
    contradiction no episode content could satisfy
    (2026-12-06). A hand-placed window still refuses: any
    edge that disagrees with the recomputation — including
    an edge that cuts a cue mid-sentence — fails the
    equality check below. Without spans only the shape
    properties are judged (the pre-manifest era's records
    bind no cues in the packet; episode_state keeps its
    historical property checks for those and calls this
    function only on the manifest path).
    """
    total = float(episode_duration_s)
    errors = []
    if not isinstance(windows, list) or len(windows) != WINDOW_COUNT:
        return ['the windows are not exactly three excerpts']
    norm = []
    for i, w in enumerate(windows):
        if not isinstance(w, dict) \
                or not isinstance(w.get('start_s'), (int, float)) \
                or not isinstance(w.get('end_s'), (int, float)):
            return [f'excerpt {i + 1} carries no numeric '
                    f'start_s/end_s']
        norm.append((float(w['start_s']), float(w['end_s'])))
    if spans is not None:
        try:
            want = compute_windows(total, spans)
        except ValueError as exc:
            return ['the recorded cue spans cannot '
                    'recompute the windows: ' + str(exc)]
        for i, (w, got) in enumerate(zip(want, norm)):
            if not _close(got[0], w['start_s']) \
                    or not _close(got[1], w['end_s']):
                errors.append(
                    f'excerpt {i + 1} is declared '
                    f'{got[0]:.3f}-{got[1]:.3f}s but the '
                    f'shared window implementation computes '
                    f"{w['start_s']:.3f}-{w['end_s']:.3f}s "
                    f'from the recorded cues — the windows '
                    f'must come from the one implementation, '
                    f'not a hand plan')
        return errors
    for i, (start, end) in enumerate(norm):
        if not _close(end - start, EXCERPT_S):
            errors.append(
                f'excerpt {i + 1} spans {end - start:.2f}s, '
                f'not a {EXCERPT_S:.0f}-second sample')
    if not _close(norm[0][0], 0.0):
        errors.append('the first excerpt does not start at '
                      'the beginning of the episode')
    if not _close(norm[-1][1], total):
        errors.append('the last excerpt does not end at the '
                      'end of the episode')
    mid = total / 2.0
    m_start, m_end = norm[1]
    if not (m_start - TOLERANCE_S <= mid <= m_end + TOLERANCE_S):
        errors.append('the middle excerpt does not cover '
                      'the middle of the episode')
    third = total / 3.0
    if m_start < third - TOLERANCE_S \
            or m_end > 2 * third + TOLERANCE_S:
        errors.append('the middle excerpt is not inside '
                      'the middle third of the episode')
    return errors


def input_identity(payload):
    """The output identity of a sample build: the SHA-256
    of the canonical JSON of everything the samples file is
    a function of — the input hashes, the computed windows
    and the encode parameters (the caller assembles the
    payload; build_samples assembles it from the manifest's
    own fields). A changed input changes the identity, and
    consumption refuses a published set whose recorded
    identity does not recompute from the live inputs."""
    raw = json.dumps(payload, sort_keys=True,
                     ensure_ascii=False).encode('utf-8')
    return sha256_bytes(raw)


def module_sha256():
    """This module's own SHA-256 — the toolchain half of a
    build's identity, so a toolchain change makes every
    previously published set stale by construction."""
    return sha256_file(Path(__file__))
