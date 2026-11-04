# RED_LINES_CHECKLIST — pre-publish (v1, merged from 3 Deep Research v7 reports, 2026-10-12)

Run by a human before every upload, after the gates pass. Referenced by `CHANNEL_IDENTITY.md`.

Gate coverage (`check.py`) is partial and lexical (keyword/regex on extracted text). A passing gate means "no listed
pattern found", never "requirement met"; every item still needs the human answer.
- 9: `pack` requires exactly one description and one standalone AI-narration disclosure sentence in a fixed canonical
  form ("Narration is AI-generated." / "AI-generated narration." …); paraphrases, denials and "AI-assisted thumbnail"
  do not count. The About page and Studio's
  altered-or-synthetic toggle are not checked.
- 10: advice / second-person voice, financial imperatives ("Put 10 percent into gold") and product picks are blocked in the
  script (`text`), storyboard on-screen text (`visual`), and every title, the full description and whole thumbnail specs
  (`pack`). Paraphrased advice can still pass.
- 11: `pack` blocks get-rich / guarantee / urgency wording in titles and thumbnail specs (quoted or not; text is
  NFKC-normalised and zero-width characters removed before scanning); the script is not scanned for hype.
- 12: `pack` blocks links whose host is in gambling / crypto / trading / promo / affiliate categories, referral/promo
  parameters and promo-code wording; category words only in the path of a non-public host are a WARNING to review;
  public-institution hosts (.gov, central banks, archives …) are exempt. The host comes from a real URL parser;
  URLs with user-info ("https://a.org:x@b.com") or percent-encoding in the host are blocked; the host is NFKC-normalised. Keyword list; sponsorship disclosure is human.
- 13: `pack` blocks a description without a standalone "Not financial advice." sentence (conditional wording fails).
- 15: storyboard and thumbnail Spec hygiene blocks human-figure terms (incl. mannequin/humanoid) and gore/shock terms;
  a negation covers only the short phrase after it (max 6 words, ending at punctuation, '/', 'and', a contrast word
  or an instruction verb), so "No labels and show a presenter" is still scanned. It scans the spec text, not the rendered image.
- 19: `text` blocks greeting / announcement / call-to-action openers in the first `hook_words` tokens (narrator text only;
  a quote is skipped only when its clause starts with a third-party subject + speech verb ('the banker said',
  'According to the Times'), never when the clause has I/me/my/we/us/our/you/your, or for quotes that mention the channel / video / subscribing; subscribing to a war loan/bond is history). Whether the promise is honest and paid off is human.
- 20: `pack` blocks gore/shock, human-figure, photoreal and non-Lucide icon terms in thumbnail specs; logos/endorsement
  are not checked.
- 25: `pack` requires >= 1 URL listed under a Sources label/heading (URL-shaped only; whether it supports the claims is
  human). Chapters are added by the operator after audio; mid-roll placement is human.
- `plan` checks that `00_PLAN.md` has a Run Key, the retention spine and money trail (or a non-placeholder waiver
  reason, not both) and non-empty decisions — structure, not truth or quality. `##` headings may be indented 0–3
  spaces (4+ is code; tabs expand to 4-column stops, so " \t" is code too); headers inside code fences are ignored; duplicate fields/sections/waivers and placeholder-only
  values ("TBD TBD") fail.
- New v17 episodes: adaptive pre-audio plan bound in B, decoded master clock and exact final encoded total including ending. 9–10min is a reference, not a floor/ceiling; no padding/rushing/automatic re-synthesis. Legacy `qa.runtime_*` windows apply only to unchanged frozen legacy hosts.

- Optional Gemini semantic review (`AI2_Pipeline_Agent/semantic/`) is SHADOW MODE: a second opinion, never a pass.
- Manual judgement is required for every item; items 1–8, 14, 16–18 and 21–24 have no lexical gate (cinema variety,
  number sync and timing gates support 3 and 24 only partially).

Yes = pass. Any "No" blocks publication. Hard identity, rights, safety and platform-policy requirements cannot be
waived. A money-trail waiver is allowed only where `CHANNEL_IDENTITY.md` permits it, with a concrete reason recorded
in the plan.

## Originality / inauthentic content
1. Episode has its own thesis, arc, evidence and conclusion (not a fact swap into a template).
2. Remove the recurring intro/outro/style: is the episode still clearly unique vs our last 2 videos?
3. Most visual sequences built for this episode; pacing/music not identical to last video.
4. Script is human-directed original writing (AI-assisted OK; not a light rewrite of one source).
5. Production log saved (research notes, script drafts, Remotion project) for appeals.

## AI use / persona
6. Narrator never presented as a human expert, adviser, or credentialed person; no named host persona.
7. Realistic/photoreal synthetic elements disclosed via Studio "AI use" (default: disclose when unsure).
8. No cloned/simulated voice or likeness of a real or historical person; no AI imagery of real people in fabricated scenes.
9. About page/description states AI narration and production method accurately.

## Money framing
10. Every money statement is historical/descriptive; no buy/sell/hold or "you should".
11. No guarantees, "get rich", urgency in script, title, or thumbnail.
12. No links/codes to crypto, trading, lending, gambling (sponsored = paid promotion disclosed).
13. "Not financial advice" line in description (recommendation, not a YouTube rule).

## Sensitive history
14. Who/what/when/where/why context stated in narration/on-screen, not only in description.
15. No graphic bodies/gore/atrocity reenactment; maps, charts, symbolic visuals only.
16. Verbal descriptions of suffering factual and brief; historical slurs obscured if quoted.
17. Extremist symbols only for analysis; no denial/minimizing/glorification of documented atrocities.
18. Atrocity-heavy episode? Plan it as possibly limited-ads before production.

## Packaging
19. Title/thumbnail promise exactly what the video delivers; intro pays it off fast.
20. Thumbnail: no gore, shock focal image, or logos implying endorsement.
21. Dates/places labeled so historical visuals can't pass as current footage.

## Rights / accuracy
22. Every external asset has a rights record (source, date, jurisdiction, license/PD basis, attribution); logos assessed per use.
23. Music from YouTube Audio Library or written monetization license, proof saved.
24. Key dates/figures/quotes checked; contested points labeled as contested (mainstream scholarship).
25. Sources listed in description; chapters added; mid-rolls (8+ min) only at natural breaks.

## After publish
- If monetization icon is limited: self-review vs advertiser-friendly guidelines, then request human review.
