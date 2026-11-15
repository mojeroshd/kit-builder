# E2 R4 audit fixes and preflight

## Outcome and resume here

Immutable `FRONT/draft-E2_R4` is structurally prepared and checkpointed, with source-aligned revisions and a 95-shot intent witness. It is **not Text Locked** and has not received a fresh independent B audit or owner approval. Real archival availability, original-source verification, asset rights, actual scene assignments and media review remain open; a smaller number of document intent labels does not prove them. Next: conduct independent B review against R4's exact plan and sources, complete needed archival verification within the owner's authorized scope, then present the full current packet for the owner’s Gate 2 decision. No provider, synthesis, ASR, visual production or publication was authorized or performed.

## Environment and preflight friction 114

Starting Kit main `46c9acc551d2c85a38ebc9b768d1163a29d4f7b4`; Studio preflight lock `b3537785b582c69a081099cad57c73caf1adabe2`. A branch plan checkpoint was pushed before further work. `stage_preflight.py` now checks an existing root `FRONT_FAILURES.jsonl` with Git; if untracked or ignored it fails closed with the instruction to preserve and move it outside the checkout before `test_rules_docs.py`, not delete it. A Git error fails closed. With `--check-tests`, it reports a missing, directory or symlinked `test-deps`, refuses broken links and invalid objects, then probes real imports and package metadata for typer, langdetect, requests, PyYAML, python-dotenv and pytest in a child interpreter with the default runner's reconstructed `PYTHONPATH`, rather than trusting inherited `PYTHONPATH` or just the current interpreter. This is a preflight: it cannot intercept commands invoked directly afterward or guarantee package behavior beyond import/metadata checks.

The regression was reproduced against the unchanged baseline in an isolated worktree: old `--check-tests` exited zero with an untracked failure log and only inherited parent dependencies, while a runner-like child failed `ModuleNotFoundError: No module named 'pytest'`. The new preflight rejected both conditions with exit 2; the first new tests also failed because the guard did not exist. The implemented tests cover untracked versus tracked evidence, a broken symlink, unavailable packages, isolated real Python without site-packages, and the reconstructed runner path. Existing sandbox-linked dependencies were reused; no check was loosened and no dependency install was needed for this task. Checkpoint creation also generated an untracked `TimeLedger_CHANNEL` policy; it was preserved outside the checkout under `/data/e2r4-diagnostics/`, not deleted or committed.

## Project, consent and bindings

The canonical `/vercel/sandbox/data/episode-1837` project already existed and, before edits, every ordinary checkpoint-manifest entry matched the requested verified R3 review checkpoint `CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_review_58057de70afeafca.zip`, SHA-256 `b217bd6e67a41d2acca41ee78883e3b916871c480c3d6cfb2975a5b3d37f8b0c`; the ZIP integrity test passed. The live research DB matched the checkpoint manifest's DB hash `6cc12a8a88309f86ee803a7e50b315fa388beb34bc939a389b6e310c7844549f`, and the existing detached archive `RESEARCH_DB_c8e29205414b04dca39f.zip` matched `7a0cd00ed447f2f1dfe2bc52d7aacbb2e3b7a483bbede120562cac50b9ce7635`. Following the runbook's restore-only-when-missing-or-invalid rule, the intact existing canonical project was reused rather than overwriting it or creating a new epoch. This is not a fresh restore in this task.

