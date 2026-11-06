# Single rule source — task ledger

- Goal: consolidate active rules in `docs/RULES.md`, lessons in the experience journal, and add the requested documentation acceptance test.
- Started from main `115221d40cc67f02c16c862e8bd7e9c625215b29`; created and pushed `task/single-rule-source` before edits. Read Kit Builder and Studio agent instructions; Studio main inspected read-only at `027adc29cc4b008f8ac2c38a1a795d412ec2a9a3`.
- Blocked pending scope clarification: `TOOLCHAIN/RULES/README.md` has a file-wide LEGACY banner while also identifying `RULES/experience-journal.jsonl` as authoritative. The requested clarification of that banner requires an edit outside the explicitly authorized file list.
- The requested journal append changes a protected runtime input: `TOOLCHAIN/SYSTEM/config/shared/RUNTIME_INPUT_PINS.json` records its exact SHA-256 and byte length; `SYSTEM/runtime_pins.py` verifies them and `SYSTEM/profiles.py` refuses stale canonical runtime pins. A read-only in-memory simulation returned `Actual pin check: PASS` and `Simulated append pin check: FAIL — common: changed TOOLCHAIN/RULES/experience-journal.jsonl`. Updating the pin is outside the authorized file list; changing or bypassing the check is not permitted.
- The inspected canonical inventory also reports `Missing/unsafe reviewed source: TOOLCHAIN/QUALITY/ADAPTIVE_DURATION/REPORT.json`; a separate read-only inventory counted 678 missing listed files. This is pre-existing and no clean full-runtime verification was claimed. Investigate implications without weakening gates if broader edits are authorized.
- No rules, journal entries, runtime pins, code, tests, releases, tags, existing friction entries, or Studio files changed. The pre-existing untracked `TimeLedger_CHANNEL/` was left untouched. Acceptance, legacy, v2 baseline, requested red/green test, and merge are not yet run.
- Invocation error fixed: the first ledger commit was refused because Git author identity was unset. Used the existing `Notion AI` noreply identity with per-command configuration and retried.
- Owner expanded authority to update integrity hashes and clarify `TOOLCHAIN/RULES/README.md`; unchanged pin checks remain mandatory. The tracked-source inventory comparison returned `Inventory missing comparison: main=678 branch=678 added=0 removed=0`; logged as pre-existing in FRICTION_LOG #53.

## Historical rule inventory and mapping
This audit is historical evidence, not an active rule source. Original source text is preserved at the named commits; each numbered row is an inventoried rule group mapped to rule IDs in `docs/RULES.md`.

### AGENTS.md@115221d
- I001 | Phase-1 mission and repeatability | mapped: C01, K01
- I002 | One task, root causes and stop boundary | mapped: C02, C03, C06
- I003 | Evidence claims, owner requests and free tiers | mapped: C15, C18, C19, C21
- I004 | Persistent setup token and per-command use | mapped: C13, C14
- I005 | Task branches, merge and legacy comparisons | mapped: C10, C11, K15
- I006 | Setup and canonical paths | mapped: C09, C10
- I007 | Invocation errors versus gate refusal | mapped: C05, C06
- I008 | Living handoff specification and truthful consumer structure | mapped: C23, K13, K14
- I009 | Asset responsibility, v3 and frozen v2 | mapped: K08, K10, K11
- I010 | Lean contracts and independent verification | mapped: K12, K14
- I011 | Scope- and input-bound consent | mapped: C16, C17
- I012 | Durable project state and EP2 historical constraints | mapped: K02, K09, K10
- I013 | Resume, dependency checks, batched inputs and closeout | mapped: C04, C15, K02, K18
- I014 | Creative and interface precedence | mapped: K17

