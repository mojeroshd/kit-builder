# 1929 opening publication draft

- Step: PROJECT.md Stage 4; ADVISOR_HANDOFF Next action 3 (private opening publication package).
- Reuse: `docs/DECISIONS.md` thumbnail and SRT decisions; `scripts/publication_step.py` and its fixtures; verified 1929 locked handoff and ledger; Studio `test-1929-opening-02` video, subtitles and release credits.
- Goal: prepare a private, never-published draft; no image generation, provider calls, media upload or Gate 5 action. C40 authorizes Git push, merge and branch deletion after required passing tests and same-main extended comparison without new failure identities.
- Starting main: `bdfeb0ec4b122e0f2ff09cb0951d8d5ba25f3864`. Branch: `task/1929-opening-publication-draft`.
- The owner's Gate 4 verdict applies only to the exact test video as an MVP. The exact verdict and source session are kept in the private receipt; its scope and video hash are recorded in `docs/DECISIONS.md`. It is not a publication grant.
- Setup: sandbox rollback restored from origin and re-bootstrapped. Bootstrap initially failed `FAIL: [Errno 2] No such file or directory: '/vercel/sandbox/data/kit-sandbox'`; friction search none, existing lessons L159/L200. Stale bindings were preserved outside the repo and bootstrap then passed. An initial sandbox infrastructure error matched friction rows 48 and 133. No credentials or credential hashes are recorded.

## Resume here

On `task/1929-opening-publication-draft`, retrieve the exact private handoff and Studio release assets read-only, verify hashes and source provenance, inspect the locked narration and real video clock, run the documented offline publication generator, then run the task tests, documentation tests, default acceptance and same-main extended comparison. Keep the owner's actual Gate 4 receipt outside Git; after a rollback it must be re-established from Studio session event 1776. Owner files a fresh agent may need reattached: `setup-token.txt` (the supplied file was `Token.txt`); no credential hashes are recorded. Do not upload media, publish, call production providers, create images, or take Gate 5 action.
