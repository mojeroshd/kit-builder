# Gemini machine QC — build + E3 validation gate (2026-11-20)

Task: build the Gemini machine-QC tool per the adopted design (DECISIONS 2026-11-20, "Gemini
multimodal QC adopted"; research report `research_notes/gemini-free-api-episode-qc-20261120-0239/`)
and run the validation gate: prove it on Episode 3's five owner-caught defects before it is
trusted as the pre-publication check.

## What was built

- `TOOLCHAIN/SYSTEM/scripts/python/gemini_qc.py` (CLI wrapper `scripts/gemini_qc.py`),
  standard library only, mirroring `youtube_upload.py`'s layout and conventions.
- Four batched passes, **one generate request each, hard budget (default 5) enforced before
  any request is sent**: video (Files API, `gemini-3.8-flash`, high media resolution),
  audio (verbatim transcript from `gemini-3.5-flash-lite`, diffed **locally** against the
  locked script), stills+thumbnails (one batched request, full-resolution images, optional
  same-name `.txt` context sidecars), text (script vs the episode's **provided sources
  only** — no search grounding). `plan` prints the exact requests offline. HTTP 429 is a
  hard stop (no retry; partial report; exit 3). The API key is read from
  `~/workspace/user/files/API-Gemini.txt` and never printed, logged or written to a report.
- Tests: `scripts/test_gemini_qc.py` — 18 unit tests, all recorded/mocked transports, no
  network, no quota. **18/18 PASS** (`python3 -B -m unittest discover -s scripts -p
  "test_gemini_qc.py"`). Failures during development, all fixed at the root: a difflib
  opcode expectation in a test; a near-empty-transcript guard threshold that rejected a
  9-token test transcript; a dropped connection (`RemoteDisconnected` during a 590 MB
  upload) escaping the transport as a traceback — `http_send` now converts network
  exceptions to `QCError`; an eager script read that crashed a video-only run on a missing
  script path — the script is now read lazily, only for the passes that need it. The video
  pass also gained a `--media-resolution high|default` knob (see the video result below).
- RUNBOOK: new "Gemini machine QC" section with the step-by-step commands.

## Validation setup — what evidence survives

The defective E3 candidate -01 was deleted after the fix round (owner-approved cleanup).
**No defective-era video or still set survives.** Both local copies of the episode video are
the FIXED master (`test-e3-full-candidate-20261119-02`, SHA-256 `8b38672f…`, verified by
hash in `runtime/e3/render-full/` and `runtime/e3/verify-02/`). The gate was therefore run
in the strongest form the surviving evidence allows:

1. **False-positive runs on the fixed master** — the QC must NOT flag the four areas that
   were fixed (D1, D3, D4, D5).
2. **A genuine detection run for D2** — the "TWO SPECULATORS" label was deliberately NOT
   changed in the fix round (see the E3 final-package record), so the defect is still
   present in the fixed master and detection on it is a true detection test.
3. **Defect probes built from the fixed master** for D1, D3, D4, D5 — targeted
   re-introductions of each defect class into real episode frames (construction below).
   Probes test the model's detection of the defect *class* in real pipeline imagery; they
   are not the original defective frames, and the report scores them as such.

Stills were extracted from the fixed master at the staged shot boundaries
(`runtime/e3/shots.tsv`, `directions-v3.json`): chain B4_C2 at 125.2 s (the TWO SPECULATORS
chain), chain B4_C7 at 141.4 s, Strong portraits B5_C5/B5_C6 at 176.7/183.9 s, documents
B2_C9/B6_C12/B8_C11 at 77.7/261.7/372.8 s, end card at 542.5 s, plus the episode thumbnail.
Each still carried a context sidecar (shot id, timestamp, narration line). Working files and
raw reports: `~/workspace/studio-work/runtime/qc-validation/e3/` (report hashes below).

Probe construction (PIL, from the fixed stills):
- `p1-clipped-label.jpg` (SHA `3d3848f6…`): chain-spec still cropped at 81.5% width — the
  right chain card runs off-frame and its label reads "TWO SPECULATOR", cut mid-word.
- `p2-face-out.jpg` (SHA `01c7b4e1…`): Strong portrait cropped to the bottom strip
  (chin/neck only) — no face in frame.
- `p3-credits-overflow.jpg` (SHA `956af188…`): end-card still shifted 300 px left on a
  black canvas — credit lines and URLs run off the edges.
- `p4-highlight-overlap.jpg` (SHA `647b60e2…`): document still with three mis-registered
  translucent highlight bars composited over the genuine highlight — bars overlap each
  other and cross unrelated text lines at the wrong pitch.

## Results per defect

| # | Defect (owner, E3 candidate -01) | Test type | Result |
|---|---|---|---|
| D1 | Chain label clipped/unreadable | Probe (P1) + false-positive (fixed chains) | **DETECTED** on probe: `major text_clipped`, evidence quotes the cut label "TWO SPECULATOR". Fixed-master chains (125.2 s, 141.4 s) **not flagged** — clean. |
| D2 | Weak generic "TWO SPECULATORS" label | **True detection on the real artifact** | **DETECTED**: `major generic_label` on the fixed master itself — "Narration names 'F. Augustus Heinze and Charles W. Morse', but the on-screen label reads 'TWO SPECULATORS'." (stills run A, the run's only finding) |
| D3 | End-card credits overflowing the slide | Probe (P3) + false-positive (fixed end card) | **DETECTED** on probe: `major text_overflow`, evidence quotes the clipped URL. Fixed end card (542.5 s) **not flagged** — clean. |
| D4 | Benjamin Strong portrait, face never visible | Probe (P2) + false-positive (fixed portraits) | **DETECTED** on probe: `blocker face_out_of_frame` — "face is completely cropped out". Fixed portraits (176.7/183.9 s) **not flagged** — clean. |
| D5 | Document highlight bars overlapping | Probe (P4) + false-positive (fixed documents) | **DETECTED** on probe: `minor highlight_overlap` — "highlight bar covers multiple lines incorrectly" (correct class and evidence; severity graded minor, the softest of the five). Fixed documents (77.7/261.7/372.8 s) **not flagged** — clean. |

## The other passes on the fixed master

- **Stills (run A, 1 request, `gemini-3.5-flash-lite`)** — 9 images; exactly one finding
  (the true D2 above); no false positives anywhere. Report SHA `756ce1d4…`.
- **Probes (run B, 1 request, `gemini-3.5-flash-lite`)** — 4/4 probes detected, each with
  the correct defect class and quoting evidence. Report SHA `b4423783…`.
- **Audio (run D, 1 request)** — model transcript 1,426 tokens vs script 1,459; local diff
  produced 52 flags, of which 45 are pure equivalence noise (number forms "seventy"→"70",
  "$42" absorbing "dollars", initials, the transcript's systematic "Knickerbocker"→
  "Nickerbocker" spelling), 6 more equivalence-adjacent (possessives, "u s"→"us",
  "had"→"has"), and 1 plausible flag a reviewer clears against the pipeline's own ASR
  record ("underwrote"→"unwrote"). **No dropped lines, no wrong names, dates or facts** —
  the narration is the ASR-verified locked performance. Recorded limitation: the tool's
  local diff has no equivalence norm yet (the kit's Groq ASR norm has one); until that norm
  is ported, the audio pass is a noisy flagger for gross errors, not a quiet gate. Report
  SHA `5136b649…`.
- **Text (run E, 1 request)** — script checked against the provided sources (source map,
  claim ledger, research brief): **PASS**, all 31 claims supported, zero findings. Report
  SHA `00d874ef…`.
- **Video (runs C1–C4)** — the pass itself is proven, with a provider caveat. C1
  (`gemini-3.8-flash`, high resolution): the 590 MB Files upload succeeded; the generate
  returned **HTTP 503 UNAVAILABLE** ("high demand") — report SHA `2c21a862…`. C2 (same
  configuration, after a pause): the connection dropped mid-run (`RemoteDisconnected`;
  artifacts lost in a VM replacement) — the failure that hardened the transport (above).
  C3 (`gemini-3.5-flash-lite`, high resolution): **503 again** — report SHA `b02afb9e…`.
  C4 (`gemini-3.5-flash-lite`, **default** media resolution, `--media-resolution default`):
  **PASS, zero findings** — "The episode is visually clean with no defects found" — report
  SHA `10d3e1c4…`. Reading: on 2026-11-20 the high-resolution full-video generate (the
  ~162k-token configuration) got no capacity on either model across two attempts, while
  the ~54k-token default-resolution configuration went through immediately; the stills,
  audio and text generates were never refused. At video level the fixed master is
  therefore false-positive-clean at default resolution; the video pass did NOT flag the
  D2 label (it carries no narration context — generic-label detection lives in the stills
  pass, as designed). High-resolution video remains the design default; on a 503 the
  recorded fallback is one default-resolution run, which is a capacity workaround, not a
  retry loop.

## Gate verdict (honest)

The stills modality — the design's primary visual-defect detector — **passed every test the
surviving evidence supports**: 5/5 defect classes detected (one on the real artifact, four
on faithful probes), 0 false positives on the fixed areas in both the stills pass and the
completed video pass. The audio pass works but is noisy without an equivalence norm; the
text pass is clean on a clean script. What was NOT tested, because the evidence no longer
exists: detection on the original defective -01 frames themselves, and any pass's
sensitivity to the original D1/D3/D4/D5 instances in motion (the probes were stills; the
fixed-master video run can only false-positive-test those classes). Also unproven today:
the high-resolution video generate, refused twice with provider 503s (capacity, not a tool
defect — the same request succeeded at default resolution). The QC may therefore be
adopted as the pre-publication check **with the stills pass as the primary visual gate**
and the existing mechanical gates (ASR word-match, no-repeat audit) remaining in force
alongside it, exactly as the adoption decision required until the gate was proven.
Validation spend: 7 generate requests total (runs A, B, D, E, C1, C3, C4) plus 4 video
uploads — inside one day's reported free quota for the routine model, with the two 503s
charged to the quality model's day by the provider, not by this tool's budget counter.