### README.md@115221d
- I015 | Phase boundary, approvals, active sources and no implied consent | mapped: C17, C26, K01, K17
- I016 | Project identity, checkpoint restore and fresh consent | mapped: C16, K02, K09
- I017 | Free tier, provider and paid-service limits | mapped: C17, C18, C30
- I018 | Acceptance and independently pinned v2 rebuild | mapped: C21, K14, K15
- I019 | Release download and independent verification | mapped: K09, K14, S01
- I020 | Do not assume source, review or consent; new identity | mapped: C06, C16, K02, K21
- I021 | Research quota and explicit owner scope | mapped: C15, C16, C18
- I022 | Actual topic/source evidence, provenance and no invented history | mapped: K03, K04, K05, K19, K21
- I023 | Actual script review and text lock | mapped: C16, K06
- I024 | Bound audio plan, two requests, no retry and owner listening | mapped: C16, C18, K06, K07
- I025 | Visual intent, asset responsibility, separate release approval | mapped: C17, K08, K09

### LESSONS.md@115221d
- I026 | ASR and source text defects remain evidence, not silent edits | mapped: K19, K22
- I027 | Frozen v2 visual-intent and contract status | mapped: K08, K10, K11
- I028 | Exact source phrases for Studio text; old caption-only rule superseded | mapped: S05, S16
- I029 | Word indices, ASR anchors, preserved accepted bytes and no assumed clearance | mapped: K22, S05, S06
- I030 | Hash-bound contract members and reviewed baseline | mapped: C25, K10, K11, K14
- I031 | Trace access, preserve evidence and use disposable fixture aliases | mapped: C21, C32
- I032 | Published verified releases and full pinned producer clone | mapped: K09, K14, S01
- I033 | Complete-sentence audio excerpts and boundary evidence | mapped: K20
- I034 | Fresh consent after restore | mapped: C16, K02

### docs/ADVISOR_START.md@115221d
- I035 | Advisor role and one prompt per agent step | mapped: A01
- I036 | Read current handoff, rules, journal and channel before advising | mapped: C26, A09, K17
- I037 | Owner is nontechnical, no owner command running | mapped: C15, A02
- I038 | Maintain current status and lessons at each stage; older handoff-section destination superseded | mapped: A09

### docs/ADVISOR_SKILL.md@115221d
- I039 | Advisor role, turn format and no coding | mapped: A01, A02
- I040 | Self-contained prompt, orientation, scope, discovery and concise stop reasons | mapped: A03, A04, A05
- I041 | Persistent token, secret placeholder and complete general rule | mapped: C13, C14, A10, C33
- I042 | Fix invocations and prerequisites; distinguish gate refusal | mapped: C05, C06
- I043 | Protection of gates versus inputs | mapped: C07
- I044 | Truthful copied templates | mapped: C23
- I045 | Size and split tasks | mapped: C27, A07
- I046 | Verify commits, diffs, results, counts and remote branches | mapped: C21, A06
- I047 | Bug reproduction and three-fix limit | mapped: C08
- I048 | Full render rubric and unenforced rules | mapped: A08, S09
- I049 | Maintain status and lessons; old section-8 destination superseded | mapped: A09
- I050 | No per-item exceptions, guessing or weakening | mapped: C03, C06, C29

### studio AGENTS.md@027adc2
- I051 | Role, root-cause repair, one task and safe continuation | mapped: C01, C02, C03, C04
- I052 | Historical observations and fact identity | mapped: C24
- I053 | Setup token, owner limits and no new connections | mapped: C13, C14, C15
- I054 | Required values from verified identity | mapped: C06, C32
- I055 | Selected-handoff resolver and per-handoff plans | mapped: C28, S02, S03
- I056 | Task branch names, path checks and gate stop | mapped: C05, C06, C09, C10, C11
- I057 | No-render diagnostic allowance | mapped: S13
- I058 | Tests, evidence and frame gates before push | mapped: C21, S14
- I059 | Durable ledger and exact reports | mapped: C12, C22
- I060 | Test release assets and no committed video | mapped: S12
- I061 | Fresh setup and creative/data precedence | mapped: K17, S01, S21

