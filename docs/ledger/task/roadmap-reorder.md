# Roadmap reorder — task ledger

Goal: build the remaining map, timeline/date and comparison scenes from actual Rehearsal 03 material, rather than inventing unsupported routes. Base `61288a8755105424597fcaac1c9491dd3349f6de`; branch `task/roadmap-reorder` pushed before edits. Initial realpath `/data/kit-sandbox/kit-builder`; continuation realpath `/data/roadmap-reorder-work/kit-sandbox/kit-builder`.

Step: roadmap change, owner-approved. Reuse: `PROJECT.md` stages 2 and 3; Studio catalog Route map, Timeline, Date and number, and Comparison; Studio `task/lean-map` discovery at `b8a6f3d054871fb9163e105c9ec2539d4eb7b4e9`. The old test-v9 route-map look was selected by the owner, but remains old-path-only and no unsupported destination may be inferred. Studio independently reported no handoff sentence with an actual route between two named places; the owner says the two short rehearsals cannot carry all three scene types.

Plan: preserve stages 2a–2c verbatim, place remaining scenes inside Rehearsal 03, make owner topic choice the next step, and record the decision in the handoff. Run documentation, EP2 rebuild, acceptance and same-main legacy failure-ID comparison, then merge only after gates pass. No visual/tool changes and no Studio catalog change are required.

Setup: the reused sandbox had stale links to `/vercel/sandbox/data/kit-sandbox` and its bootstrap failed with `No such file or directory`; the old installation was left intact. A fresh canonical sandbox was prepared by copying the existing locked dependency installation and running the normal bootstrap, which verified dependency locks and created the correct links. Existing L159 covers the relocated sandbox path; no duplicate lesson.

Release search: Kit Builder rehearsal-01 and rehearsal-02 v3 handoffs, Studio test-v9 and both locked-template releases were found. No releases were created or modified.
