# Rehearsal 01 v3 handoff — task ledger

- Started on existing remote `rehearsal-01-handoff-v3` at `27d82df`; branch pushed before work. Repository confirmed private.
- Canonical checkout: `/vercel/sandbox/data/kit-builder-rehearsal-01-v3`; work and restore: `/vercel/sandbox/data/kit-v3-work/project`. Parent paths verified free of symlinks.
- Latest project checkpoint `CHECKPOINT_FRONT_RUN-20261105-teapot-dome-leases-e3_manual_cf753cd3a8fcf7b6.zip` verified against the GitHub release SHA-256 `c9555ae215f4b21b54375494686b488bdcfa8cd493e79fcfc4e63fbcfb4b4275`; its linked research archive also verified. Native restore returned PASS, 148 files, all hashes verified, state TIMING_ACCEPTED.
- Stop: an early doctor invocation, before recording the owner's fresh post-restore consent, returned `BLOCKED` with `Missing file: .front-runtime/CONSENT.json`. This was an agent sequencing mistake. Per the requested stop-on-gate-refusal rule, no inspect, consent, export, tag, release or merge was attempted. The prior checkpoint remains unchanged.
- Added the requested canonical-path and living-spec rules; see FRICTION_LOG entries 41–44.
