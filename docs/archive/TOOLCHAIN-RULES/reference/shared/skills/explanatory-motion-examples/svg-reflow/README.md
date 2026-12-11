# Pipeline SVG transformation study

Fictional, silent, 640x360, 30fps, 300 frames. No episode content changed. No new libraries installed. This prototype adapts part-reveal and persistent-identity concepts; it is not an Anime.js/Vivus integration or benchmark.

Meaning hypothesis (not viewer-validated): one document's three marked groups are organized into three sections while the outer folded-page identity and square/circle/triangle correspondence remain. No actor or causal mechanism is claimed.

Timing, half-open frames:
0-25 outline; 25-42 identity header; 42-78 group reveals.
65-80 finite camera pullback. 80-110 exact hold.
110-150 outer-page expansion; 155-195 horizontal separation; 195-230 vertical organization and internal rearrangement. Section borders 218-230. 230-300 exact hold.

Reproduce: install package versions from package.json (Node environment required), run typecheck; render PNG sequence with Remotion CLI:
`remotion render src/index.tsx SVGTransform frames --sequence --image-format=png --concurrency=2 --browser-executable=/path/to/chromium`
Encode: `ffmpeg -framerate 30 -i frames/element-%03d.png -c:v libx264 -qp 18 -g 1 -pix_fmt yuv420p -movflags +faststart output.mp4`
This all-intra setting is a small-study choice, not a global production mandate.

QA: 300 finite states, seek-order independence check, 100 held source frames and corresponding decoded video frames exactly equal within their respective holds. Intermediate native frames inspected; original overlapping mid-transition was corrected. Full-speed perceptual viewing and independent AI1/human comprehension review have NOT been performed. Numerical/pixel stability is not semantic acceptance.

Run state check from qa: `node check-state.cjs`. See state-check.json and video-check.json. Intermediate failed render logs and superseded frames excluded from delivery.
