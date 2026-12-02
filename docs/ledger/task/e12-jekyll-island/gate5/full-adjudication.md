# E12 Gate 5 — full-render adjudication (extends smoke-adjudication.md)

Film: out/final.mp4, 606,701,030 B,
sha256 aa1c600bef31919eaea4d40d6fb7aeb28ae4c8a59c912ae3b20619e3075a95d2,
17,929 frames, 597.63 s. Driver 2026-12-01 16:45:33 → 23:50:21 UTC.
check_render FAIL (19 blocking) + final_gates FAIL (2). check_render.py blob
hash (kit-wt-e12): 0577d268d717d9192ba20db3936324ec891c4315 (same as smoke).

## Class 1 — doc_zoom_centre ×5: COVERED by the closed smoke شورا
E12_14, E12_37, E12_45, E12_69, E12_73. Identical shots, identical check,
identical root cause (pan-v moves whose end state is the page's top region
by design; manifest zoom centre = doc-box centre numerically — proven in
smoke-adjudication.md). Both voices ACCEPTed these five by name; Duck
condition 1 covers only the named 12, and these five are among them.
No new evidence required. No re-render.

## Class 2 — highlight oracle ×14: FALSE, per-shot evidence complete
All 14 banded shots run their band the full shot length; the oracle
differences band_to−5 against a "band-free" reference at band_to+1, which
for a full-lifetime band is the NEXT shot's first frame — and the next
page carries ink in the same rect, so the delta collapses (0.0–4.5 < 6.0).
Proven in smoke-adjudication.md for the 7 smoke-named shots (E12_20–24,
26, 27), accepted by both شورا voices.
The 7 NEW names (Duck condition 1: own per-shot check) were frame-checked
by the coordinator personally from the final film, mid-shot + 1 s before
shot end. Every band is fully painted over exactly the spoken passage,
larger than the text with a safe margin:
- E12_28 (t208.2): §66 — "The National Reserve Association must, for a
  period of one year, offer to purchase at a price not less than par and
  accrued interest the 2 per cent bonds held by subscribing national banks…"
- E12_29 (t216.0): §68 — "All note issues of the National Reserve
  Association must be covered to the extent of at least one-third by gold
  or other lawful money…"
- E12_30 (t220.7): §55 — "All demand liabilities… shall be covered to the
  extent of 50 per cent by a reserve of gold…"
- E12_31 (t229.1): §55 proviso — "provided, however, that whenever and so
  long as such reserve shall fall and remain below 50 per cent the National
  Reserve Association shall pay a special tax upon the deficiency…"
- E12_38 (t269.6): voting passage — "but in voting for these additional
  directors each representative shall be entitled to as many votes as the
  bank which he represents holds shares in the National Reserve
  Association. At such elections there shall be no proxies."
- E12_40 (t289.1): §24 — "The governor shall be selected by the President
  of the United States from a list submitted by the board of directors, and
  shall be subject to removal by a two-thirds vote of the board of
  directors for cause."
- E12_60 (t445.9): §71 — "The notes of the National Reserve Association
  shall be received at par in payment of all taxes, excises, and other dues
  to the United States…"
Evidence files (sha256-verified pulls from the film):
runtime/e12/full-render/frames-full/E12_{28,29,30,31,38,40,60}-t{mid,late}.jpg
(14 files) + E12_{26,27}-t{mid,late}.jpg (4 files) — all 7 probe pairs
required by Duck condition 3 are now local (the 5 smoke pairs were already
in frames/; 26/27 are here). Mid frames show the band drawing on
progressively; late frames show it fully painted. No re-render.

## Class 3 — bitrate 7,901 kbps < 8,000 floor (final_gates media): NEW item
Root cause proven by the audits (Report B, Report D finding 5): the encode
target is 8M, exactly ON the 8,000 kbps floor — any normal variance lands
under it. E11 hit 7,944 in the same class and shipped under the owner's
episode-only ruling (commit 8ad35d8). E12 is 1.24% under the floor.
Re-encoding the finished film would be a second-generation encode (quality
loss) or a full chunk re-render (hours); YouTube re-encodes on upload
regardless. Proposal: release as-is under an episode-only ruling (E11
precedent); the pin fix (encode target above the floor) is already a v2.12
item in runtime/v212-shora-brief.md. Needs the شورا + the owner.
Other final_gates checks PASS: frame_count 17929/17929, av_parity,
silence 0, black 0, loudness −14.89 LUFS / TP −1.61, sync_offset worst lag
+0.0000 s. Duration 597.63 s video / 597.65 s audio.

## Class 4 — flash ×4 within 0.267 s at ~6.8–7.067 s (final_gates)
Recorded as a FAIL. No work is done on it: the owner closed the flashing-
light topic on 2026-11-30 in its strongest form ("no work, no time, no
tokens") and E11 shipped with flash FAILs under his episode-only ruling.
Listed here only so the record is complete; the owner will see the opening
seconds himself at viewing.

## Notes
- determinism_check: NOT_APPLICABLE (no preflight stills passed to the
  join) — same as smoke.
- Run record written UNSIGNED (no HMAC key on the box); it is sealed
  locally at record time per the E11 precedent. run-record.json pull is
  pending (first attempt failed; pull in slices with the film).
- The full_render stage cannot be machine-sealed while FAILs remain
  (E11 precedent); the ruling document is the record.
