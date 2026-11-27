# v2.11 Batch 10 — Singleton 43 (the upload/visibility split)

Status: BUILT — implementation, fixtures, RED/GREEN
receipts and the baseline/post sweep reconciliation
all recorded (§6/§7); awaiting the coordinator's
two-stage review.
Branch `task/v211-build`, batch-start HEAD **7353a6d**
(Batches 0–9 accepted and pushed).
Spec: BUILD-BRIEF-v3 §1 row 18 (Singleton 43,
viewing-first upload) and §2 Batch 10 section;
CLASS-MAP-v2 item 43 (§1 inventory + the singleton
discussion: "43 closes by construction (privacy forced
in the call)"). The brief supersedes the class map and
this ledger where they differ.

## 1. Inventory survey (recorded BEFORE any code change)

### 1.1 The tool as it stands

- `scripts/youtube_upload.py` is a thin shim;
  the implementation is
  `TOOLCHAIN/SYSTEM/scripts/python/youtube_upload.py`
  (1,078 lines, standard library only).
- HALF of item 43's construction already exists: the
  insert body is private by construction —
  `PRIVACY_STATUS = "private"`, `build_video_body()`
  emits nothing else, and `assert_private()` is
  re-checked inside `resumable_upload()` before the
  first request. No caller can upload a video AS
  public today.
- The live defect is the OTHER half, in three parts:
  1. **Approval gates the upload.** `cmd_upload`
     refuses without `--approved` — a boolean the
     CALLER asserts — and requires `--state` with it.
     The whole Gate-5 boundary (channel binding,
     daily slot, sealed state record) sits on the
     upload path. This contradicts the owner's
     viewing-first rule (2026-11-25: the full video
     goes to YouTube PRIVATE first, for his viewing;
     approval comes FROM watching), so no viewing
     upload is possible through the tool at all.
  2. **The bypass driver.** Because of (1), E10's
     viewing upload ran through the interim driver
     `runtime/e10/viewing-upload.py` (27 lines,
     sha256 4b9d2dd3…53e), which imports the tool's
     library pieces and drives them directly —
     channel check, body build, resumable upload —
     a second copy of the upload contract in use,
     outside the CLI and its records.
  3. **A visibility value rides the upload call.**
     `build_video_body(metadata, publish_at=...)`
     puts `status.publishAt` into the INSERT body:
     a scheduled flip to public is a visibility
     change, and today it is a parameter of the
     upload itself, asserted alongside `--approved`.
- No visibility-change call exists anywhere in the
  tool: there is no `videos.update` — after upload,
  publication/scheduling is a manual Studio act or
  the insert-time publishAt above.

### 1.2 The approval record already exists (reuse, not reinvention)

- Batch 2's seal model is the record shape (§2 of the
  brief: this batch "depends on Batch 2's
  seal/approval model only for its record shape").
  `verify_state_record(state_path, video_path)`
  already verifies the approval end-to-end: the
  episode-state record's `final_package` stage
  verifies rule-clean under `episode_state` (the
  seal re-derives the final-package artifact's
  SHA-256), the video file's SHA-256 must equal the
  sealed `full_render` entry, the final-package
  record must state QC explicitly (R4-D: qc_status
  AND the content-validated gemini_qc block AND a
  deliverable hash bound to the same file), every
  listed asset must declare an acceptable
  rights_status, and a high voice repair count
  requires a repair_note. Approval is therefore
  already hash-bound — to the sealed final_package
  record AND to the exact file. The split moves
  this verification from the upload path to the
  visibility-change path; it does not redesign it.
- `validate_publish_slot()` + `_scheduled_publish_ats()`
  already implement the daily-slot rule (16:00
  America/New_York, one episode per New York date);
  they move with the publishAt they govern.
- `scripts/publication_step.py` does NOT call
  youtube_upload (it builds an offline private
  draft) — no coupling to update.
- `docs/STAGE_RULES.md` cites the tool only for the
  P7 language defaults — no approval procedure
  lives there; no STAGE_RULES change is needed.
- `docs/RUNBOOK.md` §"YouTube private-draft upload"
  documents the old one-act procedure ("--approved
  asserts the owner's acceptance", `--publish-at`
  on the upload) — a doc change, CE-B10-3.

