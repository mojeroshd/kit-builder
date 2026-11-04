import { describe, expect, it } from "vitest";
import { findHeatmapPeaks } from "../src/analysis.js";
import type { HeatmapMarker } from "../src/schemas.js";

function marker(start: number, duration: number, intensity: number) {
  return {
    time_range_start_millis: start,
    marker_duration_millis: duration,
    heat_marker_intensity_score_normalized: intensity,
  } as HeatmapMarker;
}

describe("findHeatmapPeaks", () => {
  it("merges adjacent selected markers and orders groups by peak intensity", () => {
    const result = findHeatmapPeaks(
      [
        marker(0, 10_000, 0.8),
        marker(10_000, 10_000, 0.9),
        marker(20_000, 10_000, 0.2),
        marker(40_000, 5_000, 0.95),
      ],
      0.75,
    );
    expect(result).toEqual([
      {
        start_seconds: 40,
        end_seconds: 45,
        peak_seconds: 40,
        peak_intensity: 0.95,
        marker_count: 1,
      },
      {
        start_seconds: 0,
        end_seconds: 20,
        peak_seconds: 10,
        peak_intensity: 0.9,
        marker_count: 2,
      },
    ]);
  });

  it("rejects an invalid threshold", () => {
    expect(() => findHeatmapPeaks([], 1.1)).toThrow(/between 0 and 1/);
  });
});
