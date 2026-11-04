import { z } from "zod";
import { HEATMAP_NOTICE, SCHEMA_VERSION } from "./constants.js";

const nullableString = z.string().nullable();
const provenance = {
  schema_version: z.literal(SCHEMA_VERSION),
  extractor_version: z.string(),
  youtubei_version: z.string(),
  node_version: z.string(),
  run_id: z.string(),
  extraction_timestamp: z.string(),
  video_id: z.string().regex(/^[A-Za-z0-9_-]{11}$/),
};

export const ThumbnailSchema = z.object({
  url: z.string(),
  width: z.number().nullable(),
  height: z.number().nullable(),
});

export const VideoMetadataSchema = z
  .object({
    ...provenance,
    canonical_url: z.string(),
    title: nullableString,
    author: nullableString,
    channel_id: nullableString,
    channel_url: nullableString,
    subscriber_count_raw: nullableString,
    description: nullableString,
    publication_date_raw: nullableString,
    relative_publication_date: nullableString,
    duration_seconds: z.number().nullable(),
    view_count: z.number().nullable(),
    like_count: z.number().nullable(),
    comment_count_raw: nullableString,
    comment_count_numeric: z.number().nullable(),
    keywords: z.array(z.string()),
    category: nullableString,
    default_audio_language: nullableString,
    caption_languages: z.array(z.string()),
    thumbnails: z.array(ThumbnailSchema),
    selected_thumbnail: ThumbnailSchema.nullable(),
    flags: z.object({
      is_live: z.boolean().nullable(),
      is_upcoming: z.boolean().nullable(),
      is_private: z.boolean().nullable(),
      is_unlisted: z.boolean().nullable(),
    }),
    playability_status: z.unknown().nullable(),
    age_restricted: z.boolean().nullable(),
    badges: z.array(z.string()),
    merchandise_present: z.boolean().nullable(),
    playlist_context: z.unknown().nullable(),
    source_method: z.enum([
      "Innertube.getInfo",
      "YouTubeDataAPI.v3.videos.list",
    ]),
    api_provenance: z
      .object({
        videos_list: z.object({
          observed_at: z.iso.datetime({ offset: true }),
          snapshot_sha256: z.string().regex(/^[a-f0-9]{64}$/),
        }),
        channels_list: z
          .object({
            observed_at: z.iso.datetime({ offset: true }),
            snapshot_sha256: z.string().regex(/^[a-f0-9]{64}$/),
          })
          .optional(),
      })
      .optional(),
    warnings: z.array(z.string()),
    may_be_incomplete: z.boolean(),
  })
  .superRefine((value, ctx) => {
    const api = value.source_method === "YouTubeDataAPI.v3.videos.list";
    if (api !== (value.api_provenance !== undefined)) {
      ctx.addIssue({
        code: "custom",
        path: ["api_provenance"],
        message:
          "Official API metadata requires API snapshot provenance; Innertube metadata must not carry it.",
      });
    }
    if (api && !value.may_be_incomplete) {
      ctx.addIssue({
        code: "custom",
        path: ["may_be_incomplete"],
        message:
          "Official API metadata does not establish Innertube-only fields.",
      });
    }
    if (
      api &&
      value.subscriber_count_raw !== null &&
      !value.api_provenance?.channels_list
    ) {
      ctx.addIssue({
        code: "custom",
        path: ["subscriber_count_raw"],
        message: "Subscriber counts require a separate channels.list snapshot.",
      });
    }
  });

export const TranscriptSegmentSchema = z.object({
  ...provenance,
  selected_language: nullableString,
  language_code: nullableString,
  is_auto_generated: z.boolean().nullable(),
  segment_index: z.number().int().nonnegative(),
  start_ms: z.number().nonnegative(),
  end_ms: z.number().nonnegative(),
  start_seconds: z.number().nonnegative(),
  end_seconds: z.number().nonnegative(),
  text: z.string(),
  segment_type: z.enum(["transcript_segment", "section_header"]),
});