### 1.3 The existing suite pins the old contract

`scripts/test_youtube_upload.py` (the tool's own
suite) pins two pieces of the OLD shape:

- `PublishAtTests` (4 tests): publishAt is carried
  by the insert body (`build_video_body(...,
  publish_at=...)` → `status.publishAt`, and the
  value reaches the resumable-insert request body).
- `UploadOrderingTests` (3 tests): `cmd_upload`'s
  composition is channel → state record → upload,
  driven with `approved=True, state=..., publish_at`
  arguments.

Both are re-shaped under CE-B10-1 / CE-B10-2 (§4) —
the properties they protect (publishAt validated;
verification completes before any mutating call)
are preserved and re-pinned on the new paths.

### 1.4 Environment note

`scripts/bootstrap_sandbox.py` fails in this VM
(`[Errno 2] No such file or directory: '/data'` —
it prepares fresh checkouts under /data). The
worktree is already prepared (Batches 1–9 ran here);
suites run directly, exactly as in Batches 8/9.
Recorded so the failure is not mistaken for a
batch defect.

## 2. Baseline (recorded BEFORE any code change)

Full sweep via `runtime/v211-batch10-work/run_suites.sh
baseline` (Batch 9's harness, output dir re-pointed):
every `scripts/test_*.py` + every FROZEN
`*_negative_tests.py`/`negative_tests.py` under
py3.12, plus the interpreter-sensitive set under
py3.13+kitdeps313. Signature at 7353a6d (66 runs;
logs in `runtime/v211-batch10-work/baseline/`):

- All rc=0 except exactly the six py3.12 standing-red
  lines of Batch 9's signature — `test_v211_batch6`,
  `asset_mix`, `fix3_face`, `preflight`, `v27`,
  `window_gates` rc=1 (the py3.12 environment family:
  no cv2 / no detector deps) — and the py3.13 set
  (asset_mix, fix3_face, preflight, window_gates,
  batch6) is all rc=0, confirming the coordinator's
  PM-B8-4 fix holds at this HEAD.
- Two harness-integrity notes. (1) The sweep's glob
  was fixed at launch, before this batch's new suite
  existed, so `test_v211_batch10` is absent from the
  baseline by construction; it appears in the post
  sweep as the one expected new line. (2)
  `test_youtube_upload` runs late in the glob and
  the worktree copy was re-shaped mid-sweep; its
  baseline rc is 0 either way, proven separately:
  the pristine suite (62 tests) against the pristine
  module in the RED worktree returns rc=0, and the
  re-shaped suite (64 tests) against the built
  module returns rc=0 (§7). No other suite imports
  the upload module, so no other baseline line is
  affected by the mid-sweep edits.

## 3. Design

The two acts are separated; each act's gate matches
what the act can do.

### 3.1 `upload` — the viewing upload (no approval)

- The subcommand loses `--approved`, `--state` and
  `--publish-at` entirely (argparse refuses them —
  there is nothing to pass). It keeps `--package`,
  `--video`, `--captions`, `--thumbnail`, `--title`,
  `--category-id`, `--client`, `--token`, and gains
  optional `--record-out PATH`.
- `build_video_body(metadata, category_id)` loses
  its `publish_at` parameter: the insert body is
  `{snippet, status: {privacyStatus: "private",
  selfDeclaredMadeForKids: false}}` — no visibility
  parameter exists to supply.
- `assert_private()` is extended: a body carrying
  `publishAt` in its status is refused like a
  non-private one (a scheduled flip smuggled into
  the insert is a visibility change in the wrong
  call). `resumable_upload()` keeps re-checking
  before the first request.
- Flow: parse package → build body → OAuth token →
  `verify_channel()` (channel binding stays — it is
  a safety invariant about WHERE the video lands,
  kept by the interim driver too; it is not an
  approval) → `resumable_upload()` → captions +
  read-back and thumbnail as before.
- The command emits an **upload record** (printed
  as one `UPLOAD_RECORD <json>` line; also written
  to `--record-out` when given):
  `{kind: "youtube_upload_record", purpose:
  "viewing", approved: false, note: "viewing is
  not Gate-5 approval…", video_id, video_sha256,
  privacyStatus: "private"}`. The record states
  viewing ≠ approval on its face (brief row 18).

### 3.2 `set-visibility` — the Gate-5 visibility change (separate call)

- New subcommand. Args: `--video-id` (required),
  `--video` (the uploaded file, required — its hash
  is the binding), `--state` (the episode's
  episode-state.json, required), `--client`,
  `--token`, and exactly one of `--publish`
  (immediate) or `--publish-at <ISO UTC>`
  (scheduled).
- Flow, all verification BEFORE any mutating call:
  OAuth token → `verify_channel()` →
  `verify_state_record(state, video)` — the
  hash-bound approval: the sealed final_package
  record must verify and the file's SHA-256 must
  equal the sealed full_render entry; a missing or
  unverifiable record refuses, a hash mismatch
  refuses — → for `--publish-at`,
  `validate_publish_slot()` against the channel's
  held slots → ONE `videos.update` call.
- New transport function
  `update_video_status(token, video_id, *,
  privacy_status=None, publish_at=None, http=...)`:
  PUT `{API_BASE}/videos?part=status` with body
  `{"id": video_id, "status": {...}}`. The only
  shapes it can emit: `{privacyStatus: "public",
  selfDeclaredMadeForKids: false}` (publish now) or
  `{privacyStatus: "private", publishAt: <validated>,
  selfDeclaredMadeForKids: false}` (schedule). Any
  other target refuses before a request.
- The command prints a `VISIBILITY_RECORD <json>`
  line binding the change to the approval it rode
  on: `{kind: "youtube_visibility_record", video_id,
  video_sha256, final_package_sha256 (from the
  sealed state record), status: <the exact status
  object sent>}`.

### 3.3 The interim driver is merged in, then retired

The tool's `upload` now performs exactly the
driver's flow (load client/token → verify channel →
parse package → build body → resumable upload), so
the contract lives in one place. Conflict recorded:
the coordinator's brief for this batch calls
runtime episode copies untouchable, while
BUILD-BRIEF-v3 row 18 requires the driver be
"merged in, then retired" so no second copy of the
upload contract survives — and the same coordinator
brief states the frozen brief wins on conflict.
Resolution: the driver file is retired by replacing
its contents with a tombstone stub that contains NO
upload contract (no imports of the tool, no request
construction) and exits non-zero with a pointer to
`scripts/youtube_upload.py upload`. The original's
sha256 (4b9d2dd3…53e, 27 lines) is recorded above
(§1.1) so the act is auditable; no episode artifact,
state record or sealed file is touched.

