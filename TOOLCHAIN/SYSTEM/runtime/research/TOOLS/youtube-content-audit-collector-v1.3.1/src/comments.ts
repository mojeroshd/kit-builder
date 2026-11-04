import type {
  CommentRecord,
  CommentThread,
  CommentsManifest,
} from "./schemas.js";
import {
  CommentRecordSchema,
  CommentThreadSchema,
  CommentsManifestSchema,
} from "./schemas.js";
import type { Provenance } from "./transcript.js";
import { parsePublicCount, sleep, text } from "./util.js";

export type CommentSort = "TOP_COMMENTS" | "NEWEST_FIRST";

export interface NormalizeCommentOptions {
  provenance: Provenance;
  sort: CommentSort;
  page: number;
  position: number;
  rootId?: string;
  parentId?: string | null;
  threadId?: string;
  includeAuthorMetadata?: boolean;
  hasReplies?: boolean;
  renderingPriority?: string | null;
}

function authorFields(comment: any): Record<string, unknown> {
  const author = comment?.author;
  return {
    author_display_name: text(author?.name ?? author?.display_name),
    author_channel_id: text(author?.id ?? author?.channel_id),
    author_profile_url: text(author?.url ?? author?.endpoint?.metadata?.url),
    avatar_url: text(
      author?.thumbnails?.at?.(-1)?.url ?? comment?.creator_thumbnail_url,
    ),
  };
}

export function normalizeComment(
  comment: any,
  options: NormalizeCommentOptions,
): CommentRecord {
  const id = String(comment?.comment_id ?? comment?.id ?? "");
  if (!id) throw new Error("Comment has no comment_id");
  const rootId = options.rootId ?? id;
  const rawLike = text(comment.like_count);
  const rawReply = text(comment.reply_count);
  const record: Record<string, unknown> = {
    ...options.provenance,
    comment_id: id,
    parent_comment_id: options.parentId ?? null,
    root_comment_id: rootId,
    reply_level: Number(comment.reply_level ?? (options.parentId ? 1 : 0)),
    text: text(comment.content) ?? "",
    published_time_raw: text(comment.published_time),
    like_count_raw: rawLike,
    like_count_numeric: parsePublicCount(rawLike),
    reply_count_raw: rawReply,
    reply_count_numeric: parsePublicCount(rawReply),
    is_pinned:
      typeof comment.is_pinned === "boolean" ? comment.is_pinned : null,
    is_hearted:
      typeof comment.is_hearted === "boolean" ? comment.is_hearted : null,
    author_is_channel_owner:
      typeof comment.author_is_channel_owner === "boolean"
        ? comment.author_is_channel_owner
        : null,
    is_member:
      typeof comment.is_member === "boolean" ? comment.is_member : null,
    rendering_priority: options.renderingPriority ?? null,
    has_replies: options.hasReplies ?? false,
    has_channel_owner_replied: null,
    source_sort: options.sort,
    source_page: options.page,
    source_position: options.position,
    source_thread_id: options.threadId ?? rootId,
  };
  if (options.includeAuthorMetadata)
    Object.assign(record, authorFields(comment));
  return CommentRecordSchema.parse(record);
}

function mergeComment(
  existing: CommentRecord,
  incoming: CommentRecord,
): CommentRecord {
  const sorts = new Set([
    ...(existing.source_sorts ?? [existing.source_sort]),
    ...(incoming.source_sorts ?? [incoming.source_sort]),
  ]);
  const pages = {
    ...(existing.first_page_by_sort ?? {
      [existing.source_sort]: existing.source_page,
    }),
  };
  const positions = {
    ...(existing.first_position_by_sort ?? {
      [existing.source_sort]: existing.source_position,
    }),
  };
  pages[incoming.source_sort] = Math.min(
    pages[incoming.source_sort] ?? Infinity,
    incoming.source_page,
  );
  positions[incoming.source_sort] = Math.min(
    positions[incoming.source_sort] ?? Infinity,
    incoming.source_position,
  );
  const differed =
    existing.text !== incoming.text ||
    existing.like_count_raw !== incoming.like_count_raw ||
    existing.reply_count_raw !== incoming.reply_count_raw;
  const output = {
    ...existing,
    source_sorts: [...sorts].sort(),
    first_page_by_sort: pages,
    first_position_by_sort: positions,
    // Sticky: once two observations disagreed, a later identical one must not hide it.
    observations_differed: existing.observations_differed === true || differed,
  };
  for (const key of Object.keys(output) as (keyof CommentRecord)[]) {
    if (output[key] == null && incoming[key] != null)
      (output as any)[key] = incoming[key];
  }
  return CommentRecordSchema.parse(output);
}