export const TranscriptManifestSchema = z.object({
  ...provenance,
  available_languages: z.array(z.string()),
  selected_language: nullableString,
  language_code: nullableString,
  selection_reason: nullableString,
  is_auto_generated: z.boolean().nullable(),
  asr_status_determinable: z.boolean(),
  segment_count: z.number().int().nonnegative(),
  first_timestamp_ms: z.number().nullable(),
  last_timestamp_ms: z.number().nullable(),
  coverage_ratio: z.number().nullable(),
  empty_segment_count: z.number().int().nonnegative(),
  missing_segment_count: z.number().int().nonnegative(),
  extraction_errors: z.array(z.string()),
  completeness_status: z.enum([
    "complete",
    "apparently_partial",
    "unavailable",
    "unknown",
  ]),
  source_method: z.enum([
    "VideoInfo.getTranscript",
    "caption_track_timedtext",
    "yt_dlp",
    "local_srt_import",
    "local_vtt_import",
    "local_json3_import",
        "owner_supplied_pending",
  ]),
  primary_method_error: nullableString.optional(),
  fallback_attempts: z
    .array(
      z.object({
        method: z.string(),
        status: z.enum(["succeeded", "failed", "skipped"]),
        reason: nullableString,
        http_status: z.number().int().nullable().optional(),
      }),
    )
    .optional(),
  selected_track_kind: nullableString.optional(),
  selected_track_name: nullableString.optional(),
  warnings: z.array(z.string()),
});

export const CommentRecordSchema = z.object({
  ...provenance,
  comment_id: z.string().min(1),
  parent_comment_id: nullableString,
  root_comment_id: z.string().min(1),
  reply_level: z.number().int().nonnegative(),
  text: z.string(),
  published_time_raw: nullableString,
  like_count_raw: nullableString,
  like_count_numeric: z.number().nullable(),
  reply_count_raw: nullableString,
  reply_count_numeric: z.number().nullable(),
  is_pinned: z.boolean().nullable(),
  is_hearted: z.boolean().nullable(),
  author_is_channel_owner: z.boolean().nullable(),
  is_member: z.boolean().nullable(),
  rendering_priority: nullableString,
  has_replies: z.boolean(),
  has_channel_owner_replied: z.boolean().nullable(),
  source_sort: z.enum(["TOP_COMMENTS", "NEWEST_FIRST"]),
  source_page: z.number().int().positive(),
  source_position: z.number().int().nonnegative(),
  source_thread_id: z.string(),
  author_display_name: nullableString.optional(),
  author_channel_id: nullableString.optional(),
  author_profile_url: nullableString.optional(),
  avatar_url: nullableString.optional(),
  source_sorts: z.array(z.enum(["TOP_COMMENTS", "NEWEST_FIRST"])).optional(),
  first_page_by_sort: z.record(z.string(), z.number()).optional(),
  first_position_by_sort: z.record(z.string(), z.number()).optional(),
  observations_differed: z.boolean().optional(),
});

export const CommentThreadSchema = z.object({
  top_level: CommentRecordSchema,
  replies: z.array(CommentRecordSchema),
  displayed_reply_count: z.number().nullable(),
  retrieved_reply_count: z.number().int().nonnegative(),
  replies_complete: z.boolean().nullable(),
  reply_stop_reason: z.string(),
  reply_pages_fetched: z.number().int().nonnegative(),
  channel_owner_replied: z.boolean().nullable(),
});

export const CommentsManifestSchema = z.object({
  ...provenance,
  sorts: z.record(
    z.string(),
    z.object({
      pages_fetched: z.number().int().nonnegative(),
      top_level_observations: z.number().int().nonnegative(),
      continuation_exhausted: z.boolean(),
      stop_reason: z.string(),
      retry_count: z.number().int().nonnegative(),
      warnings: z.array(z.string()),
    }),
  ),
  unique_top_level_comments: z.number().int().nonnegative(),
  unique_replies: z.number().int().nonnegative(),
  overlap_between_sorts: z.number().int().nonnegative(),
  source_method: z.literal("Innertube.getComments"),
  may_be_incomplete: z.boolean(),
  completeness_note: z.string(),
});