### 3.4 Docs

`docs/RUNBOOK.md` §"YouTube private-draft upload":
the per-episode procedure becomes two acts —
(1) viewing upload (no approval; the record says
viewing ≠ approval), (2) after the owner's Gate 5
acceptance, `set-visibility` with `--state`/`--video`
(the approval is the sealed record, not a flag);
the `--publish-at`-on-upload paragraph is replaced
by the scheduling form of `set-visibility`. The
section's hard-rule sentence is updated to name
both halves of the construction.

## 4. Pre-registered changed expectations (CE list)

Recorded BEFORE implementation. Any expectation
change beyond this list is a regression unless
added here with evidence before the batch closes.

- **CE-B10-1 (PublishAtTests)**: the publishAt-on-
  insert expectations are DELETED as a shape and
  re-pinned on the update path: the insert body
  never carries publishAt (there is no parameter);
  malformed publishAt is refused by
  `update_video_status`/`validate_publish_at` on
  the set-visibility path; a valid publishAt
  reaches the UPDATE request body with
  privacyStatus still "private". The asserted
  property (scheduling exists, is validated, and
  never makes the insert public) is preserved.
- **CE-B10-2 (UploadOrderingTests)**: the ordering
  property relocates. cmd_upload's composition is
  channel → upload with NO state verification and
  NO approval arguments (the fixture namespace
  carries exactly the new fields, so reading a
  removed field errors). The
  verification-before-mutation property is
  re-pinned on cmd_set_visibility: channel → state
  record → slot → update, and a verification
  failure means the update callable never runs.
- **CE-B10-3 (RUNBOOK)**: the documented procedure
  changes per §3.4. Documentation only.
