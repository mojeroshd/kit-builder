# Sim — E12 full-render gate شورا reply (2026-12-01, chat https://www.sim.ai/workspace/77b1235e-c99b-4f3c-899d-f9b6ab75f4a0/chat/a73ff642-29f5-49e8-a02a-7bd0be98b10e)

Council ruling: Episode 12 full-render gate

ACCEPT, with three conditions that must be met before the owner views the film. I also correct the stated basis for the bitrate release. The conditions are cheap: none needs a re-render or a re-encode. They close gaps in the evidence. They don't come from doubts about the film.

I didn't use any tools for this. The ruling rests only on the facts as the coordinator stated them.

Item 1: the 19 check_render FAILs are checker errors — ACCEPT, with conditions

Reasons. The highlight check is broken in a proven way. For a band that lasts the whole shot, its "band-free" reference frame falls in the next shot, on a different page. A difference near zero then says nothing about the band. The coordinator also pulled hash-verified frames from the final film. In all 7 new shots the band covers exactly the spoken passage, with a safe margin. That evidence is direct and it outweighs the broken check.

Risks the coordinator missed:

The 7 new shots are assumed to have the same defect, not shown to have it. The defect only applies to bands that last the whole shot. The record doesn't show that each of the 7 is one, or that the check's reference frame for each is the next shot's first frame. If a band starts partway through a shot, the reference falls inside the shot. A near-zero difference there could mean the band really was missing when sampled. Frames from mid-shot and 1 second before the end can't rule out a band that appears late.

Condition A: For each of E12_28, 29, 30, 31, 38, 40 and 60, show from the manifest and the frozen checker source that:

the band lasts the whole shot;
the reference frame index is the next shot's first frame;
the reported difference falls in the known 0.0–4.5 range.

Also add one frame per shot from a few frames after the band should first appear.

The 12 smoke-stage rulings were made on a different render. The 5 zoom-centre and 7 highlight rulings were made on the smoke render. This is a full render.
Condition B: Confirm the final run flags the same 12 names with the same measured values as at smoke. Alternatively, confirm the manifest entries for those shots haven't changed since smoke. If either has changed, those shots need frame evidence from the final film too.

What would change my mind: if any of the 7 turns out not to be a whole-shot band, or its difference falls outside the known range, I REJECT for that shot. That stays in place until frame evidence of the band's start clears it.

Item 2: bitrate 7,901 vs 8,000 kbps — ACCEPT releasing it as-is, but on a corrected basis

Reasons. The cause is proven: the encoder was set to exactly the 8,000 kbps floor. The shortfall is 1.24% and wouldn't be visible. Re-encoding would make a second-generation copy and lower quality, which is the opposite of what the floor is for. YouTube re-encodes on upload anyway. Every other final check passes.

Risks the coordinator missed:

Episode 11 isn't a precedent here. That ruling was episode-only, so by its own terms it can't be cited for Episode 12. Citing it quietly turns it into a standing waiver.
Condition C: The bitrate release must be the owner's own episode-only ruling for Episode 12. The council can only recommend it; it can't grant it.
The same failure has now happened twice in a row, and it's getting worse (7,944 on Episode 11, then 7,901 on Episode 12). The encoder fix in v2.12 must leave real headroom above the floor, for example a target of 8.5M or more. It also needs a test showing the average lands above 8,000 kbps.
The floor exists to protect quality. The owner's viewing should look closely at the busiest scenes for compression artefacts. That's the real-world check behind the number.
Item 3: flashes — no ruling, recorded only

I'm not reopening this. One correction to the record: cite the owner's closure of 2026-11-30 as the authority, not the Episode 11 ruling, which was episode-only. Confirm that the closure covers Episode 12 by name or by stated scope. The flashes are at about 7 seconds, in the opening, so the owner will see them during the viewing. The record should say he viewed with this finding known.

Proposal step 3: Episode 12 goes on to the owner's viewing — ACCEPT, with one binding
The adjudication applies only to final.mp4 with sha256 aa1c600b…5a95d2, 606,701,030 bytes. If the file changes in any way (re-mux, trim or metadata edit), the ruling no longer applies.
The owner should view, and later upload, that exact hashed file.
The stage record should say plainly that full_render is unsealed and adjudicated by the council, so no later automation reads it as machine-sealed.
Proposal step 4: v2.12 programme items — ACCEPT, with two additions

Negative controls for the fixed checks. The highlight check must still FAIL on a shot with a deliberately missing band, and on a band that appears late. The centre check must still FAIL on a push-in that's off-centre. A fix that only removes false FAILs could hide real ones.

Limits on the named-FAIL adjudication path:

Each named FAIL must be tied to the film hash and to hashed evidence frames.
It lapses at the end of the episode.
It can never cover a class of FAILs, only individual names.

Without these limits it becomes the blanket waiver this council is trying to avoid.

Summary: ACCEPT on all four steps once Conditions A, B and C are met. For the bitrate, "Episode 11 precedent" should be replaced by the owner's own episode-only ruling for Episode 12. If Condition A fails for any shot, my vote on that shot becomes REJECT.