export function deduplicateComments(
  records: CommentRecord[],
  videoOrder = new Map<string, number>(),
): CommentRecord[] {
  const byId = new Map<string, CommentRecord>();
  for (const record of records) {
    const existing = byId.get(record.comment_id);
    byId.set(
      record.comment_id,
      existing
        ? mergeComment(existing, record)
        : {
            ...record,
            source_sorts: [record.source_sort],
            first_page_by_sort: { [record.source_sort]: record.source_page },
            first_position_by_sort: {
              [record.source_sort]: record.source_position,
            },
            observations_differed: false,
          },
    );
  }
  return [...byId.values()].sort((a, b) => {
    const video =
      (videoOrder.get(a.video_id) ?? 0) - (videoOrder.get(b.video_id) ?? 0);
    if (video) return video;
    if (a.reply_level !== b.reply_level) return a.reply_level - b.reply_level;
    const sortRank = (record: CommentRecord) =>
      (record.source_sorts ?? [record.source_sort]).includes("TOP_COMMENTS")
        ? 0
        : 1;
    const sort = sortRank(a) - sortRank(b);
    if (sort) return sort;
    if (a.source_page !== b.source_page) return a.source_page - b.source_page;
    if (a.source_position !== b.source_position)
      return a.source_position - b.source_position;
    if (a.root_comment_id !== b.root_comment_id)
      return a.root_comment_id.localeCompare(b.root_comment_id);
    return a.comment_id.localeCompare(b.comment_id);
  });
}

export interface PageLoopState<T> {
  page: T;
  pageNumber: number;
  seenFingerprints: Set<string>;
  pagesFetched: number;
  stopReason: string;
}

export async function paginate<T>(options: {
  first: T;
  ids: (page: T) => string[];
  hasContinuation: (page: T) => boolean;
  continuation: (page: T) => Promise<T>;
  maxPages?: number;
  delayMs?: number;
  onPage: (page: T, pageNumber: number) => Promise<void>;
}): Promise<{ pagesFetched: number; stopReason: string }> {
  let page = options.first;
  const seen = new Set<string>();
  let pageNumber = 1;
  let previousEmpty = false;
  while (true) {
    const ids = options.ids(page);
    const fingerprint = ids.join("|");
    // Only a non-empty identical batch is a loop; empty pages are tracked
    // separately so two empty pages are not misreported as "repeated batch".
    if (ids.length && seen.has(fingerprint))
      return {
        pagesFetched: pageNumber - 1,
        stopReason: "repeated_comment_batch_detected",
      };
    if (!ids.length && previousEmpty && options.hasContinuation(page))
      return {
        pagesFetched: pageNumber - 1,
        stopReason: "consecutive_empty_pages_without_progress",
      };
    previousEmpty = ids.length === 0;
    seen.add(fingerprint);
    await options.onPage(page, pageNumber);
    if (!options.hasContinuation(page))
      return {
        pagesFetched: pageNumber,
        stopReason: "no_continuation_remained",
      };
    if (options.maxPages && pageNumber >= options.maxPages)
      return {
        pagesFetched: pageNumber,
        stopReason: "configured_page_limit_reached",
      };
    await sleep(options.delayMs ?? 0);
    page = await options.continuation(page);
    pageNumber++;
  }
}

export function buildThread(
  topLevel: CommentRecord,
  replies: CommentRecord[],
  state: Partial<CommentThread> = {},
): CommentThread {
  return CommentThreadSchema.parse({
    top_level: topLevel,
    replies,
    displayed_reply_count: topLevel.reply_count_numeric,
    retrieved_reply_count: replies.length,
    replies_complete: state.replies_complete ?? null,
    reply_stop_reason: state.reply_stop_reason ?? "unknown",
    reply_pages_fetched: state.reply_pages_fetched ?? 0,
    channel_owner_replied: replies.some(
      (reply) => reply.author_is_channel_owner === true,
    ),
  });
}

export function buildCommentsManifest(
  provenance: Provenance,
  sorts: CommentsManifest["sorts"],
  records: CommentRecord[],
): CommentsManifest {
  const deduplicated = deduplicateComments(records);
  const top = deduplicated.filter((record) => record.reply_level === 0);
  const replies = deduplicated.filter((record) => record.reply_level > 0);
  const topIds = new Set(
    records
      .filter((record) => record.source_sort === "TOP_COMMENTS")
      .map((record) => record.comment_id),
  );
  const newestIds = new Set(
    records
      .filter((record) => record.source_sort === "NEWEST_FIRST")
      .map((record) => record.comment_id),
  );
  const stopReasons = Object.values(sorts).map((sort) => sort.stop_reason);
  const complete = stopReasons.every(
    (reason) => reason === "no_continuation_remained",
  );
  return CommentsManifestSchema.parse({
    ...provenance,
    sorts,
    unique_top_level_comments: top.length,
    unique_replies: replies.length,
    overlap_between_sorts: [...topIds].filter((id) => newestIds.has(id)).length,
    source_method: "Innertube.getComments",
    may_be_incomplete: true,
    completeness_note: complete
      ? "All comments exposed through the retrieved public continuation chains were collected; this does not prove YouTube exposed every existing comment."
      : "Collection stopped before one or more public continuation chains ended; see stop reasons.",
  });
}
