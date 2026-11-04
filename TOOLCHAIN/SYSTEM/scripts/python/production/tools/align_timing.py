#!/usr/bin/env python3
"""Create UNVERIFIED timing candidates; importing timestamps never proves acoustic alignment.

    python tools/align_timing.py narration.wav src/data/spans.json
        [--out 04_REMOTION_EPISODE/src/data/timing.json] [--words words.json]
        [--stitch-gap-ms 120]

Timestamp tokenizer is the same parse.tokens() used by the pipeline gates. A span with zero
matched words, low token coverage, invalid word timestamps, or non-monotonic anchors blocks output.
"""
from __future__ import annotations

import argparse
import difflib
import hashlib
import json
import math
import os
import subprocess
import sys
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import parse as P  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent))
from timing_triage import triage

MIN_COVERAGE = float(P.limits()["qa"]["alignment_min_coverage"])


def tokens(text: str) -> list[str]:
    """Canonical pipeline tokens, shared with check.py and the text gate."""
    # ASR writes spoken symbols literally (40%, $5, B&B); normalize their spoken forms before
    # applying the single canonical tokenizer.
    spoken = text.replace("%", " percent ").replace("$", " dollars ").replace("&", " and ")
    return P.tokens(spoken)


def audio_seconds(path: str) -> float:
    try:
        with wave.open(path, "rb") as handle:
            return handle.getnframes() / float(handle.getframerate())
    except (wave.Error, EOFError):
        out = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
            capture_output=True, text=True, check=True,
        ).stdout.strip()
        return float(out)


def align(spans: list[dict], words: list[dict], duration: float) -> tuple[list[dict], dict]:
    """Align spoken tokens to timestamps; return null for unmatched anchors, never interpolate."""
    script, owner = [], []
    for i, span in enumerate(spans):
        for token in tokens(span["narration"]):
            script.append(token)
            owner.append(i)
    heard, when = [], []
    for word in words:
        for token in tokens(word["word"]):
            heard.append(token)
            when.append((float(word["start"]), float(word["end"])))
    matcher = difflib.SequenceMatcher(None, script, heard, autojunk=False)
    hit = {}
    for block in matcher.get_matching_blocks():
        for k in range(block.size):
            hit[block.a + k] = block.b + k
    starts, coverage = [], []
    for i in range(len(spans)):
        indices = [k for k, span_owner in enumerate(owner) if span_owner == i]
        found = [hit[k] for k in indices if k in hit]
        coverage.append(len(found) / max(1, len(indices)))
        starts.append(when[found[0]][0] if found else None)
    problems = []
    for i, start in enumerate(starts):
        if start is None:
            problems.append(f"{spans[i]['shot_id']}: no word matched; refusing to invent a timestamp")
        elif i and starts[i - 1] is not None and start <= starts[i - 1]:
            problems.append(f"{spans[i]['shot_id']}: starts before the previous span (re-take or script mismatch)")
    timed = []
    for i, span in enumerate(spans):
        end = starts[i + 1] if i + 1 < len(spans) else duration
        timed.append({
            "shot_id": span["shot_id"], "narration": span["narration"],
            "start_seconds": None if starts[i] is None else round(starts[i], 3),
            "end_seconds": None if end is None else round(end, 3),
        })
    low = [f"{spans[i]['shot_id']} ({coverage[i]:.0%})" for i in range(len(spans)) if coverage[i] < MIN_COVERAGE]
    report = {
        "words": len(heard), "matched": len(hit),
        "coverage": round(len(hit) / max(1, len(script)), 3),
        "low_coverage_spans": low, "problems": problems,
    }
    return timed, report


def reject_constant(value: str):
    raise ValueError(f"non-standard JSON numeric constant {value}")


def sha256(path: str) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def stitch_gap_ms(audio: str, report_path: str, requested: float | None) -> float:
    if os.path.isfile(report_path):
        try:
            with open(report_path, encoding="utf-8") as handle:
                report = json.load(handle, parse_constant=reject_constant)
            gap = float(report["gap_ms"])
            report_audio = os.path.realpath(os.path.join(os.getcwd(), report["out"]))
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ValueError(f"invalid TTS_STITCH_REPORT.json: {exc}") from exc
        if not math.isfinite(gap) or gap < 0:
            raise ValueError("TTS_STITCH_REPORT.json gap_ms must be finite and non-negative")
        if report_audio != os.path.realpath(audio):
            raise ValueError("TTS_STITCH_REPORT.json belongs to a different narration WAV")
        if report.get("master_sha256") != sha256(audio):
            raise ValueError("narration WAV hash does not match TTS_STITCH_REPORT.json")
        if requested is not None and abs(requested - gap) > 1e-9:
            raise ValueError(f"--stitch-gap-ms {requested:g} disagrees with the verified stitch report ({gap:g})")
        return gap
    return 120.0 if requested is None else requested


def check_candidate_output(path: str) -> None:
    """Match diagnostic adoption: never replace final or unrecognized timing."""
    target = Path(path)
    if target.is_symlink():
        sys.exit("refusing to overwrite linked timing output; choose a separate candidate path")
    if target.exists():
        try:
            previous = json.loads(target.read_text(encoding="utf-8"), parse_constant=reject_constant)
        except (OSError, ValueError) as exc:
            sys.exit(f"refusing to overwrite unreadable timing output: {exc}")
        if not isinstance(previous, dict) or previous.get("estimated") is not True or previous.get("alignment_status") not in (None, "UNVERIFIED"):
            sys.exit("refusing to overwrite final or unrecognized timing; choose a separate candidate path")


