# Silver test — private publication package

- Step: PROJECT.md Stage 4 first episode (pipeline test), publication package.
- Reuse: `project_workflow.py delivery`, publication policy and client profile, EP2, E1_R3 locked handoff and claim ledger, and Studio `test-first-episode-silver-private`. Starting main `9fd05fa1cfefded79a8f6a9cebc765dc35f7781a`; work branch `task/silver-publication-package`. No changes to the episode branch.
- Verified both GitHub repositories private (HTTP 200), and fetched the producer-pinned handoff according to `HANDOFF_SPEC.md`: release and asset HTTP 200; verifier `EXPORTED_WITH_GAPS`, 48 shots, 10 disclosed timing gaps, directing PASS; 14,270,113 bytes, SHA-256 `0c1192a9d56d8e9dd979a276fede4f2df2edbcd91a02b9af0097230c6dd708e7` matches the pinned baseline. Timing is a reviewed estimate, not measured speech onset.
- Studio private release metadata HTTP 200 says video is 960×540 and owner-supplied chart/timeline images are authorized for the private test only. The owner reports rejecting the render's visuals. No public use rights or video acceptance may be inferred.
- Existing documented legacy route: `python run.py publish pack /path/to/PUBLICATION --out /path/outside/PUBLICATION.zip`; `thumbnail_contract.py` and `publishing.py` are named in inventory but absent from this checkout and its Git history. EP2 publication files and last successful publication run not found in the active checkout or the private release catalog (9 Kit Builder and 25 Studio releases inspected via HTTP 200); do not fabricate formats or claim the route executed. Investigate the approved original private release/archive before claiming route completion.
- `project_workflow.py delivery` requires an exact completed render-execution receipt and one 1920×1080 video; the actual Studio test is 960×540 and uses a different render path. This is a preflight incompatibility, not a passed gate; do not change the test, manufacture receipts or weaken checks. The current thumbnail policy requires three native 1920×1080 JPEGs and prohibits upscaled 1280 substitutes; the owner requested 1280×720 image prompts. Do not silently upscale or change the policy.
- File-access evidence: `docs/ledger/task/silver-publication-file-access.txt`. Python opens/execs were audited in the two initial checkout roots; commands are manually recorded. Shell, Git, native tools, dynamically created temp trees and subprocesses with a replaced environment were not exhaustively traced. Absence is not evidence of non-use.

