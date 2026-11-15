# E2 R4 independent B audit — checkpoint, material gaps; no Gate 2 delivery

> **R5 author continuation:** immutable E2_R5 and its private checkpoints are prepared; the R4 audit below is historical. R5 is NOT independently reviewed, Text Locked, or approved. Refer to the R5 continuation at the end for current status and exact limitations.

## Outcome and exact blockers

Independent B reviewer: Notion AI, session `419b2060-60aa-8081-8b31-00a9f7dd0214`, separate from R4 author session `419b2060-60aa-8046-816c-00a9f4c05ed2`. Evidence is the actual restored R4 checkpoint, claim ledger and captured excerpts, not a fresh retrieval of original sources. **DEFER**: do not characterize R4 as historically verified or independently approved. No R5, new Gate 2 packet, merge or Text Lock was made. Exact material gaps and work still needed:

1. Treasury narrative says interest-bearing debt was paid, but the $33,733.05 annual series does not identify components or date-by-date balances. No original debt-component account or daily payoff record is captured. S016 must not imply the difference in scopes is established or resolves this mismatch. A corrected script must keep the unresolved boundary; original component evidence is needed before a stronger reconciliation.
2. The captured material does not establish the actual land-buyer/banknote/government transaction chain or whether bank redemption was the route for specific purchases. S036/S038 assert a generalized chain, not merely the separately supported land sale, banknote and specie facts. Need specific contemporaneous transaction/settlement evidence or carefully limit the mechanism to a hypothetical and reassess its causal role. S046's categorical settlement claim and S082/S088's implied timing/linkage likewise lack direct support.
3. R4 claims an “only time” superlative (S010) without a captured matching source, identifies states as Deposit Act recipients without an explicit saved passage (S040), and presents Temin's argument (S070) without distinguishing Rousseau's secondary account from the unread original. Find the relevant captured/original passages or remove/attribute those claims; do not promote a broad beat-level claim mapping to sentence proof.
4. No original document-image captures or 5–8 same-page context lines were established for the 18 documentary intents listed below. These remain **NEEDS_SOURCE**, not a finding that a public archive does not exist. The requested proposed relabels avoid inventing assets, but do not establish actual graphics, image rights or eventual Studio compliance. This issue expressly requires per-shot alternatives and material-gap stop; the earlier pre-lock Studio-check waiver is not evidence of asset availability.
5. The actual `--review-ready --check-tests` cannot pass in this freshly restored environment: `typer`, `langdetect`, and `pytest` are absent, no local pip wheels are available, and `pip --no-index` cannot find typer. Offline instructions prohibit downloading packages. Default suite therefore exited before running tests; it is **not green**. Structural `--review-ready` alone passed after refreshing the R4 shot witness for the new epoch. Do not merge until the real dependencies are restored and both active suites pass.

Wording candidates from the review below are recommendations, not edits or approval. Where a claim can safely be narrowed, that is not evidence that the actual historical mechanism or source gap has been resolved.

## Authority, isolation and boundaries

The requested `review_d589b4cd4bd7a520.zip` is SHA-256 `7f71f5edb29cf25e190de27feb17fb844adc04638bd320e3faa689c9da75ced6`; detached `RESEARCH_DB_c8e29205414b04dca39f.zip` is `7a0cd00ed447f2f1dfe2bc52d7aacbb2e3b7a483bbede120562cac50b9ce7635`. Both matched release digests. The native `front_safety.restore` checked manifest entries and hashes and the DB archive in a fresh canonical private directory; no prior project was overwritten. Because this is a new epoch, the actual offline Gate 2-preparation standing message in `docs/DECISIONS.md` was re-recorded with quota 0 and its original chat reference. The existing editorial-route proof and exact payload, not fabricated approval, were used. No authorization for Text Lock, audio, provider, or publication was inferred.

Red-first: the real R4 fixture demonstrated that default inspection raises `Checkpoint lacks a verified recognized embedded master` and `stage=pre_audio` initially failed with unexpected-keyword TypeError; synthetic boundary test failed for the same missing API. After the code fix, the real fixture and seven other tests passed. The explicit stage accepts only an early front checkpoint with both master bindings explicitly null, no recognized master/lock/listening markers in the snapshot or current project, and no authoritative script; default remains unchanged. Native isolated restore, all hash and detached DB checks, project identity, matching actual project grant and consent payload, and route checks still apply. This is an offline diagnostic, not an authentication or an owner action. Negative tests check master in live and archive, Text Lock, text approval, listening packet, listening checkpoints, audio lock, wrong decision/payload/route, corrupted checkpoint and missing/wrong research archive. Unknown stage is refused. The real fixture is optional in ordinary test runs because its private inputs are not committed; it was explicitly run with `PROJECT_AUTHORITY_REAL_FIXTURE`.

Refreshed shot witness `aab74d12f87dbde7acb1f04a91e9ac8dec2875b24064f018beb679fe3cae7be4` has 95 shots and is unchanged; epoch-specific R4 packet now hashes `f89ec4afc9f61b1bcbc5d894723b05327612021423550684fe2db347df3c4da0` locally. It was not uploaded and is not a new owner packet. Script SHA `0ba76093e6e1896a9ad027851594d803eb8b5de2fed616cac92a5195517580ed`; plan `85ac937bc60ce867f90b0c7a540d04e832ca8a6c4d59b34c5d5d436821ee23e1`; spec `5c1d07c8725a5c30c66c55954a31a93ee537ef2207c53278a979f40f3c3ddf9e`; ledger `abd8bdb812aa4016f525309ab1d812c396d4b68fc15721ab189c08a68ee4e496`. A refreshed packet is not an owner review.

## Evidence legend and review method

