#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""tts.py - cut an approved script into transcript-only Gemini 3.8 TTS turns.

    python tts.py 01_SCRIPT.md --out tts/
    python tts.py 01_SCRIPT.md --out tts/ --dry-run
    python tts.py 01_SCRIPT.md --out tts/ --report-dir "D:\\reports"

Each Bn_Cn.md file contains only the verbatim transcript for one TTS request, including approved
point-in-time human vocal events and pauses. It contains no headings, comments, persona, scene, style,
context or continuity instructions. Voice and model configuration stay outside the text input.

The tool refuses to run, including in dry-run mode, unless the text gate passes and the script's
spoken fingerprint is current. check.py and this tool share parse.py, so extraction and counting
cannot disagree.

Exit 0 = files written (or dry run). Exit 1 = the gate failed. Exit 2 = missing file.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

import parse as P

_CHECK = None


def _check():
    """check.py loads LIMITS.json at import time (and exits on a broken config), so the stitch
    command, which needs none of it, must not import it."""
    global _CHECK
    if _CHECK is None:
        import check
        _CHECK = check
    return _CHECK

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import client_profile as CP

def narration_profile(script, explicit=None):
    parent = Path(script).resolve().parent
    for root in (parent, *parent.parents):
        project = root / "PROJECT.json"
        if project.is_file():
            cfg = CP.read(project)
            if cfg.get("channel_contract"):
                if explicit: raise ValueError("Use the adopted project profile; no CLI override")
                return CP.bound(root, cfg.get("client_profile"))
            break
    return CP.load(explicit) if explicit else CP.default()


def fatal(message):
    """Exit 2 with machine-readable output, consistent with check.py."""
    print(json.dumps({"fatal": message}, ensure_ascii=False, indent=2))
    sys.exit(2)


class JSONArgumentParser(argparse.ArgumentParser):
    """Keep command-line mistakes on the same machine-readable error path."""

    def error(self, message):
        fatal(message)


def gate(script_path):
    C = _check()
    report = C.Report()
    C.check_text(script_path, report)
    if report.errors:
        print("The text gate failed; no voice file was written:", file=sys.stderr)
        for error in report.errors:
            print(f"  - {error}", file=sys.stderr)
        sys.exit(1)
    return report



WAV_NAME = re.compile(r"B(\d+)_C(\d+)\.wav", re.I)


def _concat_quote(path):
    """One path as an ffmpeg concat-list entry; a single quote is written as '\\''."""
    return "file '" + os.path.abspath(path).replace("'", "'\\''") + "'"


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _run_ffmpeg(args, what):
    import subprocess
    done = subprocess.run(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                          encoding="utf-8", errors="replace")
    if done.returncode != 0:
        tail = (done.stderr or "").strip()[-700:]
        fatal(f"ffmpeg failed while {what} (exit {done.returncode}): {tail}")


