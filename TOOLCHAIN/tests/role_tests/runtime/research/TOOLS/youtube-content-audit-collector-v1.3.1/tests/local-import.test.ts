import { mkdtemp, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  findLocalTranscript,
  parseLocalTranscript,
} from "../src/transcript-sources.js";

const provenance = {
  schema_version: "1.0" as const,
  extractor_version: "1.1.0",
  youtubei_version: "18.1.0",
  node_version: "v24",
  run_id: "run",
  extraction_timestamp: "2026-01-01T00:00:00.000Z",
  video_id: "gxaEcwIZv9I",
};

describe("local transcript import", () => {
  it.each([
    ["srt", "1\n00:00:00,000 --> 00:00:01,000\nHello\n", "local_srt_import"],
    ["vtt", "WEBVTT\n\n00:00.000 --> 00:01.000\nHello\n", "local_vtt_import"],
    [
      "json3",
      '{"events":[{"tStartMs":0,"dDurationMs":1000,"segs":[{"utf8":"Hello"}]}]}',
      "local_json3_import",
    ],
  ])("imports %s", async (extension, body, method) => {
    const directory = await mkdtemp(join(tmpdir(), "yt-local-"));
    const path = join(directory, `${provenance.video_id}.${extension}`);
    await writeFile(path, body);
    const result = await parseLocalTranscript(
      path,
      provenance,
      "English",
      "en",
      null,
    );
    expect(result.method).toBe(method);
    expect(result.segments).toHaveLength(1);
  });

  it("rejects ambiguous title matches", async () => {
    const directory = await mkdtemp(join(tmpdir(), "yt-local-"));
    await writeFile(
      join(directory, "[English] Same Title.srt"),
      "1\n00:00:00,000 --> 00:00:01,000\nA\n",
    );
    await writeFile(
      join(directory, "Same Title [DownSub.com].vtt"),
      "WEBVTT\n\n00:00.000 --> 00:01.000\nB\n",
    );
    await expect(
      findLocalTranscript(directory, provenance.video_id, "Same Title"),
    ).rejects.toThrow(/Ambiguous/);
  });
});
