# PROJECT OVERVIEW — start here

## Goal
Find "outlier" YouTube topics (videos far above their channel's average) and produce
long-form, narrated documentary videos (history / business / money) with AI,
as automatically as possible. Commercial quality is the target.
The owner is non-technical: keep reports short, plain and factual.

## Pipeline
topic -> Phase 1 (Kit Builder) -> handoff package -> Phase 2 (Studio) -> finished video

| Repo | Role | Status |
|---|---|---|
| github.com/mojeroshd/kit-builder | Phase 1: outlier research, sourced claim ledger, script, narration, word timing, handoff export | Usable. Entry point: README.md. Acceptance: one command (see README), 13 suites / 540 tests + byte-identical offline handoff rebuild against the current baseline (docs/BASELINES.md). 20 legacy suites pending (docs/LEGACY_STUDIO_TESTS.md). Gap: the new-topic native transcript gate is not yet verified on a real new topic. |
| github.com/mojeroshd/studio | Phase 2: Remotion video builder on the ViraLaunch base (MIT) | Early but working. 60 s test v2: 12 shots, 10 licensed archival assets (public domain / CC0 / CC BY), a map and a highlighted document; ~3.5 min render. Quality ~5.5/10. Open issues: period accuracy, asset repetition, flat "slideshow" look (no 2.5D depth yet). |

Interface between the phases: kit-builder/HANDOFF_SPEC.md (the only contract Studio relies on).
Baseline changes are recorded in kit-builder/docs/BASELINES.md.

## Next steps (in order)
1. Studio polish pass on the same 60 s: period-accurate assets only (within ~10 years of the event), no repeated assets, documents only when directly relevant, 2.5D depth via rembg cut-outs, film grain and vignette, animated ledger numbers. Target ~7/10.
2. If it works: make asset sourcing and these visual rules a standard pipeline step for every episode.
3. Phase 1: run one real NEW topic end to end; fix the transcript-gate gap.
4. Full episode render, then publishing checks (YouTube policies, licenses and credits, AI disclosure).

## Environment
- Agents run in Notion's Linux sandbox: 2 CPU, ~4 GB RAM, internet and npm available.
- Every new chat starts on an EMPTY machine: clone from GitHub first (branch main).
- Use the canonical path /vercel/sandbox/data (/data is a symlink).
- Access to the private repos uses a short-lived, repo-scoped token given by the owner. Never write it to a file, a commit, the remote URL or output.

## Working rules
- Fix root causes. No band-aids: no loosened thresholds, no hard-coded exceptions, no per-item special cases, no blind deletions.
- Search for ready-made, maintained tools and templates before building anything. Check every license first.
- One task per prompt, with a clear definition of done. Do not start other work.
- A checkpoint (saved state with an honest status) is not a certification (all gates pass).
- Validate any gate or test on known-good work first.
- Changes to a pinned baseline must prove that only the intended entries changed.
- Visual assets: real, licensed, credited (ASSETS.json); period-accurate; never AI-generated images of real people or documents.
- Agents do not write prompts for other agents; the technical advisor does.
- Motion graphics and visual effects are wanted, but every motion must explain a narrated concept (numbers, splits, maps, timelines, document quotes). Purely decorative motion is removed.

## Lessons learned (one month)
- Generating every scene from scratch in code produced fragile, low-quality video. Use ready templates filled with data, plus real assets.
- The biggest quality jump came from real archival images and a new shot every 4-6 s, not from more code.
- An unpinned browser silently changed render output. Own the environment.
- A gate that inspects nothing must fail, not pass.
- Ad-hoc zip checkpoints and patch chains were fragile. Git and GitHub replace them.

## Archives (owner's disk, not in Git)
KB_K25 (two parts + SHA256.txt), KB_K23, EP2_HANDOFF_K25.zip, and the old Studio checkpoint EP2_KIT_C3. Keep them until the new Studio has produced a full episode.
