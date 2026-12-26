# E29 r2 render record (2026-12-26)

- Commits: e36f4a12 (reviewer fixes + preflight PASS), 969fdf80 (mix binds recovered master). Branch episode/e29-bonus-army pushed.
- Fixes vs r1 c5e76d73: timelines E29_06/15/64 month-exact spans/axes (1945 on-chart, no veto bar past Jan 1936); E29_70 Kinetic -> chronological TimelineChart2 1924 PROMISED IN BEGINNING / 1936 PAID OVER VETO; unemployment y-ticks plain numbers, title UNEMPLOYMENT % (points carry %); integration c040 headdress -> c024 camp street; shanties c049 collage/CAMP MARKS -> c035 burning shanties DOWNTOWN 28 JULY 1932; mock grave c064 -> c061 1935 Waters; newspaper crops tightened c044/c045/c046/c047 (no foreign caption/photo strips). Adjused/HOOPER verified correct on full-res stills (Adjusted/HOOVER) — reviewer misreads, no change.
- Narration recovery: original master WAV 13dd0746 deleted in r1 disk cleanup; WAV re-decoded from sealed MP3 ce848e3e, duration identical 553.67s, new sha b8ad5b9d, journal reseal row appended. Mix rebuilt: REL -13.55 dB, LUFS -14.64, TP -1.59, mix sha c0baa270; stems deleted after packaging (hashes in mix-record.json).
- Preflight production exit 0, all layers PASS (first_reveal advisory only). Shotlist cc76e6ff.
- Inputs: tag e29-r2-inputs-969fdf80, asset render-inputs-e29-r2.zip 155526183 bytes, digest sha256 ad063d40 verified live before dispatch; cleanup deleted prerelease (release not found verified).
- Render run 52005483761 head 969fdf80: plan SUCCESS, 6/6 render batches SUCCESS, join FAILURE (final gates, same classes as r1), cleanup SUCCESS.
- Join gates: determinism 73/73; check_render 1 core FAIL E29_31 text_completeness ink metric (frame visually complete); final_gates FAIL silence (stem 7.2s seam+EndCard), sync_offset 0.0427s, eye_framing E29_29, counter_film crash; frame_count/av_parity/black/loudness/media PASS; LUFS -14.64 TP -1.41; small_speaker PASS; unexpected_text_scan INCOMPLETE advisory.
- Film: runtime/e29/render/film-r2/final.mp4, 648614591 bytes, sha256 73dba503ce3395f58406c54dacab10c39cc225039447ada194da426169395c5c, 558.72s, 1920x1080, 30fps, 16761 frames.
- Frames verified on final file: 38 timeline, 111 NOT REDEEMABLE, 142 unemployment, 266 camp street, 272 empty buildings, 314 HOOVER PROMISED A VETO, 413 shanties burned, 474 veto 1935, 514 Waters, 522 TWO VETOES, 556 EndCard NEXT PONZI.
- Artifacts: 8 deleted, verified 0 remaining.
- Proxy halves 480p split 279.36s: part1 19539393 bytes sha256 8a463f10328b21d177297db64d5b1037db47b93b83010ad5f625eec77aae15dd; part2 18570759 bytes sha256 3bd2c046906154147b93ceeb6a8f58e4384064654c303dd2611762b90dc1cef6. Paths runtime/e29/render/proxy-r2/.
- Disk quota: r1 film/proxies, inputs zip, mix/stem WAVs, old runtime/e6 scratch deleted to download r2 film.
- NOT uploaded, NOT scheduled.
