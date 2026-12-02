# Duck (Opus 5.5) — E12 full-render gate شورا reply (2026-12-01, chat https://duck.ai/?chatID=5fca08c6-51cb-4f5e-896c-1e3de1cc8947)

Ruling: ACCEPT, with two conditions before the record closes

I accept items 1 through 4. The reasoning holds and the evidence is tied to the right artefact. The two conditions below cover gaps in the evidence, not mistakes in the conclusion.

Reasons

Item 1, the 19 check_render FAILs

- doc_zoom_centre (5): This check runs against the manifest, not the pixels. The smoke and full renders used the same inputs.zip and the same sealed shotlist, both hash-verified, so their manifest entries are identical. The smoke ruling therefore carries over to the full render.
- highlight, 7 new names: The arithmetic is checked three ways: the manifest band ranges, the frozen checker's indexing (band_to−5 and band_to+1), and the checker's own reported probe frames (368 = 373−5; 602 = 373+229). Every band runs for the whole shot, so the reference frame always falls outside it. The coordinator's frames from final.mp4 show what the checker cannot: each band is present, covers the right passage, and appears from the start of the shot.

Item 2, bitrate: The root cause is shown, not guessed: the target was set exactly on the floor. The shortfall is 1.24%, and YouTube re-encodes on upload anyway. Re-encoding the finished file would be a second-generation encode, which is worse than the problem it fixes. The other final_gates checks pass. As an independent cross-check, 606.7 MB over 17,929 frames works out to roughly 8.1 Mbps total at about 30 fps, which matches a 7,901 kbps video stream plus audio. Release is correctly framed as the owner's own Episode 12 ruling. This council only recommends it.

Item 3: Accepted, because the owner's viewing remains a hard gate.

Item 4: The limits are right: each named FAIL is tied to the film hash and hashed evidence frames, it lapses with the episode, and it can never cover a whole class of FAILs. The negative controls are the right ones.

Risks the coordinator missed

1. Condition: the 7 smoke-stage highlight names have no frame evidence from this film. Those names were accepted on the smoke render, which is a different file. The defect means the checker can't tell whether a full-length band is present at all. A passing or failing delta is meaningless for those shots, so only looking at the frames counts as evidence. Manifest identity proves the bands were specified identically. It does not prove they rendered identically in this file. Since the ruling binds to sha256 aa1c600b…, pull the same three frames per shot (start+0.5 s, mid-shot, end−1 s) from final.mp4 for the 7 smoke names and add them to the stage record. The 5 zoom names need no new frames, because that check is manifest-only.

2. Condition: record the per-shot deltas from the full run. The smoke outcomes JSON was lost, but the full run's JSON exists. Save it now, hash it, and cite all 14 deltas from it. This also stops the record leaning on "the recorded 0.0–4.5 range."

3. The explanation of the mechanism may be incomplete. A delta of 0.0 between a band frame and the first frame of a different page is surprising. Two different pages should differ a lot, not be identical. One possibility is that the reference index is being clamped (for example, at a segment or chunk boundary) back to the same frame, or onto a matching transition frame. That doesn't change this ruling, since the frame evidence stands on its own. It does matter for the v2.12 fix: if the cause is misread, the fix may target the wrong thing. Confirm the exact reference-frame behaviour before writing the fix.

4. Missing controls for the fixed checks. Add three:

A positive control: a correct full-length band must PASS.
A band that ends before the shot ends must still be handled correctly. This is the case where the old reference landed inside the shot.
An on-centre push-in must PASS, so the scoped centre test doesn't over-fire.

5. Abuse limits on the named-FAIL path. Require sign-off from both council voices plus the owner for each named FAIL. Also require the path to be unavailable for any check that has shipped with passing negative controls in the current version. Otherwise the path could slowly become a way around fixed checks.

6. Hash continuity at upload. Re-hash the exact file at the moment of upload and record it. If any remux, metadata edit, or tool touches the file between viewing and upload, the ruling no longer applies.

7. Flash: no action, because the owner's closure governs. For the record, 4 flashes in 0.267 s is above the common 3-per-second threshold. The viewing message should say so in plain words, not just give the timestamp, so the owner's informed viewing is clear in the record.

What would change my ruling to REJECT

- Any of the 7 smoke-name frame pulls from final.mp4 shows a band that is missing, late, misplaced, or too small.
- The full-run outcomes JSON shows a delta outside 0.0–4.5 for any of the 14 highlight names, or a probe frame that doesn't match band_to−5.
- The owner's viewing finds visible compression artefacts in busy scenes. In that case the bitrate recommendation falls and the encode pin becomes a fix for this episode, not something deferred to v2.12.

Verdict in short: ACCEPT on all four proposal items, with two conditions before the record closes (frame evidence for the 7 smoke-stage highlight names from final.mp4, and saving/hashing the full-run outcomes JSON with all 14 deltas cited), plus five further risks/notes (possible reference-index clamping, three extra controls for the fixed checks, abuse limits on the named-FAIL path, hash continuity at upload, and plain-words flash disclosure in the viewing message).
