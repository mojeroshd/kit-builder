# 2008 episode topic gate

- Step: Stage 4, Improve the kit after its launch test; advisor next action 1.
- Reuse: owner decisions on pre-topic discovery and topic eras; [discovery results](topic-discovery-route.md#discovery-results--2026-11-10); L286, L261; RUNBOOK v3.1 gates; Studio CATALOG pre-topic discovery and pre-lock asset availability rows; Studio `d26ac08` availability check. Existing topic-gate implementation and fixtures are reused, not an old approval or episode packet.
- Goal: record the actual topic selection and prepare the real v3.1 topic, brief and limitations for gate-1 review. No provider calls before the real receipt.
- Plan: route view; safe synthetic dry pass through packet and post-receipt planning only; collect and fix technical blockers; prepare real project and complete review packet; run fixture tests; push; make and privately verify the documented checkpoint; show packet and wait for the actual owner reply.
- Owner selection is recorded verbatim in `docs/DECISIONS.md`; it is not the gate-1 approval. Initial heads: Kit `5effc89`, Studio `80b087a`. Realpath: `/data/episode-2008-work/kit-sandbox/kit-builder`.
- Setup friction: prior mount path was absent after remount; `run.py friction "sandbox infrastructure error"` returned rows 48 and 133. Existing bootstrap failed `FAIL: [Errno 2] No such file or directory: '/vercel/sandbox/data/kit-sandbox'` (friction none) because existing links pointed to the old mount. Preserved it and successfully bootstrapped in the separate canonical workspace `/data/episode-2008-work`; no provider calls. A version-inspection invocation returned `fatal: Needed a single revision` (friction none); using separate `git rev-parse` invocations verified both expected heads. L152 covers path and invocation inspection.

## Resume here

Continue on `task/episode-2008-topic-gate`. Topic selection is recorded; no real packet, receipt or provider call exists yet. Run route view and the safe synthetic dry pass, then prepare the real packet and checkpoint. Never treat a synthetic reply as the owner's real approval or copy it into the real project. A fresh agent may need the owner-supplied `Token.txt` setup credential; never record its value or hash.
