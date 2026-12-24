# E26 r1 render record

- Run: GitHub Actions 51471191911, head c4486efe (scene_sample sealed)
- Join conclusion: failure = advisory only (unexpected_text_scan untriaged period signage; photo_motion advisories E26_63/69/74/79). Core checks PASS: frame_count, av_parity, silence, black, loudness, media, sync_offset, eye_framing, counter_film.
- Film: runtime/e26/render/film-r1/final.mp4, sha256 e7836d6397a28035665ac8efed7def2a39bd1a53c5c2a21b8aa0b90eb57f8ef6, 639.851s, 1920x1080, 826,647,075 bytes
- Frames viewed 5/60/180/320/480/600/635s: relevant period images, $13B card, ERP poster, Truman 1951, EndCard NEXT 1929 ONE MAN.
- Proxy 480p halves (lineage: source sha above, split 319.925s):
  - proxy-part1.mp4 sha256 04c2009f223d28157c5b5f9d2639adac941aad743f1a687ec3c7851441137972, 319.933s, global 0-319.925
  - proxy-part2.mp4 sha256 d2fe8beb0a3c64965b6b466c11f37ca88737c00bbd1f29626422a9a0504a6054, 319.926s, offset +319.925
- Next: Neon+Qwen cold reviews, then full_render/final_package seals + private upload.