### owner-provided common skill text
- I062 | One task, candor, root-cause repair and discovery | mapped: C02, C03, C04
- I063 | Stop reasons, invocation errors and protected inputs | mapped: C05, C06, C07
- I064 | Red-first debugging and three-fix limit | mapped: C08
- I065 | Push first, resume and durable per-step ledger | mapped: C10, C11, C12
- I066 | Persistent secret and no owner commands | mapped: C13, C14, C15
- I067 | Free tiers, honest user agents and HTTP journal | mapped: C18
- I068 | Untrusted fetched data, no inventions, fresh evidence and Persian report | mapped: C19, C21, C22

### owner-provided Kit Builder skill text
- I069 | Claim evidence, gaps, honest origin and competitor inputs | mapped: K03, K04, K05
- I070 | Text Lock, bounded synthesis, listening, provider errors and audio routes | mapped: C18, K06, K07
- I071 | Versioned releases and private checkpoint archives | mapped: K09
- I072 | Acceptance, legacy and friction log | mapped: K15, K16
- I073 | Creative and interface precedence | mapped: K17

### owner-provided Studio skill text
- I074 | Setup, release-only intake and narration defects | mapped: S01, S04
- I075 | Proven on-screen text and independent asset metadata | mapped: S05, S16
- I076 | Licenses, period accuracy, no repeats and no deceptive AI images | mapped: S06, S07
- I077 | Creative direction, explanatory motion and labels | mapped: S08
- I078 | Full review rubric and resource/render gates | mapped: S09, S10
- I079 | Test prerelease delivery and repeatable handoff-derived values | mapped: S02, S03, S12

### owner continuation, current task
- I080 | Same-commit integrity pins and append-only proof without weakening | mapped: C25
- I081 | Lesson startup and advance render description | mapped: C26, S11