- **CE-B10-4 (module docstring + CLI help)**:
  rewritten to the two-act contract. Cosmetic;
  no behaviour beyond §§3.1–3.2.

## 5. Fixture plan (`scripts/test_v211_batch10.py`)

Every fixture runs RED against pristine 7353a6d
first (receipt: `fixtures-red-batch10.txt`; the RED
vehicle is a pristine worktree of the batch-start
HEAD with only the batch's test files copied in —
the new suite AND the re-shaped
`test_youtube_upload.py`), then GREEN after the fix
(`fixtures-green-batch10.txt`). Batch-scoped names,
standing rule. ALL fixtures run against a fake
transport patched at the module's `http_request`
(+ `access_token` stubbed; `load_client` reads a
real temp client file): NO real YouTube calls, NO
real uploads. Both commands are driven end-to-end
through `main()` argv (the Batch 8 acceptance rule:
whole-program runs, not only part-level calls).

- **B10-1 (viewing upload must-build; brief: "a
  viewing upload succeeds without --approved; its
  record shows viewing ≠ approval")**: CLI `upload`
  with no approval anywhere succeeds; the captured
  insert request body has `status.privacyStatus ==
  "private"` and NO `publishAt` key; the emitted
  UPLOAD_RECORD states `purpose: "viewing"` and
  `approved: false`; exit 0.
- **B10-2 (no flag combination produces a public
  upload; task fixture c)**: `upload --approved`,
  `upload --publish-at <valid ISO>`,
  `upload --state <path>`, `upload --privacy public`
  each die at argparse (SystemExit 2) with ZERO
  transport calls captured.
- **B10-3 (unapproved visibility change REFUSED;
  brief Gate-5 pair, refuse half; task fixture a)**:
  `set-visibility --publish` with a `--state` path
  that does not verify (missing file) exits 2 and
  issues ZERO `videos.update` requests; the same
  call without `--state` dies at argparse.
- **B10-4 (hash-mismatched approval REFUSED; task
  fixture b)**: a fully valid sealed state record
  (built with `episode_state.record_stage`, the
  existing suite's builder shape) whose sealed
  full_render hash belongs to a DIFFERENT file than
  `--video` → exit 2, zero update requests.
- **B10-5 (approved visibility change PERMITTED;
  brief Gate-5 pair, permit half; task fixture e)**:
  valid sealed record + matching file →
  `set-visibility --publish` exits 0 and issues
  exactly ONE PUT `/videos?part=status` whose body
  is `{id, status: {privacyStatus: "public",
  selfDeclaredMadeForKids: false}}` (asserted on
  the request body, adjudication-2 item I); the
  VISIBILITY_RECORD binds the final_package sha
  and the video sha.
- **B10-6 (scheduled form)**: `--publish-at
  2026-11-30T21:00:00Z` (16:00 EST) with a valid
  record and a free slot → the update body is
  `{privacyStatus: "private", publishAt: <value>,
  selfDeclaredMadeForKids: false}`; a wrong-time
  `--publish-at ...T20:00:00Z` is refused with
  zero update requests.
- **B10-7 (insert-body guard)**: a hand-tampered
  insert body carrying `status.publishAt` is
  refused by `resumable_upload` before any request
  (the extended `assert_private`).

The state-record fixtures reuse the existing
suite's proven builder (episode_state.record_stage
over synthetic stage files + an R4-D-valid
final-package record) — reuse ladder rung 2.

**Exit checks:** none named for this batch (no
E-1-style condition). The full regression sweep
(§7) is the exit gate, plus the tool's own suite.

## 6. Implementation (as built)

All in `TOOLCHAIN/SYSTEM/scripts/python/
youtube_upload.py` unless named otherwise:

- **Docstring + boundary comment** rewritten to the
  two-act contract (§3); the audit-2026-11-22
  boundary verifications are now described as gating
  the visibility change.
- **`build_video_body(metadata, category_id)`** —
  the `publish_at` parameter is DELETED; the emitted
  status is exactly `{privacyStatus: "private",
  selfDeclaredMadeForKids: false}`.
- **`assert_private()`** — extended: a status
  carrying `publishAt` refuses with the smuggled-
  visibility message. `resumable_upload()`'s
  pre-request re-check is unchanged and now covers
  both halves.
- **`update_video_status(token, video_id, *,
  privacy_status=None, publish_at=None, http=None)`**
  (new) — the one visibility-change call: PUT
  `/videos?part=status`; emits only the publish-now
  shape or the scheduled shape (§3.2); any other
  target, or both shapes at once, refuses before a
  request. Returns the exact body sent, so the
  caller's record states what was sent rather than
  a reconstruction.
- **`verify_state_record()`** — unchanged checks;
  its report gains `final_package_sha256` (read
  from the sealed record it already loads) so the
  visibility record can name the approval it rode
  on.
- **`cmd_upload`** — rewritten as the viewing
  upload (§3.1): no approval/state/slot code at
  all; channel binding, upload, captions +
  read-back, thumbnail; prints and (with
  `--record-out`) writes the UPLOAD_RECORD.
- **`cmd_set_visibility`** (new) — §3.2's
  composition: channel → `verify_state_record` →
  slot (scheduled form only) → one
  `update_video_status` call → VISIBILITY_RECORD
  binding `video_sha256` + `final_package_sha256`
  + the exact status object sent.
- **CLI** — `upload` loses `--approved`, `--state`,
  `--publish-at`, gains `--record-out`;
  `set-visibility` is added with required
  `--video-id`/`--video`/`--state` and a required
  mutually exclusive `--publish` / `--publish-at`
  group. Verified through the real shim
  (`scripts/youtube_upload.py upload --help`,
  `set-visibility --help`, and `--approved` dying
  at argparse).
- **`scripts/test_youtube_upload.py`** — re-shaped
  per CE-B10-1/CE-B10-2: `PublishAtTests` now pins
  publishAt on the update path (and its absence —
  as a TypeError — on the insert builder);
  `UploadOrderingTests` pins channel → upload with
  no state verification (args namespace carries
  exactly the new fields); new
  `VisibilityOrderingTests` pins channel → state →
  update with verification-failure ⇒ no update.
  All other classes untouched.
- **`docs/RUNBOOK.md`** — §3.4 applied: the
  section head and the per-episode commands now
  describe the two acts (viewing upload; then
  set-visibility with the sealed record as the
  approval), including the scheduled form.
- **Interim driver retired** — `runtime/e10/
  viewing-upload.py` replaced by the tombstone of
  §3.3 (no tool imports, no request construction;
  running it exits 1 with the pointer; verified).
  Outside the repo, so it is not part of the batch
  commit; the act and the original's sha256 are
  recorded here and in §1.1.

**Post-mortem (PM-B10-1, RED vehicle):** the first
RED attempt put the pristine worktree in /tmp,
which is a 512 MB tmpfs with ~152 MB free in this
VM; `git worktree add` died mid-checkout ("Could
not reset index file to revision 'HEAD'"). Root
cause: /tmp capacity, not git state — `git worktree
list` showed no partial registration and the path
did not exist. Fix: the RED vehicle lives under
`runtime/v211-batch10-work/red-tree` (disk-backed),
the batch's own work dir. No retry was attempted
before this was understood; the re-run produced
the recorded RED (§7).

## 7. Results

**RED** (`fixtures-red-batch10.txt`, pristine
7353a6d + the batch's test files only):
`test_v211_batch10.py` — 7 tests, FAILED
(failures=7): every fixture red against the old
tool, including B10-7, where the old guard let a
publishAt-carrying insert body reach the transport.
`test_youtube_upload.py` (re-shaped) — 64 tests,
FAILED (failures=1, errors=7): the re-shaped
PublishAt/ordering expectations fail against the
old implementation, as registered.

**GREEN** (`fixtures-green-batch10.txt`, the built
tree): batch10 suite **7/7 OK** — B10-1 viewing
upload with no approval input (insert body private,
no publishAt; UPLOAD_RECORD purpose "viewing",
approved false); B10-2 all four forbidden flag
shapes dead at argparse with zero transport calls;
B10-3 unapproved visibility change refused, zero
updates; B10-4 hash-mismatched approval refused,
zero updates; B10-5 approved change permitted —
exactly one PUT `/videos?part=status` with
`privacyStatus: "public"` in the body, and the
VISIBILITY_RECORD bound to the sealed
final_package sha + video sha; B10-6 scheduled
form carries publishAt on the update body with
privacyStatus private, wrong-time refused;
B10-7 tampered insert body refused pre-request.
The tool's own suite: **64/64 OK** (62 at baseline;
+3 VisibilityOrderingTests, −1 net from the
ordering re-shape, PublishAtTests re-pinned at 4).

**Baseline → post reconciliation:** the full
harness (§2) re-run on the built tree (67 runs).
Diff of the two signatures: the ONLY new line is
`test_v211_batch10 rc=0`; every pre-existing suite
is unchanged, and the six py3.12 standing-red lines
(batch6, asset_mix, fix3_face, preflight, v27,
window_gates) reproduce exactly, with the py3.13
set all rc=0. Zero movers — CE-B10-1/CE-B10-2's
re-shapes are the only expectation changes, and
both suites are green in both sweeps.

**Clean-corpus note:** the changed surface is a
publication tool whose consumers are synthetic by
design (fake transport; sealed-record fixtures
built by episode_state's own record path); the
corpus leg is the full regression sweep above,
which includes the E8–E10 packet fixtures.

## 8. Named follow-ups (not built, with reasons)

- **Real-world first use:** the first production
  `set-visibility` run happens at E11's Gate 5
  (the fixtures prove the contract against a fake
  transport; no real YouTube call was made in this
  batch, by rule). If E11's publication instead
  goes through Studio by the owner's hand, the
  command remains fixture-proven only — recorded
  here so the gap is named, not implicit.
- **`docs/DECISIONS.md`** still describes the 2026-
  11-19 upload decision in its original one-act
  form. It is a historical decisions record and was
  NOT rewritten; the current contract lives in the
  module docstring, the RUNBOOK section and this
  ledger. A dated superseding decision entry is
  the coordinator's call, not this batch's.
- The E10 viewing upload itself was performed by
  the now-retired driver and stands as shipped
  history; nothing about it re-opens.

**Lessons**: `lessons-pending-batch10.json`
(append-ready; append_lesson.py NOT run — the
coordinator appends after convergence, per the
round's standing arrangement).

## 9. Coordinator two-stage review — ACCEPTED (2026-11-26)

**Stage 1 — spec compliance.** Row 18 / item 43
closes by construction, as the class map required:
the upload call carries no visibility parameter
(the `publish_at` parameter is deleted, not
deprecated; `assert_private` refuses a publishAt-
carrying body before any request), and the
visibility change is a separate call gated by the
sealed record, not a flag. The inventory's
correction of the commissioning brief's framing
stands and is the honest one: privacy was already
forced in the insert body; the live defects were
the caller-asserted `--approved` gate on the
upload, `publishAt` riding the insert, and the
absence of any visibility-change call — the three
together forced E10's viewing upload through a
side driver. The Gate-5 pair is proven in both
directions (B10-3/B10-4 refuse with zero update
calls; B10-5 permits exactly one, body asserted).
The approval verification is Batch 2's
`verify_state_record` reused unchanged (reuse
ladder rung 2); its report gains only the
final_package sha the visibility record names.
All fixtures run end-to-end through `main()` argv
against a fake transport — no real YouTube call
was made. The §3.3 conflict (runtime copies vs
row 18's "merged in, then retired") was resolved
as the commissioning brief itself directed — the
frozen brief wins — and the retirement is a
tombstone with the original's sha256 recorded;
no episode artifact, state record, or sealed
file was touched.

**Stage 2 — quality (coordinator's own runs on
bd64437).** `test_v211_batch10.py` 7/7 OK;
`test_youtube_upload.py` 64/64 OK. Baseline→post
sweep diff is exactly the new suite's line; the
six py3.12 standing-red lines reproduce; the
py3.13 set stays green. PM-B10-1 (the /tmp
capacity failure of the first RED vehicle) is
recorded with its root cause before the retry —
the round's post-mortem discipline held.

**Coordinator act on §8's open item:** the dated
superseding entry for the 2026-11-19 one-act
upload decision is appended to docs/DECISIONS.md
in this acceptance commit. The remaining §8 item
(first production `set-visibility` run at E11's
Gate 5) is a named production follow-up, not a
build gap.

**Verdict: ACCEPTED.**