def main() -> None:
    ap = argparse.ArgumentParser(description="Pipeline narration aligner (shared tokenizer; no interpolation)")
    ap.add_argument("audio")
    ap.add_argument("spans")
    ap.add_argument("--out", default="04_REMOTION_EPISODE/src/data/timing.json")
    ap.add_argument("--words", help="word timestamps JSON from any ASR/aligner (skips faster-whisper)")
    ap.add_argument("--model", help="explicit prepared local faster-whisper model directory; no download")
    ap.add_argument("--audio-file", default="audio/narration.wav", help="path written to audio.file under public/")
    ap.add_argument("--stitch-gap-ms", type=float, default=None,
                    help="override only when TTS_STITCH_REPORT.json is not available")
    ap.add_argument("--stitch-report", default="TTS_STITCH_REPORT.json",
                    help="stitch report used to verify the exact WAV and gap (default: current folder)")
    args = ap.parse_args()
    check_candidate_output(args.out)
    if not args.words and (not args.model or not Path(args.model).is_dir()):
        sys.exit("pass --words from the existing reviewed acquisition route, or --model with an explicit prepared local directory; no model is selected or downloaded")
    try:
        with open(args.spans, encoding="utf-8") as handle:
            doc = json.load(handle, parse_constant=reject_constant)
    except (OSError, ValueError) as exc:
        sys.exit(f"invalid spans JSON: {exc}")
    if not isinstance(doc, dict) or not isinstance(doc.get("spans"), list) or not doc["spans"]:
        sys.exit("spans.json must contain a non-empty spans[] array")
    spans = doc["spans"]
    if any(not isinstance(span, dict) or not isinstance(span.get("narration"), str)
           or not isinstance(span.get("shot_id"), str) for span in spans):
        sys.exit("spans.json entries need string shot_id and narration fields")
    if args.stitch_gap_ms is not None and (
            not math.isfinite(args.stitch_gap_ms) or args.stitch_gap_ms < 0):
        sys.exit("--stitch-gap-ms must be a finite non-negative number")
    try:
        actual_gap_ms = stitch_gap_ms(args.audio, args.stitch_report, args.stitch_gap_ms)
    except (OSError, ValueError) as exc:
        sys.exit(f"cannot verify stitch settings: {exc}")
    try:
        duration = audio_seconds(args.audio)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        sys.exit(f"cannot read narration duration: {exc}")
    if not math.isfinite(duration) or duration <= 0:
        sys.exit("audio duration must be finite and greater than zero")

    if args.words:
        try:
            with open(args.words, encoding="utf-8") as handle:
                words = json.load(handle, parse_constant=reject_constant)
        except (OSError, ValueError) as exc:
            sys.exit(f"invalid word timestamps JSON: {exc}")
        if not isinstance(words, list):
            sys.exit("word timestamps must be a JSON array")
        source = f"words file {args.words}"
    else:
        try:
            words = [
                {"word": w.word, "start": float(w.start), "end": float(w.end)}
                for segment in __import__("faster_whisper").WhisperModel(
                    args.model, device="auto", compute_type="auto", local_files_only=True
                ).transcribe(args.audio, language="en", word_timestamps=True, vad_filter=False)[0]
                for w in segment.words
            ]
        except ImportError:
            sys.exit("prepared faster-whisper environment is unavailable; use the existing AudioFlow readiness/recipe route or pass --words; no installation or fallback")
        source = f"faster-whisper {args.model}"

    normalized = []
    for i, word in enumerate(words):
        if not isinstance(word, dict) or not isinstance(word.get("word"), str):
            sys.exit(f"word timestamp [{i}] needs a string 'word'")
        try:
            if any(isinstance(word[k], bool) or not isinstance(word[k], (int, float)) for k in ("start", "end")):
                raise ValueError("strict numeric timestamps required")
            start, end = float(word["start"]), float(word["end"])
        except (KeyError, TypeError, ValueError):
            sys.exit(f"word timestamp [{i}] needs numeric start/end")
        if not math.isfinite(start) or not math.isfinite(end) or start < 0 or end < start or end > duration + 0.25:
            sys.exit(f"word timestamp [{i}] is out of bounds for the audio")
        normalized.append({"word": word["word"], "start": start, "end": end})

    diagnostic = triage(normalized, duration, "scene")
    timed, report = align(spans, normalized, duration)
    report["timestamp_diagnostics"] = diagnostic
    timing = {
        "schema_version": "1.0", "run_key": doc.get("run_key"),
        "pipeline_version": doc.get("pipeline_version"), "fps": doc.get("fps", 30),
        "estimated": True, "alignment_status": "UNVERIFIED", "audio_listened": False,
        "publish_ready": False, "stitch_gap_ms": actual_gap_ms,
        "provenance": {"audio_sha256": sha256(args.audio), "spans_sha256": sha256(args.spans),
                       "raw_words_sha256": sha256(args.words) if args.words else None,
                       "source": source, "measurement_verified": False},
        "timestamp_diagnostics": diagnostic,
        "audio": {"mode": "master", "file": args.audio_file, "duration_seconds": round(duration, 3)},
        "spans": timed, "notes": f"align_timing.py ({source}); word coverage {report['coverage']:.0%}",
    }
    fatal = list(report["problems"]) + [
        f"span coverage below {MIN_COVERAGE:.0%}: {name}" for name in report["low_coverage_spans"]
    ]
    print(json.dumps(report, indent=2))
    if fatal:
        print("NOT WRITTEN: fix the alignment problems above; timestamps are never interpolated", file=sys.stderr)
        sys.exit(1)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    check_candidate_output(args.out)
    with open(args.out, "w", encoding="utf-8") as handle:
        json.dump(timing, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
    print(f"wrote UNVERIFIED candidate {args.out}; preserve raw words and use the existing hash-bound timing/audio review route before production. Import is not acoustic measurement.")


if __name__ == "__main__":
    main()
