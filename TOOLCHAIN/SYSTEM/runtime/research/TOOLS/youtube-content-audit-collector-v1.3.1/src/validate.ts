import { readdir, readFile } from "node:fs/promises";
import { join, relative } from "node:path";
import {
  ChapterSchema,
  CommentRecordSchema,
  CommentThreadSchema,
  CommentsManifestSchema,
  ExtractionErrorSchema,
  HeatmapMarkerSchema,
  RunManifestSchema,
  TranscriptManifestSchema,
  TranscriptSegmentSchema,
  VideoMetadataSchema,
} from "./schemas.js";
import { atomicJson, nowIso, parseCsv } from "./util.js";
import { transcriptText } from "./transcript.js";

export interface ValidationIssue {
  severity: "error" | "warning";
  file: string;
  message: string;
}

export interface ValidationReport {
  valid: boolean;
  integrity_valid: boolean;
  collection_status:
    | "completed"
    | "partial"
    | "interrupted"
    | "failed"
    | "unknown";
  validated_at: string;
  path: string;
  files_checked: number;
  issues: ValidationIssue[];
}

async function exists(path: string): Promise<boolean> {
  try {
    await readFile(path);
    return true;
  } catch {
    return false;
  }
}

async function readJsonl(path: string): Promise<any[]> {
  const content = await readFile(path, "utf8");
  return content
    .split(/\r?\n/)
    .filter(Boolean)
    .map((line, index) => {
      try {
        return JSON.parse(line);
      } catch (error) {
        throw new Error(
          `line ${index + 1}: ${error instanceof Error ? error.message : String(error)}`,
          { cause: error },
        );
      }
    });
}

function countCsvRows(content: string): number {
  if (!content.trim()) return 0;
  let rows = 0;
  let quoted = false;
  for (let i = 0; i < content.length; i++) {
    if (content[i] === '"') {
      if (quoted && content[i + 1] === '"') i++;
      else quoted = !quoted;
    } else if (content[i] === "\n" && !quoted) rows++;
  }
  return Math.max(0, rows - 1);
}

const THIRD_PARTY_FILES = new Set([
  "transcript.json",
  "transcript.jsonl",
  "transcript.txt",
  "description.txt",
  "description_links.json",
  "related_videos.json",
  "metadata.json",
  "chapters.json",
]);

/** Files whose body is third-party text rather than tool-authored data. */
function isThirdPartyContent(root: string, file: string): boolean {
  const rel = relative(root, file).split(/[\\/]/);
  const name = rel.at(-1) ?? "";
  if (rel[0] === "videos")
    return rel.includes("comments") || THIRD_PARTY_FILES.has(name);
  if (rel[0] === "combined")
    return /^(?:transcripts|comments)\.jsonl$|^(?:videos|chapters)\.csv$/.test(
      name,
    );
  if (rel[0] === "analysis") return true;
  return false;
}

