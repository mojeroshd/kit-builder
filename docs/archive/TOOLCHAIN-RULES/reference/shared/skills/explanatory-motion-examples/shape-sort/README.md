# Pipeline shape-sort study

Fictional silent study, 640x360, 30fps, 300 frames (10 seconds). No new dependencies installed and no episode/toolchain content edited. This is an isolated prototype, not a library integration or independent AI1 acceptance.

Meaning hypothesis, not audience-validated: six mixed tokens are grouped by a shared shape feature. Three destination guides are visible before travel. There is no additional agent or implied chooser. The moving tokens keep the same identity, shape and size; six tokens at start and finish, two per category. The outline guide in each destination is a fixed category label, not a seventh token.

Timing (half-open frames):
0-20 source reveal; 0-30 finite camera settle; 30-60 destination reveal.
60-95 exact read hold. Six sequential 26-frame transfers, 95-251.
251-300 exact final hold. Fill farther slot first so the second token does not pass through the first.

Reproduce using pinned package.json versions and a Chromium executable:
`remotion render src/index.tsx ShapeSort frames --sequence --image-format=png --concurrency=2 --browser-executable=/path/to/chromium`
`ffmpeg -framerate 30 -i frames/element-%03d.png -c:v libx264 -qp 18 -g 1 -pix_fmt yuv420p -movflags +faststart output.mp4`
This all-intra encoder is a small-study choice, not a global production policy.

QA: typecheck passed. State checks cover all 300 frames, constant token count and kind, exact endpoints, seek-order independence and axis-aligned token spacing (39px minimum on at least one axis, 36px nominal tile). An initial slot ordering collision was found and corrected. Both hold ranges, totaling 84 frames, are identical within their respective source PNG ranges and decoded video ranges. Native intermediate frames were individually inspected. Full-speed perceptual playback, blind audience comprehension and independent AI1 review NOT performed. Checks do not certify that intended semantics are understood.

Run state check from qa: `node check.cjs`. See state-check.json and video-check.json. Final video was checked for 300 decoded frames.
