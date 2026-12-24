# E26 r2 render record

- Run: GitHub Actions 51536151660, head 0133b7ab (preflight PASS), inputs sha256 601fb0aea55e4f94855587cb6febd01ac56afc6aea408e1d0648829bc3c6f407
- Join conclusion: failure = advisory only (photo_motion advisories, determinism_check 84/85 matched 1 advisory FAIL). Core check_render sections B/C/F/G/H/I/J/K PASS, 0 blocking.
- Film: runtime/e26/render/film-r2/final.mp4, sha256 1013fb9635019c80e7d581182764d1ce135ce0974dd1cf2991ca84a4f31e142a, 614.571s, 1920x1080, 795,598,976 bytes
- Frames viewed at defect timestamps 57/62/98/101/104/109/205/211/215/228/246/298/337/536/564/578s (sheet runtime/e26/render/frames-r2/sheet.jpg): German refugees CIVILIANS spelled correctly, London ruins, Berlin coal/train, London ration shop, Paris market, Paris/Eiffel invite card, Molotov group 2 July 1947, Europe split checkpoint, ERP stamp $22.4 label, ERP Wiederaufbau sign counterpart, timetable caption 1951, chart $8B/$4.5B/$2.25B with 1947·OVER label legible, ERP cartoon convertibility, corn shipment 31 Dec 1951. Credits clean (Bundesarchiv, Ministry of Information / IWM, Library of Congress, Ostarrichi, Wikimedia Commons, U.S. Department of State / USAID).
- Narration flank: Part 2 regenerated, ASR "flank." verified; master 608.09s sha256 52356d24583f5e1b89a1f2fe631cda3e3575c518e9bd34910b1d1b5929221d45; mix REL -13.58dB, -14.84 LUFS.
- Proxy 480p halves (lineage: source sha above, split 307.285s):
  - proxy-part1.mp4 sha256 021499e7c8a0fdf8dfd012d39a3df9060fe7f41f03ef8b7f63048f91a85cd95f, 307.300s, global 0-307.285
  - proxy-part2.mp4 sha256 fa641f9688086c1597055f907d9b919ca53ad73eac5f502efa7911e3d057bb61, 307.286s, offset +307.285
  - Path: runtime/e26/render/proxy-r2/
- Run artifacts deleted after download; inputs prerelease auto-deleted by workflow cleanup.
- Next: Neon+Qwen re-review of r2 proxy halves. No private upload yet. If viewer-breaking remains after r2 (max-r2), stop and escalate to owner with both verdicts.
