# E26 r2 surgical fix record (max-r2, content only, no tool-code edits)

Reviewers Neon+Qwen fix-first on r1 (sha e7836d63, 639.851s). Disputed findings verified on r1 final frames first.

## False finding (documented, skipped)
- Qwen 00:55 "CIVILLANS" typo: final frame at 57s reads "HOMELESS GERMAN CIVILIANS" — spelling correct. No change.

## Fixes applied
- Wrong-subject images replaced (each replacement viewed directly, licence bound to original source page, no repeats — 84 unique assets):
  - E26_08 homeless Germans: Bundesarchiv Bild 183-R77448 Berlin refugees from the East, CC BY-SA 3.0 de (was Czech train)
  - E26_09 Britain homes: IWM D21224 V1 bomb damage London 1944, Public domain (was German newspaper)
  - E26_14 winter coal: Bundesarchiv 183-1985-0919-500 Berlin coal Jan 1946, CC BY-SA 3.0 de (was US anthracite 1942, same-family sweep)
  - E26_15 railroads frozen: Bundesarchiv 183-V00023-3 Hamstererzug near Berlin Sep 1946, CC BY-SA 3.0 de (was truck convoy)
  - E26_16 rationed bread London: IWM D24986 Britain Queues For Food London 1945, Public domain (was sausage room)
  - E26_17 Paris bread ration: IWM D24174 Paris Spring 1945 rationed potatoes market, Public domain (was laundry)
  - E26_31 Bevin invites Moscow: bevin-05 Bevin/Attlee 1945 British Government, card now "ERNEST BEVIN / INVITES MOSCOW TO PARIS" (was Bernadotte funeral, "Unknown author")
  - E26_32 Molotov walks out: molotov-01 Molotov (left) LOC (was GENEVA cartoon)
  - E26_33 no Western scrutiny: stalin-01 Stalin 1945 LOC (was London Conference cartoon)
  - E26_35 Europe split: ironcurtain-01 Helmstedt Checkpoint Alpha 1960 (was Tehran 1943, same-family sweep)
  - E26_37 CEEC Paris $22.4B: bidault-02 Paris provisional government meeting 1945 (was African cotton workers); value reveal moved to spoken "twenty-two" onset (6.1s into shot, was 7.34s flashing ~1.7s), label earlier
  - E26_43 counterpart account: mp-de-05 ERP Wiederaufbau sign (was snake-charmer caricature)
  - E26_54 grants/loans: capitol-03 US Capitol LOC (was Rangoon, same-family sweep)
  - E26_72 industry 1951: steel-de-01 Bundesarchiv 1944 (was modern 2024 steel, same-family sweep)
  - E26_75 dollar-deficit chart background: mp-de-04 ERP stamp 1950 (was Alabama bank, same-family sweep); bar units fixed $8B / $4.5B / $2.25B
  - E26_79 convertibility 1958: erp-aid-01 LOC cartoon 1947 (was modern ceremony plaque 1989/1995/2004)
  - E26_81 program ended 31 Dec 1951: marshall-03 Marshall/Acheson/Hoffman Washington Apr 1950 LOC (was Dewey 1948)
- E26_49 timetable caption 1950 -> 1951 (document shows 1951).
- Credits sweep whole episode: all "Unknown Unknown" / "Unknown author" / "ungenannt" / "Verfasser unbekannt" placeholder credits replaced with clean attribution (Bundesarchiv, Wikimedia Commons, NARA, Ministry of Information / IWM, British Government); long Department of State credit shortened to "U.S. Department of State / USAID". Remaining credits: named photographers/institutions only; 4 chart/endcard shots carry no credit by design.
- Narration "flank" pronounced "Frank": Part 2 regenerated whole (no intra-part splice), same Charon / "Investigative, conversational", delivery spelling "flangk". ASR verifies "flank." at 144.45s into Part 2; 774 words, complete to final line. New master 608.09s sha256 52356d24583f5e1b89a1f2fe631cda3e3575c518e9bd34910b1d1b5929221d45 (P1 277.22s + 1.6s seam + P2-r2 329.27s, P2 loudness matched +0.36dB: -19.00 vs P1 -18.64 LUFS). Cues/captions/alignment/shotlist/manifests rebuilt from new ASR (102/102 sentences matched). Mix rebuilt: REL -13.58dB, -14.84 LUFS, TP -1.59, sha256 1976b45f8274a753b53ae5bf127828bf5052aa9ce1b6e6845aafee3b20ae72f8, 614.59s with EndCard hold.
- Retiming fix: E26_61 statement group anchor 'The' -> 'logic' (group fell outside shot after Part 2 retime).
- Preflight iterations (face-overlap/zoom-framing core gates): final backings E26_31 refugees-03 Paris/Eiffel 1940 LOC, E26_32 molotov-03 Tehran group 1943 LOC, E26_33 grain-05 document drawing, E26_37 mp-de-04 ERP stamp 1950, E26_72 r2-steel Bundesarchiv 183-S96066 Gröditz steelworks scrapyard 1950 CC BY-SA 3.0 de, E26_75 shipyard-04 Hamburg shipyard PD, E26_81 mp-fr-02 Marshall corn shipment France PD. Preflight exit 0, all core layers PASS, shotlist 2ecf81222f79.