- Offline checks after the roadmap edits: documentation `Ran 7 tests / OK`; acceptance `ran=673 failures=0 errors=0 skipped=0`, 26/26 suites, EP2 rebuild PASS at 19,633,404 bytes and SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`; historical comparison PASS, 34 identical entries. The first two documentation attempts failed on missing `Done criterion:` and `Evidence` labels; both were restored without changing tests. No final thumbnail/package validation has run.
- WIP checkpoint commit `e508913be6396cf8b0bd3c8f938b6a4f7cc5dcc3` pushed to private task branch; not merged. Two uncredentialed `git push` attempts failed for lack of username and one helper invocation had wrong argument order; the documented workspace-scoped helper succeeded. No publication, render, paid call, or episode-branch modification.

## Draft, not a validated package

Three distinct title/thumbnail pairings, all drawn from the locked script and claim ledger (C1–C4, C11–C12). Recommended title is A. The title and text are not embedded in the requested source images; code must render final text separately. The final review must also assess all three thumbnails with the one selected title, as required by the thumbnail policy.

- **A — recommended:** “The Hunt Brothers’ Silver Crisis: Rules, Margin Calls and Bank Credit” / thumbnail text “THE MARGIN CALL”. An additional margin demand is not final losses.
- **B:** “What COMEX’s Silver Rule Really Allowed” / “NOT A TOTAL BAN”. Scope is COMEX silver futures and the documented exceptions, not all silver markets.
- **C:** “Where Silver Margin Money Went” / “WHO GOT PAID?” The record describes payments to clearing members, not every ultimate winner.

Description draft:

In 1980 the Hunt brothers’ silver positions came under pressure as prices fell. This episode follows exchange rules and their exceptions, a reported margin demand, how variation-margin payments moved through clearing, and a later bank credit line. A margin call is not a final accounting of losses, the COMEX rule was not a total ban on every silver purchase, and the record does not identify every ultimate winner.

Sources: CFTC/U.S. Senate report, https://www.govinfo.gov/content/pkg/CPRT-96SPRT61760O/pdf/CPRT-96SPRT61760O.pdf ; Federal Reserve Board chair Paul Volcker’s 1980 testimony, https://fraser.stlouisfed.org/files/docs/historical/volcker/Volcker_19800501.pdf ; Federal Reserve Bank of Minneapolis, E. Gerald Corrigan, https://fraser.stlouisfed.org/files/docs/historical/frbminn/presidents/corrigan/corrigan_19811001.pdf ; Minpeco v. Hunt, https://law.justia.com/cases/federal/district-courts/FSupp/718/168/2269252 .

Image credits from the private Studio release: CFTC/U.S. Senate report printed pages 61, 64, 75, 76; Federal Reserve Board/FRASER statement printed pages 8 and 9; two owner-supplied graphic backgrounds, authorized for the private test only. Music: “CAVERNS” — Density & Time, YouTube Audio Library, https://www.youtube.com/audiolibrary ; Studio recorded an attribution-not-required filter, without inferring broader off-platform rights. This draft does not grant public-use clearance.

Tags draft: Hunt brothers, silver crisis, silver market, COMEX, margin calls, futures trading, financial history, bank credit, clearinghouse.

Chapters draft, shot starts at 30 fps (rounded down to whole seconds):

- 0:00 The margin call (B1_C1, frame 0)
- 0:39 Rising prices and exchange rules (B2_C1, frame 1181)
- 1:51 Liquidation-only and exceptions (B3_C1, frame 3338)
- 2:36 Falling prices and margin payments (B4_C1, frame 4700)
- 3:37 Credit, official response and the court case (B5_C1, frame 6524)

## Owner image prompts — requested 1280×720 source images

1. Create a 1280×720, 16:9 cinematic editorial illustration for a historical finance video: a single heavy silver bar on one side of a mechanical balance scale and a smaller stack of unmarked silver bars on the other, dramatic directional lighting, restrained charcoal and silver palette, uncluttered composition with clear negative space on the left for text to be added later. A conceptual image, not a depiction of a specific historical event. No text, letters, numbers, symbols, logos, watermarks, documents, or people.
2. Create a 1280×720, 16:9 cinematic editorial illustration for a historical finance video: an abstract metal gate partly open between two groups of plain silver bars, the opening clearly visible, dark neutral background, strong visual contrast, uncluttered composition with negative space on the left for text to be added later. Conceptual, not a real exchange or location. No text, letters, numbers, symbols, logos, watermarks, documents, or people.
3. Create a 1280×720, 16:9 cinematic editorial illustration for a historical finance video: unmarked silver tokens moving through a central, anonymous mechanical clearing mechanism into two simple receiving trays, a clear left-to-right composition with restrained dramatic lighting and generous negative space on the left for text to be added later. Conceptual only; do not identify real winners, institutions or people. No text, letters, numbers, symbols, logos, watermarks, documents, or people.

These are requested source prompts, not final thumbnails. The active policy forbids upscaled 1280 substitutes for the final three native 1920×1080 JPEGs; obtain compliant native-resolution source imagery without waiving the contract.

- Closeout verification after owner decisions and route notices: documentation 7/7 PASS; exact pin check PASS (only three intended policy entries); acceptance 673/673 and 26/26 suites PASS; EP2 rebuild 19,633,404 bytes / `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, historical comparison PASS, 34 identical entries.

## Owner decisions — 2026-11-09

- Owner: “موافقم دو اصلاح زمان‌بندی این قسمت به نسخهٔ اصلی کیت منتقل شود.” Subsequently confirmed: no thumbnail images for this test; stop the package here as a draft, merge only the two isolated timing fixes and their tests, then await a separately sent cleanup task. No upload or public action is authorized.
- Three titles, description, sources, tags and chapter draft remain above; the earlier image prompts are retained as historical work only, not a pending image request. No package or image validation is claimed.

## Resume here

Close and merge this documentation-only publication draft after checks under C40. Then transfer only the two isolated timing fixes with tests into a separate task branch from latest main; preserve the frozen EP2 producer, update related friction resolutions to the resulting main implementation, run focused checks, documentation and acceptance including exact EP2 rebuild, and merge under C40. Await the separate cleanup task; do not preempt it. Do not upload or publish media.