### docs/ADVISOR_HANDOFF.md@115221d, former lessons section
- I082 | bullet 1: The old Studio generated every scene from scratch in code: fragile, 3-4/10, endless gates. Ready templates plus real assets are what moved quality (2.5 -> 6.3 in three short rounds). | mapped to: S07, C20
- I083 | bullet 2: Search for existing solutions first. The tools existed all along. | mapped to: C20
- I084 | bullet 3: An unpinned system browser (Chrome 153) silently changed pixels. Own the environment; record it. Likewise, pin the producer commit Studio verifies against. | mapped to: C25, S01
- I085 | bullet 4: A gate that inspects nothing must fail. Validate every gate on known-good work first. | mapped to: C31
- I086 | bullet 5: Checkpoints and 7-patch chains were fragile. Store active project checkpoint ZIPs and research archives as assets of a private kit-builder pre-release tagged `project-<run_key>`, never in the repository; active state must not depend on the owner's disk. A checkpoint is saved state, not certification that gates passed. | mapped to: K09
- I087 | bullet 6: Separate by evidence (file-access tracing), not by guessing. Never copy individual files from another repo: clone it whole. | mapped to: C32
- I088 | bullet 7: Multi-goal prompts stall agents. Each prompt: one task, one deliverable. | mapped to: C02
- I089 | bullet 8: Agents stop correctly on surprises. Reply with a complete rule, not another narrow exception. | mapped to: A05, C33
- I090 | bullet 9: Do not over-invest in legacy tests or polish before the main bottleneck (video quality) is solved. | mapped to: C01
- I091 | bullet 10: Never claim an ability you have not tested (the advisor once claimed GitHub write access it did not have). | mapped to: C21
- I092 | bullet 11: Never copy hashes into several docs (see section 2). | mapped to: C20
- I093 | bullet 12: Fix the machine, not the episode: a manual per-episode fix only counts once it becomes a Studio rule or an automatic gate. | mapped to: C03, C28
- I094 | bullet 13: A release tag can predate its documentation: read a procedure at the commit that contains it, and run it against the pin that procedure names. | mapped to: K13
- I095 | bullet 14: One clock: visuals and captions take their timing from the same handoff segment ids. No fixed grids, no hard-coded durations. | mapped to: S15
- I096 | bullet 15: Gates check only what the agent owns: Studio proves its own labels and checks captions match the handoff word for word; narration facts belong to Kit Builder and are recorded as narration defects, never fixed or hidden in Studio. | mapped to: S04, S05
- I097 | bullet 16: Separate claims from citations: content labels are proven by page quotes; credit and citation lines are checked against ASSETS.json and stored source metadata. | mapped to: S05
- I098 | bullet 17: Never verify free text by word overlap: build labels only from exact source phrases. | mapped to: S16
- I099 | bullet 18: Separate facts from display: facts come verbatim from the source record; display only goes through fixed, testable formatters. | mapped to: S16
- I100 | bullet 19: One verified input: an old owner-attached ZIP silently fed renders; every entry point must accept only the verified Release package. | mapped to: S01
- I101 | bullet 20: Agent chats can come back on an old checkout or a different path: every prompt starts by fast-forwarding to origin/main, confirming the expected commit and reporting realpath. | mapped to: C09, C10, A03
- I102 | bullet 21: Owners can paste a prompt with the token placeholder still in it: say plainly "replace PASTE_TOKEN_HERE"; follow the setup-phase secrets rule in AGENTS.md. | mapped to: A10
- I103 | bullet 22: Copy brand strings exactly in prompts; agents apply them literally. | mapped to: A11
- I104 | bullet 23: Doc updates to this file go through a documentation-only Kit Builder prompt with the exact text, so the owner does not edit by hand. | superseded by: A09
- I105 | bullet 24: Evidence quote and display excerpt differ: the full quote proves the claim; a short exact excerpt with one key fact (value plus subject) is what the viewer reads. Never shorten readability holds to fit. | mapped to: S17
- I106 | bullet 25: Matching rules must state case, number and symbol handling up front; agents correctly stop on every unstated case. | mapped to: A11
- I107 | bullet 26: Review real rendered frames (contact sheets) every stage and turn each visible defect into an automatic rendered-frame check. | mapped to: S20
- I108 | bullet 27: Metadata comes from the holding institution's record, never an aggregator copy; no self-made translations in labels, replace the asset instead. | mapped to: S05
- I109 | bullet 28: Display formatters normalize catalog formats (LOC "Ohio--Akron", inverted places, abbreviated dates) without changing stored source values. | mapped to: S16
- I110 | bullet 29: Duplicate checks compare normalized facts, not raw strings. Narration repeated by evidence is proof, not duplication; fact checks cover only agent-authored text. | mapped to: S16
- I111 | bullet 30: Follow the channel profile: titles only at chapter starts; one fixed label zone; every label at least 2 s. | mapped to: S18
- I112 | bullet 31: Agents never ask the owner for sources or billing records. One blocked shot never stops the whole task. | mapped to: C04, C15
- I113 | bullet 32: "Stop and report" means external blockers only; agents fix failures caused by their own in-progress changes. | superseded by: C06
- I114 | bullet 33: Setup must work from a fresh clone by following README alone; gates guard render commands only, not setup commands. | mapped to: S01, S21
- I115 | bullet 34: Split large tasks into parts; agents push every finished step to a work branch so a lost session loses nothing. | mapped to: C11, C27
- I116 | bullet 35: Agent sessions get lost: each repo has AGENTS.md so a new agent starts from one sentence. | mapped to: C26
- I117 | bullet 36: "No external compute" means rendering, hosting and storage; free-tier AI audio APIs (Gemini TTS, Groq ASR) are allowed within consent and request caps. | mapped to: C30
- I118 | bullet 37: The old "free tier stopped working" was an invalid key (401 ACCESS_TOKEN_TYPE_UNSUPPORTED): check keys with a no-cost models-list call before blaming the tier. | mapped to: A12
- I119 | bullet 38: A request rejected with 401/403 before processing is reconciled as "not processed, no cost" from the verbatim provider error. | mapped to: A12
- I120 | bullet 39: Cloudflare 1010 means a blocked client signature: every provider request sends an explicit, honest User-Agent; Python's default is banned at Groq's edge. | mapped to: C18
- I121 | bullet 40: Test excerpts are cut at sentence boundaries in silence, never at a fixed second. | mapped to: K20
- I122 | bullet 41: Owner standing rules: free tiers only (Gemini, Groq); build tools and skills of any license; published content must be licensed. | mapped to: C18, S06, S07
- I123 | bullet 42: Precedence: docs/CHANNEL.md governs creative and editorial direction; HANDOFF_SPEC.md and toolchain contracts govern data and interfaces. Every rules document states its scope. | mapped to: K17
- I124 | bullet 43: Secrets: follow the setup-phase rule in AGENTS.md; the owner cannot run commands. | mapped to: C13, C14, C15
- I125 | bullet 44: Push first: create or check out the task branch and push before any work; check the remote before declaring work lost. | mapped to: C10
- I126 | bullet 45: Size every prompt so one session can finish it: split implementation, offline tests and live proof into parts, each ending with a push. | mapped to: C27, A07
- I127 | bullet 46: Never weaken an approval gate for tests; for scratch projects the owner gives a real, project-scoped approval in the exact form the gate expects. | mapped to: C29
- I128 | bullet 47: Merge gate: acceptance passes and no new legacy failures versus main; existing legacy failures are known debt. | mapped to: K15
- I129 | bullet 48: Provider journals record the exact HTTP status code of every request. | mapped to: C18
- I130 | bullet 49: Advisor prompts put every secret placeholder on its own line at the very top. | mapped to: A10
- I131 | bullet 50: Advisor knowledge lives in the repo (ADVISOR_START, ADVISOR_SKILL, ADVISOR_HANDOFF), never only in a chat; any future advisor LLM starts at docs/ADVISOR_START.md. | mapped to: A09, C26
- I132 | bullet 51: Consent is a budget per project and provider; agents ask only when a request would exceed it. | mapped to: C15, C16
- I133 | bullet 52: Every owner-supplied input needs an honest intake route with an origin label (native_collection, owner_supplied, later gemini_youtube_url). | mapped to: K04, K21
- I134 | bullet 53: Competitor transcript and comments are core inputs for gap analysis. The official YouTube API cannot download other channels' captions; the Gemini API reads public YouTube URLs (preview, free tier up to 8 hours a day); comments come from the YouTube Data API. | mapped to: K05
- I135 | bullet 54: Never anchor on the owner's latest remark: review every render against the full CHANNEL.md rule set; rules without an enforcing check are the main gap. | mapped to: A08, S09
- I136 | bullet 55: Camera-direction variety is not explanatory motion; each visual_intent needs its own graphic recipe. | mapped to: S08, S19
- I137 | bullet 56: Test videos are delivered as GitHub pre-release assets (studio, tag test-<version>), never committed. | mapped to: S12
- I138 | bullet 57: Active project state never lives only on the owner's disk: checkpoints and research archives go to a private pre-release (project-<run_key>). | mapped to: K09
- I139 | bullet 58: Audit repeatability before the first new handoff: Studio had 30 EP2-specific assumption groups and 12 undocumented manual steps. | mapped to: C28
- I140 | bullet 59: One setup-phase token covers both repos and stays in a persistent, git-ignored 0600 file outside the repo. Deleting it after each task forced the owner to resend it; ask again only if a new sandbox lacks the file. | mapped to: C13, C14
- I141 | bullet 60: When a rule changes, name every place the old wording lives, or require find-and-replace-all. | mapped to: C33
- I142 | bullet 61: Keep a session ledger per branch. | mapped to: C12
- I143 | bullet 62: For owner-supplied secret placeholders, say what a valid value looks like. | mapped to: A10
- I144 | bullet 63: Use at most 3 text groups; fades <= 0.5 s; check contrast on settled frames. | mapped to: S18
- I145 | bullet 64: EP2 timing was real Groq Whisper (98.94% coverage); "estimated/UNVERIFIED" means not yet listened, not guessed. | mapped to: K22
- I146 | bullet 65: Preserve exact legal entity names and roles from the source quote; a possessive shortcut must not conflate a trading company with its bank agency. If sources conflict, record a gap instead of silently choosing. | mapped to: K19
- I147 | bullet 66: Walking skeleton first: get one thin end-to-end rehearsal working before hardening contracts. Add a file, field or check only after a real rehearsal failure (lean contract). | mapped to: C01, K12
- I148 | bullet 67: Goal-based prompts work better than rigid step-by-step prompts with long do-not-touch lists, which caused one stop per turn. Give the goal, authority and short stop reasons: a rule or threshold refuses correct inputs, EP2 output changes, new owner approval is needed, or an action is irreversible or public. The render task succeeded in one turn this way. | mapped to: A03, A04, A05
- I149 | bullet 68: Run a discovery pass through every safe pipeline stage in record-and-continue mode, list all blockers and fix them together without bypassing gates. | mapped to: C04
- I150 | bullet 69: Separate failure kinds: fix and rerun own invocation errors, sandbox-layout issues and authorised prerequisites; only rules or thresholds refusing correct inputs stop the task. The broad instruction "stop if any gate refuses" caused needless stops. | mapped to: C05, C06
- I151 | bullet 70: "Do not touch X" protects X's thresholds and rules, not its inputs, unless the prompt explicitly also protects those inputs. | mapped to: C07
- I152 | bullet 71: "Copy the template and change only these values" can leave false instructions. Preserve the parsed structure and make every other line true for the current release. | mapped to: C23
- I153 | bullet 72: A file embedded and byte-compared in packages cannot carry changing labels or status; status lives outside versioned contract directories in `VERSIONS.md`. | mapped to: K11
- I154 | bullet 73: Consumers trust independent expectations: the spec asserts at the declaring commit plus the pinned baseline, never the package's own manifest. | mapped to: K14
- I155 | bullet 74: Consent is scope-explicit and input-bound. Restore starts a new epoch and drops consent, so the prompt must carry the owner's actual message and the step to record fresh consent. | mapped to: C16
- I156 | bullet 75: Agents and chats change often. Make every prompt self-contained: orientation, expected head commit and repository as source of truth. | mapped to: A03
- I157 | bullet 76: Use canonical paths (realpath, no symbolic links); tags and branches never share a name. Use `task/<name>` and delete the task branch after merge. | mapped to: C09, C11
- I158 | bullet 77: Code built around one episode hides assumptions (Studio `REPEATABILITY_AUDIT` A01-A30). A shot plan belongs to one handoff and all readers use one resolver; add a new shot type to every visual-type switch in the same task. Inventory all readers or switches before fixing one. | mapped to: C28, S02, S03
- I159 | bullet 78: When removing release-specific values, preserve dated, labelled historical observations; confirm it is the same fact, not merely the same number. | mapped to: C24
- I160 | bullet 79: Never fill a missing required value with an empty or guessed one; use an already verified identity such as handoff ID plus package SHA-256. | mapped to: C06, C32
- I161 | bullet 80: The advisor verifies agent claims using GitHub commits, diffs and releases before the next prompt. A kit-builder-only token could not read Studio (403). | mapped to: A06
- I162 | bullet 81: The owner is non-technical: one prompt per turn, short Persian explanation and an exact report list. The advisor admits its own prompt mistakes and fixes the rule, never the gate. | mapped to: A01, A02


