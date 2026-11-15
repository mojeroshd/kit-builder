# Surgical friction audit and gate preflight

## Scope and evidence

Owner directive: [Issue #1](https://github.com/mojeroshd/kit-builder/issues/1); starting main `8ca37e8a11871718f85262c47b5582adc7010b37`. No external model, research, media or paid provider calls are in scope. Review covered the 234 historical friction entries and the 323 journal lessons, focusing on recent 190–234 and L290–L323; entries are recorded observations, not independent agent surveys or comparable incidence counts. The following are five priority clusters selected qualitatively for recurrence, cross-gate impact and the current episode, not a statistically ranked frequency table. Source pointers below permit the next agent to consult full context and applicability.

## پنج گلوگاه و جراحی

1. **مسیر سندباکس و وابستگی‌ها:** جابه‌جایی mount و لینک‌های قدیمی باعث انتخاب پروژه یا محیط اشتباه شد (friction 192, 205, 215, 220, 232, 233؛ L306/L310). پیش‌پرواز مسیر واقعی مخزن و پروژه، شناسه و محیط پایتون را نشان می‌دهد؛ مسیر گمشده یا لینک‌شده، شناسهٔ ناسازگار و وابستگی ناقص در حالت آزمون را رد می‌کند. هیچ فایلی را جابه‌جا یا نصب نمی‌کند؛ تطبیق هویت هنوز وظیفهٔ عامل است.
2. **هش نامناسب طرح کامنت:** هش فایل بیرونی و `consent_sha256` داخلی نقش متفاوت دارند (friction 234؛ L323). پیش‌پرواز هش داخلی طرح معتبر را نشان می‌دهد و در حالت `--confirm-plan` هش اشتباه، تغییر طرح، اجرای قبلی و خروجی موجود را رد می‌کند؛ به جای کنترل مجوز یا محدودیت API نیست و درخواست شبکه نمی‌فرستد.
3. **بازگردانی، رضایت و حافظهٔ غیرفعال:** epoch و شواهد مسیر متفاوت‌اند (friction 193, 196, 209–212؛ L307/L310/L322). جدول اجباری هر پنج دروازه را به درس‌های L304–L323 متصل می‌کند؛ پیش‌پرواز درس‌های همان مرحله را از ژورنال می‌خواند و فقدان آن‌ها را رد می‌کند. ثبت خطای مشاهده‌شده و درس مستند برای عامل بعدی الزامی است؛ این ابزار رضایت نمی‌سازد و قواعد بازیابی همچنان معتبرند.
4. **سناریو و مدت:** طرح بومی متن می‌تواند صرفاً placeholder باشد؛ اشاره‌گر پرداخت‌کنندهٔ نسخهٔ قبلی به جملهٔ نامرتبط رفت، و تاریخ ISO همیشه توسط مبدل گفتاری حل نمی‌شود (گزارش E2_R2 و L320). پیش‌پرواز placeholder، پیوند هش نامعتبر، اشاره‌گر بدون نشانهٔ پرداخت و مقادیر گفتاری حل‌نشده را رد می‌کند. `prepare_authored_draft.py` نسخهٔ تازه و تغییرناپذیر با طرح تألیفی و ارزیابی بومی می‌سازد؛ نشانهٔ واژگانی و تأیید ساختاری جای بازبینی معنا یا حسابرسی مستقل B نیست.
5. **انتشار و کنترل‌های بصری:** مخفف SHA در ساخت release و خطاهای تصاویر/زمان‌بندی بارها هزینه داشتند (friction 199–202, 218–220؛ L304–L306 و L308–L318). گزینهٔ `--release-target` فقط SHA کامل و موجود محلی را می‌پذیرد؛ تأیید commit از راه دور، خصوصی‌بودن و هش دانلود همچنان جداگانه لازم است. درس‌های دقیق گیت ۴ به‌صورت فعال نمایش داده می‌شوند، ولی ابزار رندر، مجوز یا کیفیت بصری را تأیید نمی‌کند.

## Interface and boundaries

- `python3 -B scripts/stage_preflight.py --gate N [--project PROJECT]`; add `--run-key`, `--project-id`, `--confirm-plan`, `--release-target`, `--check-tests` or `--review-ready` as applicable. It reads local data only. New lessons after L326 are routed automatically by their stage; unknown or common-stage labels are shown at every gate. A pass is not an approval and cannot intercept unwrapped shell commands; rerun immediately with the actual arguments before the relevant action. Gate 1 without a project explicitly reports project-specific checks not run.
- `python3 -B scripts/prepare_authored_draft.py --project PROJECT --spec SPEC --plan PLAN` uses current research and cooperative project consent, native rendering/claim assessment and adaptive duration validation, creates a new immutable unreviewed revision, binds the authored plan to the packet, and keeps the old revision. It never invents a reviewer, consent or Text Lock. Follow with native `front v31-shots`; before asking the owner, `stage_preflight.py --gate 2 --project PROJECT --review-ready` checks packet/epoch and source bindings. Full owner review and actual independent B audit still apply.
- `AGENTS.md` and the runbook route all L304–L323; `test_rules_docs.py` enforces gate-specific mapping and standing policies without increasing the registered documentation suite count. `scripts/test_stage_preflight.py` supplies isolated offline tests.
- Phrase-cue detection is deliberately conservative, not semantic verification; it can reject valid alternatives and cannot prove an apparently valid sentence names the payer. Date conversion is proposed, not a guarantee of correct spoken context. Release remote existence/privacy require independent checks. Failures and corrective attempts remain in task evidence rather than being represented as clean first passes.


## Durable lessons and E2_R3 correction

L324–L326 were appended using `scripts/append_lesson.py` in the dedicated single-parent commit `703774de3465443969d130f8667a3e6e82890cd2`; append-only and all five derived outputs were verified together. They are routed to Gate 2 in the preflight, AGENTS and quick reference. The two prior preflight test failures (fixture used plural `payments`, and a test expected wording unlike the actual disclaimer) were corrected and rerun; neither failure involved a provider.

E2_R2 remains intact. An immutable **E2_R3** was created rather than rewriting an existing packet: its narration matches R2 except for the revision header, while the `who_paid` reference changes from S032 to S036 and its limitation remains explicit. S036 says: “Purchases connected people seeking land, banks issuing notes, and a government receiving payment.” This is not a complete account of who paid or a semantic proof. The full R2 narration and earlier source-bound research are preserved in the [previous ledger](episode-1837-transcripts-and-gate2.md); exact E2_R3 narration and plan follow below.

The authored plan specifies each of the seven beats' purpose and loss-if-removed, provisional 130–150 wpm with no padding or time stretching, and no unimplemented ending: 1,451 words imply approximately 580.4–669.7 seconds before actual narration, not measured duration. This is structurally validated, not independent semantic approval. The prior E2_R2 snapshot remained untouched. The v3.1 packet contains 95 shots and no unresolved spoken-number forms; the owner must review all 7 native text advisories and the complete packet, including its proposed Text Lock, free-tier synthesis and ASR scope. The R2 review is not an R3 approval. **No owner Text Lock, independent B audit, synthesis, ASR, image clearance or publication is claimed.**

Bindings (SHA-256):
- `directory`: `FRONT/draft-E2_R3`
- `duration_plan_sha256`: `9cc338d79acce625bc9ae2c9072d0d75f5ecf4865568dd02dbc944088ef6f0b3`
- `ledger_sha256`: `abd8bdb812aa4016f525309ab1d812c396d4b68fc15721ab189c08a68ee4e496`
- `report_sha256`: `79b8614f6b7947e3e76122f0f2d75e2fb4a6ec3855bf947384869364d5e43b94`
- `script_sha256`: `31ea773d533f6327f84a6b8b50c53c69658ea66d3efe3729e8cec4e011d1fe39`
- `spec_sha256`: `41f6b25289c3d95ce72ef569570401c1bd546ccfe4b230b0871326e0d36764e2`
- `OWNER_REVIEW_PACKET.json`: `346b72ae414b98cffba9fb959003ddcb2639f06c306ccb661c2606d5f2250720`; `v31_shots_sha256`: `63095fcf8c41ef5988dc397c188aba6032c5e8b456aa2e0fd85a23e4b1897fc5`.
- Private `CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_draft_3e00c5f0e61886ff.zip`: `11b8c3cc83c756a041f00d6dfb8b5c4e836b91b9d6db131c20b5c0b526eeb947`; ZIP test passed, downloaded without overwrite and byte-compared successfully.
- Private `CHECKPOINT_FRONT_RUN-20261115-national-debt-1837-e2_review_498a68a3ed946a32.zip`: `564457369d922e072df2a3caa8683af88e18145d7cea0e0e348ff122fb053719`; ZIP test passed, downloaded without overwrite and byte-compared successfully.
- [Private checkpoint release](https://github.com/mojeroshd/kit-builder/releases/tag/project-RUN-20261115-national-debt-1837-e2); the existing research DB archive was preserved and verified in the prior continuation. No release target was changed.

Preflight measured 0.168 seconds on this environment with the actual project and `--review-ready`; it is not a platform-wide performance guarantee. Payer cue detection is a fail-closed heuristic, not evidence of factual correctness. A preflight failure does not replace actual gate-specific checks; arbitrary unwrapped commands remain outside its control. `prepare_authored_draft.py` publishes a new folder before updating `PROJECT.json`, so a crash can leave an unreferenced folder; preserve it and inspect before using a fresh revision, never overwrite.

### Authored E2_R3 duration plan (verbatim)

```json
{
  "audience_promise": "Explain the apparent debt paradox and the contested route to the panic.",
  "causal_answer": "The interest-bearing debt narrative and aggregate snapshot differ in scope; a mix of land, credit, transfers and international forces is contested, not a single proven cause.",
  "editorial_checks": {
    "compression_loss": "Removing the annual-balance qualification or competing interpretation risks a false zero or unsupported single cause.",
    "redundancy_removed": "The seven turns are intended to add distinct understanding; human review should still challenge analogies and repeated caveats.",
    "visual_vs_spoken": "Word-anchored visual intentions are conceptual only; actual imagery, rights, availability and durations require later review."
  },
  "ending_purpose": "",
  "ending_seconds": 0,
  "evidence_boundary": "Treasury annual balance lacks a component breakdown; competing secondary historical causal explanations remain contested; owner transcripts are comparison material, not historical proof.",
  "limitations": "Provisional text estimate, not actual audio, proof of historical claims, independent editorial review, or permission to synthesize.",
  "pacing": {
    "basis": "Provisional conversational estimate; no matching narration has been measured.",
    "padding": false,
    "time_stretch": false,
    "wpm_max": 150,
    "wpm_min": 130
  },
  "policy": "adaptive-understanding.v1",
  "position": "longer",
  "runtime_reason": "The debt-accounting distinction, land, two forms of surplus movement, specie demand and competing international explanation each answer a separate part of the opening question; use the longer estimate, not padding.",
  "schema": "ledger.adaptive-duration.v1",
  "scope_split_decision": "The fiscal paradox and private-bank mechanism serve one audience promise; a split would detach the answer from the question. Reassess if the evidentiary scope expands.",
  "script_content_sha256": "31ea773d533f6327f84a6b8b50c53c69658ea66d3efe3729e8cec4e011d1fe39",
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
      "spoken_words": 204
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
      "spoken_words": 269
    },
    {
      "beat_id": 5,
      "hold_purpose": "",
      "loss_if_removed": "The viewer would not see how the form of payment could translate into pressure on reserves.",
      "new_understanding": "The Specie Circular required gold or silver for government land, potentially increasing demands on banks for coin.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did the public-land payment rule matter?",
      "spoken_words": 165
    },
    {
      "beat_id": 6,
      "hold_purpose": "",
      "loss_if_removed": "The sequence could become a misleading single-cause story or fail to show the bank-customer consequences.",
      "new_understanding": "The British-credit and cotton explanation competes with domestic mechanisms; New York banks suspended specie payments.",
      "nonoverlap_hold_seconds": 0,
      "question": "What did the international shock and bank suspension add?",
      "spoken_words": 249
    },
    {
      "beat_id": 7,
      "hold_purpose": "",
      "loss_if_removed": "The central paradox and the evidence boundary would remain unresolved.",
      "new_understanding": "Federal debt accounts and a bank’s immediate ability to redeem claims are distinct; causation remains contested.",
      "nonoverlap_hold_seconds": 0,
      "question": "Why did debt retirement not make private promises safe?",
      "spoken_words": 161
    }
  ],
  "spoken_sha256": "7e8481915d16e4f0fbc16c37ebb4ca4cc462140959d2fb075e442c86c02ffda4"
}
```

### Complete E2_R3 script (verbatim)

# 01_SCRIPT
Pipeline Version: Pipeline v4.2
Run Key: RUN-20261115-national-debt-1837-e2
Revision: E2_R3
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
But the historical debt series reports a balance in its annual snapshot at the start of that year.
It does not break that amount into components, and the snapshot is not a daily account.

### CHUNK 2
#### TRANSCRIPT
That means the table cannot tell us precisely what happened on every later day.
The table does not identify the obligations inside that balance, or establish a daily payoff date.
So the apparent contradiction remains visible: the annual snapshot and historical summary describe different things.
Retiring interest-bearing debt is not the same claim as proving every obligation vanished everywhere.

### CHUNK 3
#### TRANSCRIPT
And a federal accounting milestone does not tell us whether a private bank has enough coin for its customers.
Those are different questions, asked of different books, and each book tells only part of the story.
Imagine paying off a loan while an unrelated bill remains on the kitchen table.
So a responsible account leaves the difference visible instead of filling it with a convenient guess.

### CHUNK 4
#### TRANSCRIPT
The banking question leads away from the Treasury ledger and into the market for land.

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
After the Bank of the United States lost its charter, state banknotes multiplied across the economy.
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
But Treasury also ordered supplemental transfers among deposit banks before and during the distribution.
Historian Peter Rousseau estimates more than $38 million in supplemental transfers were ordered.

### CHUNK 2
#### TRANSCRIPT
By the end of 1836, he calculates $26.4 million had actually been transferred.
These supplemental movements were separate from the formal distribution, not another name for it.
A balance held at a bank can be large on paper while the bank's available coin is limited.
When public funds move, the banks involved must settle obligations across their own balance sheets.

### CHUNK 3
#### TRANSCRIPT
The mechanism is the tension between a claim to money and the coin available to meet it.
Rousseau argues these transfers, alongside demand for specie, drained reserves and intensified the strain.
His interpretation competes with other explanations; the evidence does not let us declare a single uncontested cause.
And it is important not to substitute the official distribution for the earlier transfers in his account.

### CHUNK 4
#### TRANSCRIPT
They are connected decisions, but they are not the same transaction.
Consider a bank whose customers all hold valid claims against it.
If the claims come due at different times, available coin can be enough to meet ordinary withdrawals.
If demands arrive together, the timing can matter even when the underlying assets have not disappeared.

### CHUNK 5
#### TRANSCRIPT
That simplified example illustrates liquidity, not the actual balance sheet of any named bank.
Those movements intensified the timing problem in Rousseau’s interpretation, just as another rule demanded hard coin.

## BEAT 5 - A new rule for buying land
### CHUNK 1
#### TRANSCRIPT
The Specie Circular of 1836 required gold or silver for purchases of government land.
Harvard's account describes paper money depreciating rapidly after that change.
The policy did not simply ask a buyer to pay a different label for the same thing.
It changed the form of payment demanded at the point where public land was sold.

### CHUNK 2
#### TRANSCRIPT
If a buyer held paper but needed coin, the promise printed on the paper suddenly mattered more.
A bank asked to redeem a note needed access to the kind of money the buyer could actually use at the land office.
That demand could put pressure on reserves rather than merely change a price written in a ledger.
But the existence of pressure does not prove that this policy alone produced the panic.

### CHUNK 3
#### TRANSCRIPT
Harvard treats the circular as part of a broader story of speculative land and banking.
Other historians assign different weights to the forces involved.
Meanwhile, public balances had already been moving among the banks that held them.

## BEAT 6 - A crisis across borders
### CHUNK 1
#### TRANSCRIPT
Across the Atlantic, another part of the credit system was coming under pressure.
In 1836, the Bank of England raised its discount rate twice, tightening credit.
Historian Peter Temin connected that tightening and falling cotton prices to American credit losses.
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
Cotton-backed credit joined merchants and banks across the Atlantic; losses could travel through those connections.
At home, public balances shifted between deposit banks while land buyers faced demands for coin.
Those explanations can overlap even when researchers disagree about which mattered most.

### CHUNK 5
#### TRANSCRIPT
The sources considered here do not establish exactly who profited from this sequence.

## BEAT 7 - The answer
### CHUNK 1
#### TRANSCRIPT
The debt story and the panic story share a setting, but they do not share a simple cause.
The government retired interest-bearing debt; an annual Treasury series still shows an outstanding balance.
The records we have cannot resolve the balance's components or prove the amount on every day.
Meanwhile, land speculation, paper credit, new demand for coin and public-fund transfers intersected.

### CHUNK 2
#### TRANSCRIPT
The historian's task is to decide how those forces interacted, not merely put them in sequence.
Rousseau emphasizes supplemental transfers and specie demand, while allowing an international shock an aggravating role.
Harvard summarizes a broader tradition of explanations centered on property speculation and banking policy.
Neither account justifies saying that paying the debt alone broke the banks.

### CHUNK 3
#### TRANSCRIPT
The useful distinction is between a government's long-term obligations and the financial system's immediate ability to pay.
The fiscal position can improve while liquidity becomes fragile.
That is the paradox behind the headline: a celebrated public ledger did not make private promises safe.

## Final verification

On code checkpoint `c108781c925d4c03c00cad4198a7ca358a614e97`, the focused offline preflight tests passed 12/12, the rules documentation tests passed 12/12, and the default active acceptance passed 873/873 across 37/37 suites, with no failures, errors or skips. The pinned document-only handoff comparison passed, while its export retains one historical gap (`EXPORTED_WITH_GAPS`). All five actual-project gate preflights completed in under one second. The 19 producer files and 10 attached contract files remain byte-identical to their baseline. Append-only lesson verification passed for commit `703774de3465443969d130f8667a3e6e82890cd2`. Both private checkpoints were downloaded and verified byte-for-byte after upload. Independent B audit and owner text approval remain pending; no provider call or text lock was performed.
