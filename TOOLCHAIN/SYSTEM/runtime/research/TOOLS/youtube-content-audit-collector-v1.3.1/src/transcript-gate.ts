import { access, readdir, readFile } from "node:fs/promises";
import { basename, extname, join } from "node:path";
import { createHash, randomBytes } from "node:crypto";
import { APP_VERSION, SCHEMA_VERSION } from "./constants.js";
import type { CollectionCompleteness, RunManifest } from "./schemas.js";
import { atomicJson, nowIso, readJson } from "./util.js";

/** Exit code for mandatory transcript gate block (distinct from integrity=2). */
export const EXIT_TRANSCRIPT_GATE_BLOCKED = 3;

/**
 * Exit-code precedence (documented in README): 2 integrity failure
 * outranks 3 transcript gate BLOCKED, which outranks 0.
 */
export function exitCodeFor(integrityValid: boolean, gate: string): number {
  if (!integrityValid) return 2;
  return gate === "BLOCKED" ? EXIT_TRANSCRIPT_GATE_BLOCKED : 0;
}

export const COVERED_TRANSCRIPT_STATUSES = new Set([
  "available",
  "imported",
  "needs_review",
  "complete", // legacy collector completeness_status maps to available/imported
]);

export type GateTranscriptStatus =
  | "available"
  | "imported"
  /** Transcript exists but coverage looks off (outro, music intro, live VOD, unknown duration). Covered, flagged for human review. */
  | "needs_review"
  | "bot_wall"
  | "no_captions"
  | "captions_disabled"
  | "private_or_removed"
  | "rate_limited"
  | "error";

export type TranscriptGateState = "BLOCKED" | "COMPLETE" | "WAIVED";

export interface TranscriptGateMissing {
  video_id: string;
  title: string | null;
  url: string;
  status: GateTranscriptStatus;
  error: string | null;
  priority: number;
}

export interface TranscriptWaiver {
  waiver_id: string;
  operator: string;
  timestamp: string;
  reason: string;
  videos: string[];
  run_id: string;
}

export interface TranscriptGateDocument {
  schema_version: string;
  extractor_version: string;
  run_id: string;
  created_at: string;
  updated_at: string;
  total_videos: number;
  covered: number;
  /** Video IDs whose transcript exists but should be eyeballed (coverage outside 95-105 % or unknown duration). */
  needs_review: string[];
  missing: TranscriptGateMissing[];
  gate: TranscriptGateState;
  waiver: TranscriptWaiver | null;
  per_video: Array<{
    video_id: string;
    title: string | null;
    url: string;
    transcript_status: GateTranscriptStatus;
    error: string | null;
    covered: boolean;
  }>;
}

export function youtubeWatchUrl(videoId: string): string {
  return "https://www.youtube.com/watch?v=" + videoId;
}

export function classifyTranscriptFailure(
  raw: string | null | undefined,
): GateTranscriptStatus {
  const msg = (raw ?? "").toLowerCase();
  if (!msg.trim()) return "error";
  if (
    /bot|sign in to confirm|confirm you.?re not a bot|captcha|consent|login required|cookies?/.test(
      msg,
    )
  )
    return "bot_wall";
  if (/rate.?limit|too many requests|\b429\b|slow down|quota/.test(msg))
    return "rate_limited";
  if (
    /private|removed|deleted|not available|video is not available|\b410\b|\b404\b/.test(
      msg,
    )
  )
    return "private_or_removed";
  if (/disabled|owner has disabled|subtitles? are disabled/.test(msg))
    return "captions_disabled";
  if (
    /no caption|no subtitle|no transcript|captions? unavailable|subtitles? unavailable|could not find|unavailable/.test(
      msg,
    )
  )
    return "no_captions";
  return "error";
}

