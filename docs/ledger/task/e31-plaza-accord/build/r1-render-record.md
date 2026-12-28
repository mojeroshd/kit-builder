# E31 Render #1 record
- Branch episode/e31-plaza-accord, commits 8cd76f4d (fix round) + e48b5f47 (zoom/face preflight PASS)
- Validator PASS 67 shots/140 cues/43 assets; still_preflight EXIT 0 (zoom PASS, face PASS; window_gates first_reveal advisory only)
- Narration P1c+P2c master wav e584c1ed, ASR zero prompt leak; mix wav a4295409 REL -14.0 LUFS -14.65, 603.66s
- Run 52231159697 plan refused zoom FAIL (no render); run 52236339737 rendered all batches, join assembly failed: packaged audio master was stale mix-mastered.mp3 576.32s vs film 603.66s; check_render core PASS, advisory DocPage highlight containment
- Final assembled locally from run segments + mix-mastered.wav: runtime/e31/render/film-r1/final.mp4 sha256 f7be7c65d9141ea601ae2e014112dc1a862a3424cd162d41334a134f38fed5f1, 603.667s, 740354869 bytes
- Proxy 480p cb00fb07; half1 301.90s 76db9e1b; half2 offset +301.83s 301.84s df5c9fc0 (runtime/e31/render/proxy-r1/)
- Artifacts deleted both runs (0), inputs prerelease gone. No upload, no Render #2.
- Known risks: modern Plaza place photos, map crude, Takeshita ASR heard Takashita once, DocPage highlight advisory, first_reveal advisory