### Additional active context at the starting commit
- I163 | docs/ADVISOR_HANDOFF.md sections 1–3: owner communication, no invented access, and exact filenames | mapped: A02, A06, A13, C15
- I164 | docs/ADVISOR_HANDOFF.md sections 4–5: frozen v2 baseline and published content/tool licenses | mapped: K10, K14, K15, S06, S07
- I165 | docs/ADVISOR_HANDOFF.md section 7: bounded audio APIs and no unapproved external compute | mapped: C17, C18, C30
- I166 | docs/CHANNEL.md: channel subject, target audience and narration | mapped: K07, K23
- I167 | docs/CHANNEL.md: palette, accents, period atmosphere and 2.5D | mapped: S22, S24
- I168 | docs/CHANNEL.md: evidence and atmosphere layers, source integrity and licensing | mapped: S05, S06, S23
- I169 | docs/CHANNEL.md: scene recipe, labeled parts, muted explanation and pacing | mapped: S08, S25
- I170 | docs/CHANNEL.md: typography, fixed zones and metric anchors | mapped: S18, S26
- I171 | docs/CHANNEL.md: camera, transitions, sound effects and narration priority | mapped: S27
- I172 | docs/CHANNEL.md: data honesty, reading time, audio timing and quality review | mapped: S09, S18, S28, S29
- I173 | docs/CHANNEL.md: budgets, consent and render delivery | mapped: C16, C17, C18, K06, S10, S11, S12, S29
- I174 | docs/CHANNEL.md: title and thumbnail recommendations | mapped: K24
- I175 | docs/CHANNEL.md: earlier request for owner-provided transcripts superseded by newer rule not to ask the owner for sources; owner-supplied input remains an honest explicit intake route | superseded by: C15, K04, K05
- I176 | docs/CHANNEL.md: earlier vague gate-stop wording superseded by current failure-kind distinction | superseded by: C05, C06