def _probe_format(path):
    """Probe the real first-chunk format; never guess when the probe fails."""
    import subprocess
    try:
        done = subprocess.run(
            ["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries",
             "stream=sample_rate,channels", "-of", "json", path],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        stream = json.loads(done.stdout)["streams"][0]
        rate, channels = int(stream["sample_rate"]), int(stream["channels"])
        if rate <= 0 or channels not in (1, 2):
            raise ValueError(f"unsupported audio stream format ({rate} Hz, {channels} channels)")
        return rate, channels
    except (OSError, ValueError, KeyError, IndexError, subprocess.CalledProcessError) as exc:
        fatal(f"cannot probe audio format for {os.path.basename(path)!r}: {exc}")


def ordered_wavs(tts_dir):
    """B<beat>_C<chunk>.wav files sorted NUMERICALLY by (beat, chunk): B2 before B10, C2 before C10."""
    found, ignored = [], []
    for name in os.listdir(tts_dir):
        match = WAV_NAME.fullmatch(name)
        if match:
            found.append(((int(match[1]), int(match[2])), os.path.join(tts_dir, name)))
        elif name.lower().endswith(".wav") and name[:1] in "Bb":
            ignored.append(name)
    found.sort()
    return [path for _, path in found], [key for key, _ in found], ignored


def stitch_chunks(tts_dir, out_wav, gap_ms=120):
    """Concatenate B*_C*.wav in (beat, chunk) order with a fixed silence gap into one master WAV.

    Every chunk is first re-encoded to ONE common PCM format (sample rate / channels of the first
    chunk, 16-bit), so chunks from different takes or tools can never glitch the concat."""
    import shutil
    import tempfile
    if not shutil.which("ffmpeg"):
        fatal("ffmpeg was not found on PATH; install it or stitch the chunks in an audio editor")
    wavs, keys, ignored = ordered_wavs(tts_dir)
    if not wavs:
        fatal(f"no B<beat>_C<chunk>.wav files in {tts_dir!r}")
    if gap_ms < 0:
        fatal("--gap-ms must be a non-negative integer")
    md_keys = []
    for name in os.listdir(tts_dir):
        match = re.fullmatch(r"B(\d+)_C(\d+)\.md", name, re.I)
        if match:
            md_keys.append((int(match[1]), int(match[2])))
    md_keys.sort()
    if not md_keys:
        fatal(f"no B<beat>_C<chunk>.md transcript manifest in {tts_dir!r}; run tts.py first")
    if len(keys) != len(set(keys)) or len(md_keys) != len(set(md_keys)):
        fatal("duplicate chunk numbers were found; keep exactly one WAV and transcript per chunk")
    if set(keys) != set(md_keys):
        missing = sorted(set(md_keys) - set(keys))
        extra = sorted(set(keys) - set(md_keys))
        fatal(f"audio chunks do not match transcript chunks; missing WAVs={missing}, "
              f"unlisted WAVs={extra}")
    md_by_key = {
        (int(m[1]), int(m[2])): os.path.join(tts_dir, name)
        for name in os.listdir(tts_dir)
        if (m := re.fullmatch(r"B(\d+)_C(\d+)\.md", name, re.I))
    }
    stale = [
        os.path.basename(wav) for wav, key in zip(wavs, keys)
        if os.path.getmtime(wav) < os.path.getmtime(md_by_key[key])
    ]
    if stale:
        fatal(f"audio chunk(s) predate the current transcript file and may be stale: {stale}")
    warnings = []
    for beat in sorted({k[0] for k in keys}):
        present = sorted(c for b, c in keys if b == beat)
        if present != list(range(1, present[-1] + 1)):
            warnings.append(f"beat {beat}: chunk numbers are not contiguous: {present}")
    if sorted({k[0] for k in keys}) != list(range(1, max(k[0] for k in keys) + 1)):
        warnings.append(f"beat numbers are not contiguous: {sorted({k[0] for k in keys})}")
    if ignored:
        fatal(f"unexpected B* WAV files not listed in the transcript manifest: {ignored}")
    rate, channels = _probe_format(wavs[0])
    gap_s = max(0, gap_ms) / 1000.0
    os.makedirs(os.path.dirname(os.path.abspath(out_wav)), exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="stitch_") as work:
        entries = []
        silence = os.path.join(work, "gap.wav")
        if gap_s > 0:
            _run_ffmpeg(["ffmpeg", "-y", "-f", "lavfi", "-i",
                         f"anullsrc=r={rate}:cl={'mono' if channels == 1 else 'stereo'}",
                         "-t", f"{gap_s:.3f}", "-c:a", "pcm_s16le", "-ar", str(rate),
                         "-ac", str(channels), silence], "making the silence gap")
        for i, wav in enumerate(wavs):
            norm = os.path.join(work, f"n{i:04d}.wav")
            _run_ffmpeg(["ffmpeg", "-y", "-i", wav, "-vn", "-c:a", "pcm_s16le", "-ar", str(rate),
                         "-ac", str(channels), norm], f"normalising {os.path.basename(wav)}")
            entries.append(_concat_quote(norm))
            if gap_s > 0 and i < len(wavs) - 1:
                entries.append(_concat_quote(silence))
        list_path = os.path.join(work, "list.txt")
        with open(list_path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(entries) + "\n")
        _run_ffmpeg(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
                     "-c:a", "pcm_s16le", out_wav], "concatenating the chunks")
    index_path = os.path.join(tts_dir, "TTS_INDEX.md")
    try:
        with open(index_path, encoding="utf-8") as handle:
            index = handle.read()
    except OSError:
        index = ""
    fingerprint = re.search(r"^Spoken SHA-256:\s*([a-f0-9]{64})\s*$", index, re.M | re.I)
    if not fingerprint:
        fatal("TTS_INDEX.md is missing a valid Spoken SHA-256 fingerprint")
    return {"wavs": [os.path.basename(w) for w in wavs], "out": out_wav, "gap_ms": gap_ms,
            "count": len(wavs), "sample_rate": rate, "channels": channels, "warnings": warnings,
            "spoken_sha256": fingerprint.group(1).lower(),
            "audio_sha256": {os.path.basename(w): _sha256(w) for w in wavs},
            "master_sha256": _sha256(out_wav)}