export function mapCompletenessToGateStatus(
  completenessStatus: string | null | undefined,
  sourceMethod: string | null | undefined,
  errorText: string | null | undefined,
  importedFlag?: boolean,
  segmentCount?: number | null,
): GateTranscriptStatus {
  const status = (completenessStatus ?? "").toLowerCase();
  const method = (sourceMethod ?? "").toLowerCase();
  const hasSegments = segmentCount == null || segmentCount > 0;
  // An operator-supplied file only counts when it actually produced cues.
  if (
    (importedFlag || method.startsWith("local_") || status === "imported") &&
    hasSegments
  )
    return status === "apparently_partial" || status === "unknown"
      ? "needs_review"
      : "imported";
  // A transcript with cues but odd coverage is evidence, not a missing file.
  if (
    (status === "apparently_partial" || status === "unknown") &&
    segmentCount &&
    segmentCount > 0
  )
    return "needs_review";
  if (status === "complete" || status === "available") return "available";
  if (
    status === "bot_wall" ||
    status === "no_captions" ||
    status === "captions_disabled" ||
    status === "private_or_removed" ||
    status === "rate_limited" ||
    status === "error"
  )
    return status as GateTranscriptStatus;
  return classifyTranscriptFailure(
    errorText || completenessStatus || "transcript unavailable",
  );
}

export function isCoveredStatus(status: string): boolean {
  return (
    status === "available" ||
    status === "imported" ||
    status === "needs_review" ||
    status === "complete"
  );
}

export function gatePath(root: string): string {
  return join(root, "transcript_gate.json");
}

export function waiverDir(root: string): string {
  return join(root, "waivers");
}

export function formatGateSummary(doc: TranscriptGateDocument): string {
  const lines = [
    "========================================",
    `TRANSCRIPT GATE: ${doc.gate}`,
    `run_id: ${doc.run_id}`,
    `coverage: ${doc.covered}/${doc.total_videos}`,
  ];
  if (doc.gate === "BLOCKED") {
    lines.push("STATUS: BLOCKED — operator decision required before research.");
    lines.push("Missing transcripts (priority order):");
    for (const m of doc.missing) {
      lines.push(
        `  ${m.priority}. ${m.video_id}  status=${m.status}  ${m.title ?? ""}`,
      );
      if (m.error) lines.push(`     error: ${m.error}`);
      lines.push(`     url: ${m.url}`);
    }
    lines.push(
      "Resolve with: yt-audit import-transcripts <pack> --transcript-dir <dir>",
    );
    lines.push(
      'Or waive: yt-audit waive-transcripts --run <id> -o <pack> --videos <ids|all-missing> --operator "name" --reason "text"',
    );
    lines.push(`exit_code: ${EXIT_TRANSCRIPT_GATE_BLOCKED}`);
  } else if (doc.gate === "WAIVED" && doc.waiver) {
    lines.push(
      `waiver_id: ${doc.waiver.waiver_id} operator=${doc.waiver.operator} at=${doc.waiver.timestamp}`,
    );
    lines.push(`waived videos: ${doc.waiver.videos.join(", ")}`);
  } else {
    lines.push("All audited videos have available or imported transcripts.");
  }
  if (doc.needs_review?.length)
    lines.push(
      `REVIEW: transcript coverage looks unusual for: ${doc.needs_review.join(", ")} (kept as evidence; verify before making omission claims)`,
    );
  lines.push("========================================");
  return lines.join("\n");
}

export function reportHeaderLines(doc: TranscriptGateDocument): string[] {
  const coverage = `Transcript coverage: ${doc.covered}/${doc.total_videos}`;
  const review = doc.needs_review?.length
    ? [
        `Transcript review: ${doc.needs_review.length} need review (${doc.needs_review.join(",")})`,
      ]
    : [];
  if (doc.gate === "COMPLETE") {
    return [coverage, "Transcript gate: COMPLETE", ...review];
  }
  if (doc.gate === "WAIVED" && doc.waiver) {
    return [
      coverage,
      `Transcript gate: WAIVED (${doc.waiver.waiver_id}, ${doc.waiver.timestamp.slice(0, 10)}, ${doc.waiver.videos.join(",")})`,
      ...review,
    ];
  }
  return [coverage, "Transcript gate: BLOCKED", ...review];
}

async function loadTitle(
  root: string,
  videoId: string,
): Promise<string | null> {
  try {
    const meta = await readJson<{ title?: string | null }>(
      join(root, "videos", videoId, "metadata.json"),
    );
    return meta.title ?? null;
  } catch {
    return null;
  }
}

