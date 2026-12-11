# Pipeline file-type sorting study

Fictional, silent 640x360, 30fps, 300 frames. No real files touched. No episode/toolchain edited. Existing pinned lucide-react 0.468.0 reused; no installation or upgrades.

Hypothesis, not viewer-validated: six mixed photo/audio/text files are grouped by file type, with category guides visible before movement. Source icons Image/AudioLines/AlignLeft and destination icons Images/Headphones/FileText deliberately differ: this tests a meaningful family relationship rather than identical geometry matching. In particular, Headphones could be read as playback instead of an audio category; viewer feedback is required before adopting that pairing.

Timing: source reveal 0-20; finite camera settle 0-30; destination reveal 30-60; exact hold 60-95; six sequential 26-frame transfers 95-251; final exact hold 251-300. Farther slot filled first. No extra agent, source destruction, token duplication or causal claim is represented. Destination guide icons are fixed labels, not transferred files.

Technical QA: TypeScript passed; all 300 frame states checked for constant six tokens, kind preservation, exact endpoints, seek-order independence and collision-free spacing. Source card is 36x46px plus fixed 3px shadow; at least 39px horizontal or 49px vertical spacing required. All 84 held frames match exactly within each respective source-PNG and decoded-video hold. Native start, intermediate and final frames inspected. Full-speed perceptual playback, independent AI1 review and blind audience comprehension NOT performed. No claim of universally understood icons or production approval.

Reproduce with pinned package.json versions:
`remotion render src/index.tsx FileTypeSort frames --sequence --image-format=png --concurrency=2 --browser-executable=/path/to/chromium`
`ffmpeg -framerate 30 -i frames/element-%03d.png -c:v libx264 -qp 18 -g 1 -pix_fmt yuv420p -movflags +faststart output.mp4`
All-intra encoding is a small-study choice, not a production mandate.
State test: from qa, run `node check.cjs`.

Icons: Lucide https://lucide.dev / https://github.com/lucide-icons/lucide . See LICENSE-LUCIDE.txt for upstream notices.
