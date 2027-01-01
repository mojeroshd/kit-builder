#!/usr/bin/env python3
"""FROZEN FORMAT — the MUSIC BED PICK: which bank track an
episode's mix uses, chosen per episode from the channel bank
(owner order 2026-12-06, in force from Episode 16).

Episodes 1–15 all shipped with the same bed — EBB's "Density
& Time" — because the bank's other eight tracks were never
migrated out of the Studio release (the 2026-12-05 migration
brought only EBB into kit-builder; see assets/music/README.md
and DECISIONS 2026-12-07). The owner placed nine YouTube
Audio Library tracks in the bank so the videos would NOT all
sound the same, and ordered them used at random. Four
tracks remain in the bank (owner order 2026-12-24 removed
CAVERNS and Hostile Planet). The tracks
live in this repo's `music-bank-v1` release, outside the
main code tree (owner 2026-12-12); only the registry
(SHA256SUMS), manifest, terms and README stay in
TOOLCHAIN/FROZEN_FORMAT_V1/assets/music/. This module is
the pick the episode mix step consumes: it draws from the
registry, fetches the chosen track from the release when
it is not on disk, and hash-verifies it before any pick.

The contract:

  * The bank's own SHA256SUMS is the registry and the
    rotation set. The chosen track must hash to its recorded
    value before the pick is made; a missing chosen track is
    fetched from the release and then verified, and an
    altered track is a hard failure, never a silent drop
    from the rotation.
  * The pick is seeded by the episode id
    (random.Random("music-bed:<episode>")): the SAME episode
    always picks the SAME track, so a mix rebuilt in a fix
    round keeps its music, while different episodes draw
    independently across the four. It is a recorded pick,
    not a dice roll at render time.
  * The mix build records the returned dict in its
    mix-record.json (the "music_pick" field, beside the
    human-readable "bed" line), so the sealed mix states
    which track it used and the bytes' hash.

This module PICKS and builds the bed stem. Levels are
untouched: the bed still runs at the approved REL -13.83 dB
recipe (src/deliverable-spec.json group `music`, enforced by
tools/small_speaker_check.py). The built bed fades in over
14 frames, crossfades 0.75 s between rotation tracks and
fades out over 2.75 s; those windows are recorded on the
bed record and excluded from the level and balance
measurements (see build_bed).

Music in acts (broadcast standard, owner 2026-12-31, from the
episode music_acts reads): the bed is shaped into 3-4 acts in
fixed order -- `hook`, the analytical `build`, optional
pre-failure `tension`, and a deliberate low or silent `breath`
on the casualties/closing -- declared as the shotlist's
`music_acts` and validated by `validate_acts`. `build_bed(...,
acts=...)` applies one gain automation (`act_volume_filter`,
1.5 s ramps between acts) before the edges; the level and the
REL balance are measured on the non-breath body, so the approved
ratio is unchanged.

Usage:
  python3 tools/music_bed.py --episode E16 [--bank DIR]
                              [--out O]
Writes the pick record as JSON (to --out, else stdout).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import urllib.request
from pathlib import Path

BANK_REL = "TOOLCHAIN/FROZEN_FORMAT_V1/assets/music"
DEFAULT_BANK = Path(__file__).resolve().parents[1] / "assets" \
    / "music"
DEFAULT_SPEC = Path(__file__).resolve().parents[1] / "src" \
    / "deliverable-spec.json"
RELEASE_TAG = "music-bank-v1"
RELEASE_BASE = ("https://github.com/mojeroshd/kit-builder"
                f"/releases/download/{RELEASE_TAG}")
class MusicBedError(Exception):
    """The bank does not verify; no pick may be made."""

def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()

def _registry(bank: Path) -> dict:
    """{filename: sha256} for the .mp3 entries of the bank's
    own SHA256SUMS — the bank's record of what it holds."""
    sums = bank / "SHA256SUMS"
    if not sums.is_file():
        raise MusicBedError(f"bank has no SHA256SUMS: {bank}")
    out = {}
    for line in sums.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        sha, _, name = line.partition(" ")
        name = name.strip().lstrip("*")
        if name.endswith(".mp3"):
            out[name] = sha.strip()
    if not out:
        raise MusicBedError(
            f"bank SHA256SUMS names no .mp3 tracks: {sums}")
    return out

