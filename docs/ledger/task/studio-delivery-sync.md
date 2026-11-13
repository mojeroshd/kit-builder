# Studio delivery synchronization

## Goal and scope

Step: PROJECT.md Stage 4, synchronize the already-merged reusable-explainer delivery status for the next advisor. Reuse: the latest applicable owner-accepted Paper evidence / v3.1 staging verdict (Studio catalog), followed by the candidate Comparison and Money flow rows, Studio reusable-explainer task ledger and Kit L304–L306. The corrected sample is a candidate, not an owner-accepted template or episode.

Risk: the Kit handoff predates Studio's explainer merge and could misstate the pending review or treat a historical test as current acceptance. This is documentation reconciliation, not a new visual or render.

## Plan

1. Verify remote heads, Studio ledger and catalog and actual source paths; preserve the owner messages verbatim.
2. Synchronize decisions, friction, root roadmap and advisor handoff; keep prior history and record limits.
3. Run docs, default and same-main extended tests; compare failure/error identities, then merge and delete the branch only if C40 permits.

## Evidence and completed work

- Starting Kit main: `3f4a3593f29b8a21c46836119e44e6dda8cfff87`; Studio main: `bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34`. Studio's explainer merge was `568c7f1453b963cdaf6bc5099ea8365c473d19ba`; the task branch was absent from fetched Studio remote heads. The Kit task branch was created and pushed before edits.
- Studio's [ledger](https://github.com/mojeroshd/studio/blob/bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34/docs/ledger/task/reusable-explainer-templates.md) and [catalog](https://github.com/mojeroshd/studio/blob/bc3b1a080d2f104ad2f3bc7b1323e44c5d29ff34/docs/CATALOG.md) report corrected sample SHA-256 `1bc2c117be89bfdf5f86bc462007f7272897fb6c414c9fc9257e96375fb792c1`, 960×540, 600 frames, 20.010 seconds. These are prior-session claims, not a new hash verification, render, contact-sheet inspection or audio listening in this session. Owner review of this exact corrected sample is pending. Its sample-only nine-frame hold is not authority to extend the episode.
- Studio's recorded fresh comparison: exact same-main `b988f62af4ba10e6d22f5d9557cf98a68a7786de` and task `20080300eb68fb607007aac601abc56d786e69da` each ran 203, failures 3, errors 66, skips 0; zero new failure or error identities and zero test-count delta. Studio targeted rules 11 OK, catalog PASS, 20 pinned skills PASS, fixtures 24 OK, review audit six PASS, caption-orphans four PASS, label-rule two PASS. Those legacy errors and failures are not a pass. Prior Kit acceptance at `aa5d68f4a95b2c1df12513a0735f3e4ca7ae8d65`: ran 873, failures 0, errors 0, skipped 0, suites passed 37/37; handoff comparison PASS with one pre-existing export gap.
- Tracked Studio vendor paths contain Remocn, OpenMontage, anything2explainer and diagram-design references. Catalog says vendor components were not directly imported/adapted into the corrected sample. Open Design chart and motion guides were consulted according to Studio `docs/LICENSES.md`, with Apache-2.0 license at `licenses/OpenDesign-APACHE-2.0.txt`; no Open Design tree was found in `lean-render/vendor`. Owner's rights statement is not independent verification of a third-party grant.
- No private release download, provider, paid service, new release, public publication, media commit or video render. Bootstrap noted npm audit warnings; no audit fix or lockfile change. L304–L306 were already merged and are not repeated. Search for exact Studio stops found no earlier friction matches; existing L200/L152 cover this session's setup and path errors. The initial authenticated clone used askpass rather than the specifically authorized credential helper; subsequent operations use the documented helper. No credential was printed, logged, hashed or added to URLs/configuration.

## Resume here

Documentation changes are in progress. Run fresh tests and same-main comparison, record exact evidence, push passing steps and merge/delete only if C40 passes. No owner review of the corrected sample is recorded. No owner files are needed for the documentation tests; the supplied setup token remains in the owner-only bootstrap location for authorized Git commands.