### Conflicts and choices
- Earlier stop-on-any-gate wording is superseded by the newest distinction between invocation/prerequisite fixes and correct-input rule or gate refusals (C05–C06).
- Token deletion and separate tokens are superseded by the persistent single setup token (C13–C14).
- Lesson section 8 as a destination is superseded by the journal; status stays in the handoff (A09, C26).
- v2 catalog and v2-only consumer instructions apply to frozen historical releases; new work uses visual-intent-only v3 and release-true consumer documentation (K08–K14).
- Old lesson journal LEGACY labeling is superseded: old commands/workflows remain historical; lessons are active startup reading (C26).
- One branch/tag name is superseded by task-prefixed branches and post-merge deletion (C11).
- The older request to obtain competitor transcripts from the owner is superseded by the newer no-source-requests rule; owner-supplied material retains an honest intake path (C15, K04–K05).
- Earlier blanket stop reasons in historical prompts do not override the current task’s explicit authorized stop conditions (C06).

Inventory total: 176; mapped or explicitly superseded: 176; unmapped: 0.

### Proposed Studio AGENTS.md replacement (later Studio task; not applied here)

Read the sole active rules at `https://github.com/mojeroshd/kit-builder/blob/main/docs/RULES.md` and the lessons at `https://github.com/mojeroshd/kit-builder/blob/main/TOOLCHAIN/RULES/experience-journal.jsonl` before work. Current status is `https://github.com/mojeroshd/kit-builder/blob/main/docs/ADVISOR_HANDOFF.md`; follow Studio README for setup and commands.

