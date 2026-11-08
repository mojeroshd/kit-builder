# Runbook review text fix

- Step: PROJECT.md Backlog, episode runbook (follow-up).
- Reuse: `docs/RUNBOOK.md` Video review section at main `d583d9d4ad9631b346b42e4063a61d66fd9198f6`; L105 and L183.
- Goal: make the fixed review prompt match the owner's supplied corrections exactly; only the specified runbook section changes, plus this mandatory task ledger (C12/C39).
- Plan: insert the specified evidence instruction, replace the final sentence, and wrap the prompt in a plain fence long enough to contain the literal triple backticks. Compare against the base; run doc tests, acceptance and same-main legacy comparison, then merge per C40 if passing.
- Branch `task/runbook-review-text-fix` created from the requested main and pushed before edits. No provider calls, renders, code, gate or rule changes.

## Resume here

- Verify and push the minimal text edit, run the documented tests, record outcomes and merge only after acceptance passes with no new legacy failure IDs.
