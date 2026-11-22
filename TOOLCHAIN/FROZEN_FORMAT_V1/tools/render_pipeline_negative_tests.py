#!/usr/bin/env python3
"""FROZEN FORMAT — negative tests for the render pipeline's trust
boundary (audit round 2, items 9 + the E1 readiness failure).

package_render_inputs.py builds the zip every render worker
trusts; render_chunks.py certifies chunk files by probing them.
These tests pin the fail-closed behaviour of both:

  packager, good project                 -> exit 0, zip + sha256 line
  packager, symlink planted in src/      -> exit 1, names the symlink
  packager, traversal asset in data.json -> exit 1, non-basename
  packager, no @remotion/cli declared    -> exit 1, not render-ready
  packager, lock without the CLI bin     -> exit 1, not render-ready
  packager, no lock at all               -> exit 1, not render-ready
  driver, stale chunk + real render      -> exit 0, fresh bytes win
  driver, stale chunk + no-op render     -> exit 1, controlled FAIL
    (the pre-fix driver probed the stale file and certified it)
  driver, garbage render output          -> exit 1, controlled FAIL
  driver, corrupt chunk in --join-only   -> exit 1, controlled FAIL
    (the pre-fix join crashed with a ValueError traceback on int(''))

Fixtures are generated in a temp dir (a fake `remotion` shell
script stands in for the CLI; ffmpeg makes the tiny real mp4s).
Nothing here touches an episode.

Usage: python3 tools/render_pipeline_negative_tests.py
Exit 0 when every expectation holds.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGER = HERE / "package_render_inputs.py"
DRIVER = HERE / "render_chunks.py"

FAKE_REMOTION = """#!/bin/sh
if [ "$1" = "bundle" ]; then
  prev=""; out=""
  for a in "$@"; do [ "$prev" = "--out-dir" ] && out="$a"; prev="$a"; done
  mkdir -p "$out"
  exit 0
fi
if [ "$1" = "render" ]; then
  dest="$4"
  case "$FAKE_REMOTION_MODE" in
    fresh) cp "$FAKE_FRESH_MP4" "$dest" ;;
    garbage) printf 'not a video' > "$dest" ;;
    noop) : ;;
  esac
  exit 0
