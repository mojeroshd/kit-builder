import { mkdir, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { HEATMAP_NOTICE, SCHEMA_VERSION } from "../../src/constants.js";
import { buildCommentsManifest } from "../../src/comments.js";
import { combine } from "../../src/collector.js";
import { buildTranscriptManifest } from "../../src/transcript.js";
import {
  CollectionCompletenessSchema,
  VideoMetadataSchema,
} from "../../src/schemas.js";
import { writeTranscriptGate } from "../../src/transcript-gate.js";

const prov = (runId: string, id: string) =>
  ({
    schema_version: SCHEMA_VERSION,
    extractor_version: "1.3.1",
    youtubei_version: "18.1.0",
    node_version: process.version,
    run_id: runId,
    extraction_timestamp: "2026-10-09T00:00:00.000Z",
    video_id: id,
  }) as const;

const json = (path: string, value: unknown) =>
  writeFile(path, `${JSON.stringify(value, null, 2)}\n`);

/**
 * Builds a complete, validator-clean evidence pack for `ids` whose transcripts
 * are all missing (bot wall). Fixture-based, no network and no env vars.
 */
export async function buildFixturePack(
  root: string,
  runId: string,
  ids: string[],
  durationSeconds: number | null = 10,
): Promise<void> {
  await mkdir(join(root, "combined"), { recursive: true });
  const completeness: ReturnType<typeof CollectionCompletenessSchema.parse>[] =
    [];
  for (const id of ids) {
    const base = prov(runId, id);
    const dir = join(root, "videos", id);
    await mkdir(join(dir, "comments"), { recursive: true });
    await mkdir(join(root, "checkpoints", runId, id), { recursive: true });
    const metadata = VideoMetadataSchema.parse({
      ...base,
      canonical_url: `https://www.youtube.com/watch?v=${id}`,
      title: `Title ${id}`,
      author: "Author",
      channel_id: "UC1",
      channel_url: null,
      subscriber_count_raw: null,
      description: "",
      publication_date_raw: null,
      relative_publication_date: null,
      duration_seconds: durationSeconds,
      view_count: 1,
      like_count: 1,
      comment_count_raw: null,
      comment_count_numeric: 0,
      keywords: [],
      category: null,
      default_audio_language: null,
      caption_languages: [],
      thumbnails: [],
      selected_thumbnail: null,
      flags: {
        is_live: false,
        is_upcoming: false,
        is_private: false,
        is_unlisted: false,
      },
      playability_status: null,
      age_restricted: false,
      badges: [],
      merchandise_present: false,
      playlist_context: null,
      source_method: "Innertube.getInfo",
      warnings: [],
      may_be_incomplete: false,
    });
    const tm = buildTranscriptManifest(base, {
      languages: [],
      selectedLanguage: null,
      selectionReason: null,
      segments: [],
      durationSeconds,
      errors: ["Sign in to confirm you are not a bot"],
    });
    const cm = buildCommentsManifest(
      base,
      {
        TOP_COMMENTS: {
          pages_fetched: 1,
          top_level_observations: 0,
          continuation_exhausted: true,
          stop_reason: "no_continuation_remained",
          retry_count: 0,
          warnings: [],
        },
        NEWEST_FIRST: {
          pages_fetched: 1,
          top_level_observations: 0,
          continuation_exhausted: true,
          stop_reason: "no_continuation_remained",
          retry_count: 0,
          warnings: [],
        },
      },
      [],
    );
    await Promise.all([
      json(join(dir, "metadata.json"), metadata),
      json(join(dir, "metadata.raw.sanitized.json"), {
        ...base,
        sanitized: true,
      }),
      writeFile(join(dir, "description.txt"), ""),
      json(join(dir, "description_links.json"), { ...base, links: [] }),
      json(join(dir, "thumbnails.json"), { ...base, thumbnails: [] }),
      json(join(dir, "chapters.json"), []),
      json(join(dir, "captions.json"), { ...base, tracks: [] }),
      json(join(dir, "transcript.json"), []),
      writeFile(join(dir, "transcript.jsonl"), ""),
      writeFile(join(dir, "transcript.txt"), ""),
      json(join(dir, "transcript_manifest.json"), tm),
      json(join(dir, "public_replay_heatmap.json"), {
        ...base,
        notice: HEATMAP_NOTICE,
        status: "unavailable",
        markers: [],
      }),
      ...["cards", "annotations", "endscreen", "storyboards"].map((n) =>
        json(join(dir, `${n}.json`), {
          ...base,
          status: "unavailable",
          data: null,
        }),
      ),
      json(join(dir, "related_videos.json"), {
        ...base,
        status: "disabled",
        items: [],
      }),
      writeFile(join(dir, "comments", "comments_deduplicated.jsonl"), ""),
      writeFile(join(dir, "comments", "comments_flat.csv"), "\n"),
      json(join(dir, "comments", "threads_nested.json"), []),
      json(join(dir, "comments", "comments_manifest.json"), cm),
      json(join(dir, "errors.json"), []),
    ]);
    const row = CollectionCompletenessSchema.parse({
      schema_version: SCHEMA_VERSION,
      video_id: id,
      metadata_status: "complete",
      transcript_status: tm.completeness_status,
      transcript_language: null,
      transcript_segment_count: 0,
      transcript_source_method: tm.source_method,
      comments_top_pages: 1,
      comments_newest_pages: 1,
      unique_top_level_comments: 0,
      unique_replies: 0,
      displayed_comment_count: 0,
      comments_complete: true,
      comments_stop_reason: "no_continuation_remained;no_continuation_remained",
      chapters_status: "unavailable",
      heatmap_status: "unavailable",
      thumbnail_status: "disabled",
      related_status: "disabled",
      warning_count: 1,
      error_count: 0,
    });
    completeness.push(row);
    await json(join(root, "checkpoints", runId, id, "video-complete.json"), {
      input_index: 0,
      completeness: row,
      warnings: [],
      completed_at: "2026-10-09T00:01:00.000Z",
    });
  }
  await json(join(root, "manifest.json"), {
    schema_version: SCHEMA_VERSION,
    extractor: { name: "youtube-content-audit-collector", version: "1.3.1" },
    youtubei: { version: "18.1.0", git_commit: null },
    node_version: process.version,
    platform: "test",
    run_id: runId,
    started_at: "2026-10-09T00:00:00.000Z",
    completed_at: "2026-10-09T00:01:00.000Z",
    input_video_ids: ids,
    options: { transcriptLanguage: "en" },
    status: "partial",
    videos: ids.map((video_id) => ({
      video_id,
      status: "partial",
      warnings: [],
      errors: 0,
    })),
    heatmap_notice: HEATMAP_NOTICE,
  });
  await combine(root, ids, completeness);
  await writeTranscriptGate(root);
}

export function srt(lines: string[], startSec = 0, stepSec = 2): string {
  return lines
    .map((text, i) => {
      const f = (s: number) =>
        `00:${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")},000`;
      return `${i + 1}\n${f(startSec + i * stepSec)} --> ${f(startSec + (i + 1) * stepSec)}\n${text}\n`;
    })
    .join("\n");
}
