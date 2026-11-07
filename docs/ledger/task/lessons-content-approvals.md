# Stopped content-approvals lessons

- Goal: preserve the stopped task branch, carry its reusable lessons to main and record its status without merging derived-approval rule or runtime changes.
- Baseline: `origin/main` `466f928b29909be035b2438477a592928d600de3`; bootstrap PASS at `/data/kit-sandbox/kit-builder`. Pushed `task/content-approvals` through `7d5c64ec1b9a772ec138a421c936d90dd4fbdaa6`; preserve it unmerged and do not delete.
- Created `task/lessons-content-approvals` from latest main and pushed first after EP2 PASS. Used `scripts/append_lesson.py` to append former L203 and L204 plus the advisor summary as L203–L205. Append-only proof PASS in `27811a0d5113041faaf6df65dc5f6ae758d14325`; documentation tests `Ran 6 tests ... OK` and offline EP2 rebuild PASS, SHA-256 `05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4`, 19633404 bytes, one historical gap.
- Updated `docs/ADVISOR_HANDOFF.md` to mark the stopped task branch not merged. No `docs/RULES.md`, README, or runtime edit is included; the four existing Phase 1 approval gates remain the main baseline. Final doc, EP2, acceptance and K15 legacy comparison, merge, and lessons-branch deletion follow.
