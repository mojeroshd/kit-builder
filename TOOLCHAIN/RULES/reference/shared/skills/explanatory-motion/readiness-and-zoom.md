# Asset readiness, measurements and finite zoom

Use the pinned asset readiness APIs (including balanced delayRender/continueRender where required). Wait for fonts/images before dependent layout/measurement; fail on missing required assets rather than publishing a shifted fallback. premountFor is a preparation candidate for supported components/contexts, not a guarantee that asynchronous assets are ready in a render. Check error and timeout paths.

For DOM measurement account for Studio preview scaling via supported useCurrentScale. Match loaded font family/weight/size/letter spacing and actual output width. @remotion/layout-utils is optional/uninstalled: use fitText/measureText/fillTextBox only after approved installation and target tests. Do not shrink necessary text below small-screen readability to make a box fit. Compare Studio and native render; inspect wrapping, masks and source/qualifier labels.

The native interpolate option output:'perceptual-scale' is a zoom candidate verified by a numerical probe, not a finished camera preset. Compare against existing finite zoom with same endpoints and intended inference. Use runtime.md endpoints/hold rules; a perceptual curve is not a jitter fix. No uncontrolled follow lag, no new rounding of moving frames, no quantitative ratio distortion.

Declare scene/parent/global clock and offsets once. Transition overlaps reduce total sequence duration; overlays do not shorten it. Preserve locked audio/caption/span durations and presentation budgets, never silently steal timing for a glamorous transition. Existing transition/sync gates remain authoritative.

Sources:
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-markup/timing.md
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-markup/measuring-dom-nodes.md
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-markup/transitions.md