- T-history / T-surplus: captured Treasury [institutional history](https://www.treasurydirect.gov/government/historical-debt-outstanding); quote “all of the government's interest-bearing debt was paid off”; $17.9m surplus greater than expenses. This is a summary, not original ledger proof.
- T-table: [Treasury historical debt documentation](https://fiscaldata.treasury.gov/datasets/historical-debt-outstanding/historical-debt-outstanding?format=csv) and captured [API annual row](https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_outstanding?fields=record_date,debt_outstanding_amt&filter=record_date:gte:1834-01-01,record_date:lte:1838-01-01&sort=record_date&page%5Bsize%5D=100); no components or daily series.
- H-land, H-notes, H-specie, H-banks, H-after: captured [Harvard 1837 collection](https://www.library.hbs.edu/hc/crises/1837.html), respectively traditional interpretations and displacement, money supply, gold/silver rule, nonredemption and depression. Secondary, not checked primary records.
- R-intro, R-debate, R-transfer, R-completed, R-Temin: captured excerpts from [Rousseau NBER w7528](https://www.nber.org/system/files/working_papers/w7528/w7528.pdf), intro pp. 1–3, pp. 7–8 and p. 9. It is an interpretation and a secondary representation of Temin. No full paper was freshly downloaded.
- LOC suspension: captured [LOC 1837 Treasury-note satire catalog](https://www.loc.gov/item/2008661305/) describes New York May 10 suspension; this is a satirical print, not a real Treasury note or neutral causal evidence.

`SUPPORTED` means the exact wording is supported within these captured sources or is explicitly a conditional illustration/editorial framing, not independently authenticated primary history. `ATTRIBUTE` requires clearer source/secondary attribution, `SOFTEN` requires a specific qualification/removal of an unsupported implication, and `CUT` would remove an irreparable assertion. This is an independent sentence-level review, not a fresh historical source examination. The native beat-wide mapping is not accepted as sentence-level proof.

## All 95 sentence verdicts

| ID | Actual witnessed sentence | Verdict | Evidence or issue |
| --- | --- | --- | --- |
| S001 (B1_C1) | In 1835, the United States reached an extraordinary milestone: its interest-bearing federal debt was paid off. | ATTRIBUTE | T-history: add Treasury attribution; summary rather than original account. |
| S002 (B1_C2) | Yet a Treasury snapshot dated January 1, 1835 still records $33,733.05 outstanding. | SUPPORTED | T-table: exact Jan 1 row; component identity unknown. |
| S003 (B1_C3) | By May 10, 1837, New York banks had suspended coin payments, as panic spread. | SUPPORTED | LOC catalog plus H-banks: dated New York suspension; catalog is secondary. |
| S004 (B1_C4) | That combination sounds impossible only if every debt is the same thing, and every ledger answers the same question. | SUPPORTED | Analytical framing, not a claim of reconciled ledger components. |
| S005 (B1_C5) | We will trace the difference between federal debt and the bank promises that broke under pressure. | SUPPORTED | Editorial promise; banknote nonredemption described in H-banks. |
| S006 (B1_C6) | A public balance can shrink while private promises grow harder to keep, especially when many people demand payment together. | SUPPORTED | Conditional liquidity illustration; no claim of a specific bank. |
| S007 (B1_C7) | So what exactly did the government pay, what did the table count, and why did banks run short? | SUPPORTED | Question; the captured record cannot fully identify table components. |
| S008 (B1_C8) | The answer follows money through land, banks, a federal surplus, and a contested international shock. | SUPPORTED | Narrative roadmap; contested causation is explicit. |
| S009 (B1_C9) | It also begins with a warning: the cleanest version of this story is not necessarily the truest. | SUPPORTED | Editorial caution, not a historical fact. |
| S010 (B2_C1) | Treasury's history says this was the only time all federal interest-bearing debt was paid off. | SOFTEN | T-history capture proves payoff of interest-bearing debt, not the superlative “only time”; remove it or find source. |
| S011 (B2_C2) | That milestone describes a particular class of federal obligations, not every number in every ledger. | SUPPORTED | T-history plus T-table: class of debt versus aggregate, not a reconciliation. |
| S012 (B2_C3) | But the annual debt series reports a balance at the start of that year. | SUPPORTED | T-table exact 1835 annual row. |
| S013 (B2_C4) | The snapshot gives no component breakdown and is not a daily account. | SUPPORTED | T-table documentation: no components and annual, not daily. |
| S014 (B2_C5) | It cannot tell us precisely what happened on later days. | SUPPORTED | Inference from annual reporting, not proof of what happened. |
| S015 (B2_C6) | Nor does it identify the obligations or establish a daily payoff date. | SUPPORTED | T-table explicitly lacks components and daily resolution. |
| S016 (B2_C7) | The summary and snapshot differ in scope, but the available records do not reconcile the balance. | SOFTEN | T-history/T-table use different descriptions; component scope of row is unknown, so do not assert their scopes explain the difference. |
| S017 (B2_C8) | Retiring interest-bearing debt does not prove every obligation vanished. | SUPPORTED | Logical evidentiary limit; T-table does not identify components. |
| S018 (B2_C9) | Nor does a federal milestone tell us whether a private bank has enough coin. | SUPPORTED | Federal versus private balance sheets: conceptual non-implication. |
| S019 (B2_C10) | These are different questions, asked of different books. | SUPPORTED | Conceptual distinction; no specific ledger claimed. |
| S020 (B2_C11) | Imagine paying off a loan while an unrelated bill remains unpaid. | SUPPORTED | Explicit hypothetical; not evidence of actual unrelated debt. |
| S021 (B2_C12) | The responsible answer leaves the difference visible instead of guessing. | SUPPORTED | Editorial restraint about unresolved data. |
| S022 (B2_C13) | The banking question leads from the Treasury ledger into the land market. | SUPPORTED | Transition, not specific historical causation. |
| S023 (B3_C1) | Harvard's historical collection points to a real estate bubble and erratic banking policy in traditional explanations of the panic. | SUPPORTED | H-land: explicitly attributes traditional explanations to Harvard. |
| S024 (B3_C2) | Much of that speculation concerned western land opened to settlement after Indigenous removal. | ATTRIBUTE | H-land supports account; attribute historical interpretation to Harvard rather than imply original-source verification. |
| S025 (B3_C3) | That context matters: the land market was tied to displacement, not an empty landscape waiting for buyers. | SUPPORTED | H-land documents removal context; interpretive ethical clarification. |
| S026 (B3_C4) | The same account also describes overvalued holdings in northeastern forests. | SUPPORTED | H-land exact quote identifies overvalued northeastern forests. |
| S027 (B3_C5) | Land could appear to be a golden opportunity while its price depended on an uncertain future buyer willing to pay more. | SOFTEN | Hypothetical price mechanism; qualify as possible, not universal price dependence or direct proof of 1830s trading. |
| S028 (B3_C6) | Harvard says the money supply swelled when the Bank of the United States lost its charter. | SUPPORTED | H-notes exact account, already attributed. |
| S029 (B3_C7) | A banknote was useful because people expected it to be accepted and, when demanded, redeemed in coin. | ATTRIBUTE | H-banks documents refusal to redeem; generalized original terms/acceptance of all banknotes not established by capture. |
| S030 (B3_C8) | The confidence behind such a promise matters most when many holders ask for coin at once. | SUPPORTED | Conditional liquidity explanation; not an observed run measurement. |
| S031 (B3_C9) | A rising price can support borrowing, but it does not guarantee that a bank can satisfy every demand immediately. | SUPPORTED | Conditional conceptual point about asset price and liquidity. |
| S032 (B3_C10) | That distinction is a central hinge in this story: an asset's apparent value is not the same as ready cash. | SUPPORTED | Conceptual distinction between market value and liquid coin. |
| S033 (B3_C11) | The federal government was also involved, because it sold public land. | SUPPORTED | H-specie describes purchases of government land. |
| S034 (B3_C12) | The rule for paying that government would change, and the kind of money mattered. | SUPPORTED | H-specie describes change in accepted payment. |
| S035 (B3_C13) | That is why the land story cannot be reduced to the choices of a single buyer. | SUPPORTED | Interpretive transition; not a universal causal finding. |
| S036 (B3_C14) | Purchases connected people seeking land, banks issuing notes, and a government receiving payment. | SOFTEN | C05/H-specie and H-notes suggest connection, but direct buyer-bank-government transaction evidence is missing; phrase conditionally and source the actual flow. |
| S037 (B3_C15) | A rule applied at the government counter could therefore affect decisions made at a bank counter. | SUPPORTED | Conditional mechanism “could”; not observed counter-level proof. |
| S038 (B3_C16) | Behind a land buyer stood a bank, and behind each paper note stood a promise to pay. | SOFTEN | “Behind a land buyer stood a bank” and “each” overgeneralize; capture does not establish every purchase or note. |
| S039 (B4_C1) | Treasury reports a $17.9 million budget surplus in 1835, larger than that year's government expenses. | SUPPORTED | T-surplus exact $17.9m and comparison to expenses. |
| S040 (B4_C2) | The Deposit Act of 1836 set up distribution of federal surplus funds to the states. | ATTRIBUTE | R-intro identifies Deposit Act and official distribution, but saved passage does not explicitly identify recipient states; source that specific detail or remove it. |
| S041 (B4_C3) | Rousseau describes Treasury supplemental transfers among deposit banks in preparation for official distribution. | SUPPORTED | R-intro p.2 explicitly distinguishes supplemental transfers in preparation. |
| S042 (B4_C4) | Historian Peter Rousseau estimates more than $38 million in supplemental transfers were ordered. | SUPPORTED | R-transfer p.9: orders exceed $38m, explicitly attributed. |
| S043 (B4_C5) | By the end of 1836, he calculates $26.4 million had actually been transferred. | SUPPORTED | R-completed p.9: $26.4m completed by end 1836, explicitly attributed. |
| S044 (B4_C6) | These supplemental transfers were separate from the formal distribution. | SUPPORTED | R-intro distinguishes supplemental from official distribution. |
| S045 (B4_C7) | A bank balance can be large on paper while available coin is limited. | SUPPORTED | Conditional liquidity illustration, not a particular balance. |
| S046 (B4_C8) | When public funds move, the banks involved must settle obligations across their own balance sheets. | SOFTEN | Balance-sheet claim is too categorical; distinguish transfers from actual settlement and identify evidence for method. |
| S047 (B4_C9) | The tension is between a claim to money and available coin. | SUPPORTED | Conceptual distinction, not a numerical finding. |
| S048 (B4_C10) | Rousseau argues these transfers, alongside demand for specie, drained reserves and intensified the strain. | SUPPORTED | R-intro: interpretation attributed to Rousseau. |
| S049 (B4_C11) | His interpretation competes with other explanations; the evidence does not let us declare a single uncontested cause. | SUPPORTED | R-debate and H-land show competing interpretations; not a survey of all historians. |
| S050 (B4_C12) | His account distinguishes these transfers from the official distribution. | SUPPORTED | R-intro distinguishes the transfers. |
| S051 (B4_C13) | They are connected decisions, not the same transaction. | SUPPORTED | Inference from R-intro; no identity between transactions. |
| S052 (B4_C14) | Consider a bank whose customers all hold valid claims against it. | SUPPORTED | Explicit hypothetical starts the example. |
| S053 (B4_C15) | If the claims come due at different times, available coin can be enough to meet ordinary withdrawals. | SUPPORTED | Conditional part of example, no actual bank asserted. |
| S054 (B4_C16) | If demands arrive together, the timing can matter even when the underlying assets have not disappeared. | SUPPORTED | Conditional part of example, no actual bank asserted. |
| S055 (B4_C17) | This simplified example illustrates liquidity, not a named bank’s balance sheet. | SUPPORTED | Explicitly labels hypothetical as illustration. |
| S056 (B4_C18) | Rousseau argues those movements intensified strain as another rule demanded coin. | SUPPORTED | R-intro: transfer/specie interpretation attributed. |
| S057 (B5_C1) | The Specie Circular of 1836 required gold or silver for purchases of government land. | ATTRIBUTE | H-specie describes rule; qualify according to Harvard, since original circular and exceptions not captured. |
| S058 (B5_C2) | Harvard's account describes paper money depreciating rapidly after that change. | SUPPORTED | H-specie explicitly describes rapid depreciation, attributed. |
| S059 (B5_C3) | The policy changed more than the label on a payment. | SUPPORTED | Interpretive bridge about payment form, not a numerical finding. |
| S060 (B5_C4) | It changed the money required at the public land office. | SUPPORTED | H-specie: government-land payment in gold or silver. |
| S061 (B5_C5) | If a buyer held paper but needed coin, the promise printed on the paper suddenly mattered more. | SUPPORTED | Conditional buyer example; not universal behavior. |
| S062 (B5_C6) | A bank asked to redeem a note needed access to the kind of money the buyer could actually use at the land office. | SUPPORTED | Conditional redemption mechanism; no historical volume asserted. |
| S063 (B5_C7) | That demand could pressure reserves, not merely change a ledger price. | SUPPORTED | R-intro: plausible reserve-pressure mechanism, expressed as possibility. |
| S064 (B5_C8) | But pressure does not prove this policy alone caused the panic. | SUPPORTED | R-debate: pressure alone does not establish a single cause. |
| S065 (B5_C9) | Harvard treats the circular as part of a broader story of speculative land and banking. | SUPPORTED | H-land/H-specie summarize speculation and policy together. |
| S066 (B5_C10) | Other historians assign different weights to the forces involved. | SUPPORTED | R-debate describes Temin and Rousseau as giving different weight. |
| S067 (B5_C11) | Meanwhile, public balances had already been moving among the banks that held them. | SUPPORTED | R-intro p.2 and R-completed p.9: transfers predate formal distribution. |
| S068 (B6_C1) | Across the Atlantic, another part of the credit system was coming under pressure. | ATTRIBUTE | R-Temin describes international shock; attribute this historical framing. |
| S069 (B6_C2) | In 1836, the Bank of England raised its discount rate twice. | ATTRIBUTE | R-Temin p.7–8 reports two increases; attribute to Rousseau’s account. |
| S070 (B6_C3) | Historian Peter Temin linked British credit tightening and falling cotton prices to American credit losses. | ATTRIBUTE | R-Temin is Rousseau’s account of Temin, not an independently read Temin text; make secondary attribution explicit. |
| S071 (B6_C4) | Rousseau challenges that interpretation and gives domestic transfers more weight, though he recognizes international pressure. | SUPPORTED | R-intro/R-Temin summarize Rousseau’s competing explanation and international shock. |
| S072 (B6_C5) | A bank does not need every loan to fail before a shortage of immediately available coin becomes dangerous. | SUPPORTED | Conditional conceptual liquidity claim, not a bank-specific historical finding. |
| S073 (B6_C6) | It needs enough holders to doubt that their claims can be redeemed when they ask. | SOFTEN | “needs” incorrectly makes doubt necessary for a shortage; say doubts can accelerate redemptions. |
| S074 (B6_C7) | On May 10, 1837, New York banks suspended payment in gold and silver. | SUPPORTED | LOC suspension catalog: New York on May 10, not all US banks. |
| S075 (B6_C8) | For a person holding a banknote, that was more than an abstract change in a ledger. | SUPPORTED | Interpretive consequence for a hypothetical holder; no specific individual asserted. |
| S076 (B6_C9) | A promise to exchange paper for coin was no longer being honored in the expected way. | SUPPORTED | H-banks and LOC suspension describe failure of specie redemption. |
| S077 (B6_C10) | And for commerce built on trust in those promises, the consequences spread beyond the bank counter. | ATTRIBUTE | H-banks attributes commerce-wide effect; identify as Harvard’s characterization. |
| S078 (B6_C11) | Harvard describes a prolonged depression and lasting effects after the crisis. | SUPPORTED | H-after describes six-year depression and lasting effects, attributed. |
| S079 (B6_C12) | These sources do not tell us that every family suffered in the same way or by the same amount. | SUPPORTED | Evidence boundary: no universal family-level outcomes established. |
| S080 (B6_C13) | They do show why a federal fiscal milestone was not a guarantee of financial stability. | SUPPORTED | Inference from Treasury and suspension accounts; not causal proof. |
| S081 (B6_C14) | Rousseau describes falling market values of cotton-backed bills in Temin’s account. | SUPPORTED | R-Temin pp.7–8, attributed to Rousseau’s account of Temin. |
| S082 (B6_C15) | At home, public balances shifted between deposit banks while land buyers faced demands for coin. | SOFTEN | R-intro supports transfers and specie rule, but simultaneity and representative buyer flows are not independently demonstrated; avoid “while” as a proven linkage. |
| S083 (B6_C16) | Those explanations can overlap even when researchers disagree about which mattered most. | SUPPORTED | Analytical possibility with explicit disagreement, not causation proven. |
| S084 (B6_C17) | The sources considered here do not establish exactly who profited from this sequence. | SUPPORTED | Evidence boundary; captured sources do not identify full beneficiaries. |
| S085 (B7_C1) | Debt and panic share a setting, not a simple cause. | SUPPORTED | Framing denies a simple causal claim. |
| S086 (B7_C2) | The government retired interest-bearing debt; an annual Treasury series still shows an outstanding balance. | ATTRIBUTE | T-history and T-table: attribute historical summary, retain unresolved row components. |
| S087 (B7_C3) | Available records cannot resolve its components or establish every daily amount. | SUPPORTED | T-table lacks component breakdown and daily observations. |
| S088 (B7_C4) | Meanwhile, land speculation, paper credit, new demand for coin and public-fund transfers intersected. | SOFTEN | Captured sources place factors in the narrative but do not establish how all intersected; characterize as competing proposed mechanisms. |
| S089 (B7_C5) | The question is how these forces interacted, not merely their sequence. | SUPPORTED | Research question, not a causal conclusion. |
| S090 (B7_C6) | Rousseau emphasizes supplemental transfers and specie demand, while allowing an international shock an aggravating role. | SUPPORTED | R-intro gives Rousseau interpretation and aggravating international role. |
| S091 (B7_C7) | Harvard summarizes a broader tradition of explanations centered on property speculation and banking policy. | SUPPORTED | H-land attributes tradition to property speculation and banking policy. |
| S092 (B7_C8) | Neither account justifies saying that paying the debt alone broke the banks. | SUPPORTED | Neither captured account establishes debt retirement as sole cause. |
| S093 (B7_C9) | The useful distinction is between a government's long-term obligations and the financial system's immediate ability to pay. | SUPPORTED | Analytical distinction between public obligations and system liquidity. |
| S094 (B7_C10) | The fiscal position can improve while liquidity becomes fragile. | SUPPORTED | Conditional conceptual comparison; not an empirical measured trajectory. |
| S095 (B7_C11) | That is the paradox behind the headline: a celebrated public ledger did not make private promises safe. | SUPPORTED | Interpretive takeaway, not a claim that public repayment caused panic. |

## Seven native warnings

- S002, S003, S074: month-day-year wording triggers date-format warnings. Dates preserve year/month/day; zero converter unknowns are a proposal, not a heard pronunciation or owner approval. Keep warnings for owner review.
- S020: “Imagine” triggers narrator-instruction warning but is clearly a hypothetical analogy, not a real debt-component claim.
- S039, S042, S043: digit-plus-million warnings; respective $17.9m surplus, more-than-$38m ordered, and $26.4m completed retain distinct qualifiers and source precision. Spoken number projections were proposed, not applied or listened to.

## Duration and editorial plan

Actual R4 parser count 1,324 words; seven beat counts 148/158/255/233/143/244/143 sum to 1,324. At 138 wpm the estimate is 575.65 seconds; at 130–150 wpm the range is 529.6–611.08 seconds (midpoint 570.34). This is a model, not measured speech; the entire range does not fit 540–600 seconds. No holds or narrated/non-narrated ending are budgeted. A conceptual answer and uncertainty are retained, though repeated reserve pressure may tax comprehension; no reliable listening or actual visual timing exists. A real hold or substantive rewrite requires a fresh script-bound duration plan and independent assessment; never pad, accelerate or pretend estimated duration is measured. S036 identifies conceptual participants, not a supported actual payer incidence; S084 explicitly states beneficiaries are unknown.

## All 18 document-quote intents: NEEDS_SOURCE

These are proposed conceptual relabels only, not applied and not evidence of real assets, layout assignments, source rights or 5–8-line verified quote crops. Recheck meaning after any script revision. Labels correspond to existing intent vocabulary, not a promise of a particular Studio vendor layout.

| Sentence | Proposed alternative | Reason / qualification |
| --- | --- | --- |
| S002 | `split_compare` | Show annual aggregate as a sourced conceptual data display, not a facsimile. |
| S010 | `cause_chain` | Remove unsupported superlative first; history-summary cue. |
| S011 | `split_compare` | Contrast debt class with other ledgers without claiming resolution. |
| S012 | `split_compare` | Present annual row vs daily unknown. |
| S013 | `cause_chain` | Explain missing breakdown and frequency. |
| S015 | `cause_chain` | Show unresolved components and dates. |
| S016 | `split_compare` | Two descriptions with relationship explicitly unknown. |
| S039 | `split_compare` | Compare Treasury surplus with expenses; keep units and precision. |
| S041 | `cause_chain` | Distinguish supplemental transfer preparation from distribution. |
| S045 | `split_compare` | Conceptual paper balance vs coin, not a historic balance sheet. |
| S046 | `cause_chain` | Conditional interbank flow after wording revision; no invented transactions. |
| S063 | `cause_chain` | Specie demand could strain reserves; attribution as needed. |
| S067 | `cause_chain` | Show Rousseau’s pre-distribution transfer sequence. |
| S075 | `split_compare` | Conceptual note vs redeemability, not a real note image. |
| S082 | `cause_chain` | Show separate proposed mechanisms only after qualifying timing. |
| S086 | `split_compare` | Contrast Treasury history and annual row without reconciling them. |
| S087 | `cause_chain` | Indicate unknown components and missing daily observations. |
| S095 | `split_compare` | Conceptual public balance versus private liquidity, not documentary proof. |

R4 visual intents: 18/95 `document_quote`, 47 `cause_chain`, 19 `map_reveal`, 11 `split_compare`. The 18.95% is an intent ratio, **not** actual document scenes or verification of the 22% cap, zero document backgrounds, six-shot photo reuse spacing, per-vendor 20% cap, source integrity, licensing or rendered geometry. No document image bytes were located in the prior inventory; this does not prove no source exists.

## Verification and continuation

- Real R4 authority and synthetic tests: 8/8 pass with private fixture; original default master refusal is covered. Root cause lesson L328 appended via `append_lesson.py`; all five coupled journal/index/pin files regenerated. Friction 236 updated. The initial append attempt failed because input was not an array; the second failed because unrelated tracked edits existed. Neither altered the journal; the tested code checkpoint was committed/pushed and append then succeeded.
- Documentation suite passed 12/12 after lesson and report; stage-preflight unit tests passed 16/16. Default suite failed before tests because packages missing; no green claim. `--check-tests` failed as described above; structural preflight passed separately. Handoff is 30 lines. No 19 producer-hashed files changed relative to task start; verify before handoff.
- No network content discovery, provider/synthesis/ASR, Chromium, image/media download, Text Lock or approval. GitHub private checkpoint/DB downloads and Git push are persistence/recovery only. The branch is deliberately retained on this material-gap checkpoint; `main` was not changed and no Gate 2 release exists for this work. To resume: restore the real test dependencies without breaking offline scope, resolve or properly narrow the specific material claims above using authorized evidence, create immutable R5 and refresh its full bound witness and duration plan, independently review the exact changed text, build and verify a private packet only after gaps are resolved, run green suites, then merge and use explicit-SHA lease deletion. Stop for the actual Gate 2 owner decision; never infer Text Lock.

## R5 author execution checkpoint

The original R4 author session resumed from `fbabe9c9909ca89edf2ce05a93958b34e876202c` in `/vercel/sandbox/data/kit-builder`. Plan: preserve this independent audit, restore the named private R4 checkpoint and detached research DB, rebind the actual standing offline consent for the new epoch, apply the sentence-level narrowing and source-intent triage, build a fresh immutable R5 and native witness/duration plan, run review preflight and the two active suites, verify immutable checkpoint downloads and producer hashes, then merge only on success. No Text Lock, provider, synthesis, ASR or external source retrieval is authorized. This plan is a checkpoint, not a claim that the work is complete.

## E2_R5 author continuation — unreviewed and not Text Locked

Reuse: R4 independent audit and captured excerpts, `prepare_authored_draft.py`, native `v31-shots`, R4 visual intents, Studio `docs/CATALOG.md` at `b3537785b582c69a081099cad57c73caf1adabe2` (EpisodePlan and ViraLaunch registry), and existing `project-RUN-20261115-national-debt-1837-e2` private release; searched both repository files and private release names for 1837, document, catalog and layouts. No image or layout was selected or cleared.

Original R4 author session `419b2060-60aa-8046-816c-00a9f4c05ed2`; independent R4 auditor session `419b2060-60aa-8081-8b31-00a9f7dd0214`. Base `main` `9aaa7fd7b04589a4ea6ecda73c63698856d2f322`; author branch resumed at `fbabe9c9909ca89edf2ce05a93958b34e876202c` and checkpointed the execution plan before downloads. `realpath /data/kit-builder` returned `/vercel/sandbox/data/kit-builder`. The independent B DEFER is not an R5 review. A separate independent B must review this exact R5 diff and its duration plan before Checkpoint B/audio; owner must separately decide Gate 2. No approval, Text Lock, provider, synthesis, ASR, asset retrieval or public publication occurred.

### Recovery and dependencies

Private R4 review ZIP SHA-256 `7f71f5edb29cf25e190de27feb17fb844adc04638bd320e3faa689c9da75ced6` and detached research DB ZIP `7a0cd00ed447f2f1dfe2bc52d7aacbb2e3b7a483bbede120562cac50b9ce7635` matched the independent ledger and passed ZIP integrity. Native `front restore` restored 139 verified files and one research DB to canonical `/vercel/sandbox/data/episode-1837`, creating a new epoch; the actual recorded 2026-11-15 offline Gate 2 preparation message was re-recorded via `front consent` with quota 0 and its original chat reference. It is not consent for Text Lock, synthesis or ASR. R4 script remains byte-identical (`0ba76093e6e1896a9ad027851594d803eb8b5de2fed616cac92a5195517580ed`).

The first dependency installation used unpinned versions: import-only `--check-tests` passed, but the default runner correctly refused `Phase 1 dependency version mismatch: typer` before executing tests. The documented bootstrap recipe requires the pinned `front-requirements.lock` and `PY_EXTRAS`, not merely importability. A separate external `/data/test-deps-pinned` was installed using only the explicitly authorized package index; repository `test-deps` points there. Root `TimeLedger_CHANNEL` generated by the native checkpoint was preserved outside the checkout, not deleted. A missing `/data/journal-python` also initially blocked preflight and was created. Final full preflight passed with real runner imports; no guard was weakened. Existing L123/L155/L327 already cover dependency recovery and environment preflight; this is not a new code remedy.

### Wording and evidence

Applied all 19 `SOFTEN` / `ATTRIBUTE` verdicts by sentence ID; no `CUT` was needed. Unknown Treasury components and the outstanding balance stay unresolved. Buyer/bank/government links and settlement are explicitly illustrative or conditional, not observed flows. S036 remains the payer pointer with a limitation. Neither broad native claim mappings nor this author pass establish sentence-level factual approval. No new source claims, transactions, original-image availability or asset rights were fabricated.

| Sentence | R4 | R5 |
| --- | --- | --- |
| S001 | In 1835, the United States reached an extraordinary milestone: its interest-bearing federal debt was paid off. | Treasury's history reports that in 1835, the United States paid off its interest-bearing federal debt. |
| S010 | Treasury's history says this was the only time all federal interest-bearing debt was paid off. | Treasury's history says all federal interest-bearing debt was paid off. |
| S016 | The summary and snapshot differ in scope, but the available records do not reconcile the balance. | The summary and snapshot use different descriptions, but their relationship and the outstanding balance remain unresolved. |
| S024 | Much of that speculation concerned western land opened to settlement after Indigenous removal. | Harvard's account says much of that speculation concerned western land opened to settlement after Indigenous removal. |
| S027 | Land could appear to be a golden opportunity while its price depended on an uncertain future buyer willing to pay more. | Land could appear to be a golden opportunity, but a buyer hoping to resell at a higher price might not find another buyer. |
| S029 | A banknote was useful because people expected it to be accepted and, when demanded, redeemed in coin. | Harvard describes banks refusing to redeem paper in coin; acceptance can depend on confidence in such a promise. |
| S036 | Purchases connected people seeking land, banks issuing notes, and a government receiving payment. | In a possible path, a buyer could seek coin from a bank to pay the government for land. |
| S038 | Behind a land buyer stood a bank, and behind each paper note stood a promise to pay. | In that illustration, a banknote could be presented for redemption, but these records do not establish that buyers used this path. |
| S040 | The Deposit Act of 1836 set up distribution of federal surplus funds to the states. | The Deposit Act of 1836 set up distribution of federal surplus funds. |
| S046 | When public funds move, the banks involved must settle obligations across their own balance sheets. | A transfer between banks could require settlement of obligations across their balance sheets, depending on how it was carried out. |
| S057 | The Specie Circular of 1836 required gold or silver for purchases of government land. | Harvard says the Specie Circular of 1836 required gold or silver for purchases of government land. |
| S068 | Across the Atlantic, another part of the credit system was coming under pressure. | Rousseau also describes credit pressure across the Atlantic. |
| S069 | In 1836, the Bank of England raised its discount rate twice. | Rousseau reports that in 1836, the Bank of England raised its discount rate twice. |
| S070 | Historian Peter Temin linked British credit tightening and falling cotton prices to American credit losses. | In Rousseau's account, historian Peter Temin linked British credit tightening and falling cotton prices to American credit losses. |
| S073 | It needs enough holders to doubt that their claims can be redeemed when they ask. | Doubts about redemption can accelerate demands for coin. |
| S077 | And for commerce built on trust in those promises, the consequences spread beyond the bank counter. | Harvard describes consequences for commerce that spread beyond the bank counter. |
| S082 | At home, public balances shifted between deposit banks while land buyers faced demands for coin. | Public balances moved between deposit banks; a buyer needing coin could approach a bank, but the records do not establish a link. |
| S086 | The government retired interest-bearing debt; an annual Treasury series still shows an outstanding balance. | Treasury's history reports interest-bearing debt was retired; its annual series still shows an outstanding balance. |
| S088 | Meanwhile, land speculation, paper credit, new demand for coin and public-fund transfers intersected. | Land speculation, paper credit, demand for coin and public transfers are factors in competing proposed explanations. |

### Witness, duration and remaining warnings

95 sentence-bound shots: 54 `cause_chain`, 19 `map_reveal`, 18 `split_compare`, 4 `document_quote` (4.21%). The surviving named-source intents S002, S010, S039 and S041 are explicitly marked `NEEDS_SOURCE` in the visual draft; source page imagery, 5–8 same-page context lines, accurate crops, licensing and final Studio assignments are not verified. All 14 other formerly documentary intents were relabeled per the audit; this is not proof of actual scene mix, source availability, visual compliance or rights. Existing source captures—not new web retrieval—remain the evidence.

Parser count 1,337 words, beat counts 147/153/270/235/145/240/147; 138 wpm estimate 581.30 seconds, reference 540–600 seconds. At 130–150 wpm the estimate ranges 534.8–617.08 seconds; this is not measured speech, and the entire range is not inside the window. Zero holds, tail or padding; adjust and re-audit if real delivery or visual requirements alter timing.

Native assessment: no errors; ten warnings remain: S002/S003/S074 date-format advisories; S020 hypothetical narrator cue; S039/S042/S043 digit-plus-million warnings; maximum two spoken attributions; re-hook interval; visual-intent gap. Attribution is deliberately retained to reflect source limits. Number-reading proposals have zero unknowns but are un-applied and unheard. The native packet lists `text-lock`, `free-tier-synthesis`, and `free-tier-asr` as its potential review actions; no such authorization was obtained or used here. Before any owner decision, show and interpret the exact current scope; this offline task does not authorize these actions.

Bindings: script `d0ee6916b2dbc5592a18787dcf1c5bd2b0691100f06fead445aa7200005da5b3`, spec `1f61fbad92c4c20bfba958047130fdbcf7d9871a80ef744705bf67fa1aa76de2`, plan `51d4be5dde3cf53c7b6a628d0e2a3e001e556829ff04857cfc786968a5cc491c`, retention `6e7090a25cb369d795b23c7a2519bccaa580baaa68acddf336e489a02222f6b6`, ledger `abd8bdb812aa4016f525309ab1d812c396d4b68fc15721ab189c08a68ee4e496`, visual `2287543837057a343ad409ec812a732ac34042f0b07f851392ca1d21a012a821`, shots `0f4d9a74de8cf78444446acff64e2ba1e49b512a2c365366184fc39d4ebd93d2`, owner packet `a796664838e0b3ecdad9491282eb2c09172f05149bef43c7b6c5e428dbda451f`. Packet is epoch-bound; a restore requires new consent and a refreshed unapproved witness.

### Private recovery checkpoints

Private release confirmed; both new assets uploaded once without overwrite, re-downloaded, compared byte-for-byte, SHA-256 verified and ZIP-tested:

- [R5 draft before shot witness](https://github.com/mojeroshd/kit-builder/releases/download/project-RUN-20261115-national-debt-1837-e2/CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_draft_0be67bc737b7b0b6.zip): `5731eeab60514499b6e5cb9030bda7ec26a2ad206759429c399a17b25ed37a0d`.
- [R5 review checkpoint with witness](https://github.com/mojeroshd/kit-builder/releases/download/project-RUN-20261115-national-debt-1837-e2/CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_review_b6cc02db73baa7c9.zip): `c0ec3f6f25fc45767c03d4d051fb69765341b494bba5b7108598553f42688bf0`. Both bind the unchanged detached research archive above.

### Verification and next action

Native `stage_preflight.py --gate 2 --review-ready --check-tests` passed for actual R5 and the linked pinned dependencies. Focused `scripts/test_stage_preflight.py` passed 16/16. `TOOLCHAIN/tests/test_rules_docs.py` passed 12/12 and default `TOOLCHAIN/run.py test` passed 873/873 across 37/37 suites, zero failures, errors or skips; document-only handoff comparison passed with one disclosed historical gap (`EXPORTED_WITH_GAPS`). All 19 producer-hashed Python files match starting main byte-for-byte, and `docs/ADVISOR_HANDOFF.md` has 30 lines. These checks are not an independent R5 audit or owner approval.

Independent B should examine the R5 diff, entire actual script and bound duration plan, the ten warnings, the gap between claims and sources, and the four explicitly unsourced document intents. Do not confuse structural preflight with independent verification or Gate 2 authorization.

### E2_R5 bound authored duration plan — verbatim

```json
{
  "audience_promise": "Explain the apparent debt paradox and the contested route to the panic.",
  "causal_answer": "The Treasury summary and annual snapshot use different descriptions; their relationship and the balance remain unresolved, and accounts of the panic offer competing mechanisms.",
  "editorial_checks": {
    "compression_loss": "Further cuts to the accounting limits, Indigenous removal, transfer distinction, liquidity example or competing interpretations would conceal important context.",
    "redundancy_removed": "Shortened repeated accounting and reserve-pressure sentences while preserving each beat and uncertainty.",
    "visual_vs_spoken": "Conceptual intent labels are not cleared assets, scene assignments or measured timing; any necessary nonoverlap hold needs a revised plan and independent review."
  },
  "ending_purpose": "",
  "ending_seconds": 0,
  "evidence_boundary": "Treasury annual balance has no component breakdown or daily resolution; captures do not reconcile it or establish the hypothetical buyer-bank-government flow; causal accounts are interpretations and Studio source assets remain unverified.",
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
  "script_content_sha256": "d0ee6916b2dbc5592a18787dcf1c5bd2b0691100f06fead445aa7200005da5b3",
  "sections": [
    {
      "beat_id": 1,
      "hold_purpose": "",
      "loss_if_removed": "Without the question the viewer could confuse federal debt retirement with bank safety.",
      "new_understanding": "Federal interest-bearing debt, the aggregate Treasury snapshot and bank redemption promises describe different obligations.",
      "nonoverlap_hold_seconds": 0,
      "question": "How can the debt milestone coexist with a recorded balance and bank suspensions?",
      "spoken_words": 147
    },
    {
      "beat_id": 2,
      "hold_purpose": "",
      "loss_if_removed": "The apparently contradictory records could be falsely reconciled or treated as an exact daily zero.",
      "new_understanding": "The historical account refers to interest-bearing debt; the annual balance has no component breakdown or daily resolution.",
      "nonoverlap_hold_seconds": 0,
      "question": "What does the reported zero mean?",
      "spoken_words": 153
    },
    {
      "beat_id": 3,
      "hold_purpose": "",
      "loss_if_removed": "The pressure on payment and coin would lack its land and banking context.",
      "new_understanding": "Harvard links speculation to Indigenous displacement; a buyer seeking coin from a bank is an illustration, not an established transaction chain.",
      "nonoverlap_hold_seconds": 0,
      "question": "How did land speculation and banknotes intersect?",
      "spoken_words": 270
    },
    {
      "beat_id": 4,
      "hold_purpose": "",
      "loss_if_removed": "The reserve mechanism and distinction between transfers and distribution would disappear.",
      "new_understanding": "Rousseau distinguishes supplemental transfers from official distribution and argues they strained reserves; settlement method is not established here.",
      "nonoverlap_hold_seconds": 0,
      "question": "How did a surplus move through banks?",
      "spoken_words": 235
    },
    {
      "beat_id": 5,
      "hold_purpose": "",
      "loss_if_removed": "The viewer would not see how the form of payment could translate into pressure on reserves.",
      "new_understanding": "Harvard describes a gold-or-silver land-payment rule; a buyer seeking bank redemption is a conditional illustration.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did the public-land payment rule matter?",
      "spoken_words": 145
    },
    {
      "beat_id": 6,
      "hold_purpose": "",
      "loss_if_removed": "The sequence could become a misleading single-cause story or fail to show the bank-customer consequences.",
      "new_understanding": "The British-credit and cotton explanation competes with domestic mechanisms; New York banks suspended specie payments.",
      "nonoverlap_hold_seconds": 0,
      "question": "What did the international shock and bank suspension add?",
      "spoken_words": 240
    },
    {
      "beat_id": 7,
      "hold_purpose": "",
      "loss_if_removed": "The central paradox and the evidence boundary would remain unresolved.",
      "new_understanding": "Federal debt accounts and a bank’s immediate ability to redeem claims are distinct; causation remains contested.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did debt retirement not make private promises safe?",
      "spoken_words": 147
    }
  ],
  "spoken_sha256": "d2ccb36957d391f48867ddf2408af97f0dad7e64e859bde8b68391df31a0417d"
}
```

### E2_R5 script — verbatim

```markdown
# 01_SCRIPT
Pipeline Version: Pipeline v4.2
Run Key: RUN-20261115-national-debt-1837-e2
Revision: E2_R5
Status: DRAFT

## BEAT 1 - The ledger and the panic
### CHUNK 1
#### TRANSCRIPT
Treasury's history reports that in 1835, the United States paid off its interest-bearing federal debt.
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
Treasury's history says all federal interest-bearing debt was paid off.
That milestone describes a particular class of federal obligations, not every number in every ledger.
But the annual debt series reports a balance at the start of that year.
The snapshot gives no component breakdown and is not a daily account.

### CHUNK 2
#### TRANSCRIPT
It cannot tell us precisely what happened on later days.
Nor does it identify the obligations or establish a daily payoff date.
The summary and snapshot use different descriptions, but their relationship and the outstanding balance remain unresolved.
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
Harvard's account says much of that speculation concerned western land opened to settlement after Indigenous removal.
That context matters: the land market was tied to displacement, not an empty landscape waiting for buyers.
The same account also describes overvalued holdings in northeastern forests.

### CHUNK 2
#### TRANSCRIPT
Land could appear to be a golden opportunity, but a buyer hoping to resell at a higher price might not find another buyer.
Harvard says the money supply swelled when the Bank of the United States lost its charter.
Harvard describes banks refusing to redeem paper in coin; acceptance can depend on confidence in such a promise.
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
In a possible path, a buyer could seek coin from a bank to pay the government for land.
A rule applied at the government counter could therefore affect decisions made at a bank counter.
In that illustration, a banknote could be presented for redemption, but these records do not establish that buyers used this path.

## BEAT 4 - The surplus and the transfers
### CHUNK 1
#### TRANSCRIPT
Treasury reports a $17.9 million budget surplus in 1835, larger than that year's government expenses.
The Deposit Act of 1836 set up distribution of federal surplus funds.
Rousseau describes Treasury supplemental transfers among deposit banks in preparation for official distribution.
Historian Peter Rousseau estimates more than $38 million in supplemental transfers were ordered.

### CHUNK 2
#### TRANSCRIPT
By the end of 1836, he calculates $26.4 million had actually been transferred.
These supplemental transfers were separate from the formal distribution.
A bank balance can be large on paper while available coin is limited.
A transfer between banks could require settlement of obligations across their balance sheets, depending on how it was carried out.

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
Harvard says the Specie Circular of 1836 required gold or silver for purchases of government land.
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
Rousseau also describes credit pressure across the Atlantic.
Rousseau reports that in 1836, the Bank of England raised its discount rate twice.
In Rousseau's account, historian Peter Temin linked British credit tightening and falling cotton prices to American credit losses.
Rousseau challenges that interpretation and gives domestic transfers more weight, though he recognizes international pressure.

### CHUNK 2
#### TRANSCRIPT
A bank does not need every loan to fail before a shortage of immediately available coin becomes dangerous.
Doubts about redemption can accelerate demands for coin.
On May 10, 1837, New York banks suspended payment in gold and silver.
For a person holding a banknote, that was more than an abstract change in a ledger.

### CHUNK 3
#### TRANSCRIPT
A promise to exchange paper for coin was no longer being honored in the expected way.
Harvard describes consequences for commerce that spread beyond the bank counter.
Harvard describes a prolonged depression and lasting effects after the crisis.
These sources do not tell us that every family suffered in the same way or by the same amount.

### CHUNK 4
#### TRANSCRIPT
They do show why a federal fiscal milestone was not a guarantee of financial stability.
Rousseau describes falling market values of cotton-backed bills in Temin’s account.
Public balances moved between deposit banks; a buyer needing coin could approach a bank, but the records do not establish a link.
Those explanations can overlap even when researchers disagree about which mattered most.

### CHUNK 5
#### TRANSCRIPT
The sources considered here do not establish exactly who profited from this sequence.

## BEAT 7 - The answer
### CHUNK 1
#### TRANSCRIPT
Debt and panic share a setting, not a simple cause.
Treasury's history reports interest-bearing debt was retired; its annual series still shows an outstanding balance.
Available records cannot resolve its components or establish every daily amount.
Land speculation, paper credit, demand for coin and public transfers are factors in competing proposed explanations.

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
