# Episode Research Brief — 1907-panic E3

Channel: Time & Ledger. Episode: E3 (next episode after E2, 1837).
Topic (owner-selected, Gate 1, 2026-11-19; DECISIONS.md): the Panic of
1907 and the birth of the Federal Reserve.
One clear question: "In 1907 one 70-year-old private citizen,
J.P. Morgan, was America's central bank — why did Congress decide the
country could never again depend on one man?"

Audience promise: follow the money of the 1907 rescue — who paid
(the Treasury, the Clearing House banks, the trust presidents' pool),
who decided (one private banker), who bore the cost (depositors of
the institutions he let fall; the real economy in 1908) — and show
that the Federal Reserve's design (twelve regional banks plus a
public board) is the direct institutional answer to that night.

Demand basis: captured public YouTube metadata in
`docs/ledger/task/e3-topic-shortlist.md` (five full 1907
documentaries in the last ~4 months, three in the last two weeks;
adjacent Fed-creation demand). Captured 2026-11-19; not refreshed.

## RESEARCH TO STORY

```json
{
  "schema": "ledger.research-story.v1",
  "run_key": null,
  "episode": "1907-panic E3",
  "claim_ledger": "Episode_Claim_Ledger_1907-panic_E3.csv",
  "sources": [
    {"id": "S1", "kind": "primary", "reference": "Moen & Tallman, 'The Panic of 1907', Federal Reserve History (federalreservehistory.org)", "locator": "essay, full text", "accessed": "full", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Federal Reserve's own history site; scholarly essay by two economic historians."},
    {"id": "S2", "kind": "primary", "reference": "'Federal Reserve Act Signed into Law', Federal Reserve History", "locator": "essay, full text", "accessed": "full", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Institutional history; used for legislative sequence and the Fed's own statement of motive."},
    {"id": "S3", "kind": "primary", "reference": "Pujo Committee, Report of the Committee Appointed Pursuant to House Resolutions 429 and 504 to Investigate the Concentration of Control of Money and Credit, GPO, Feb 28 1913", "locator": "findings on interlocking directorates", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Figures as reported by the committee for the Morgan inner group (Morgan & Co., First National, National City, Guaranty Trust, Bankers Trust)."},
    {"id": "S4", "kind": "primary", "reference": "Pujo Committee hearings, testimony of J.P. Morgan, December 19, 1912 (House Committee on Banking and Currency); excerpt published by the SEC Historical Society", "locator": "Untermyer credit/character exchange", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Verbatim exchange cross-checked against an academic thesis quoting the House record (Colley 2017, Kent Academic Repository)."},
    {"id": "S5", "kind": "primary", "reference": "President Cleveland's message to Congress, February 8, 1895, with the Morgan–Belmont syndicate contract (53d Congress, House report, serial set, via congress.gov)", "locator": "gold reserve figure; contract terms", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Contract: 3,500,000 oz gold, slightly over $65,000,000, for a little less than $62,400,000 in 4% bonds; reserve then $42,217,081.95."},
    {"id": "S6", "kind": "secondary", "reference": "Bruner & Carr, The Panic of 1907: Lessons Learned from the Market's Perfect Storm (2007/2009)", "locator": "Knickerbocker payout hours; Barney death Nov 14, 1907; library-night timing", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Standard scholarly account; used only where it agrees with or specifies S1."},
    {"id": "S7", "kind": "secondary", "reference": "Tallman & Moen, 'Lessons from the Panic of 1907', Federal Reserve Bank of Cleveland Economic Review (1990)", "locator": "Treasury placements Oct 21–31, 1907: $37.6M plus $36M in small bills; Cortelyou $25M deposit", "accessed": "excerpt", "excerpt": "as reported in sourced secondary summaries captured 2026-11-19", "evidence_file": "source-map.md", "sha256": null, "limitations": "Read via sourced summaries, not the original PDF, in this pass; figures are the standard cited values."},
    {"id": "S8", "kind": "secondary", "reference": "Morgan Library & Museum exhibition account of the 1907 library meeting", "locator": "'summoned the trust company presidents to his library and quietly locked the front doors'", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "The holding institution's own account of the building's history."},
    {"id": "S9", "kind": "secondary", "reference": "Sprague, History of Crises under the National Banking System (National Monetary Commission, 1910), NYSE money pool figure", "locator": "$25,000,000 pool, October 24, 1907", "accessed": "excerpt", "excerpt": "as cited in sourced summaries", "evidence_file": "source-map.md", "sha256": null, "limitations": "Some later accounts give $23M for the amount actually lent that afternoon; narration figure follows Sprague's pool total and the ledger records the variance."},
    {"id": "S10", "kind": "secondary", "reference": "Chernow, The House of Morgan (1990)", "locator": "library-night sequence; solitaire detail; Gary-Frick Washington trip, November 4, 1907", "accessed": "excerpt", "excerpt": "captured in source-map.md", "evidence_file": "source-map.md", "sha256": null, "limitations": "Added at the Review B fix pass to map the solitaire detail (MINOR-5)."}
  ],
  "questions": [
    {"id": "Q1", "question": "Why did the rescue of 1907 depend on one private man?", "origin": {"kind": "creator_hypothesis", "reference": "owner-approved Gate 1 question, DECISIONS.md 2026-11-19"}, "proposed_answer": "Because the US had no central bank: the only crisis machinery was a members-only bank club, a Treasury with limited cash, and Morgan's personal credit — proven in 1895 and again in 1907.", "claim_refs": ["C02", "C03", "C04", "C05"], "payoff": "Beat 2 and Beat 9", "placement": "00_PLAN.md beats 2, 9", "limitations": "Framing answer; every factual element is separately claimed.", "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Independent B review recorded in review-b.md."}},
    {"id": "Q2", "question": "Why did Congress decide the country could never again depend on one man?", "origin": {"kind": "creator_hypothesis", "reference": "owner-approved Gate 1 question, DECISIONS.md 2026-11-19"}, "proposed_answer": "Because the rescue worked by one man's unaccountable, mortal discretion — he chose which institutions lived; the Pujo count (341 directorships, 112 corporations, $22.245B) made the concentration undeniable; Congress replaced the man with a designed system: twelve regional Reserve Banks under a public, presidentially appointed board.", "claim_refs": ["C24", "C25", "C28", "C30"], "payoff": "Beats 8–10", "placement": "00_PLAN.md beats 8-10", "limitations": "The Fed historians' own summary of motive is quoted as a fragment in the narration.", "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Independent B review recorded in review-b.md."}}
  ],
  "concepts": [
    {"id": "T1", "title": "The Night Wall Street Was Locked in a Library", "thumbnail_text": "HE LOCKED THE DOOR", "visual_concept": "Morgan Library interior, PD photograph/architectural view, gold-on-graphite title treatment", "distinct_angle": "The library night as the whole system in one room", "curiosity_gap": "Why were the bankers locked in, and who held the key?", "audience_promise": "The full story of November 2, 1907 and what it forced Congress to build", "claim_refs": ["C20"], "question_refs": ["Q2"], "payoff_placement": "Beat 7 (library) and Beat 10 (close)", "risk": "Scene-led; must not imply the lock-in alone ended the panic — narration states the sequence.", "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Textual draft only; final packaging is a Gate 5 decision."}},
    {"id": "T2", "title": "America's Central Bank Was a 70-Year-Old Man", "thumbnail_text": "NO FED. JUST HIM.", "visual_concept": "Canonical Morgan portrait (LOC, PD) against an empty central-bank chair", "distinct_angle": "The one-man system itself", "curiosity_gap": "How could one private citizen be a country's central bank?", "audience_promise": "How Morgan did a central bank's job in 1895 and 1907 — and why that had to end", "claim_refs": ["C01", "C05", "C13"], "question_refs": ["Q1"], "payoff_placement": "Beat 9 (the replacement design)", "risk": "None material; age and role both sourced.", "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Textual draft only."}},
    {"id": "T3", "title": "341 Directorships: The Count That Killed the Money Trust", "thumbnail_text": "341 DIRECTORSHIPS", "visual_concept": "Pujo report page (PD document) with the count as display numeral", "distinct_angle": "The investigation and the number that made concentration undeniable", "curiosity_gap": "What did Congress count, and why did it end an era?", "audience_promise": "The Pujo evidence and the Federal Reserve Act it pushed over the line", "claim_refs": ["C24"], "question_refs": ["Q2"], "payoff_placement": "Beat 8 (Pujo) to Beat 9", "risk": "Number must keep its exact scope (inner group) wherever used on screen.", "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Textual draft only."}}
  ],
  "comments": [],
  "review": {"method": "AGENT", "status": "REVIEWED", "limitations": "Historical research and narration draft reviewed by an independent B reviewer (review-b.md). The v16 owner-supplied competitor-transcript comparison has NOT been run for this episode and remains open before any Text Lock; demand evidence here is captured public metadata only."},
  "youtube_audit": {"state": "METADATA_ONLY_TRANSCRIPTS_NOT_COLLECTED", "basis": "docs/ledger/task/e3-topic-shortlist.md (public metadata captured 2026-11-19)", "limitations": "No competitor transcripts selected, supplied or compared in this task; the formal research-story v16 stage remains open on the production path."}
}
```

