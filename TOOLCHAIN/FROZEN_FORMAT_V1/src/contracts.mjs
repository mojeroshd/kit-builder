// GENERATED from contracts.json by tools/sync_library.py — do not edit by hand.
export const CONTRACTS = {
 "comment": "FROZEN FORMAT \u2014 template contracts (stability build, 2026-11-24; shora #4, docs/DECISIONS.md 2026-11-24). Each template's TESTED INPUT ENVELOPE: the data shapes the edge grid (tools/edge_grid.mjs) exercises and the validator (tools/validate_shotlist.py) enforces. Text-length, count and font envelopes live in src/limits.json (limits.templates.<Template>) and are NOT duplicated here; this file declares what limits.json does not carry: required shot fields, required props, and the asset envelope (required / aspect range / focal). A template with no contract here is outside the format: the validator rejects its shots. Widening an envelope is a format change: extend the edge grid FIRST, then edit this file, bump the library version, and record it in docs/FROZEN_FORMAT_V1.md.",
 "shot_required_fields": [
  "shot_id",
  "template",
  "start",
  "end",
  "duration_s",
  "narration"
 ],
 "templates": {
  "AreaCompare": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "BarChart": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "DocPage": {
   "asset": {
    "aspect_max": 3.0,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true
   },
   "highlight_binding": "text-span: props.band is a normalized rect SELECTED FROM the page's own text lines (the episode build's OCR line record) covering exactly the spoken lines \u2014 never hand-placed pixel coordinates and never a whole-section band. A band-less DocPage declares props.band_none with the reason instead (validator-enforced since v1.9).",
   "required_props": [
    "docAspect"
   ]
  },
  "EndCard": {
   "asset": {
    "focal_required": false,
    "required": false
   },
   "required_props": [
    "card"
   ]
  },
  "KineticStatement": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": true,
    "required": true
   },
   "required_props": [
    "statement"
   ]
  },
  "LineChart": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "MapShot": {
   "asset": {
    "aspect_max": 3.0,
    "aspect_min": 0.5,
    "focal_required": false,
    "required": true
   },
   "required_props": [],
   "path_points_margin": 0.0,
   "path_note": "props.path.points are map-space coordinates in the unit square; the validator rejects any point outside the square extended by path_points_margin, and geometry_check resolves the path element's real bbox from its points against the same bound (post-E8 fix build, R6-F10; survey 2026-11-24: every stored episode point - E1 B8_C2, E7_13/E7_18, E8_03/E8_52, golden G-MapShot - lies inside [0.03,0.938]x[0.175,0.955], so the margin is 0: no stored data needs headroom)"
  },
  "MoneyFlow": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "flow"
   ]
  },
  "NumberCard": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": true,
    "required": true
   },
   "required_props": [
    "value"
   ]
  },
  "PhotoCard": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": true,
    "required": true
   },
   "required_props": [
    "card"
   ]
  },
  "PhotoFull": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": true,
    "required": true
   },
   "required_props": []
  },
  "QuoteCard": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": true,
    "required": false
   },
   "required_props": [
    "quote"
   ]
  },
  "ShareDonut": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "SlopeChart": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "TimeBreakdown": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "TimelineChart": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "UnitGrid": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  },
  "WaterfallChart": {
   "asset": {
    "aspect_max": 3.4,
    "aspect_min": 0.35,
    "focal_required": false,
    "required": true,
    "focal_note": "the asset is a dimmed backdrop under the chart panel, not the photo subject; focal is required only where the photo is the subject (the E7_29 class)"
   },
   "required_props": [
    "source",
    "chart"
   ]
  }
 },
 "version": "2.3"
};