async function loadTranscriptError(
  root: string,
  videoId: string,
): Promise<string | null> {
  try {
    const man = await readJson<{
      primary_method_error?: string | null;
      extraction_errors?: string[];
    }>(join(root, "videos", videoId, "transcript_manifest.json"));
    if (man.primary_method_error) return man.primary_method_error;
    if (man.extraction_errors?.length) return man.extraction_errors.join("; ");
  } catch {
    // fall through
  }
  try {
    const errors = await readJson<Array<{ message?: string; stage?: string }>>(
      join(root, "videos", videoId, "errors.json"),
    );
    const t = errors.find((e) =>
      /transcript|caption|subtitle/i.test(
        `${e.stage ?? ""} ${e.message ?? ""}`,
      ),
    );
    if (t?.message) return t.message;
    if (errors[0]?.message) return errors[0].message;
  } catch {
    // none
  }
  return null;
}

export async function buildTranscriptGate(
  root: string,
  opts?: { preserveWaiver?: boolean },
): Promise<TranscriptGateDocument> {
  const manifest = await readJson<RunManifest>(join(root, "manifest.json"));
  const previous = await loadTranscriptGate(root).catch(() => null);
  const per_video: TranscriptGateDocument["per_video"] = [];

  for (const videoId of manifest.input_video_ids) {
    let completenessStatus: string | null;
    let sourceMethod: string | null = null;
    let importedFlag = false;
    let segmentCount: number | null = null;
    try {
      const tm = await readJson<{
        completeness_status?: string;
        source_method?: string;
        segment_count?: number;
      }>(join(root, "videos", videoId, "transcript_manifest.json"));
      completenessStatus = tm.completeness_status ?? null;
      sourceMethod = tm.source_method ?? null;
      segmentCount =
        typeof tm.segment_count === "number" ? tm.segment_count : null;
    } catch {
      try {
        const cp = await readJson<{ completeness?: CollectionCompleteness }>(
          join(
            root,
            "checkpoints",
            manifest.run_id,
            videoId,
            "video-complete.json",
          ),
        );
        completenessStatus = cp.completeness?.transcript_status ?? null;
        sourceMethod = cp.completeness?.transcript_source_method ?? null;
        segmentCount = cp.completeness?.transcript_segment_count ?? null;
      } catch {
        completenessStatus = null;
      }
    }
    try {
      const cp = await readJson<{ transcript_imported?: boolean }>(
        join(
          root,
          "checkpoints",
          manifest.run_id,
          videoId,
          "video-complete.json",
        ),
      );
      if (cp.transcript_imported) importedFlag = true;
    } catch {
      // ignore
    }
    const error = await loadTranscriptError(root, videoId);
    const title = await loadTitle(root, videoId);
    const status = mapCompletenessToGateStatus(
      completenessStatus,
      sourceMethod,
      error,
      importedFlag,
      segmentCount,
    );
    const covered = isCoveredStatus(status);
    per_video.push({
      video_id: videoId,
      title,
      url: youtubeWatchUrl(videoId),
      transcript_status: status,
      error: covered
        ? null
        : (error ?? completenessStatus ?? "transcript missing"),
      covered,
    });
  }

  const missingBase = per_video
    .filter((v) => !v.covered)
    .map((v, index) => ({
      video_id: v.video_id,
      title: v.title,
      url: v.url,
      status: v.transcript_status,
      error: v.error,
      priority: index + 1,
    }));

  let waiver: TranscriptWaiver | null = null;
  if (opts?.preserveWaiver !== false && previous?.waiver) {
    // A waiver is only honoured when it belongs to this run AND its signed-off
    // record still exists in waivers/ unchanged (a hand-edited gate file alone
    // is never enough).
    if (
      previous.waiver.run_id === manifest.run_id &&
      (await waiverRecordMatches(root, previous.waiver))
    ) {
      waiver = previous.waiver;
    }
  }

  let missing = missingBase;
  let gate: TranscriptGateState;
  if (missingBase.length === 0) {
    gate = "COMPLETE";
    waiver = null;
  } else if (waiver) {
    const waived = new Set(waiver.videos);
    const stillMissing = missingBase.filter((m) => !waived.has(m.video_id));
    if (stillMissing.length === 0) {
      gate = "WAIVED";
      missing = missingBase;
    } else {
      // Partial coverage after a prior waiver attempt — stay blocked until
      // every missing ID is imported or explicitly waived in one waiver.
      gate = "BLOCKED";
      missing = stillMissing.map((m, i) => ({ ...m, priority: i + 1 }));
      waiver = null;
    }
  } else {
    gate = "BLOCKED";
  }

  const covered = per_video.filter((v) => v.covered).length;
  const doc: TranscriptGateDocument = {
    schema_version: SCHEMA_VERSION,
    extractor_version: APP_VERSION,
    run_id: manifest.run_id,
    created_at: previous?.created_at ?? nowIso(),
    updated_at: nowIso(),
    total_videos: manifest.input_video_ids.length,
    covered,
    needs_review: per_video
      .filter((v) => v.transcript_status === "needs_review")
      .map((v) => v.video_id),
    missing,
    gate,
    waiver: gate === "WAIVED" ? waiver : null,
    per_video,
  };
  return doc;
}