fi
exit 0
"""

LOCK_WITH_CLI = {
    "name": "fixture", "version": "1.0.0", "lockfileVersion": 3,
    "packages": {
        "": {"name": "fixture", "version": "1.0.0",
             "dependencies": {"@remotion/cli": "4.0.534"}},
        "node_modules/@remotion/cli": {
            "version": "4.0.534",
            "bin": {"remotion": "remotion-cli.js"}},
        "node_modules/remotion": {"version": "4.0.534"}}}

LOCK_WITHOUT_CLI = {
    "name": "fixture", "version": "1.0.0", "lockfileVersion": 3,
    "packages": {
        "": {"name": "fixture", "version": "1.0.0",
             "dependencies": {"react": "19.2.4"}},
        "node_modules/react": {"version": "19.2.4"}}}


def make_mp4(path, size):
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
         f"testsrc=size={size}:rate=30", "-frames:v", "10",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(path)],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg fixture failed: " + r.stderr)


def make_project(td, *, cli_dep=True, lock="with", asset="a1.jpg",
                 frames=20):
    project = td / "project"
    (project / "src").mkdir(parents=True)
    (project / "public" / "img").mkdir(parents=True)
    data = {"fps": 30, "segments": [{
        "id": "SegA", "frames": frames,
        "shots": [{"from": 0, "shot": {"shot_id": "S1",
                                       "asset": {"file": asset}}}]}]}
    (project / "src" / "data.json").write_text(json.dumps(data))
    (project / "src" / "index.tsx").write_text("export {};\n")
    (project / "public" / "img" / "a1.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    (project / "public" / "img" / "grain.png").write_bytes(b"\x89PNG")
    deps = {"@remotion/cli": "4.0.534", "remotion": "4.0.534"} \
        if cli_dep else {"react": "19.2.4"}
    (project / "package.json").write_text(json.dumps(
        {"name": "fixture", "private": True, "dependencies": deps}))
    if lock == "with":
        (project / "package-lock.json").write_text(
            json.dumps(LOCK_WITH_CLI))
    elif lock == "without":
        (project / "package-lock.json").write_text(
            json.dumps(LOCK_WITHOUT_CLI))
    bin_dir = project / "node_modules" / ".bin"
    bin_dir.mkdir(parents=True)
    stub = bin_dir / "remotion"
    stub.write_text(FAKE_REMOTION)
    stub.chmod(0o755)
    return project


def run(args, env=None):
    return subprocess.run([sys.executable, *args], capture_output=True,
                          text=True, env=env)


def main() -> int:
    fails = []

    def expect(name, cond, detail=""):
        print(f"{'PASS' if cond else 'FAIL'}: {name}"
              + (f" — {detail}" if detail and not cond else ""))
        if not cond:
            fails.append(f"{name}: {detail}")

    with tempfile.TemporaryDirectory() as td:
        td = Path(td)

        # ---- packager -------------------------------------------------
        good = make_project(td / "good")
        out = td / "good.zip"
        r = run([str(PACKAGER), "--project", str(good), "--out", str(out)])
        expect("packager accepts a ready project",
               r.returncode == 0 and out.exists()
               and "sha256: " in r.stdout,
               r.stdout + r.stderr)

        planted = make_project(td / "planted")
        secret = td / "secret.txt"
        secret.write_text("out of scope")
        (planted / "src" / "evil.txt").symlink_to(secret)
        r = run([str(PACKAGER), "--project", str(planted),
                 "--out", str(td / "planted.zip")])
        expect("packager rejects a symlink planted in src/",
               r.returncode != 0 and "symlink" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        trav = make_project(td / "trav", asset="../../secret.txt")
        (td / "secret.txt").write_text("out of scope")
        r = run([str(PACKAGER), "--project", str(trav),
                 "--out", str(td / "trav.zip")])
        expect("packager rejects a traversal asset name",
               r.returncode != 0 and "non-basename" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        nocli = make_project(td / "nocli", cli_dep=False, lock="without")
        r = run([str(PACKAGER), "--project", str(nocli),
                 "--out", str(td / "nocli.zip")])
        expect("packager rejects a project with no @remotion/cli",
               r.returncode != 0 and "not render-ready" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        badlock = make_project(td / "badlock", lock="without")
        r = run([str(PACKAGER), "--project", str(badlock),
                 "--out", str(td / "badlock.zip")])
        expect("packager rejects a lock that installs no remotion bin",
               r.returncode != 0 and "not render-ready" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        nolock = make_project(td / "nolock", lock="none")
        r = run([str(PACKAGER), "--project", str(nolock),
                 "--out", str(td / "nolock.zip")])
        expect("packager rejects a project with no lock to package",
               r.returncode != 0 and "not render-ready" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        # ---- driver: chunk freshness ----------------------------------
        fresh = td / "fresh.mp4"
        stale = td / "stale.mp4"
        make_mp4(fresh, "320x240")
        make_mp4(stale, "160x120")
        if fresh.read_bytes() == stale.read_bytes():
            raise RuntimeError("fixture mp4s must differ in bytes")

        def chunk_run(mode):
            project = make_project(td / f"drv-{mode}")
            outdir = td / f"out-{mode}"
            outdir.mkdir()
            dest = outdir / "chunk.mp4"
            dest.write_bytes(stale.read_bytes())
            env = {**os.environ, "FAKE_REMOTION_MODE": mode,
                   "FAKE_FRESH_MP4": str(fresh)}
            r = run([str(DRIVER), "--project", str(project),
                     "--out", str(outdir), "--chunk", "SegA:0-9",
                     "--chunk-out", str(dest)], env=env)
            return r, dest

        r, dest = chunk_run("fresh")
        expect("driver replaces a stale chunk with the fresh render",
               r.returncode == 0
               and dest.read_bytes() == fresh.read_bytes(),
               r.stdout + r.stderr)

        r, dest = chunk_run("noop")
        expect("driver refuses to certify a stale chunk (no-op render)",
               r.returncode != 0 and "Traceback" not in (r.stdout + r.stderr)
               and "failing closed" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        r, dest = chunk_run("garbage")
        expect("driver turns garbage render output into a controlled FAIL",
               r.returncode != 0 and "Traceback" not in (r.stdout + r.stderr)
               and "probe failed" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

        # ---- driver: corrupt chunk at the join -------------------------
        project = make_project(td / "join", frames=10)
        outdir = td / "out-join"
        (outdir / "chunks").mkdir(parents=True)
        (outdir / "chunks" / "SegA-000000-000009.mp4").write_bytes(
            b"not a video at all")
        r = run([str(DRIVER), "--project", str(project), "--out",
                 str(outdir), "--join-only", "--skip-gates"])
        expect("driver turns a corrupt chunk at the join into a "
               "controlled FAIL",
               r.returncode != 0 and "Traceback" not in (r.stdout + r.stderr)
               and "probe failed" in (r.stdout + r.stderr)
               and "failing closed" in (r.stdout + r.stderr),
               r.stdout + r.stderr)

    print()
    if fails:
        print(f"RENDER PIPELINE NEGATIVE TESTS: FAIL ({len(fails)})")
        for f in fails:
            print(" -", f)
        return 1
    print("RENDER PIPELINE NEGATIVE TESTS: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