def main():
    # stitch mode: python tts.py stitch tts/ --out path/narration.wav [--gap-ms 120]
    if len(sys.argv) >= 2 and sys.argv[1] == "stitch":
        sp = JSONArgumentParser(description="Stitch B*_C*.wav into master narration.wav")
        sp.add_argument("stitch")
        sp.add_argument("tts_dir")
        sp.add_argument("--out", required=True)
        sp.add_argument("--gap-ms", type=int, default=120)
        sp.add_argument("--report-dir", default=None)
        sargs = sp.parse_args()
        if not os.path.isdir(sargs.tts_dir):
            fatal(f"tts dir not found: {sargs.tts_dir!r}")
        result = stitch_chunks(sargs.tts_dir, sargs.out, gap_ms=sargs.gap_ms)
        payload = {"tool": "tts.py stitch", "pipeline_version": P.VERSION, **result}
        P.write_report("TTS_STITCH_REPORT.json", payload, sargs.report_dir)
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    parser = JSONArgumentParser(
        description="Cut a stamped script into transcript-only Gemini 3.8 TTS turns")
    parser.add_argument("script")
    parser.add_argument("--out", default="tts")
    parser.add_argument("--dry-run", action="store_true",
                        help="write no transcript/index files; still write and print TTS_REPORT.json")
    parser.add_argument("--report-dir", default=None,
                        help="folder for the JSON report (default: the current folder)")
    parser.add_argument("--client-profile", help="Explicit client profile for standalone preparation; adopted projects use their hash-bound profile")
    args = parser.parse_args()
    try:
        profile = narration_profile(args.script, args.client_profile)
    except (OSError, ValueError, KeyError) as exc:
        fatal(f"invalid narration profile: {exc}")
    voice = profile["narration"]["voice"]
    style = profile["narration"]["style"]

    if not os.path.isfile(args.script):
        fatal(f"script not found: {args.script!r}")

    gate(args.script)
    script = P.read_script(args.script)
    chunks = script.chunks
    if not chunks:
        fatal("no chunk found in the script")

    fingerprint = P.spoken_fingerprint(script)
    C = _check()
    run_key = C.field(script.header, "Run Key") or "unknown"
    revision = C.field(script.header, "Revision") or "unknown"
    planned = [
        (position, f"B{beat}_C{index}.md", beat, index, P.count_words(chunk["text"]))
        for position, (beat, index, chunk) in enumerate(chunks, start=1)
    ]
    rows = []

    if not args.dry_run:
        os.makedirs(args.out, exist_ok=True)
        for stale in os.listdir(args.out):
            if re.fullmatch(r"B\d+_C\d+\.md", stale) or stale == "TTS_INDEX.md":
                os.remove(os.path.join(args.out, stale))

        for position, (beat, index, chunk) in enumerate(chunks, start=1):
            name = f"B{beat}_C{index}.md"
            words = P.count_words(chunk["text"])
            # Gemini 3.8 treats input as verbatim. This file is intentionally transcript-only.
            P.write_text_atomic(os.path.join(args.out, name), chunk["text"].strip() + "\n")
            rows.append((position, name, beat, index, words))

        lines = [
            "# TTS INDEX", "",
            "Model family: Gemini 3.8 TTS (select Flash or Flash-Lite externally)",
            f"Required voice: {voice} (configure externally; bound client policy)",
            f"Required separate style: {style}",
            f"Run Key: {run_key}",
            f"Spoken SHA-256: {fingerprint}",
            f"Script revision: {revision}",
            f"Files: {len(rows)}", "",
            "| Order | Text input | Save audio as | Beat | Chunk | Words |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
        for position, name, beat, index, words in rows:
            lines.append(
                f"| {position} | {name} | B{beat}_C{index}.wav | {beat} | {index} | {words} |")
        lines += [
            "",
            "Each Bn_Cn.md file is one complete verbatim text input. Paste the entire file and",
            "nothing else into the text field of one Gemini 3.8 TTS request. Keep the same voice,",
            "model and session settings for every chunk. Voice and any concise turn-level style",
            "belong in external session or speech_metadata configuration, never in these files.",
            "Never add prompt prose, context or continuity instructions. Never merge chunks. Save the",
            "returned audio with the listed filename. If one take drifts, regenerate that chunk",
            "without editing its transcript.",
            "",
        ]
        P.write_text_atomic(os.path.join(args.out, "TTS_INDEX.md"), "\n".join(lines))

    listed = rows if rows else planned
    payload = {
        "pipeline_version": P.VERSION,
        "tool": "tts.py",
        "tts_model_family": "Gemini 3.8 TTS",
        "model_selection": "external",
        "recommended_voice": voice,
        "required_voice": voice,
        "required_style": style,
        "client_profile_id": profile["id"],
        "voice_and_style_location": "external session or speech_metadata configuration",
        "input_format": "verbatim transcript only",
        "script": os.path.basename(args.script),
        "dry_run": args.dry_run,
        "written": len(rows),
        "out": args.out,
        "spoken_sha256": fingerprint,
        "count_method": P.COUNT_METHOD,
        "files": [
            {"order": row[0], "file": row[1], "audio": f"B{row[2]}_C{row[3]}.wav", "words": row[4]}
            for row in listed
        ],
    }
    P.write_report("TTS_REPORT.json", payload, args.report_dir)
    print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