def _display_names(bank: Path) -> dict:
    """{filename: "Artist - Title"} from the bank manifest's
    original filenames (the upload-safe bank names flatten
    the spaces); falls back to the filename stem."""
    manifest = bank / "asset-bank-manifest.json"
    names = {}
    if manifest.is_file():
        data = json.loads(manifest.read_text(encoding="utf-8"))
        for asset in data.get("assets", []):
            if asset.get("kind") == "music":
                original = asset.get("original_filename") or ""
                if original.endswith(".mp3"):
                    original = original[:-4]
                if original:
                    names[asset["filename"]] = original
    return names

def verified_tracks(bank: Path, fetch: bool = True) -> list:
    """Every track the bank's SHA256SUMS names, verified
    against its recorded hash, sorted by filename. A track
    missing on disk is fetched from the music-bank release
    first (fetch=True, the default — a fresh clone holds no
    tracks, so refusing on absence broke every mix build
    that asked for the whole bank); with fetch=False a
    missing track raises. An altered track always raises:
    fetched or present, bytes that do not hash to the
    registry value are never returned."""
    registry = _registry(bank)
    names = _display_names(bank)
    tracks = []
    for filename in sorted(registry):
        path = bank / filename
        if not path.is_file():
            if not fetch:
                raise MusicBedError(
                    f"bank track missing: {filename} (named "
                    f"by SHA256SUMS in {bank}; fetch disabled)")
            path = _fetch(filename, bank)
        digest = _sha256(path)
        if digest != registry[filename]:
            raise MusicBedError(
                f"bank track hash mismatch: {filename} — "
                f"SHA256SUMS records {registry[filename]}, "
                f"the bytes hash to {digest}; refusing to "
                f"pick from an unverified bank")
        tracks.append({"file": filename,
                       "name": names.get(
                           filename,
                           filename[:-4].replace("-", " ")),
                       "sha256": digest,
                       "path": str(path)})
    return tracks

def _fetch(filename: str, bank: Path) -> Path:
    """Download one track from the music-bank release into
    the bank dir (untracked cache; .gitignore covers it)."""
    url = f"{RELEASE_BASE}/{filename}"
    dest = bank / filename
    tmp = bank / (filename + ".part")
    try:
        with urllib.request.urlopen(url, timeout=120) as resp, \
                tmp.open("wb") as fh:
            for chunk in iter(lambda: resp.read(1 << 20), b""):
                fh.write(chunk)
    except Exception as exc:
        tmp.unlink(missing_ok=True)
        raise MusicBedError(
            f"bank track fetch failed: {filename} from "
            f"{url}: {exc}") from exc
    tmp.replace(dest)
    return dest

def pick_track(episode: str, bank: Path = DEFAULT_BANK,
               fetch: bool = True) -> dict:
    """The episode's bed: a seeded draw over the registry.
    Same episode -> same track, always. The chosen track is
    fetched from the release when missing (fetch=True) and
    hash-verified either way; a mismatch refuses."""
    if not episode or not episode.strip():
        raise MusicBedError("an episode id is required")
    episode = episode.strip()
    registry = _registry(bank)
    names = _display_names(bank)
    filename = random.Random(
        f"music-bed:{episode}").choice(sorted(registry))
    path = bank / filename
    if not path.is_file():
        if not fetch:
            raise MusicBedError(
                f"bank track missing: {filename} (named by "
                f"SHA256SUMS in {bank}; fetch disabled)")
        path = _fetch(filename, bank)
    digest = _sha256(path)
    if digest != registry[filename]:
        raise MusicBedError(
            f"bank track hash mismatch: {filename} — "
            f"SHA256SUMS records {registry[filename]}, "
            f"the bytes hash to {digest}; refusing to "
            f"pick from an unverified bank")
    return {"episode": episode,
            "track_file": filename,
            "track_name": names.get(
                filename, filename[:-4].replace("-", " ")),
            "track_sha256": digest,
            "bank": BANK_REL,
            "path": str(path),
            "seed": f"music-bed:{episode}",
            "rotation_size": len(registry)}

