# E26 r3 surgical fix record (owner-approved 2026-12-24, 5 defect groups only)

1. Audio voice shift 03:53 + prompt leak 04:38 (r2): both narration parts regenerated
   (Charon, style "Investigative, conversational" as style metadata only).
   P1 263.11s sha256 a2c07ec4b623..., P2 358.54s sha256 24815aa68800..., 1 attempt each.
   Pre-render ASR check (Groq whisper-large-v3, full both parts): ZERO prompt/style
   directions spoken ("investigative"/"conversational" absent); Part 2 starts
   "America rarely handed over suitcases of cash."; "southeastern flank" correct;
   pitch medians per 30s window P1 100.0-130.1Hz, P2 98.8-127.0Hz — single voice.
   Master 623.25s sha256 62506d608312..., alignment resealed (1554 tokens).
2. Image 06:15 novelty postcard (capitol-03) replaced: bidault-02, French government
   at table with papers (de Gaulle centre), viewed directly, public domain
   (Wikimedia Commons), credit on screen. PlateCard $11.82B GRANTS · $1.51B LOANS.
   (marshall-03 report photo and bevin-05 Attlee/Bevin tried first; both failed
   core zoom/face gates as authored — eye-target unreachable / mic false-face.)
3. Image 08:29 rubble (r2-steel) replaced: mp-fr-05 French rubber-industry worker
   at factory machinery, viewed directly, public domain (Dept. of State/USAID).
   PlateCard 35% INDUSTRY ABOVE 1938 · END OF 1951, zoom to worker.
4. Date contradiction reconciled: narration end-date sentence now "...under the
   Mutual Security Agency; deliveries already in the pipeline were still counted
   through June nineteen fifty-two." Sources: C01 CRS R45079 (Apr 1948-Jun 1952
   $13,325.8M), C25 State Dept Bulletin 1952-01-14 (ERP ended 31 Dec 1951).
   ASR-verified spoken. Delivered 1948-1952 card unchanged.
5. End music fade-out added: bed fades over final 4s. Mix REL -13.78dB,
   -14.58 LUFS, TP -1.59, master sha256 68cef0584a1b...

Preflight: PASS all core layers (validator, layout, geometry, word-sync,
face-overlap, zoom-framing, endcard, audio-denylist), shotlist 0acb2c3de6f6.
Inputs sha256 3d7eaa534ce7119a14ecdfa87d4c9e979ed56f969caf657baeb2577f240363da,
Actions run 51597097522, head f1af41df.