## Migration and checks
- Red before pointers: `Ran 3 tests in 0.136s` / `FAILED (failures=3)`; green after migration: `Ran 3 tests in 0.040s` / `OK`. The three documentation tests are included in the acceptance registry.
- Journal append-only proof: PASS; previous_entries=55 previous_bytes=58351 new_entries=96 total=151. Eighty advisor lessons, fourteen non-index historical lessons and two owner-specified entries were appended; one advisor duplicate was skipped. No previous bytes changed.
- Runtime pin check: `TOOLCHAIN/RULES/README.md` PASS; `TOOLCHAIN/RULES/experience-journal.jsonl` PASS. Module journal hash: PASS. No integrity check was loosened.
- Integrity-pin inventory also found the two generated role journal digest entries in `TOOLCHAIN/tests/role-byte-locks.json`; both were refreshed with the journal in the same consolidation commit. Role-output journal pins: PASS (2).
- Correction: the first role-pin update raised `KeyError` on a nested JSON container and the shell continued; the apparent earlier PASS was premature. Inspected the schema, corrected both entries, verified them and amended this commit; see FRICTION_LOG #54.
- Discovered a separate legacy workflow gate after updating all located pins: journal IDs=151, mapped=55, missing=96. `SYSTEM/unified_workflow.py` requires equality with `SYSTEM/config/shared/workflow.json` lesson applications. A controlled in-memory diagnostic, masking only a pre-existing earlier config-digest refusal, produced `Journal lessons missing executable/policy application` for the branch; with main's original journal it reached a different missing legacy implementation. The unmodified validator first reports `Approved channel/safety defaults changed: RULES/reference/shared/CHANNEL_VOICE_POLICY.json` on both main and branch. See FRICTION_LOG #55. No mapping, gate or workflow behavior was changed; explicit resolution is needed before merge.

