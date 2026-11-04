# Timing drop-in

`src/data/timing.json` is the ONLY timing file compositions import. The skeleton ships a stub with
`"estimated": true`; previews may use `timing.estimated.json` (no narration Audio), but final props
fail closed unless the measured file replaces this stub.

Before the final render replace the stub with the measured file:

From the AI2 package root (next to `check.py`), run `python tools/align_timing.py 04_REMOTION_EPISODE/public/audio/narration.wav 04_REMOTION_EPISODE/src/data/spans.json`; it writes
the measured file to this canonical path by default.

`python check.py remotion 04_REMOTION_EPISODE 02_STORYBOARD.md --final` fails while `timing.json` is
still estimated, has a placeholder run key, or does not match the storyboard shot for shot.