const SECRET_PATTERNS = [
  /https?:\/\/[^\s"'<>]*(?:timedtext|caption)[^\s"'<>]*/i,
  /https?:\/\/[^\s"'<>]*[?&](?:expire|sig|signature|lsig)=[^\s"'<>]*/i,
  /SAPISIDHASH\s+\S+/i,
  /\b(?:__Secure-\dPAPISID|SAPISID|APISID|SID|HSID|SSID)=[^;\s&]{8,}/,
  /Bearer\s+[A-Za-z0-9._~+/-]+=*/i,
  /"?(?:cookie|authorization|po[_-]?token|visitor[_-]?data)"?\s*:\s*"(?!\[REDACTED\]|")[^"]+"/i,
];

export async function validatePackage(
  root: string,
  writeReport = true,
): Promise<ValidationReport> {
  const issues: ValidationIssue[] = [];
  let filesChecked = 0;
  const expectedCombinedTranscripts: any[] = [];
  const expectedCompleteness = new Map<
    string,
    {
      transcriptStatus: string;
      /** Operator-supplied transcripts are recorded as "imported" in the per-video row. */
      importedLocally?: boolean;
      transcriptLanguage: string | null;
      segmentCount: number;
      sourceMethod: string | null;
      commentsTopPages?: number;
      commentsNewestPages?: number;
      uniqueTopLevel?: number;
      uniqueReplies?: number;
    }
  >();
  const issue = (
    severity: ValidationIssue["severity"],
    file: string,
    message: string,
  ) => issues.push({ severity, file: relative(root, file) || ".", message });
  const manifestPath = join(root, "manifest.json");
  let manifest: any;
  try {
    manifest = RunManifestSchema.parse(
      JSON.parse(await readFile(manifestPath, "utf8")),
    );
    filesChecked++;
  } catch (error) {
    issue(
      "error",
      manifestPath,
      `Missing or invalid run manifest: ${error instanceof Error ? error.message : String(error)}`,
    );
    const report = {
      valid: false,
      integrity_valid: false,
      collection_status: "unknown" as const,
      validated_at: nowIso(),
      path: root,
      files_checked: filesChecked,
      issues,
    };
    if (writeReport)
      await atomicJson(join(root, "validation_report.json"), report);
    return report;
  }
  for (const videoId of manifest.input_video_ids) {
    const dir = join(root, "videos", videoId);
    const required = [
      "metadata.json",
      "metadata.raw.sanitized.json",
      "description.txt",
      "description_links.json",
      "thumbnails.json",
      "chapters.json",
      "captions.json",
      "transcript.json",
      "transcript.jsonl",
      "transcript.txt",
      "transcript_manifest.json",
      "public_replay_heatmap.json",
      "cards.json",
      "annotations.json",
      "endscreen.json",
      "storyboards.json",
      "related_videos.json",
      join("comments", "comments_deduplicated.jsonl"),
      join("comments", "comments_flat.csv"),
      join("comments", "threads_nested.json"),
      join("comments", "comments_manifest.json"),
      "errors.json",
    ];
    for (const name of required)
      if (!(await exists(join(dir, name))))
        issue("error", join(dir, name), "Required artifact is missing");
    let videoDuration: number | null = null;
    try {
      const metadata = VideoMetadataSchema.parse(
        JSON.parse(await readFile(join(dir, "metadata.json"), "utf8")),
      );
      videoDuration = metadata.duration_seconds;
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "metadata.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    let segments: any[] = [];
    try {
      segments = await readJsonl(join(dir, "transcript.jsonl"));
      segments.forEach((segment) => TranscriptSegmentSchema.parse(segment));
      expectedCombinedTranscripts.push(...segments);
      filesChecked++;
      for (let i = 0; i < segments.length; i++) {
        if (segments[i].segment_index !== i)
          issue(
            "error",
            join(dir, "transcript.jsonl"),
            `Unexpected segment_index at row ${i + 1}`,
          );
        if (i && segments[i].start_ms < segments[i - 1].start_ms)
          issue(
            "error",
            join(dir, "transcript.jsonl"),
            "Segments are not ordered",
          );
      }
      if (
        videoDuration != null &&
        segments.length &&
        Math.max(...segments.map((segment) => segment.end_seconds)) >
          videoDuration + 5
      )
        issue(
          "error",
          join(dir, "transcript.jsonl"),
          "Transcript end exceeds video duration by more than the documented 5-second tolerance",
        );
      const jsonSegments = JSON.parse(
        await readFile(join(dir, "transcript.json"), "utf8"),
      );
      if (JSON.stringify(jsonSegments) !== JSON.stringify(segments))
        issue(
          "error",
          join(dir, "transcript.json"),
          "transcript.json and transcript.jsonl are not equivalent",
        );
      const readable = await readFile(join(dir, "transcript.txt"), "utf8");
      if (readable !== transcriptText(segments))
        issue(
          "error",
          join(dir, "transcript.txt"),
          "transcript.txt does not match normalized transcript segments",
        );
    } catch (error) {
      issue(
        "error",
        join(dir, "transcript.jsonl"),
        `Invalid JSONL or schema: ${String(error)}`,
      );
    }
    try {
      const transcriptManifest = TranscriptManifestSchema.parse(
        JSON.parse(
          await readFile(join(dir, "transcript_manifest.json"), "utf8"),
        ),
      );
      if (transcriptManifest.segment_count !== segments.length)
        issue(
          "error",
          join(dir, "transcript_manifest.json"),
          "segment_count does not match transcript.jsonl",
        );
      const first = segments.length
        ? Math.min(...segments.map((segment) => segment.start_ms))
        : null;
      const last = segments.length
        ? Math.max(...segments.map((segment) => segment.end_ms))
        : null;
      if (
        transcriptManifest.first_timestamp_ms !== first ||
        transcriptManifest.last_timestamp_ms !== last
      )
        issue(
          "error",
          join(dir, "transcript_manifest.json"),
          "Transcript manifest timing does not match transcript data",
        );
      expectedCompleteness.set(videoId, {
        transcriptStatus: transcriptManifest.completeness_status,
        importedLocally: transcriptManifest.source_method.startsWith("local_"),
        transcriptLanguage: transcriptManifest.selected_language,
        segmentCount: transcriptManifest.segment_count,
        sourceMethod: transcriptManifest.source_method,
      });
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "transcript_manifest.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    try {
      const chapterRows = JSON.parse(
        await readFile(join(dir, "chapters.json"), "utf8"),
      );
      chapterRows.forEach((row: unknown) => ChapterSchema.parse(row));
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "chapters.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    try {
      const data = JSON.parse(
        await readFile(join(dir, "public_replay_heatmap.json"), "utf8"),
      );
      (data.markers ?? []).forEach((row: unknown) =>
        HeatmapMarkerSchema.parse(row),
      );
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "public_replay_heatmap.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    let comments: any[] = [];
    try {
      comments = await readJsonl(
        join(dir, "comments", "comments_deduplicated.jsonl"),
      );
      comments.forEach((comment) => CommentRecordSchema.parse(comment));
      const ids = new Set<string>();
      for (const comment of comments) {
        if (ids.has(comment.comment_id))
          issue(
            "error",
            join(dir, "comments", "comments_deduplicated.jsonl"),
            `Duplicate ${comment.comment_id}`,
          );
        ids.add(comment.comment_id);
      }
      const roots = new Set(
        comments
          .filter((comment) => comment.reply_level === 0)
          .map((comment) => comment.comment_id),
      );
      const allIds = new Set(comments.map((comment) => comment.comment_id));
      for (const comment of comments.filter((item) => item.reply_level > 0)) {
        if (!roots.has(comment.root_comment_id))
          issue(
            "error",
            join(dir, "comments", "comments_deduplicated.jsonl"),
            `Reply ${comment.comment_id} has missing root ${comment.root_comment_id}`,
          );
        if (comment.parent_comment_id && !allIds.has(comment.parent_comment_id))
          issue(
            "error",
            join(dir, "comments", "comments_deduplicated.jsonl"),
            `Reply ${comment.comment_id} has missing parent ${comment.parent_comment_id}`,
          );
      }
      filesChecked++;
      const csvRows = countCsvRows(
        await readFile(join(dir, "comments", "comments_flat.csv"), "utf8"),
      );
      if (csvRows !== comments.length)
        issue(
          "error",
          join(dir, "comments", "comments_flat.csv"),
          `CSV rows ${csvRows} != JSONL rows ${comments.length}`,
        );
    } catch (error) {
      issue(
        "error",
        join(dir, "comments"),
        `Invalid comment outputs: ${String(error)}`,
      );
    }
    try {
      const commentsManifest = CommentsManifestSchema.parse(
        JSON.parse(
          await readFile(
            join(dir, "comments", "comments_manifest.json"),
            "utf8",
          ),
        ),
      );
      if (
        commentsManifest.unique_top_level_comments !==
        comments.filter((comment) => comment.reply_level === 0).length
      )
        issue(
          "error",
          join(dir, "comments", "comments_manifest.json"),
          "Top-level count does not match",
        );
      if (
        commentsManifest.unique_replies !==
        comments.filter((comment) => comment.reply_level > 0).length
      )
        issue(
          "error",
          join(dir, "comments", "comments_manifest.json"),
          "Reply count does not match",
        );
      for (const [sort, data] of Object.entries(commentsManifest.sorts)) {
        if (!data.continuation_exhausted && !data.stop_reason)
          issue(
            "error",
            join(dir, "comments", "comments_manifest.json"),
            `${sort} is incomplete without a reason`,
          );
      }
      const expected = expectedCompleteness.get(videoId);
      if (expected) {
        expected.commentsTopPages =
          commentsManifest.sorts.TOP_COMMENTS?.pages_fetched ?? 0;
        expected.commentsNewestPages =
          commentsManifest.sorts.NEWEST_FIRST?.pages_fetched ?? 0;
        expected.uniqueTopLevel = commentsManifest.unique_top_level_comments;
        expected.uniqueReplies = commentsManifest.unique_replies;
      }
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "comments", "comments_manifest.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    try {
      const threads = JSON.parse(
        await readFile(join(dir, "comments", "threads_nested.json"), "utf8"),
      );
      threads.forEach((thread: unknown) => CommentThreadSchema.parse(thread));
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "comments", "threads_nested.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
    try {
      const errors = JSON.parse(
        await readFile(join(dir, "errors.json"), "utf8"),
      );
      errors.forEach((entry: unknown) => ExtractionErrorSchema.parse(entry));
      filesChecked++;
    } catch (error) {
      issue(
        "error",
        join(dir, "errors.json"),
        `Schema validation failed: ${String(error)}`,
      );
    }
  }
  try {
    const combined = await readJsonl(
      join(root, "combined", "transcripts.jsonl"),
    );
    if (
      JSON.stringify(combined) !== JSON.stringify(expectedCombinedTranscripts)
    )
      issue(
        "error",
        join(root, "combined", "transcripts.jsonl"),
        "Combined transcripts do not match per-video transcript artifacts",
      );
    filesChecked++;
  } catch (error) {
    issue(
      "error",
      join(root, "combined", "transcripts.jsonl"),
      `Combined transcript validation failed: ${String(error)}`,
    );
  }
  try {
    const rows = parseCsv(
      await readFile(
        join(root, "combined", "collection_completeness.csv"),
        "utf8",
      ),
    );
    for (const videoId of manifest.input_video_ids) {
      // csvEscape protects leading '-' cells with an apostrophe. Match only
      // the exact expected, schema-valid ID (never strip arbitrary cell text).
      const row = rows.find(
        (candidate) =>
          candidate.video_id === videoId ||
          (videoId.startsWith("-") && candidate.video_id === `'${videoId}`),
      );
      const expected = expectedCompleteness.get(videoId);
      if (!row || !expected) {
        issue(
          "error",
          join(root, "combined", "collection_completeness.csv"),
          `Missing completeness row for ${videoId}`,
        );
        continue;
      }
      if (
        !(
          row.transcript_status === expected.transcriptStatus ||
          (expected.importedLocally && row.transcript_status === "imported")
        ) ||
        Number(row.transcript_segment_count) !== expected.segmentCount ||
        (row.transcript_language || null) !== expected.transcriptLanguage ||
        (row.transcript_source_method || null) !== expected.sourceMethod ||
        Number(row.comments_top_pages) !== expected.commentsTopPages ||
        Number(row.comments_newest_pages) !== expected.commentsNewestPages ||
        Number(row.unique_top_level_comments) !== expected.uniqueTopLevel ||
        Number(row.unique_replies) !== expected.uniqueReplies
      )
        issue(
          "error",
          join(root, "combined", "collection_completeness.csv"),
          `Transcript completeness fields do not match ${videoId}`,
        );
    }
    filesChecked++;
  } catch (error) {
    issue(
      "error",
      join(root, "combined", "collection_completeness.csv"),
      `Completeness CSV validation failed: ${String(error)}`,
    );
  }
  async function scan(path: string): Promise<void> {
    for (const entry of await readdir(path, { withFileTypes: true })) {
      if (
        entry.name === ".yt-audit-cache" ||
        /^thumbnail\.(?:jpe?g|png|webp|gif)$/i.test(entry.name)
      )
        continue;
      const child = join(path, entry.name);
      if (entry.isDirectory()) await scan(child);
      else if (/\.(?:json|jsonl|txt|md|csv|log)$/i.test(entry.name)) {
        const content = await readFile(child, "utf8");
        try {
          if (entry.name.endsWith(".json")) JSON.parse(content);
          if (entry.name.endsWith(".jsonl") && content.trim())
            content
              .split(/\r?\n/)
              .filter(Boolean)
              .forEach((line) => JSON.parse(line));
        } catch (error) {
          issue(
            "error",
            child,
            `File does not parse: ${error instanceof Error ? error.message : String(error)}`,
          );
        }
        const pattern = SECRET_PATTERNS.find((candidate) =>
          candidate.test(content),
        );
        // Third-party text (transcripts, comments, descriptions) can legitimately
        // contain words like "Bearer" or "?sid=1": only warn there. Files the tool
        // writes itself must be clean, so a hit is an integrity error.
        if (pattern)
          issue(
            isThirdPartyContent(root, child) ? "warning" : "error",
            child,
            isThirdPartyContent(root, child)
              ? "Pattern resembling a secret found in third-party content (review manually)"
              : "Possible secret pattern found",
          );
        filesChecked++;
      }
    }
  }
  await scan(root);
  const integrityValid = !issues.some((item) => item.severity === "error");
  const report: ValidationReport = {
    valid: integrityValid,
    integrity_valid: integrityValid,
    collection_status: manifest.status,
    validated_at: nowIso(),
    path: root,
    files_checked: filesChecked,
    issues,
  };
  if (writeReport)
    await atomicJson(join(root, "validation_report.json"), report);
  return report;
}