## Comparison results; merge withheld
- Main acceptance: `{"scope": "Owner-approved Phase 1 acceptance", "ran": 623, "failures": 0, "errors": 0, "skipped": 0, "successful": true, "suites": 21, "suites_passed": 21, "handoff": {"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}, "report": "/data/single-rules-main-acceptance.json"}`
- Branch acceptance: `{"scope": "Owner-approved Phase 1 acceptance", "ran": 626, "failures": 0, "errors": 0, "skipped": 0, "successful": true, "suites": 22, "suites_passed": 22, "handoff": {"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}, "report": "/data/single-rules-final-acceptance.json"}`
- Main legacy: `{"scope": "Full legacy suite", "ran": 1253, "failures": 2, "errors": 89, "skipped": 0, "successful": false, "suites": 41, "suites_passed": 21, "handoff": null, "report": "/data/single-rules-main-legacy.json"}`
- Branch legacy: `{"scope": "Full legacy suite", "ran": 1256, "failures": 2, "errors": 89, "skipped": 0, "successful": false, "suites": 42, "suites_passed": 22, "handoff": null, "report": "/data/single-rules-final-legacy.json"}`
- Independent v2 baseline: `{"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}`
- Legacy ID comparison: baseline=91 branch=91 new=0 removed=0. Acceptance gained exactly the three new documentation tests; no test-count decrease.
- The new application-coverage refusal remains unresolved under the current no-behavior-change authority; no merge or branch deletion was attempted.

## Owner resolution and merge continuation
- The owner explicitly decided the journal-application check is a legacy-workflow gate outside the current merge gate; no workflow configuration, application mappings or gate changes are authorized. The pre-existing configuration refusal and the additional lesson coverage issue remain documented in FRICTION_LOG #56, to revisit only if that workflow is revived.
- I177 | owner continuation: search Studio's existing scene templates first, then external solutions, before new scene, visual or tool work; prefer templates plus real assets | mapped: S30. Inventory after this addition: 177 mapped or superseded; 0 unmapped.
- Owner continuation commit `a849eb6`: S30 and FRICTION_LOG #56 added; legacy gate and workflow configuration unchanged in this continuation.
- Documentation test: `Ran 3 tests in 0.036s` / `OK`; the test does not count rules.
- Re-run acceptance: `{"scope": "Owner-approved Phase 1 acceptance", "ran": 626, "failures": 0, "errors": 0, "skipped": 0, "successful": true, "suites": 22, "suites_passed": 22, "handoff": {"status": "PASS", "comparison": "SHA-256 and size match the pinned document-only baseline", "sha256": "05b3d4266481a1e1ee9cdd79476f34033e067dd630caf672c441ea238d4e40a4", "bytes": 19633404, "export_status": "EXPORTED_WITH_GAPS", "gap_count": 1, "historical_comparison": "PASS", "historical_identical_entries": 34}, "report": "/data/single-rules-owner-resolution-acceptance.json"}`
- Earlier same-base legacy ID comparison remains baseline=91 branch=91 new=0 removed=0; the continuation changed only the rules, friction log and this ledger.
