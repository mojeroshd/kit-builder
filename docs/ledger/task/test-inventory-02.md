# Test inventory 02 — mechanical use trace

- Step: PROJECT Stage 4, test inventory continuation from merged Kit `377a1e2` and Studio `7493382`.
- Reuse: the 91 suite-qualified identities and dispositions in `harm-triage-pass.md` and `kit-fix-01-test-inventory.md`, current v3.1 front entrypoint, module registry, and the frozen EP2 producer.
- Scope: classify the remaining failures using an auditable offline script and recorded output. Do not delete or repair tests, change frozen EP2, mock validation, search for the missing runtime package or lock, call providers, or publish. Class-level and import failures can conceal multiple methods; they require conservative treatment rather than an inferred safe deletion.
- Verification: script fixtures, default acceptance and same-main extended comparison; no new failure identities. Owner approval is required before any deletion.

## Resume here

Continue branch `task/test-inventory-02` from Kit main `377a1e2`; Studio `7493382` is merged. The owner's exact acceptance of 12 off-topic calls is in DECISIONS. The historical baseline had 91 failure identities; #89 was faithfully repaired on main, leaving 90 in scope. Existing `TimeLedger_CHANNEL/` is untracked and must not be overwritten or deleted. Do not search for the missing pinned runtime package or lock files, and do not mock. `Token.txt` must be reattached for bootstrap, never print, log or hash it. The paused episode needs no transcripts for this task.

## Results and limitation

Kit `task/kit-fix-01` is merged to main at `377a1e2`; Studio `task/kit-fix-01-catalog` is merged to main at `7493382`. The current branch adds an offline inventory script, its historical-identity input, a trace of the existing offline frozen EP2 acceptance rebuild, a machine-readable result, and unit checks. No test has been repaired or deleted and no provider was called.

The inventory covers the 90 remaining historical failure identities; the old #89 failure was repaired on main. It expands each class/import failure to its discovered test methods and records static imports, path expressions, module reachability, direct-call graph signals, the original failure category and observed EP2 calls. Path expressions are evidence, not an assertion that the resulting files exist. A trace of one successful producer execution cannot prove an unobserved branch unused. Static imports cannot resolve all dynamic calls or calls through generated output; several failure identities mask entire suites or class setups. On the present evidence there are **0 DEAD, 0 FROZEN-EP2, 0 ALIVE-BROKEN and 90 UNRESOLVED**: these are conservative evidence classifications, not a claim that 90 tests are active. No deletion list is supported yet.

The owner has identified identities 90–91 as failing in a historical-only setup recipe and active restore protection as separately covered. Those identities' test methods also call current restore or Text Lock code. The stated disposition identifies the failing recipe; it does not by itself prove the *whole test's* targets are unreachable. They remain unresolved for deletion rather than being relabelled as wholly dead. Do not look for the missing pinned runtime package or lock files. No test is authorized for deletion by this report.
