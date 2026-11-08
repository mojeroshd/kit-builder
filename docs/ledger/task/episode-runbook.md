# Episode runbook

- Step: PROJECT.md Backlog, episode runbook (stage 4 preparation).
- Reuse: README commands and doctor checks; Rehearsal 02/03 task ledgers; Studio catalog and closeout; friction 100–151; lessons L200–L231. No previous runbook was found in repository history.
- Goal: a single operational guide, real owner-message templates and a CLI parser-based drift test; no gate, consent or provider-code changes and no provider calls.
- Task branch created and pushed from main `e217cd97bfaedff88530f96d909b6bd2d3bba850`.
- Discovery: no additional operational runbook existed. Doctor check IDs and status values were read directly from `front_safety.doctor`; accepted message examples came from the Rehearsal 02/03 ledgers and actual Rehearsal 03 handoff message. Studio main `63d70e3` records owner acceptance but no Gemini review; `PROJECT.md` explicitly requires both for stage 2.
- Documentation test introduced red-first: intentionally nonexistent `front non-existent` caused parser rejection, `Ran 1 test` / `FAILED`; after the actual guide, focused test `Ran 1 test` / `OK`. It parses every executable `front` command against `front_cli` without dispatch or provider calls. Acceptance selection registry and its identity digest updated together.
- Design: retain README setup and per-run cap summary; move duplicate operational route to `docs/RUNBOOK.md`, link from README and advisor entry, map doctor checks to actual dependency steps, fresh consent, checkpoint verification and private handoff. No gate, consent, provider, or frozen contract code changed.