export const ChapterSchema = z.object({
  ...provenance,
  title: z.string(),
  start_ms: z.number().nonnegative(),
  start_seconds: z.number().nonnegative(),
  thumbnail_urls: z.array(z.string()),
  chapter_order: z.number().int().nonnegative(),
  source: z.enum(["youtube_chapter_node", "description_timestamp"]),
});

export const HeatmapMarkerSchema = z.object({
  ...provenance,
  time_range_start_millis: z.number().nonnegative(),
  marker_duration_millis: z.number().nonnegative(),
  heat_marker_intensity_score_normalized: z.number(),
  notice: z.literal(HEATMAP_NOTICE),
});

export const ExtractionErrorSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  run_id: z.string(),
  video_id: nullableString,
  stage: z.string(),
  timestamp: z.string(),
  name: z.string(),
  message: z.string(),
  retryable: z.boolean(),
  retry_count: z.number().int().nonnegative(),
  details: z.unknown().optional(),
});

export const CollectionCompletenessSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  video_id: z.string(),
  metadata_status: z.string(),
  transcript_status: z.string(),
  transcript_language: nullableString,
  transcript_segment_count: z.number().int().nonnegative(),
  transcript_source_method: nullableString.optional(),
  comments_top_pages: z.number().int().nonnegative(),
  comments_newest_pages: z.number().int().nonnegative(),
  unique_top_level_comments: z.number().int().nonnegative(),
  unique_replies: z.number().int().nonnegative(),
  displayed_comment_count: z.number().nullable(),
  comments_complete: z.boolean(),
  comments_stop_reason: z.string(),
  chapters_status: z.string(),
  heatmap_status: z.string(),
  thumbnail_status: z.string(),
  related_status: z.string(),
  warning_count: z.number().int().nonnegative(),
  error_count: z.number().int().nonnegative(),
});

export const RunManifestSchema = z.object({
  schema_version: z.literal(SCHEMA_VERSION),
  extractor: z.object({ name: z.string(), version: z.string() }),
  youtubei: z.object({
    version: z.string(),
    git_commit: z.string().nullable(),
  }),
  node_version: z.string(),
  platform: z.string(),
  run_id: z.string(),
  started_at: z.string(),
  completed_at: nullableString,
  input_video_ids: z.array(z.string()),
  options: z.record(z.string(), z.unknown()),
  status: z.enum(["running", "completed", "partial", "interrupted", "failed"]),
  videos: z.array(
    z.object({
      video_id: z.string(),
      status: z.enum(["pending", "complete", "partial", "failed", "skipped"]),
      warnings: z.array(z.string()),
      errors: z.number().int().nonnegative(),
    }),
  ),
  heatmap_notice: z.literal(HEATMAP_NOTICE),
});

export type VideoMetadata = z.infer<typeof VideoMetadataSchema>;
export type TranscriptManifest = z.infer<typeof TranscriptManifestSchema>;
export type TranscriptSegment = z.infer<typeof TranscriptSegmentSchema>;
export type CommentRecord = z.infer<typeof CommentRecordSchema>;
export type CommentThread = z.infer<typeof CommentThreadSchema>;
export type CommentsManifest = z.infer<typeof CommentsManifestSchema>;
export type Chapter = z.infer<typeof ChapterSchema>;
export type HeatmapMarker = z.infer<typeof HeatmapMarkerSchema>;
export type ExtractionError = z.infer<typeof ExtractionErrorSchema>;
export type RunManifest = z.infer<typeof RunManifestSchema>;
export type CollectionCompleteness = z.infer<
  typeof CollectionCompletenessSchema
>;