async function waiverRecordMatches(
  root: string,
  waiver: TranscriptWaiver,
): Promise<boolean> {
  if (!/^WVR-[0-9]{14}-[0-9a-f]{6}$/.test(waiver.waiver_id)) return false;
  try {
    const record = await readJson<TranscriptWaiver>(
      join(waiverDir(root), `${waiver.waiver_id}.json`),
    );
    return (
      record.run_id === waiver.run_id &&
      record.operator === waiver.operator &&
      record.reason === waiver.reason &&
      JSON.stringify([...record.videos].sort()) ===
        JSON.stringify([...waiver.videos].sort())
    );
  } catch {
    return false;
  }
}

export async function writeTranscriptGate(
  root: string,
  doc?: TranscriptGateDocument,
): Promise<TranscriptGateDocument> {
  const value = doc ?? (await buildTranscriptGate(root));
  await atomicJson(gatePath(root), value);
  return value;
}

export async function loadTranscriptGate(
  root: string,
): Promise<TranscriptGateDocument> {
  return readJson<TranscriptGateDocument>(gatePath(root));
}

export async function assertGateAllowsDownstream(
  root: string,
): Promise<TranscriptGateDocument> {
  // Never trust the stored file: recompute from the pack on every downstream
  // call and persist only if something changed.
  const fresh = await buildTranscriptGate(root);
  const stored = await loadTranscriptGate(root).catch(() => null);
  if (
    !stored ||
    stored.run_id !== fresh.run_id ||
    stored.gate !== fresh.gate ||
    stored.covered !== fresh.covered ||
    stored.total_videos !== fresh.total_videos
  )
    await atomicJson(gatePath(root), fresh);
  const doc = fresh;
  if (doc.gate === "BLOCKED") {
    const summary = formatGateSummary(doc);
    const err = new Error(summary) as Error & {
      exitCode?: number;
      gate?: TranscriptGateDocument;
    };
    err.exitCode = EXIT_TRANSCRIPT_GATE_BLOCKED;
    err.gate = doc;
    throw err;
  }
  return doc;
}

export function createWaiverId(): string {
  return `WVR-${nowIso()
    .replace(/[-:.TZ]/g, "")
    .slice(0, 14)}-${randomBytes(3).toString("hex")}`;
}