def rotation_order(episode: str, bank: Path = DEFAULT_BANK) -> list:
    """The episode's deterministic rotation: the seeded pick
    first, then the remaining bank tracks in seeded order.
    When a track ends the NEXT rotation track goes on the
    timeline (owner rule 2026-12-10: the bed covers the whole
    film; E17's silent EndCard tail is the defect class)."""
    registry = _registry(bank)
    names = sorted(registry)
    rng = random.Random(f"music-bed:{episode.strip()}")
    first = rng.choice(names)
    rest = [n for n in names if n != first]
    rng.shuffle(rest)
    return [first] + rest

def _probe_duration(path: Path):
    import subprocess
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "quiet", "-print_format", "json",
             "-show_format", str(path)],
            capture_output=True, text=True)
        return float(json.loads(r.stdout)["format"]["duration"])
    except Exception:
        return None

# Bed edges (Phase 2 section 5, audio hygiene). The bed no
# longer starts and stops on a hard edge, and a rotation
# track no longer butts against the next with a click:
#   * fade IN over FADE_IN_FRAMES film frames (12-16 at the
#     deliverable's 30 fps) at the film's head;
#   * an equal-power CROSSFADE of CROSSFADE_S (0.5-1.0 s)
#     between consecutive rotation tracks;
#   * fade OUT over FADE_OUT_S (2.5-3.0 s) at the film's end.
# The music balance target (REL -13.83 dB +/- 1.0, the one
# home is src/deliverable-spec.json group `music`) is NOT
# touched: these windows are recorded on the bed record
# (`fade_windows`) and excluded from the level measurement
# here (`bed_body_rms_db`) and from the balance measurement
# in small_speaker_check.py, so a fade can never pull the
# measured ratio. The bed level is measured on the body
# BEFORE the fade-out window opens.
FILM_FPS = 30
FADE_IN_FRAMES = 14
FADE_IN_FRAMES_RANGE = (12, 16)
FADE_IN_S = FADE_IN_FRAMES / FILM_FPS
CROSSFADE_S = 0.75
CROSSFADE_RANGE_S = (0.5, 1.0)
FADE_OUT_S = 2.75
FADE_OUT_RANGE_S = (2.5, 3.0)
# The pre-fade-out window that must carry signal: the bed
# covers the whole film, so the second BEFORE the fade-out
# opens is never silent (replaces the old final-second
# -60 dB rejection, which a correct fade-out would trip).
PRE_FADE_CHECK_S = 1.0
SILENCE_FLOOR_DB = -60.0
# The shortest take a crossfaded segment may carry: both
# sides of a crossfade must be longer than the crossfade.
MIN_SEGMENT_S = 2 * CROSSFADE_S + 0.1


def _check_edge_constants():
    lo, hi = FADE_IN_FRAMES_RANGE
    if not lo <= FADE_IN_FRAMES <= hi:
        raise MusicBedError(
            f"FADE_IN_FRAMES {FADE_IN_FRAMES} outside {lo}-{hi}")
    lo, hi = CROSSFADE_RANGE_S
    if not lo <= CROSSFADE_S <= hi:
        raise MusicBedError(
            f"CROSSFADE_S {CROSSFADE_S} outside {lo}-{hi} s")
    lo, hi = FADE_OUT_RANGE_S
    if not lo <= FADE_OUT_S <= hi:
        raise MusicBedError(
            f"FADE_OUT_S {FADE_OUT_S} outside {lo}-{hi} s")


