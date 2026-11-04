**Before any task read KB_PLAYBOOK.md, LESSONS.md and APPROVALS.md. At the end of every task append to LESSONS.md (max 3 lines, future-useful only).**

# TimeLedger — Phase 1, for the owner

Phase 1 turns a research idea into a checked script and an audio/timing package for the separate Studio team. It does **not** render or publish video.

## One episode

Every episode uses one sentence per span; shots match spans exactly, and no timed span may exceed 30 seconds.

1. **Approve research.** The agent shows the scope and a YouTube quota estimate; say whether to proceed. Discovery uses YouTube API metadata only—never YouTube watch pages. No new API run may reuse an old approval.
2. **Pick a topic.** Review the candidate list and choose one. For Episode 2 you chose *Standard Oil and IG Farben*. Phase 1 for that episode is complete; its v2 handoff is included.
3. **Supply competitor transcripts.** The agent will request the exact videos. Send full English `.srt`, `.vtt`, or `.txt` files. The agent compares them and checks historical sources; video titles are not proof.
4. **Review the script.** The agent prepares a source-linked draft and sends it to you. Reply in plain words: “approve” or list the changes. The agent records your actual reply. Short edits can receive a focused re-review.
5. **Provide narration.** After Text Lock, record the final approved words. Supply `narration_master.wav`, `timing.json`, and `words.json` together in the owner audio package. The agent can explain the timing format and ask for the listening checks; do not rename or alter the locked script silently.
6. **Send to Studio.** After audio/timing and handoff checks pass, the agent creates `HANDOFF_<run-key>_<fingerprint>.zip` in the agreed output folder and gives you a download link and checksum. Give that ZIP to the separate Studio agent; do not upload the private key.

**Important:** K-U3 research floor and five new search queries are configured but not connected to the K-U2 scorer. Do not rely on them until the agent fixes and tests the integration. See `CURRENT_STATE.md` and `K_U3_REPORT.md`.

To restore: `unzip -p KB_K25_part1.zip RESTORE.py > RESTORE.py`, then `python RESTORE.py --parts-dir . --dest ./KB_RESTORED --restore-check-message "<actual owner consent>" --intent-ref "<actual message reference>"`. For future research put your own `.env` beside its research config; the included `.env.example` has placeholders only.
