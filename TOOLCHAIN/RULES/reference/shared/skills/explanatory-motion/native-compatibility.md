# Version-bound feature evaluation

Baseline observed during this review: pinned project Remotion 4.0.534, React 18.3.1, TypeScript 5.6.3; upstream main skill frontmatter 4.0.535; Chrome for Testing 153.0.8010.12. Re-read actual package/lock/browser metadata for every target; this snapshot is not a runtime promise.

Observed exports: Interactive, Interactive.withSchema, Interactive.Path, createEffect, HtmlInCanvas, CanvasImage, Solid, useCurrentScale, Easing.spring. Small interpolate probes for perceptual-scale/posterize were successful. No Studio editing, shader/effect rendering, browser flag or nested canvas integration was tested. These probes are not rendered integration evidence.

The pinned project does not install @remotion/effects, @remotion/motion-blur, @remotion/layout-utils, @remotion/transitions, @remotion/paths or @remotion/media as direct packages. Other workspace packages are not permission to silently add them to this project. Require explicit scoped dependency approval; preserve lockfiles and matching Remotion versions. If unavailable, use the existing supported renderer or leave the candidate UNVERIFIED.

HTML-in-canvas documentation specifies browser >=149 and an experimental enablement flag; nested canvas requires >=157. Our observed Chrome 153 meets the former version threshold but not the nesting threshold; flags/render behavior remain untested. No nesting claim for this environment.

For each candidate record source commit, target versions, API/import probe, package/flag requirements, deterministic frame/seek tests, asset readiness, intermediate/native renders, source and decoded holds, render cost, baseline diffs and rollback. Run actual render tests before adoption; never infer visual quality or stability from export presence. Upgrade requires a separate authorized plan, not this documentation release.

See RELEASE_EVIDENCE_v13.10/native-api-probe.json at toolchain root for fresh producer probes. These are not independent review.