def _verified_track_path(filename: str, bank: Path,
                         registry: dict, fetch: bool) -> tuple:
    """(path, sha256) of one registry track, fetched when
    missing (fetch=True) and hash-verified either way."""
    path = bank / filename
    if not path.is_file():
        if not fetch:
            raise MusicBedError(
                f"bank track missing: {filename} "
                f"(fetch disabled)")
        path = _fetch(filename, bank)
    digest = _sha256(path)
    if digest != registry[filename]:
        raise MusicBedError(
            f"bank track hash mismatch: {filename}")
    return path, digest


def plan_segments(order: list, duration_of,
                  duration_s: float) -> list:
    """The bed timeline: rotation tracks in `order` (cycled)
    until `duration_s` is covered, each segment after the
    first starting CROSSFADE_S before the previous one ends
    (the crossfade overlap). A final segment that would be
    shorter than MIN_SEGMENT_S is avoided by shortening the
    previous take. `duration_of(track_file)` returns a
track's duration in seconds (a dict's .get works).
Returns [{track_file, start_s, take_s}]
    with segments[-1].start_s + take_s == duration_s."""
    segments = []
    end = 0.0
    index = 0
    while end < duration_s - 1e-6:
        filename = order[index % len(order)]
        index += 1
        track_dur = duration_of(filename)
        if not track_dur or track_dur < MIN_SEGMENT_S:
            raise MusicBedError(
                f"bank track too short for a {CROSSFADE_S}s "
                f"crossfade: {filename} ({track_dur}s)")
        start = 0.0 if not segments else end - CROSSFADE_S
        take = min(track_dur, duration_s - start)
        rest = duration_s - (start + take)
        # the next segment's take would be rest + CROSSFADE_S
        if 1e-6 < rest and rest + CROSSFADE_S < MIN_SEGMENT_S:
            take -= MIN_SEGMENT_S - (rest + CROSSFADE_S)
        segments.append({"track_file": filename,
                         "start_s": round(start, 6),
                         "take_s": round(take, 6)})
        end = start + take
    return segments


def fade_windows(segments: list, duration_s: float) -> list:
    """Every window where the bed is not at its body level:
    the head fade-in, each crossfade, the tail fade-out —
    [start_s, end_s] pairs, the windows the level and the
    balance measurements exclude."""
    wins = [[0.0, round(FADE_IN_S, 6)]]
    for seg in segments[1:]:
        wins.append([round(seg["start_s"], 6),
                     round(seg["start_s"] + CROSSFADE_S, 6)])
    wins.append([round(duration_s - FADE_OUT_S, 6),
                 round(duration_s, 6)])
    return wins


def _body_windows(windows: list, duration_s: float) -> list:
    """The complement of the fade windows inside the film:
    the stretches where the bed plays at its body level."""
    out = []
    cursor = 0.0
    for a, b in sorted(windows):
        if a > cursor:
            out.append((cursor, a))
        cursor = max(cursor, b)
    if cursor < duration_s:
        out.append((cursor, duration_s))
    return [(a, b) for a, b in out if b - a > 1e-6]


def _read_wav_mono(path: Path):
    """(samples as float32 mono in [-1, 1], sample rate)."""
    import wave
    import numpy as np
    with wave.open(str(path), "rb") as w:
        sr = w.getframerate()
        ch = w.getnchannels()
        width = w.getsampwidth()
        raw = w.readframes(w.getnframes())
    if width != 2:
        raise MusicBedError(f"bed is not 16-bit PCM: {path}")
    x = np.frombuffer(raw, dtype="<i2").astype(np.float32) / 32768.0
    if ch > 1:
        x = x.reshape(-1, ch).mean(axis=1)
    return x, sr


