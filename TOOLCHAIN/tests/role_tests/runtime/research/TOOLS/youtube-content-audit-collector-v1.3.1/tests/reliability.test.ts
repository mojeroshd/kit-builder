import { mkdtemp } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { readCompleted } from "../src/collector.js";
import {
  deduplicateComments,
  normalizeComment,
  paginate,
} from "../src/comments.js";
import { atomicJson } from "../src/util.js";
import { CollectionCompletenessSchema } from "../src/schemas.js";

const base = {
  schema_version: "1.0" as const,
  extractor_version: "1",
  youtubei_version: "18.1.0",
  node_version: "v24",
  run_id: "resume-run",
  extraction_timestamp: "2026-01-01T00:00:00.000Z",
  video_id: "gxaEcwIZv9I",
};

describe("resume and deterministic finalization", () => {
  it("retries a partial per-video checkpoint after interruption", async () => {
    const output = await mkdtemp(join(tmpdir(), "yt-resume-"));
    const completeness = CollectionCompletenessSchema.parse({
      schema_version: "1.0",
      video_id: base.video_id,
      metadata_status: "complete",
      transcript_status: "unavailable",
      transcript_language: null,
      transcript_segment_count: 0,
      comments_top_pages: 0,
      comments_newest_pages: 0,
      unique_top_level_comments: 0,
      unique_replies: 0,
      displayed_comment_count: null,
      comments_complete: false,
      comments_stop_reason: "disabled",
      chapters_status: "unavailable",
      heatmap_status: "unavailable",
      thumbnail_status: "disabled",
      related_status: "disabled",
      warning_count: 1,
      error_count: 0,
    });
    await atomicJson(
      join(
        output,
        "checkpoints",
        base.run_id,
        base.video_id,
        "video-complete.json",
      ),
      {
        completeness,
      },
    );
    await expect(
      readCompleted(output, base.run_id, base.video_id),
    ).resolves.toBeNull();
  });

  it("reuses a fully complete per-video checkpoint", async () => {
    const output = await mkdtemp(join(tmpdir(), "yt-resume-"));
    const completeness = CollectionCompletenessSchema.parse({
      schema_version: "1.0",
      video_id: base.video_id,
      metadata_status: "complete",
      transcript_status: "complete",
      transcript_language: "English",
      transcript_segment_count: 10,
      transcript_source_method: "local_srt_import",
      comments_top_pages: 1,
      comments_newest_pages: 1,
      unique_top_level_comments: 2,
      unique_replies: 1,
      displayed_comment_count: 3,
      comments_complete: true,
      comments_stop_reason: "no_continuation_remained;no_continuation_remained",
      chapters_status: "available",
      heatmap_status: "unavailable",
      thumbnail_status: "downloaded",
      related_status: "available",
      warning_count: 0,
      error_count: 0,
    });
    await atomicJson(
      join(
        output,
        "checkpoints",
        base.run_id,
        base.video_id,
        "video-complete.json",
      ),
      { completeness },
    );
    await expect(
      readCompleted(output, base.run_id, base.video_id, { comments: "all" }),
    ).resolves.toEqual(completeness);
  });

  it("applies a reply page limit", async () => {
    const page2: any = { ids: ["r2"], more: true };
    const page1: any = {
      ids: ["r1"],
      more: true,
      getContinuation: async () => page2,
    };
    const result = await paginate({
      first: page1,
      ids: (page) => page.ids,
      hasContinuation: (page) => page.more,
      continuation: (page) => page.getContinuation(),
      maxPages: 1,
      onPage: async () => undefined,
    });
    expect(result.stopReason).toBe("configured_page_limit_reached");
  });

  it("sorts top-level records before replies deterministically", () => {
    const root = normalizeComment(
      { comment_id: "root", content: "root", reply_level: 0 },
      { provenance: base, sort: "TOP_COMMENTS", page: 1, position: 2 },
    );
    const reply = normalizeComment(
      { comment_id: "reply", content: "reply", reply_level: 1 },
      {
        provenance: base,
        sort: "TOP_COMMENTS",
        page: 1,
        position: 0,
        rootId: "root",
        parentId: "root",
      },
    );
    expect(
      deduplicateComments([reply, root]).map((record) => record.comment_id),
    ).toEqual(["root", "reply"]);
  });
});