export async function waiveTranscripts(options: {
  root: string;
  runId: string;
  videos: string;
  operator: string;
  reason: string;
}): Promise<TranscriptGateDocument> {
  const { root, runId, operator, reason } = options;
  if (operator.trim().length < 2) throw new Error("--operator is required");
  if (reason.trim().length < 10)
    throw new Error(
      "--reason must explain the decision (at least 10 characters).",
    );
  if (!options.videos.trim())
    throw new Error(
      "--videos is required (comma-separated IDs or all-missing). Never defaults.",
    );

  const manifest = await readJson<RunManifest>(join(root, "manifest.json"));
  if (manifest.run_id !== runId) {
    throw new Error(
      `Run ID mismatch: flag --run ${runId} != manifest ${manifest.run_id}. Waivers never carry across runs.`,
    );
  }

  const base = await buildTranscriptGate(root, { preserveWaiver: false });
  if (base.gate === "COMPLETE") {
    throw new Error("All transcripts already covered; nothing to waive.");
  }

  const missingIds = base.missing.map((m) => m.video_id);
  let target: string[];
  if (options.videos.trim() === "all-missing") {
    target = [...missingIds];
  } else {
    target = options.videos
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
    if (!target.length)
      throw new Error("--videos must list IDs or all-missing");
  }

  const unknown = target.filter((id) => !manifest.input_video_ids.includes(id));
  if (unknown.length)
    throw new Error(`Videos not in this run: ${unknown.join(", ")}`);

  const notMissing = target.filter((id) => !missingIds.includes(id));
  if (notMissing.length)
    throw new Error(
      `Cannot waive videos that already have transcripts: ${notMissing.join(", ")}`,
    );

  const stillMissing = missingIds.filter((id) => !target.includes(id));
  if (stillMissing.length) {
    throw new Error(
      `Waiver must cover every missing video or leave gate BLOCKED. Still missing: ${stillMissing.join(", ")}. Pass those IDs or all-missing.`,
    );
  }

  const waiver: TranscriptWaiver = {
    waiver_id: createWaiverId(),
    operator: operator.trim(),
    timestamp: nowIso(),
    reason: reason.trim(),
    videos: target,
    run_id: runId,
  };

  await atomicJson(join(waiverDir(root), `${waiver.waiver_id}.json`), waiver);

  const doc: TranscriptGateDocument = {
    ...base,
    updated_at: nowIso(),
    gate: "WAIVED",
    waiver,
    missing: base.missing,
  };
  await atomicJson(gatePath(root), doc);
  return doc;
}

/**
 * `<video_id>` or `<video_id>.<lang>` where <lang> is a BCP-47-like tag
 * (en, pt-BR, zh-Hans, es-419). Video IDs are case-sensitive.
 */
export function matchImportStem(stem: string, videoId: string): boolean {
  return parseImportStem(stem, videoId).matched;
}

const LANG_TAG = /^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$/;

export function parseImportStem(
  stem: string,
  videoId: string,
): { matched: boolean; languageTag: string | null } {
  if (stem === videoId) return { matched: true, languageTag: null };
  if (!stem.startsWith(`${videoId}.`))
    return { matched: false, languageTag: null };
  const tag = stem.slice(videoId.length + 1);
  return LANG_TAG.test(tag)
    ? { matched: true, languageTag: tag }
    : { matched: false, languageTag: null };
}

/** Match import files: <video_id>.vtt|srt|json3 or <video_id>.<lang>.vtt|srt|json3 */
export function matchImportFilename(name: string, videoId: string): boolean {
  const base = basename(name);
  const ext = extname(base).toLowerCase();
  if (!/^\.(vtt|srt|json3)$/i.test(ext)) return false;
  return matchImportStem(base.slice(0, -ext.length), videoId);
}

/** Language tag from `<video_id>.<lang>.<ext>`, or null when not present. */
export function languageTagFromImportFile(
  path: string,
  videoId: string,
): string | null {
  const base = basename(path);
  const ext = extname(base);
  return parseImportStem(base.slice(0, base.length - ext.length), videoId)
    .languageTag;
}

export async function listImportFilesForVideo(
  transcriptDir: string,
  videoId: string,
): Promise<string[]> {
  const files = await readdir(transcriptDir);
  return files
    .filter((name) => matchImportFilename(name, videoId))
    .map((name) => join(transcriptDir, name))
    .sort();
}

export async function shaFile(path: string): Promise<string> {
  const body = await readFile(path);
  return createHash("sha256").update(body).digest("hex");
}

export async function pathExists(path: string): Promise<boolean> {
  try {
    await access(path);
    return true;
  } catch {
    return false;
  }
}
