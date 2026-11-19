# YouTube private-draft upload + E2 thumbnails

Step: Stage 5 (Routine production) — Gate 5 delivery route: after owner acceptance, an episode goes from its private GitHub release to a private YouTube draft; the owner publishes.
Reuse: owner-accepted E2 candidate `test-e2-full-candidate-20261118-01` and its delivered publication package; `scripts/publication_step.py` (metadata limits + `validate_owner_image` reused for thumbnail QA); E2 pool imagery for the thumbnails. No existing uploader found; searched: both repos and releases for `videos.insert`, `thumbnails.set`, `captions.insert`, OAuth upload tooling (only the research tool's read-only API client exists).

## Goal and plan

Owner decisions recorded in `docs/DECISIONS.md` (2026-11-19): (1) episodes upload from GitHub to the owner's channel via the official YouTube Data API v3 as PRIVATE drafts after his approval, first test = Episode 2; he publishes himself. (2) The agent makes the thumbnail images (programmatic compositing over real period imagery), superseding the owner-made arrangement; `TOOLCHAIN/RULES/thumbnail-policy.md` wording updated to match (C33).

Plan: build a stdlib-only resumable uploader with a hard-coded private guard → unit tests → dry-run against the real E2 package and release → real GitHub download of the E2 assets with SHA-256 verification → owner step list for the one-time Google setup → build and visually QA the three E2 thumbnails. No Google Cloud project is created and no YouTube call is made in this task (no credentials exist yet).

## Results

- Tool: `TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py` + CLI wrapper `scripts/youtube_upload.py`. Subcommands: `parse`, `dry-run`, `download`, `auth-url`, `auth-exchange`, `upload` (requires `--approved`). Resumable upload implemented over `http.client` (308/Range resume), captions via multipart `captions.insert`, thumbnail via `thumbnails.set`. OAuth scopes: `youtube.upload` + `youtube.force-ssl` (captions). Secrets only in `~/workspace/user/files/` (0600): `Token-Github.txt`, `YouTube-OAuth-Client.json`, `YouTube-OAuth-Token.json`.
- Tests: `python3 -B scripts/test_youtube_upload.py` — 15/15 PASS (package parsing incl. the real E2 format, privacy guard incl. refusal before any HTTP call, OAuth helpers, resumable flow with a mid-chunk resume, caption multipart). `shortcut:` the test file is standalone, not yet registered in `front-test-boundary.json`/`front_acceptance.py`; registering a new suite needs the registry regeneration procedure, left as a follow-up.
- Dry run (real): package parsed — recommended title "The Only Time America Paid Off Its Entire National Debt", 8 tags, description 2,473 bytes; release lookup listed all 6 assets; body status `private`.
- Download (real): `captions.srt` (11,765 B), `SHA256SUMS`, `e2-publication-package.md` and the full video `e2-1837-national-debt-full-1080p.mp4` (579,932,523 B) downloaded to `~/workspace/studio-work/runtime/youtube-upload/e2/`; video SHA-256 `47c1bc729ddbf8fd0bc8c2f42c4831d067c372d2e569bbd73052690d33ca1f3e` — matches the accepted candidate and SHA256SUMS.
- Bootstrap note: `scripts/bootstrap_sandbox.py` fails in this VM with `No such file or directory: '/data'` (pre-existing environment layout issue, same as the main checkout); work proceeded in a separate worktree so the concurrent E3 full-render branch was not disturbed.

## Owner step list — one-time Google setup (relay verbatim, simple Persian)

۱. با همان حساب گوگلی که کانال یوتیوبت روی آن است، وارد شو و برو به console.cloud.google.com
۲. بالای صفحه روی انتخاب پروژه بزن و «New Project» را انتخاب کن؛ یک اسم ساده بده (مثلاً My YouTube Upload) و «Create» را بزن. صبر کن پروژه ساخته و انتخاب شود.
۳. از منوی سمت چپ برو به «APIs & Services» و بعد «Library». «YouTube Data API v3» را جستجو کن، بازش کن و «Enable» را بزن.
۴. برو به «APIs & Services» و بعد «OAuth consent screen». گزینه «External» را انتخاب کن و «Create» را بزن. فقط اسم برنامه و ایمیل پشتیبانی (ایمیل خودت) را پر کن و تا آخر «Save and Continue» بزن. در همان صفحه دکمه «Publish App» را بزن و تأیید کن (این کار لازم است تا دسترسی ما بعد از ۷ روز قطع نشود).
۵. برو به «APIs & Services» و بعد «Credentials». روی «Create Credentials» بزن و «OAuth client ID» را انتخاب کن. نوع برنامه را «Desktop app» بگذار و «Create» را بزن.
۶. در پنجره‌ای که باز می‌شود «Download JSON» را بزن. فایل دانلودشده را با نام YouTube-OAuth-Client.json در پوشه فایل‌های محافظت‌شده (همان جایی که بقیه کلیدها هست) بگذار و به من بگو «فایل آماده است». داخل فایل را برای هیچ‌کس نفرست.
۷. بعد من یک لینک ورود بهت می‌دهم. آن را با همان حساب کانال باز کن، اگر هشدار «برنامه تأیید نشده» آمد روی «Advanced» و بعد لینک رفتن به برنامه بزن (برنامه مال خودت است)، دسترسی آپلود را «Allow» کن. صفحه‌ای که بعدش باز می‌شود خطا می‌دهد و لود نمی‌شود؛ اشکالی ندارد: آدرس کامل همان صفحه را از نوار آدرس کپی کن و برای من بفرست. تمام.

English reference for the agent: (1) console.cloud.google.com signed in as the channel's Google account → (2) project picker → New Project → Create → (3) APIs & Services → Library → YouTube Data API v3 → Enable → (4) OAuth consent screen → External → fill app name + support email → Save and Continue → Publish App → (5) Credentials → Create Credentials → OAuth client ID → Desktop app → Create → (6) Download JSON → save as `YouTube-OAuth-Client.json` in `~/workspace/user/files/` → (7) agent runs `python3 -B scripts/youtube_upload.py auth-url`, owner opens the link, clicks through the unverified-app warning (Advanced → Go to project), allows, copies the full `http://127.0.0.1:8765/?code=...` address-bar URL back → agent runs `auth-exchange --code <pasted URL>`.

## E2 thumbnails — build and review notes

Method: `~/workspace/studio-work/runtime/youtube-upload/build_e2_thumbnails.py` (Pillow; 2x supersample, code-rendered Noto Serif Display Black text, graphite/gold/ivory channel palette). Delivered to `~/workspace/your_files/e2-thumbnail-1.jpg` … `-3.jpg`; each passes `publication_step.validate_owner_image` (JPEG, 1280×720, ≤ 2 MB) and was visually checked at full size and at 320×180 (all three texts legible, no clipping or distortion).

| # | Paired title | On-image text | Base (real E2 pool material) | Final SHA-256 |
|---|---|---|---|---|
| 1 | The Only Time America Paid Off Its Entire National Debt | DEBT: ZERO | Treasury document page, Washington, Aug 29 1835 (pool: `downloads/e2-dedup-candidates-20261118-01/treasury-1835.tif`), graphite treatment; ZERO as a code-drawn red stamp overlay | `92716bfe8d5b90bcbacbf4315504586796ccaf3204d68407e2945075dc7f9f0f` |
| 2 | America Had a $17.9 Million Surplus. Then the Banks Broke. | $17.9M SURPLUS | Second Bank photo, HABS/LOC (`public/images/e2-v2-shot-031-turn1c-second-bank.jpg`) + real ca.1830 Merchants & Planters Bank $5 note as a tilted card | `5e2f7e8fa6983a5f695a0e4c0bdf053f1f5c71bae57a4c4545c3817cbcff6816` |
| 3 | When the Government Demanded Gold — and Paper Money Collapsed | GOLD ONLY | The Specie Circular page itself, Treasury Department, Jul 11 1836 (`public/images/e2-treasury-specie-circular-1836-crop.png`) — its text orders payment in "gold and silver" | `d340688dc6481d34e3b17c0f13ac1cf7a37112a9a2ac143f914b75b0033d8780` |

Deviations from the package's authored concepts (real-photo route preferred, per brief): #1 uses a period Treasury document page as the ledger texture rather than a literal ledger; #2 replaces the scattering-notes/locked-vault scene with the bank facade + a real banknote; #3 replaces the land-office human scene with the actual circular document. No generated imagery anywhere; all text/numbers are code-rendered.

## Post-mortem — first suite run (fixed before merge)

First branch-vs-main comparison of the default suite (same interpreter + kitdeps, this VM): branch 750 ran / 6 failures / 101 errors vs main control 750 ran / 3 failures / 101 errors. The 3 branch-only failures were all in `tests/test_front_route.py` (RouteView). Root cause: the route view treats every new `##`/`###` RUNBOOK heading between the research-scope and friction sections as an unmapped route step by design, so the new upload section added a phantom step and blocked the publication step. Fix: the upload procedure now lives inside the existing `## Studio` section body under a bold lead line, with no new heading; `test_front_route.py` then passes 25/25. The remaining failures/errors are the pre-existing environmental set, identical on main (owner-verification tests need a non-root isolated agent; `/data` layout absent). Docs test: 12/12 PASS.

## Not done / blocked

- No YouTube upload: no OAuth credentials exist until the owner completes the one-time setup above. After that, the E2 pilot is: `download` (done, reusable) → `upload --approved` with captions + one owner-chosen thumbnail.