## TOPIC DECISION

```json
{
  "schema": "ledger.topic-decision.v1",
  "decision": "SELECT",
  "route": "OWNER_GATE_1_DECISION",
  "owner_decision_ref": "docs/DECISIONS.md — 2026-11-19, E3 topic selection (owner reply «موافقم» to the agent's recommended candidate 1)",
  "eligibility": {
    "channel_fit": {"state": "PASS", "basis": "US money history, follow-the-money, central documented US connection (K23); natural series line from E2 (1837)."},
    "evidence": {"state": "PASS", "basis": "Federal Reserve History essays, Pujo report and hearings, 1895 congressional record, NMC-era scholarship; claim ledger Episode_Claim_Ledger_1907-panic_E3.csv."},
    "permissions": {"state": "PASS", "basis": "Public/free sources only for research; visual clearance is a Studio Gate 4 matter under S06/S41."},
    "production_feasibility": {"state": "PASS", "basis": "Photo-rich PD pool (LOC Bain / Harris & Ewing) per shortlist visual audit; eligible inventory covers flows and timelines."}
  },
  "comparison": {
    "demand": {"state": "OBSERVED", "note": "Five full 1907 documentaries in ~4 months, three in the last two weeks (captured public metadata, 2026-11-19).", "reference": "docs/ledger/task/e3-topic-shortlist.md", "value": null},
    "evidence_quality": {"state": "OBSERVED", "note": "Primary federal sources for every load-bearing claim.", "reference": "source-map.md", "value": null},
    "differentiation": {"state": "OBSERVED", "note": "Document-led treatment (NMC and Pujo records) and the closing one-man question, per shortlist.", "reference": "docs/ledger/task/e3-topic-shortlist.md", "value": null},
    "production_cost": {"state": "UNKNOWN", "note": "Standard single-episode path; no new tooling.", "reference": null, "value": null}
  },
  "unknowns": ["Competitor-transcript comparison not yet run (see youtube_audit state)."],
  "next_material_action": "Owner text approval of the reviewed narration (Gate 2), then the production path.",
  "cumulative_budget_reference": null
}
```

Selection policy: audience-selection.v1 — applied with the recorded
deviation that selection authority for this episode is the owner's own
Gate 1 decision (DECISIONS.md, 2026-11-19) on captured public-metadata
demand evidence; the MARKET_LED transcript machinery remains open as
recorded in `youtube_audit`.
