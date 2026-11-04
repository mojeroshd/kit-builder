# Kit Builder — Phase 1 WIP (not accepted)

This branch is incomplete: 13 of 33 suites pass and Studio coupling remains.
See `STATUS.md`, `HANDOFF_SPEC.md`, and `docs/LEGACY_STUDIO_TESTS.md`.

## Clone
```sh
cd /vercel/sandbox/data
git clone --branch wip-isolation https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```
On the original restore machine use `/vercel/sandbox/data`: `/data` was a
symlink and the safety-checked restorer rejects symlinked ancestors.

## Setup
Requires Linux x86_64, Python 3.13 with pip, Node, ffmpeg/ffprobe and OpenSSL.
```sh
python3 -m pip install --target test-deps --upgrade requests==2.34.2 typer==0.27.3 langdetect==1.0.9 python-dotenv==1.2.4 PyYAML==6.0.3 click==8.5.0 rich==15.0.0 shellingham==1.5.4 annotated-doc==0.0.5 markdown-it-py==4.2.0 mdurl==0.1.2 Pygments==2.21.0 charset-normalizer==3.5.2 idna==3.20 urllib3==2.8.0 certifi==2026.10.23 six==1.17.0 pytest==8.4.2 responses==0.26.3
python3 -B TOOLCHAIN/run.py front setup --verify
```
No model, browser or paid API is needed for the tests.

## Run and test
```sh
python3 -B TOOLCHAIN/run.py front --help
python3 -B TOOLCHAIN/run.py test --out /tmp/front-tests.json
python3 -B TOOLCHAIN/tests/test_phase1_isolation.py
```
The 33-suite run is expected to fail until the remaining coupling is resolved;
its full output is in `docs/TEST_RUN.txt`. The optional `studio-build` target
requires the complete Studio archive and is not supported by this WIP kit.
The sample offline handoff was byte-identical but exported with gaps.
Before staging: `find . -type f -not -path './.git/*' -size +50000000c -print`.
Gitignore cannot enforce size; do not stage files over 50,000,000 bytes.
