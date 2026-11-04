# Kit Builder — Phase 1 (candidate; not yet verified)

This candidate is not ready to publish: the unchanged test runner requires omitted
Studio files. The original restore is unchanged; do not remove tests or bypass checks.
See `HANDOFF_SPEC.md` for the video-builder interface and `KB_PLAYBOOK.md` for workflow.

## Clone
```sh
cd /vercel/sandbox/data
git clone https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```
Use the canonical `/vercel/sandbox/data` location when restoring on the original
machine: `/data` was a symlink, and the restorer refuses symlinked ancestors.
The clone command applies only after a repository has actually been published.

## Setup
Requires Linux x86_64, Python 3.13 with pip, Node, ffmpeg/ffprobe and OpenSSL.
```sh
python3 -m pip install --target test-deps --upgrade requests==2.34.2 typer==0.27.3 langdetect==1.0.9 python-dotenv==1.2.4 PyYAML==6.0.3 click==8.5.0 rich==15.0.0 shellingham==1.5.4 annotated-doc==0.0.5 markdown-it-py==4.2.0 mdurl==0.1.2 Pygments==2.21.0 charset-normalizer==3.5.2 idna==3.20 urllib3==2.8.0 certifi==2026.10.23 six==1.17.0 pytest==8.4.2 responses==0.26.3
python3 -B TOOLCHAIN/run.py front setup --verify
```
Only install packages from a trusted source; no model, browser or paid API is needed.

## Run and test
```sh
python3 -B TOOLCHAIN/run.py front --help
python3 -B TOOLCHAIN/run.py test --out /tmp/front-tests.json
```
The candidate test currently stops in `SYSTEM/manager.py` before tests run: the
build first requires an excluded Studio fixture: `SYSTEM/runtime/shared/skills/explanatory-motion-examples/filetype-sort/qa/check.cjs`.
Do not infer that any unrun test passed. A fresh clone has not been verified.
For new work, follow the playbook and obtain separate scoped owner consent.
Before staging, check size: `find . -type f -not -path './.git/*' -size +50000000c -print`.
Gitignore cannot match file sizes; do not stage any file over 50,000,000 bytes.