def body_level_db(path: Path, windows: list,
                  duration_s: float) -> float:
    """Pooled RMS (dBFS) of the bed over its BODY: every
    sample outside the fade windows, all of it before the
    fade-out window opens. This is the bed level the mix
    sets the ratio from — a fade never enters it."""
    import numpy as np
    x, sr = _read_wav_mono(path)
    parts = []
    for a, b in _body_windows(windows, duration_s):
        seg = x[int(round(a * sr)):int(round(b * sr))]
        if seg.size:
            parts.append(seg)
    if not parts:
        raise MusicBedError(
            "the bed has no body outside its fade windows")
    body = np.concatenate(parts)
    power = float(np.mean(body.astype(np.float64) ** 2))
    if power <= 0.0:
        return float("-inf")
    return 10.0 * float(np.log10(power))


def approved_ratio(spec_path=None) -> tuple:
    """(approved_gap_rel_db, ratio_tolerance_db) from the ONE
    home of the music balance target, the deliverable spec's
    `music` group (src/deliverable-spec.json). Never a code
    copy: a spec that cannot be read raises."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import deliverable_spec
    spec = deliverable_spec.load_spec(
        spec_path or DEFAULT_SPEC)
    return (float(spec["music"]["approved_gap_rel_db"]),
            float(spec["music"]["ratio_tolerance_db"]))


def gain_for_ratio(bed_body_rms_db: float,
                   narration_active_db: float,
                   spec_path=None) -> float:
    """The one constant bed gain (dB) that puts the bed's
    BODY level (bed_body_rms_db, measured outside the fade
    windows) at the approved ratio below the narration's
    pooled active level. The fades ride on top of this gain
    and never enter the level it is computed from."""
    target, _tol = approved_ratio(spec_path)
    return target + narration_active_db - bed_body_rms_db


# ---------------------------------------------- music in acts
#: Act roles in their one fixed order. hook, build and breath are
#: required; tension is the optional fourth act.
MUSIC_ACT_ROLES = ("hook", "build", "tension", "breath")
MUSIC_ACT_REQUIRED = ("hook", "build", "breath")
#: Gain (dB, relative to the bed's body level) each sounding act
#: may take: the hook and build sit at or under the body, the
#: tension act may lift slightly.
ACT_GAIN_RANGE_DB = {"hook": (-3.0, 0.0), "build": (-6.0, 0.0),
                     "tension": (-3.0, 1.5)}
#: The breath is deliberate: at least 12 dB under the body, or
#: declared silent.
BREATH_MAX_GAIN_DB = -12.0
SILENT_GAIN_DB = -120.0
#: What the breath sits under.
BREATH_COVERS = ("casualties", "closing")
#: Gain ramp centred on each act boundary.
ACT_RAMP_S = 1.5


def _act_gain(act) -> float:
    if act.get("silent") is True:
        return SILENT_GAIN_DB
    return float(act.get("gain_db", 0.0))


def validate_acts(acts, duration_s) -> list:
    """Problems with an episode's music_acts (empty = valid)."""
    out = []
    if not isinstance(acts, list) or not acts:
        return ["music_acts is missing -- the bed is shaped into "
                "3-4 acts: hook, build, optional tension, breath"]
    if not 3 <= len(acts) <= 4:
        out.append(f"music_acts has {len(acts)} acts -- the bed "
                   f"carries 3-4 acts")
    roles = [a.get("role") if isinstance(a, dict) else None
             for a in acts]
    bad = [r for r in roles if r not in MUSIC_ACT_ROLES]
    if bad:
        out.append(f"music_acts roles {bad} are not in "
                   f"{list(MUSIC_ACT_ROLES)}")
        return out
    if len(set(roles)) != len(roles):
        out.append(f"music_acts repeats a role: {roles}")
    if sorted(roles, key=MUSIC_ACT_ROLES.index) != roles:
        out.append(f"music_acts order {roles} is not the act order "
                   f"hook -> build -> tension -> breath")
    for need in MUSIC_ACT_REQUIRED:
        if need not in roles:
            out.append(f"music_acts has no {need} act")
    starts = []
    for a in acts:
        st = a.get("start")
        if not isinstance(st, (int, float)) or isinstance(st, bool):
            out.append(f"music act {a.get('role')} start {st!r} "
                       f"is not a number")
            return out
        starts.append(float(st))
    if starts[0] != 0.0:
        out.append(f"the hook act starts at {starts[0]} s -- the "
                   f"bed opens on the hook at 0.0 s")
    bounds = starts + [float(duration_s)]
    for k, a in enumerate(acts):
        span = bounds[k + 1] - bounds[k]
        if span < 2 * ACT_RAMP_S:
            out.append(f"music act {a['role']} spans {span:.2f} s -- "
                       f"each act holds at least {2 * ACT_RAMP_S} s")
        role = a["role"]
        if role == "breath":
            if a.get("covers") not in BREATH_COVERS:
                out.append(f"the breath act covers "
                           f"{a.get('covers')!r} -- it sits under "
                           f"the {' or '.join(BREATH_COVERS)}")
            if a.get("silent") is not True and \
                    _act_gain(a) > BREATH_MAX_GAIN_DB:
                out.append(f"the breath act is {_act_gain(a)} dB -- "
                           f"a breath is silent or at most "
                           f"{BREATH_MAX_GAIN_DB} dB under the body")
        else:
            if a.get("silent") is True:
                out.append(f"music act {role} is silent -- only the "
                           f"breath may drop to silence")
                continue
            lo, hi = ACT_GAIN_RANGE_DB[role]
            g = _act_gain(a)
            if not lo <= g <= hi:
                out.append(f"music act {role} gain {g} dB is outside "
                           f"[{lo}, {hi}] dB")
    return out


