# E26 r3 render record

- Run: GitHub Actions 51597097522, head f1af41df (preflight PASS all core),
  inputs sha256 3d7eaa534ce7119a14ecdfa87d4c9e979ed56f969caf657baeb2577f240363da
- Join conclusion: failure (advisory pattern as r1/r2; film artifact produced).
- Film: runtime/e26/render/film-r3/final.mp4,
  sha256 d9ea4f77a89c4473f35fec65ba74ef9fca9ac61496f8e7c0cc7ae84d56a6d560,
  629.739s, 1920x1080, 811,709,846 bytes
- Defect frames viewed on final file (runtime/e26/render/frames-r3/sheet.jpg):
  372s grants card over bidault-02 French government table (Wikimedia Commons
  credit, no postcard); 521s 35% industry card over mp-fr-05 factory worker
  (U.S. Department of State / USAID credit, no rubble, no empty plate);
  592s 31 DECEMBER 1951 card (pipeline-through-June-1952 clause in narration).
- End fade measured on final file: mean volume 620s -15.6dB, 624s -19.1dB,
  627.5s -29.1dB — fade-out present, no hard cut.
- Proxy 480p halves (lineage: source sha above, split 314.869s):
  - proxy-part1.mp4 sha256 8ff8f64344aa6e2c6a6a0b99781ad441b99d6dbecc19da2b98205e1ffde08985, 314.900s, global 0-314.869
  - proxy-part2.mp4 sha256 7915e2ce0885def37c1bf8daa6a9a8425ba8c14554c27a056a50d1bb55a14f34, 314.870s, offset +314.869
  - Path: runtime/e26/render/proxy-r3/
- Run artifacts deleted after download; inputs prerelease cleanup by workflow.
- Next: parent Neon+Qwen re-review of r3 proxy halves, then seals + private
  upload. Title "America Paid to Rebuild Its Enemy: The $13 Billion Bet",
  thumbnail text "BOMBED IT. THEN PAID $13B."
