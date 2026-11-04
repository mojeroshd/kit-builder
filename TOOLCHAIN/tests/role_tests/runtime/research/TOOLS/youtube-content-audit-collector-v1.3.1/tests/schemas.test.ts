import { describe, expect, it } from "vitest";
import { HeatmapMarkerSchema } from "../src/schemas.js";
import { HEATMAP_NOTICE } from "../src/constants.js";

describe("versioned schemas", () => {
  it("validates a heatmap marker and required notice", () => {
    expect(
      HeatmapMarkerSchema.parse({
        schema_version: "1.0",
        extractor_version: "1",
        youtubei_version: "18.1.0",
        node_version: "v24",
        run_id: "run",
        extraction_timestamp: "2026-01-01T00:00:00Z",
        video_id: "gxaEcwIZv9I",
        time_range_start_millis: 0,
        marker_duration_millis: 1000,
        heat_marker_intensity_score_normalized: 0.5,
        notice: HEATMAP_NOTICE,
      }).notice,
    ).toBe(HEATMAP_NOTICE);
  });
});

import { mkdtemp, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildFixturePack } from "./helpers/pack.js";
import { VideoMetadataSchema } from "../src/schemas.js";

it("accepts official API metadata only with explicit snapshot provenance", async () => {
  const root = await mkdtemp(join(tmpdir(), "api-schema-"));
  const id = "gxaEcwIZv9I";
  await buildFixturePack(root, "api-test", [id]);
  const metadata = JSON.parse(
    await readFile(join(root, "videos", id, "metadata.json"), "utf8"),
  );
  const api = {
    ...metadata,
    may_be_incomplete: true,
    source_method: "YouTubeDataAPI.v3.videos.list",
    api_provenance: {
      videos_list: {
        observed_at: "2026-01-01T00:00:00Z",
        snapshot_sha256: "a".repeat(64),
      },
    },
  };
  expect(VideoMetadataSchema.safeParse(api).success).toBe(true);
  expect(
    VideoMetadataSchema.safeParse({ ...api, api_provenance: undefined })
      .success,
  ).toBe(false);
  expect(
    VideoMetadataSchema.safeParse({
      ...api,
      api_provenance: {
        videos_list: { observed_at: "yesterday", snapshot_sha256: "fake" },
      },
    }).success,
  ).toBe(false);
  expect(
    VideoMetadataSchema.safeParse({
      ...metadata,
      api_provenance: api.api_provenance,
    }).success,
  ).toBe(false);
  expect(VideoMetadataSchema.safeParse(metadata).success).toBe(true);
});