def act_gain_db_at(acts, t: float) -> float:
    """The act automation's gain in dB at time t (ramps of
    ACT_RAMP_S centred on each boundary, linear in dB)."""
    gains = [_act_gain(a) for a in acts]
    g = gains[0]
    for k in range(1, len(acts)):
        b = float(acts[k]["start"])
        a0, a1 = b - ACT_RAMP_S / 2, b + ACT_RAMP_S / 2
        if t <= a0:
            return g
        if t < a1:
            return g + (gains[k] - g) * (t - a0) / ACT_RAMP_S
        g = gains[k]
    return g


def act_volume_filter(acts) -> str:
    """One ffmpeg `volume` filter carrying the whole act
    automation (evaluated per frame)."""
    gains = [_act_gain(a) for a in acts]
    # Nested from the last boundary inward: the outer branches
    # route every earlier t, so the segment before boundary k
    # holds gains[k-1].
    expr = f"{gains[-1]:.3f}"
    for k in range(len(acts) - 1, 0, -1):
        b = float(acts[k]["start"])
        a0, a1 = b - ACT_RAMP_S / 2, b + ACT_RAMP_S / 2
        g0, g1 = gains[k - 1], gains[k]
        ramp = f"({g0:.3f}+({g1 - g0:.3f})*(t-{a0:.6f})/{ACT_RAMP_S})"
        expr = (f"if(lte(t,{a0:.6f}),{g0:.3f},if(lt(t,{a1:.6f}),"
                f"{ramp},{expr}))")
    return f"volume='pow(10,({expr})/20)':eval=frame"


def breath_windows(acts, duration_s: float) -> list:
    """[start, end] of the breath act (ramp included), excluded
    from the body level like the fade windows."""
    out = []
    for k, a in enumerate(acts):
        if a.get("role") == "breath":
            end = float(acts[k + 1]["start"]) if k + 1 < len(acts) \
                else float(duration_s)
            out.append([round(max(0.0, float(a["start"])
                                  - ACT_RAMP_S / 2), 6),
                        round(end, 6)])
    return out


