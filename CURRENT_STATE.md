# K25 addendum — 2026-11-04

- Future restores on this machine: use the canonical destination under `/vercel/sandbox/data` rather than `/data`, because `/data` is a symlink and the restorer refuses symlinked destination ancestors. Keep the safety check enabled.

- Pre-package active suite: 1,225 tests, 0 failures/errors/skips (62 new tests). Full result: K25_ACTIVE_TESTS.json. Clean-restore results are reported separately at delivery.

- New preferred Studio package: `EP2_HANDOFF_K25.zip`; SHA-256 `6d5eaecc9a5d4065d222d8ad2f6347e45f8da66e48a583b8c242620db22bf2f2`. The original handoff remains untouched.
- Additive directing-inputs@1: 81 shots, 23 topic boards (all 3-5 sentences), 163 exact labels, 22 canonical entities and 2 MISSING needs (civilian public, decision junction).
- All shots carry the existing non-none visual_intent. Every label has a validated global word-entry range; all 12 matched:false entries are excluded.
- B1_C5 uses the owner's three explicitly named labels and produces the sole directing warning. Pending catalog plates remain not owner-cleared.
- New exports require project-root DIRECTING_INPUTS.json and PLATE_CATALOG.txt; the bundled README documents the independent sidecar version. The v2 shot schema, locked script, Text Lock, accepted word/timing files, audio, ledger and legacy data are unchanged.
- One pre-existing unverified-claim source gap remains visible in the bundle; no new factual, artwork, render or publication acceptance is asserted.
- Current task authority is recorded in EPISODE_2/K25_OWNER_REQUEST.txt; runtime consent is not transferable in a checkpoint. Historical state below is retained verbatim.

---

# Current state — 2026-11-03 UTC

- Episode 2 Phase 1 is complete: sourced ledger and research pack bound; owner-approved draft Text Locked; owner audio accepted; owner confirmed 15 listening checks; doctor READY_FOR_HANDOFF at export.
- The included v2 HANDOFF ZIP has 81 sentence-level shots and one documented source gap for an unverified claim, which remains out of narration. Handoff SHA-256: `ed7931991cc5d1f13c5e6e41bcde43946daa8f6a6b47daac8aa9f0586c9a151c`. Studio v1-only compatibility is not established.
- Alignment independently calculated 98.94% word coverage with warnings; timing is owner-reviewed, not a guarantee of exact word alignment. The locked text and narration master remain unchanged. No video render or publication is approved.
- Active front toolchain includes K-U1 gate changes, status alias, sentence spans matching shots, 30-second timed span maximum, and v2 handoff. Fresh consent is required after restore; past review evidence is historical and does not authorize new API calls.
- Dependencies are included for the tested Linux/Python environment; other systems may need to install from the lock file. No credential is included; example files contain placeholders.
- Restore using `unzip -p KB_GOLDEN_V3_part1.zip RESTORE.py > RESTORE.py`, then `python RESTORE.py --parts-dir . --dest ./KB_RESTORED --restore-check-message "<actual owner consent>" --intent-ref "<actual message reference>"`. SHA-256 checks corruption, not authenticity.

## Historical K-U3 limitations (still relevant)

# Current state — 2026-11-02 UTC

- K-U3 cleanup was partial; the owner accepted its backup as the base. Episode 2 was later completed as the owner-selected EDITORIAL_TEST; demand is not established and the video-title claims remain unverified.
- **Research policy requested:** ≥10,000 target views and ≥1,000 median views, plus five period queries, and YouTube API metadata only. A new native YAML template includes the target-view floor and queries. The old K-U2 scorer reads neither floor nor the new query list; the native scorer has no configured median floor. Do not claim the two floors are active. New behavior tests expose these gaps. No YouTube API calls in K-U3.
- **Cleanup is partial:** 56 legacy-only test files and `VERIFY_PACKAGE.py` were moved into uniquely named `ARCHIVE/` folders; 12 mixed active/legacy test files and one shared fixture test file remain. Render/scene/publish code stays in `TOOLCHAIN/` because the existing build and active handoff parser depend on production files and integrity manifests. It remains legacy and is not a supported render path. `VERIFY_M2_CHECKPOINT.py` remains at the root.
- **Base version:** K-U2 completed checkpoint SHA-256 `c5944e4fd71bd4820c8cb88f0fceb0ff6abb0f24871494a9ba2f15c7810219ee`. It remains the authoritative full fallback. K-U3 is a partial development checkpoint, not a certified final upgrade. Check the separately delivered ZIP hash; an archive cannot contain its own final hash.
- **Known K-U2 incident:** public extraction of a YouTube watch page returned transcript text despite the no-captions instruction. No captions API was called; see `K_U2_REPORT.md`. The new discovery policy prohibits watch pages.
- **Studio boundary:** frozen handoff v1 remains unchanged. The Kreuger project and frozen M1 handoff must remain byte-identical; quantity suggestions remain unapproved. Legacy render is not covered by active front-half certification.
- Do not use the proposed research floor as an automatic gate or claim all legacy code has moved.
