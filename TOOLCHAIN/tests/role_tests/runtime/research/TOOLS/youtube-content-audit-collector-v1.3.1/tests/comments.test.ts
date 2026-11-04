import { describe, expect, it, vi } from "vitest";
import {
  buildCommentsManifest,
  buildThread,
  deduplicateComments,
  normalizeComment,
  paginate,
} from "../src/comments.js";

const provenance = {
  schema_version: "1.0" as const,
  extractor_version: "1",
  youtubei_version: "18.1.0",
  node_version: "v24",
  run_id: "run",
  extraction_timestamp: "2026-01-01T00:00:00.000Z",
  video_id: "gxaEcwIZv9I",
};

function record(
  id: string,
  sort: "TOP_COMMENTS" | "NEWEST_FIRST",
  parent: string | null = null,
) {
  return normalizeComment(
    {
      comment_id: id,
      content: { toString: () => `text-${id}` },
      published_time: "2 months ago",
      like_count: "1.2K",
      reply_level: parent ? 1 : 0,
    },
    {
      provenance,
      sort,
      page: 1,
      position: 0,
      rootId: parent ?? id,
      parentId: parent,
    },
  );
}

describe("comments", () => {
  it("preserves raw counts and relative dates", () => {
    expect(record("a", "TOP_COMMENTS")).toMatchObject({
      like_count_raw: "1.2K",
      like_count_numeric: 1200,
      published_time_raw: "2 months ago",
    });
  });
  it("preserves parent/root relationships", () => {
    const reply = record("reply", "TOP_COMMENTS", "root");
    expect(reply).toMatchObject({
      parent_comment_id: "root",
      root_comment_id: "root",
      reply_level: 1,
    });
    expect(
      buildThread(record("root", "TOP_COMMENTS"), [reply])
        .retrieved_reply_count,
    ).toBe(1);
  });
  it("deduplicates by ID across sorts and records differences", () => {
    const a = record("same", "TOP_COMMENTS");
    const b = { ...record("same", "NEWEST_FIRST"), text: "changed" };
    const union = deduplicateComments([a, b]);
    expect(union).toHaveLength(1);
    expect(union[0]?.source_sorts).toEqual(["NEWEST_FIRST", "TOP_COMMENTS"]);
    expect(union[0]?.observations_differed).toBe(true);
  });
  it("reports continuation exhaustion", async () => {
    const second = { ids: ["b"], more: false, getContinuation: vi.fn() };
    const first = {
      ids: ["a"],
      more: true,
      getContinuation: vi.fn(async () => second),
    };
    const seen: number[] = [];
    const result = await paginate({
      first,
      ids: (page) => page.ids,
      hasContinuation: (page) => page.more,
      continuation: (page) => page.getContinuation(),
      onPage: async (_page, number) => void seen.push(number),
    });
    expect(result).toEqual({
      pagesFetched: 2,
      stopReason: "no_continuation_remained",
    });
  });
  it("detects loops and page limits", async () => {
    const page: any = { ids: ["a"], more: true };
    page.getContinuation = async () => page;
    const loop = await paginate({
      first: page,
      ids: (item) => item.ids,
      hasContinuation: (item) => item.more,
      continuation: (item) => item.getContinuation(),
      onPage: async () => undefined,
    });
    expect(loop.stopReason).toBe("repeated_comment_batch_detected");
    const limited = await paginate({
      first: page,
      ids: (item) => item.ids,
      hasContinuation: (item) => item.more,
      continuation: (item) => item.getContinuation(),
      maxPages: 1,
      onPage: async () => undefined,
    });
    expect(limited.stopReason).toBe("configured_page_limit_reached");
  });
  it("builds a conservative manifest for disabled comments", () => {
    const manifest = buildCommentsManifest(
      provenance,
      {
        TOP_COMMENTS: {
          pages_fetched: 0,
          top_level_observations: 0,
          continuation_exhausted: false,
          stop_reason: "disabled",
          retry_count: 0,
          warnings: [],
        },
      },
      [],
    );
    expect(manifest.may_be_incomplete).toBe(true);
  });
});