def build_bed(episode: str, duration_s: float, out,
              bank: Path = DEFAULT_BANK, fetch: bool = True,
              acts=None) -> dict:
    """Produce the bed stem covering the WHOLE film: rotation
    tracks (each hash-verified) laid end to end with an
    equal-power crossfade between them until the film
    duration is covered, faded in at the head and out at
    the tail. The produced file is probed; a bed shorter
    than the film, or silent in the second before its
    fade-out opens (a silent tail that is not the fade),
    refuses and is deleted. Levels are untouched — the mix
    sets the REL -13.83 dB recipe from `bed_body_rms_db`,
    measured outside every fade window."""
    import re as _re
    import subprocess
    _check_edge_constants()
    if not episode or not episode.strip():
        raise MusicBedError("an episode id is required")
    if acts is not None:
        problems = validate_acts(acts, duration_s)
        if problems:
            raise MusicBedError("music_acts refused: "
                                + "; ".join(problems))
    if not isinstance(duration_s, (int, float)) or duration_s <= 0:
        raise MusicBedError(f"film duration {duration_s!r} is not positive")
    shortest = FADE_IN_S + PRE_FADE_CHECK_S + FADE_OUT_S
    if duration_s <= shortest:
        raise MusicBedError(
            f"film duration {duration_s}s is too short for the "
            f"bed edges (fade-in {FADE_IN_S:.3f}s + "
            f"{PRE_FADE_CHECK_S}s body + fade-out {FADE_OUT_S}s)")
    out = Path(out)
    registry = _registry(bank)
    order = rotation_order(episode, bank)
    # the seeded pick goes through pick_track (its own
    # verification + record); every rotation track after it
    # is verified the same way before it is used
    pick_track(episode, bank, fetch=fetch)
    paths, digests, durations = {}, {}, {}

    def duration_of(name):
        """Verify a track the first time the timeline uses
        it, then probe its duration."""
        if name not in paths:
            paths[name], digests[name] = _verified_track_path(
                name, bank, registry, fetch)
            durations[name] = _probe_duration(paths[name])
        dur = durations[name]
        if not dur or dur <= 0:
            raise MusicBedError(
                f"bank track duration unreadable: {name}")
        return dur

    segments = plan_segments(order, duration_of, duration_s)
    for seg in segments:
        seg["track_sha256"] = digests[seg["track_file"]]
        seg["path"] = str(paths[seg["track_file"]])
    windows = fade_windows(segments, duration_s)
    out.parent.mkdir(parents=True, exist_ok=True)
    inputs, filters = [], []
    for k, seg in enumerate(segments):
        inputs += ["-i", seg["path"]]
        filters.append(
            f"[{k}:a]atrim=0:{seg['take_s']},asetpts=PTS-STARTPTS,"
            f"aformat=sample_fmts=fltp:sample_rates=48000:"
            f"channel_layouts=stereo[a{k}]")
    current = "[a0]"
    for k in range(1, len(segments)):
        filters.append(
            f"{current}[a{k}]acrossfade=d={CROSSFADE_S}:"
            f"c1=qsin:c2=qsin[x{k}]")
        current = f"[x{k}]"
    fade_out_start = duration_s - FADE_OUT_S
    act_chain = (act_volume_filter(acts) + ",") if acts else ""
    filters.append(
        f"{current}{act_chain}afade=t=in:st=0:d={FADE_IN_S:.6f},"
        f"afade=t=out:st={fade_out_start:.6f}:d={FADE_OUT_S},"
        # mp3 decoders deliver a few ms less than the probed
        # duration per track; the pad lands inside the
        # completed fade-out, so the stem is exactly the film
        f"apad=whole_dur={duration_s:.6f}[bed]")
    cmd = ["ffmpeg", "-y", *inputs, "-filter_complex",
           ";".join(filters), "-map", "[bed]",
           "-t", str(duration_s), "-ar", "48000",
           "-c:a", "pcm_s16le", str(out)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        out.unlink(missing_ok=True)
        raise MusicBedError(
            f"bed build failed: {proc.stderr[-1500:]}")
    produced = _probe_duration(out)
    if produced is None or produced < duration_s - 0.25:
        out.unlink(missing_ok=True)
        raise MusicBedError(
            f"produced bed is {produced}s for a {duration_s}s "
            f"film — a silent tail refuses")
    # Silent-tail check on the produced bytes, moved off the
    # fade: the second BEFORE the fade-out window opens must
    # carry signal (the fade-out itself decays by design).
    check_start = max(0.0, fade_out_start - PRE_FADE_CHECK_S)
    silent_breath_tail = bool(acts) and acts[-1].get("silent") is True
    tail = subprocess.run(
        ["ffmpeg", "-ss", f"{check_start:.6f}",
         "-t", f"{PRE_FADE_CHECK_S:.6f}",
         "-i", str(out), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True)
    peak = _re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB",
                      tail.stderr)
    if not silent_breath_tail and (
            peak is None or peak.group(1) == "-inf"
            or float(peak.group(1)) < SILENCE_FLOOR_DB):
        out.unlink(missing_ok=True)
        raise MusicBedError(
            "produced bed is silent in the second before its "
            "fade-out — the bed must cover the whole film")
    level_windows = windows + (breath_windows(acts, duration_s)
                               if acts else [])
    level = body_level_db(out, level_windows, duration_s)
    return {"episode": episode.strip(),
            "acts": ([{k: a[k] for k in ("role", "start", "gain_db",
                                         "silent", "covers")
                       if k in a} for a in acts] if acts else None),
            "act_ramp_s": ACT_RAMP_S if acts else None,
            "film_duration_s": duration_s,
            "bed_path": str(out),
            "bed_sha256": _sha256(out),
            "bed_duration_s": produced,
            "edges": {"fade_in_frames": FADE_IN_FRAMES,
                      "film_fps": FILM_FPS,
                      "fade_in_s": round(FADE_IN_S, 6),
                      "crossfade_s": CROSSFADE_S,
                      "crossfade_curve": "qsin (equal power)",
                      "fade_out_s": FADE_OUT_S},
            "fade_windows": windows,
            "bed_body_rms_db": round(level, 2),
            "level_window": ("pooled RMS outside fade_windows "
                             "(head fade-in, crossfades, tail "
                             "fade-out); measured before the "
                             "fade-out window opens"),
            "segments": [{k: s[k] for k in
                          ("track_file", "track_sha256",
                           "start_s", "take_s")}
                         for s in segments]}

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode", required=True,
                    help="episode id the pick is for, e.g. E16")
    ap.add_argument("--bank", default=None,
                    help="bank directory (default: the "
                         "toolchain's assets/music)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--no-fetch", action="store_true",
                    help="refuse instead of fetching a missing "
                         "chosen track from the release")
    ap.add_argument("--build-bed", metavar="OUT_WAV",
                    help="produce the bed stem covering the "
                         "whole film (rotation tracks until "
                         "--duration is covered)")
    ap.add_argument("--duration", type=float,
                    help="film duration in seconds (with --build-bed)")
    args = ap.parse_args()
    bank = Path(args.bank) if args.bank else DEFAULT_BANK
    try:
        if args.build_bed:
            if not args.duration:
                print("music_bed FAIL: --build-bed needs --duration",
                      file=sys.stderr)
                return 2
            record = build_bed(args.episode, args.duration,
                               args.build_bed, bank,
                               fetch=not args.no_fetch)
        else:
            record = pick_track(args.episode, bank,
                                fetch=not args.no_fetch)
    except MusicBedError as exc:
        print(f"music_bed FAIL: {exc}", file=sys.stderr)
        return 1
    text = json.dumps(record, indent=1) + "\n"
    if args.out:
        Path(args.out).write_bytes(text.encode("utf-8"))
    else:
        sys.stdout.write(text)
    if "segments" in record:
        print(f"music bed for {record['episode']}: "
              f"{len(record['segments'])} segment(s) covering "
              f"{record['film_duration_s']}s -> "
              f"{record['bed_path']}", file=sys.stderr)
    else:
        print(f"music bed for {record['episode']}: "
              f"{record['track_name']} ({record['track_file']})",
              file=sys.stderr)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
