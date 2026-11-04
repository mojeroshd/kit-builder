# Kit Builder — Phase 1

See `STATUS.md`, `HANDOFF_SPEC.md`, and `KB_PLAYBOOK.md` for the handoff and workflow.
The sample handoff exports with gaps; a matching rebuild is not factual approval.

## Clone
Authenticate to the private GitHub repository when prompted, then:
```sh
cd /vercel/sandbox/data
git clone --branch main https://github.com/mojeroshd/kit-builder.git KB_CLEAN
cd KB_CLEAN
```
On the original restore machine use `/vercel/sandbox/data`: `/data` was a
symlink, and the safety-checked restorer rejects symlinked ancestors.

## Setup
Requires Linux x86_64, Python 3.13 with pip, Node, ffmpeg/ffprobe and OpenSSL.
```sh
python3 -m pip install --target test-deps --upgrade requests==2.34.2 typer==0.27.3 langdetect==1.0.9 python-dotenv==1.2.4 PyYAML==6.0.3 click==8.5.0 rich==15.0.0 shellingham==1.5.4 annotated-doc==0.0.5 markdown-it-py==4.2.0 mdurl==0.1.2 Pygments==2.21.0 charset-normalizer==3.5.2 idna==3.20 urllib3==2.8.0 certifi==2026.10.23 six==1.17.0 pytest==8.4.2 responses==0.26.3
python3 -B TOOLCHAIN/run.py front setup --verify
```

## Run and test
```sh
python3 -B TOOLCHAIN/run.py front --help
python3 -B TOOLCHAIN/run.py test
```
The test command runs 13 suites and an offline EP2 rebuild in a temporary copy.
It compares the archive's SHA-256 and size with the owner-supplied sample; the
sample archive itself is not stored in git. No paid API is called.
For the full 33-suite historical run: `python3 -B TOOLCHAIN/run.py test --legacy`.
The 20 pending suites and their blockers are in `docs/LEGACY_STUDIO_TESTS.md`.
