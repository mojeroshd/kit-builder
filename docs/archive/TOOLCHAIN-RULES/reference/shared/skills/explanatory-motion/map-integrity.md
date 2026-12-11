# Maps: source truth before camera spectacle

For limited pan/zoom prefer a sufficiently resolved fixed base plate where adequate, rather than per-frame live map resampling. Bake supported ordered routes separately from camera paths; camera path is not geographic evidence. Keep map, route, markers and world labels under the exact same transform, with readable screen-space attribution where appropriate. Choose overscan/resolution from target scale and actual hardware limits, not blindly 3x or a universal GPU maximum.

Use dated/custom GeoJSON or another verified source for historical, proposed or disputed boundaries/routes. Modern provider data is not proof of past conditions. Preserve disputed/proposed qualifiers and scope. Tile geometries may not be globally ordered: verify route continuity/direction and parameterize meaningful travel by geographic/projected arc length, not vertex index. Test projection, clipping, antimeridian crossing and full route coverage; do not copy an example that chooses the longest segment of a MultiLineString and silently loses the rest.

Keep provider-required logos/attribution and license terms. Reject blanket hiding of attribution even when an upstream example suggests it. Record provider/data/asset licenses, acquisition date, provenance and local export hash. No provider account/key guessed; no dependency/network/service adoption in this release.

Acceptance: shared map/label transforms, verified complete route, source-supported geography and timing, stable holds, native readable annotations, lawful attribution and AI1 actual media review. A beautiful map is not historical verification.

Sources:
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-maps/techniques/maptiler/references/render-stability.md
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-maps/techniques/maptiler/references/map-data-sources.md
- https://github.com/remotion-dev/skills/blob/7ba4dcf8ebe1626b00baa41e1f2478113719b60b/skills/remotion-maps/techniques/maplibre/TECHNIQUE.md