The user explicitly directed re-recording the standing offline preparation consent in [the current chat](https://app.notion.com/chat?t=419b206060aa8046816c00a9f4c05ed2); `front consent` recorded the actual scoped instruction, quota 0, on the existing project and epoch. It is not Text Lock, audio, provider or publication consent; it is excluded from checkpoints. After any future restore, follow the actual receipt requirements without inventing approvals.

R3 script `31ea773d533f6327f84a6b8b50c53c69658ea66d3efe3729e8cec4e011d1fe39`, plan `9cc338d79acce625bc9ae2c9072d0d75f5ecf4865568dd02dbc944088ef6f0b3`, spec `41f6b25289c3d95ce72ef569570401c1bd546ccfe4b230b0871326e0d36764e2`, report `79b8614f6b7947e3e76122f0f2d75e2fb4a6ec3855bf947384869364d5e43b94` and owner packet `5e3698c7dbbace74d2c759429e2097cde0d4f733f777ae0acb34bc4f57b7a60f` were preserved; prior visual draft is copied in `research/E2_R3_visual_intent.md`. The bound ledger remains `abd8bdb812aa4016f525309ab1d812c396d4b68fc15721ab189c08a68ee4e496`.

R4 SHA-256 bindings: script `0ba76093e6e1896a9ad027851594d803eb8b5de2fed616cac92a5195517580ed`; plan `85ac937bc60ce867f90b0c7a540d04e832ca8a6c4d59b34c5d5d436821ee23e1`; spec `5c1d07c8725a5c30c66c55954a31a93ee537ef2207c53278a979f40f3c3ddf9e`; retention `ecb602b291e239b21a7d172d7ef613432f69c1f7d42b880939ce98dba38c4832`; current epoch owner packet `c12ecc4f9deb5471c81b7853a282ab3e5acb86824818bace339a518f22df1cce`; visual draft `29871c3115a52a676d823b1fa768283c27884e55775af26678171e9774ea266a`; native shot witness `aab74d12f87dbde7acb1f04a91e9ac8dec2875b24064f018beb679fe3cae7be4`. R4's fresh native `--review-ready --check-tests` preflight passed, but checks structure, not historical truth, owner decision or visual clearance. All proposed spoken number forms had zero unknowns; they remain un-applied and unlistened.

## Changes and limitations

- S016 now says the summary and snapshot differ in scope but explicitly says the balance remains unreconciled; the original component and daily-account evidence is still missing.
- S028 uses Harvard's captured “money supply swelled” rather than the unsupported magnitude of state-banknote multiplication. S041 attributes supplemental interbank transfers in preparation for official distribution to Rousseau without asserting “before and during.” S069 states the recorded rate increases without presenting tightening as independently proven, and S081 attributes falling cotton-backed-bill values to Rousseau's account of Temin. S070 continues to attribute the interpretation to Temin as presented by Rousseau. Captures are not a substitute for direct original-source inspection.
- Retained 95 sentence shots and payer pointer S036; it connects buyers and government receipts, not an exhaustive incidence or actual transaction ledger. Trimmed repetition in Beats 2/4/5/7 while preserving uncertainty, the Indigenous-removal context, the distinction between transfer and distribution, and the bank-liquidity analogy. Beat-level claim lists remain broad and must be checked sentence by sentence in independent review.
- Parser count 1,324 words; at 138 wpm the text-only estimate is 575.65 seconds, inside the requested 540–600-second reference. Provisional 130–150 wpm range is 529.6–611.08 seconds; midpoint 570.34 seconds. There are no planned non-overlap holds or non-narrated tail. This does not demonstrate actual pace, audience comprehension, an implemented credit tail, or measured final duration; any necessary hold/ending requires a revised plan and fresh review.
- `document_quote` is 18 of 95 intents (18.95%); four labels, S004, S006, S022 and S055, were changed to conceptual `cause_chain`. Other labels: 47 cause-chain, 19 map-reveal, 11 split-compare. They are not actual selected document scenes or vendor-layout assignments; zero document backgrounds, 22% document scene limit, 20% vendor-layout limit, six-shot reuse and rights cannot be certified until the real visual plan and assets exist.
- Native report has no errors and seven warnings: S002/S003/S074 date style (month-day-year avoids unresolved converter forms but requires owner review); S020 hypothetical analogy; S039/S042/S043 digit-plus-million warnings with distinctions and precision retained. These warnings remain visible in the current review packet/report. No owner decision is implied.

## Private checkpoints

[Private release](https://github.com/mojeroshd/kit-builder/releases/tag/project-RUN-20261115-national-debt-1837-e2): `CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_draft_a6ff177df516f6a4.zip`, SHA-256 `443c9d1ac81362ce7ec81e8d7b9f1fd2faede62d2f0bb7870d627399677121c1`; `CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_review_d589b4cd4bd7a520.zip`, SHA-256 `7f71f5edb29cf25e190de27feb17fb844adc04638bd320e3faa689c9da75ced6`. Each was uploaded without overwrite, re-downloaded, byte-compared, SHA-256 checked and ZIP-tested. Both bind the existing detached research archive. The draft checkpoint predates native shot preparation; use the review checkpoint for the complete current packet. Restoring it still starts a new epoch: refresh the unreviewed shot packet and rerun preflight; do not carry owner consent or approval.

## Verification

After the L327 journal/pin update, focused `scripts/test_stage_preflight.py` passed 16/16, `TOOLCHAIN/tests/test_rules_docs.py` passed 12/12, and active default `TOOLCHAIN/run.py test` passed 873/873 across 37/37 suites, no failures, errors or skips. The document-only handoff comparison passed with one pre-existing historical gap (`EXPORTED_WITH_GAPS`). The 19 producer Python files and all 10 handoff-v2 contract files are byte-identical to starting main; handoff is 30 lines. `append_lesson.py verify --commit 3a8c5cf489de91860448dd86b8ae3883e10e7ecf` passed the append-only proof for L327 and the five coupled outputs. No structural or test pass proves historical truth, independently reviewed R4 quality, asset clearance or an owner decision.

## E2_R4 authored duration plan — verbatim

```json
{
  "audience_promise": "Explain the apparent debt paradox and the contested route to the panic.",
  "causal_answer": "The Treasury summary and annual snapshot have different scopes, but their discrepancy is unresolved; multiple explanations of the panic remain contested.",
  "editorial_checks": {
    "compression_loss": "Further cuts to the accounting limits, Indigenous removal, transfer distinction, liquidity example or competing interpretations would conceal important context.",
    "redundancy_removed": "Shortened repeated accounting and reserve-pressure sentences while preserving each beat and uncertainty.",
    "visual_vs_spoken": "Conceptual intent labels are not cleared assets, scene assignments or measured timing; any necessary nonoverlap hold needs a revised plan and independent review."
  },
  "ending_purpose": "",
  "ending_seconds": 0,
  "evidence_boundary": "Treasury annual balance has no component breakdown or daily resolution; source captures do not reconcile it; causal histories are interpretations, not proof; source and visual rights remain unverified.",
  "limitations": "Provisional text estimate, not actual audio, proof of historical claims, independent editorial review, or permission to synthesize.",
  "pacing": {
    "basis": "Provisional conversational estimate; no matching narration has been measured.",
    "padding": false,
    "time_stretch": false,
    "wpm_max": 150,
    "wpm_min": 130
  },
  "policy": "adaptive-understanding.v1",
  "position": "reference",
  "runtime_reason": "The compressed single-promise explanation retains the annual-data uncertainty, land, the transfer distinction, specie pressure, and competing international interpretation; estimated timing is not a duration target or measured audio.",
  "schema": "ledger.adaptive-duration.v1",
  "scope_split_decision": "The fiscal paradox and private-bank mechanism serve one audience promise; a split would detach the answer from the question. Reassess if the evidentiary scope expands.",
  "script_content_sha256": "0ba76093e6e1896a9ad027851594d803eb8b5de2fed616cac92a5195517580ed",
  "sections": [
    {
      "beat_id": 1,
      "hold_purpose": "",
      "loss_if_removed": "Without the question the viewer could confuse federal debt retirement with bank safety.",
      "new_understanding": "Federal interest-bearing debt, the aggregate Treasury snapshot and bank redemption promises describe different obligations.",
      "nonoverlap_hold_seconds": 0,
      "question": "How can the debt milestone coexist with a recorded balance and bank suspensions?",
      "spoken_words": 148
    },
    {
      "beat_id": 2,
      "hold_purpose": "",
      "loss_if_removed": "The apparently contradictory records could be falsely reconciled or treated as an exact daily zero.",
      "new_understanding": "The historical account refers to interest-bearing debt; the annual balance has no component breakdown or daily resolution.",
      "nonoverlap_hold_seconds": 0,
      "question": "What does the reported zero mean?",
      "spoken_words": 158
    },
    {
      "beat_id": 3,
      "hold_purpose": "",
      "loss_if_removed": "The pressure on payment and coin would lack its land and banking context.",
      "new_understanding": "Speculation followed Indigenous displacement; buyers, land receipts and private banknote promises connected the markets.",
      "nonoverlap_hold_seconds": 0,
      "question": "How did land speculation and banknotes intersect?",
      "spoken_words": 255
    },
    {
      "beat_id": 4,
      "hold_purpose": "",
      "loss_if_removed": "The reserve mechanism and distinction between transfers and distribution would disappear.",
      "new_understanding": "Supplemental interbank transfers were separate from formal distribution, and Rousseau argues they strained reserves.",
      "nonoverlap_hold_seconds": 0,
      "question": "How did a surplus move through banks?",
      "spoken_words": 233
    },
    {
      "beat_id": 5,
      "hold_purpose": "",
      "loss_if_removed": "The viewer would not see how the form of payment could translate into pressure on reserves.",
      "new_understanding": "The Specie Circular required gold or silver for government land, potentially increasing demands on banks for coin.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did the public-land payment rule matter?",
      "spoken_words": 143
    },
    {
      "beat_id": 6,
      "hold_purpose": "",
      "loss_if_removed": "The sequence could become a misleading single-cause story or fail to show the bank-customer consequences.",
      "new_understanding": "The British-credit and cotton explanation competes with domestic mechanisms; New York banks suspended specie payments.",
      "nonoverlap_hold_seconds": 0,
      "question": "What did the international shock and bank suspension add?",
      "spoken_words": 244
    },
    {
      "beat_id": 7,
      "hold_purpose": "",
      "loss_if_removed": "The central paradox and the evidence boundary would remain unresolved.",
      "new_understanding": "Federal debt accounts and a bank’s immediate ability to redeem claims are distinct; causation remains contested.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did debt retirement not make private promises safe?",
      "spoken_words": 143
    }
  ],
  "spoken_sha256": "f3b33d8b4c63bc2dc2f46cb09f0203c9706fe13ba2287b42c8e248451b198ca4"
}
```

## E2_R4 script — verbatim

```markdown
# 01_SCRIPT
Pipeline Version: Pipeline v4.2
Run Key: RUN-20261115-national-debt-1837-e2
Revision: E2_R4
Status: DRAFT

## BEAT 1 - The ledger and the panic
### CHUNK 1
#### TRANSCRIPT
In 1835, the United States reached an extraordinary milestone: its interest-bearing federal debt was paid off.
Yet a Treasury snapshot dated January 1, 1835 still records $33,733.05 outstanding.
By May 10, 1837, New York banks had suspended coin payments, as panic spread.
That combination sounds impossible only if every debt is the same thing, and every ledger answers the same question.

### CHUNK 2
#### TRANSCRIPT
We will trace the difference between federal debt and the bank promises that broke under pressure.
A public balance can shrink while private promises grow harder to keep, especially when many people demand payment together.
So what exactly did the government pay, what did the table count, and why did banks run short?
The answer follows money through land, banks, a federal surplus, and a contested international shock.

### CHUNK 3
#### TRANSCRIPT
It also begins with a warning: the cleanest version of this story is not necessarily the truest.

## BEAT 2 - What the zero means
### CHUNK 1
#### TRANSCRIPT
Treasury's history says this was the only time all federal interest-bearing debt was paid off.
That milestone describes a particular class of federal obligations, not every number in every ledger.
But the annual debt series reports a balance at the start of that year.
The snapshot gives no component breakdown and is not a daily account.

### CHUNK 2
#### TRANSCRIPT
It cannot tell us precisely what happened on later days.
Nor does it identify the obligations or establish a daily payoff date.
The summary and snapshot differ in scope, but the available records do not reconcile the balance.
Retiring interest-bearing debt does not prove every obligation vanished.

### CHUNK 3
#### TRANSCRIPT
Nor does a federal milestone tell us whether a private bank has enough coin.
These are different questions, asked of different books.
Imagine paying off a loan while an unrelated bill remains unpaid.
The responsible answer leaves the difference visible instead of guessing.

### CHUNK 4
#### TRANSCRIPT
The banking question leads from the Treasury ledger into the land market.

## BEAT 3 - Land and paper
### CHUNK 1
#### TRANSCRIPT
Harvard's historical collection points to a real estate bubble and erratic banking policy in traditional explanations of the panic.
Much of that speculation concerned western land opened to settlement after Indigenous removal.
That context matters: the land market was tied to displacement, not an empty landscape waiting for buyers.
The same account also describes overvalued holdings in northeastern forests.

### CHUNK 2
#### TRANSCRIPT
Land could appear to be a golden opportunity while its price depended on an uncertain future buyer willing to pay more.
Harvard says the money supply swelled when the Bank of the United States lost its charter.
A banknote was useful because people expected it to be accepted and, when demanded, redeemed in coin.
The confidence behind such a promise matters most when many holders ask for coin at once.

### CHUNK 3
#### TRANSCRIPT
A rising price can support borrowing, but it does not guarantee that a bank can satisfy every demand immediately.
That distinction is a central hinge in this story: an asset's apparent value is not the same as ready cash.
The federal government was also involved, because it sold public land.
The rule for paying that government would change, and the kind of money mattered.

### CHUNK 4
#### TRANSCRIPT
That is why the land story cannot be reduced to the choices of a single buyer.
Purchases connected people seeking land, banks issuing notes, and a government receiving payment.
A rule applied at the government counter could therefore affect decisions made at a bank counter.
Behind a land buyer stood a bank, and behind each paper note stood a promise to pay.

## BEAT 4 - The surplus and the transfers
### CHUNK 1
#### TRANSCRIPT
Treasury reports a $17.9 million budget surplus in 1835, larger than that year's government expenses.
The Deposit Act of 1836 set up distribution of federal surplus funds to the states.
Rousseau describes Treasury supplemental transfers among deposit banks in preparation for official distribution.
Historian Peter Rousseau estimates more than $38 million in supplemental transfers were ordered.

### CHUNK 2
#### TRANSCRIPT
By the end of 1836, he calculates $26.4 million had actually been transferred.
These supplemental transfers were separate from the formal distribution.
A bank balance can be large on paper while available coin is limited.
When public funds move, the banks involved must settle obligations across their own balance sheets.

### CHUNK 3
#### TRANSCRIPT
The tension is between a claim to money and available coin.
Rousseau argues these transfers, alongside demand for specie, drained reserves and intensified the strain.
His interpretation competes with other explanations; the evidence does not let us declare a single uncontested cause.
His account distinguishes these transfers from the official distribution.

### CHUNK 4
#### TRANSCRIPT
They are connected decisions, not the same transaction.
Consider a bank whose customers all hold valid claims against it.
If the claims come due at different times, available coin can be enough to meet ordinary withdrawals.
If demands arrive together, the timing can matter even when the underlying assets have not disappeared.

### CHUNK 5
#### TRANSCRIPT
This simplified example illustrates liquidity, not a named bank’s balance sheet.
Rousseau argues those movements intensified strain as another rule demanded coin.

## BEAT 5 - A new rule for buying land
### CHUNK 1
#### TRANSCRIPT
The Specie Circular of 1836 required gold or silver for purchases of government land.
Harvard's account describes paper money depreciating rapidly after that change.
The policy changed more than the label on a payment.
It changed the money required at the public land office.

### CHUNK 2
#### TRANSCRIPT
If a buyer held paper but needed coin, the promise printed on the paper suddenly mattered more.
A bank asked to redeem a note needed access to the kind of money the buyer could actually use at the land office.
That demand could pressure reserves, not merely change a ledger price.
But pressure does not prove this policy alone caused the panic.

### CHUNK 3
#### TRANSCRIPT
Harvard treats the circular as part of a broader story of speculative land and banking.
Other historians assign different weights to the forces involved.
Meanwhile, public balances had already been moving among the banks that held them.

## BEAT 6 - A crisis across borders
### CHUNK 1
#### TRANSCRIPT
Across the Atlantic, another part of the credit system was coming under pressure.
In 1836, the Bank of England raised its discount rate twice.
Historian Peter Temin linked British credit tightening and falling cotton prices to American credit losses.
Rousseau challenges that interpretation and gives domestic transfers more weight, though he recognizes international pressure.

### CHUNK 2
#### TRANSCRIPT
A bank does not need every loan to fail before a shortage of immediately available coin becomes dangerous.
It needs enough holders to doubt that their claims can be redeemed when they ask.
On May 10, 1837, New York banks suspended payment in gold and silver.
For a person holding a banknote, that was more than an abstract change in a ledger.

### CHUNK 3
#### TRANSCRIPT
A promise to exchange paper for coin was no longer being honored in the expected way.
And for commerce built on trust in those promises, the consequences spread beyond the bank counter.
Harvard describes a prolonged depression and lasting effects after the crisis.
These sources do not tell us that every family suffered in the same way or by the same amount.

### CHUNK 4
#### TRANSCRIPT
They do show why a federal fiscal milestone was not a guarantee of financial stability.
Rousseau describes falling market values of cotton-backed bills in Temin’s account.
At home, public balances shifted between deposit banks while land buyers faced demands for coin.
Those explanations can overlap even when researchers disagree about which mattered most.

### CHUNK 5
#### TRANSCRIPT
The sources considered here do not establish exactly who profited from this sequence.

## BEAT 7 - The answer
### CHUNK 1
#### TRANSCRIPT
Debt and panic share a setting, not a simple cause.
The government retired interest-bearing debt; an annual Treasury series still shows an outstanding balance.
Available records cannot resolve its components or establish every daily amount.
Meanwhile, land speculation, paper credit, new demand for coin and public-fund transfers intersected.

### CHUNK 2
#### TRANSCRIPT
The question is how these forces interacted, not merely their sequence.
Rousseau emphasizes supplemental transfers and specie demand, while allowing an international shock an aggravating role.
Harvard summarizes a broader tradition of explanations centered on property speculation and banking policy.
Neither account justifies saying that paying the debt alone broke the banks.

### CHUNK 3
#### TRANSCRIPT
The useful distinction is between a government's long-term obligations and the financial system's immediate ability to pay.
The fiscal position can improve while liquidity becomes fragile.
That is the paradox behind the headline: a celebrated public ledger did not make private promises safe.

```
