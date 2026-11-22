# E6 cold-review triage — coordinator, 2026-11-22

Scope: pilot samples -08 (file SHA-256 1915647eb34d578171483ef91aa9dc42317d12589ca0f20a4c303bb98d8c6b90) and the full render (file SHA-256 2d18936c1405a83488243960a9ddf3f2f1bcd0f35c3a64e776df8b311e27ec4a).

Routes and their state:
- Mechanical gates on the EXACT delivered bytes: final_gates (16,552/16,552 frames, 0 black, 0 silence, −14.67 LUFS, TP −1.14), check_render, docpage_readability, word_sync, small_speaker (REL −14.21 dB, inside the approved ratchet) — all PASS. Coordinator independently re-measured the delivered file: SHA prefix match, 16,552 frames at 1920×1080, loudnorm −14.67/−1.14 and ebur128 −14.6 LUFS, black 0, silence 0.
- Gemini web (mandatory route): ran on the -08 samples file itself and on a 540p review encode of the full episode in 3 parts (the 826 MB file exceeds every direct upload route; per the owner's review-copy rule, 2026-11-22). Chats: samples https://gemini.google.com/app/7ae2b44c0a4dde7e · parts https://gemini.google.com/app/c4dae8b323ec6a3f , https://gemini.google.com/app/d196fe8069a6c4fc , https://gemini.google.com/app/d8aaa2497d052adf . PROCESS FINDING: the three part-reviews describe the SAME middle segment, and the samples review contains claims about files it cannot have seen — this run's web-route video understanding was unreliable; findings below are weighted accordingly, each verified against the episode data before acceptance.
- Gemini API video pass on the exact file: provider-blocked (HTTP 503 / dropped connection on 4 attempts across the builder and coordinator runs); 0 requests consumed, budget intact (E6 remains 3/4). Retry at the next opportunity; not a blocker — the owner watched the full video himself and ordered publication as-is.

Findings (finding → verdict + evidence):
- "$2,243 on screen vs $5,000 spoken" → REJECTED (invented). Evidence: the string "2243" occurs 0 times in shotlist.json and the full manifest; the Oakland NumberCard counts to $5,000 and the owner watched the count and ruled it correct.
- "THE BANKING LAW OF 1937" → REJECTED (invented). Evidence: "1937" occurs 0 times in the episode data.
- "CARRING MONEY" spelling error → REJECTED (invented). Evidence: "CARRING"/"CARRYING" occur 0 times in the episode data.
- "Loud whoosh sound effect" → REJECTED. Evidence: the episode contains narration + music only by construction (all SFX removed by owner order, 2026-11-21); no SFX asset exists in the mix.
- "Music too loud under the opening / swells and cuts" → REJECTED as stated. Evidence: delivered mix measured REL −14.21 dB (approved v3 ratio, ratchet PASS) and −14.67 LUFS by two independent tools; the part-reviews contradict it ("score supports the mood without drowning out the narrator"); the owner — headphones, ground truth — approved the recipe and raised no music complaint on the full video.
- "Graphics lag the narration by 1–2 s" → REJECTED as unproven. Evidence: word_sync_audit PASS on samples (104 words) and on the full episode; Gemini samples ~1 fps (owner's standing ruling: his eyes govern motion/timing); the owner's own full-video notes name specific items (below), not a global lag.
- Chart credit "generated in-house" reads as a leftover/debug label → ACCEPTED (verified: the credit string "generated in-house" is on 5 chart shots in the data). Owner decision 2026-11-22: ships on E6; fix queued for later episodes (chart credits name the data source).
- Credit naming "Government of the United States Virgin Islands" category on the "ALL swindlers?" shot → ACCEPTED (verified: 1 occurrence in the data). Ships on E6; fix queued.
- "Credit boxes look like template/debug tags" → KNOWN/SETTLED: on-screen credits are channel-mandatory (owner rule); only the two wording items above are defects.
- "Counter intermediate values look like unexplained facts" → SETTLED by owner ruling (the count is the content; final value holds per D6).
- "Flat/robotic voice" → SETTLED: one flat voice per episode is the owner's own rule (2026-11-20 reversal).
- "No sound effects make cards feel weightless" → SETTLED: SFX banned by owner order.
- Bobcat/lynx literal visual for "the name stuck" → NOTED (design judgment). The owner watched the full video and did not flag it.

Owner's own full-video findings (authoritative; recorded in MEMORY 2026-11-22; E6 ships as-is by his order, all binding on later episodes):
1. DocPage zoom on highlights too deep — the highlight band leaves the frame.
2. Black plates not sized to the text.
3. An empty page at the "$4 million" line.
4. Many documents carry no highlight.
5. MapShot route line hard to see; the line slides against the map when the camera moves.
6. Audible voice join at "4 million dollars" → voice method amended (up to 5 pieces at real breaths; whole-piece regeneration replaces sentence splices).
