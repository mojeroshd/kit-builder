import { access } from "node:fs/promises";
import { join } from "node:path";
import { APP_VERSION, SCHEMA_VERSION, YOUTUBEI_VERSION } from "./constants.js";
import { combine } from "./collector.js";
import { CollectionCompletenessSchema, RunManifestSchema, VideoMetadataSchema, } from "./schemas.js";
import { extractCaptionTracks, findLocalTranscript, parseLocalTranscript, selectCaptionTrack, } from "./transcript-sources.js";
import { buildTranscriptManifest, transcriptText } from "./transcript.js";
import { atomicJson, atomicWrite, errorMessage, readJson, sanitize, } from "./util.js";
import { buildTranscriptGate, languageTagFromImportFile, listImportFilesForVideo, writeTranscriptGate, } from "./transcript-gate.js";
async function loadCompleteness(root, runId, videoId) {
    try {
        const checkpoint = await readJson(join(root, "checkpoints", runId, videoId, "video-complete.json"));
        return CollectionCompletenessSchema.parse(checkpoint.completeness);
    }
    catch {
        const comments = await readJson(join(root, "videos", videoId, "comments", "comments_manifest.json")).catch(() => null);
        const metadata = VideoMetadataSchema.parse(await readJson(join(root, "videos", videoId, "metadata.json")));
        return CollectionCompletenessSchema.parse({
            schema_version: SCHEMA_VERSION,
            video_id: videoId,
            metadata_status: "complete",
            transcript_status: "unavailable",
            transcript_language: null,
            transcript_segment_count: 0,
            transcript_source_method: null,
            comments_top_pages: comments?.sorts?.TOP_COMMENTS?.pages_fetched ?? 0,
            comments_newest_pages: comments?.sorts?.NEWEST_FIRST?.pages_fetched ?? 0,
            unique_top_level_comments: comments?.unique_top_level_comments ?? 0,
            unique_replies: comments?.unique_replies ?? 0,
            displayed_comment_count: metadata.comment_count_numeric,
            comments_complete: comments?.sorts?.TOP_COMMENTS?.continuation_exhausted === true &&
                comments?.sorts?.NEWEST_FIRST?.continuation_exhausted === true,
            comments_stop_reason: comments
                ? `${comments.sorts?.TOP_COMMENTS?.stop_reason ?? "unknown"};${comments.sorts?.NEWEST_FIRST?.stop_reason ?? "unknown"}`
                : "unknown;unknown",
            chapters_status: "unknown",
            heatmap_status: "unknown",
            thumbnail_status: "unknown",
            related_status: "unknown",
            warning_count: 0,
            error_count: 0,
        });
    }
}
function languageLabel(tag) {
    if (!tag)
        return "Unknown";
    try {
        return new Intl.DisplayNames(["en"], { type: "language" }).of(tag) ?? tag;
    }
    catch {
        return tag;
    }
}
/**
 * Import operator-supplied transcripts into an existing pack.
 *
 * Two phases so a failure can never leave a half-imported pack:
 *   1. parse + validate every target file in memory (nothing is written);
 *   2. write artefacts, checkpoints, combined files, manifest and gate.
 *
 * Targets: every video whose transcript is missing in the gate (a file is
 * mandatory for those) plus any other video for which an explicitly named
 * `<video_id>[.<lang>].(srt|vtt|json3)` file is supplied (replaces it).
 * Language comes from the `<lang>` filename tag, otherwise `und` — it is never
 * assumed to be English.
 */
export async function importTranscripts(root, transcriptDir) {
    await access(transcriptDir);
    const manifestPath = join(root, "manifest.json");
    const manifest = RunManifestSchema.parse(await readJson(manifestPath));
    let gateMissing = new Set();
    try {
        // Recompute: a stale gate file must not decide what is "missing".
        const gate = await buildTranscriptGate(root);
        gateMissing = new Set(gate.missing.map((m) => m.video_id));
    }
    catch {
        // Pack without usable gate inputs: only explicitly named files are imported.
    }
    const prepared = [];
    for (const videoId of manifest.input_video_ids) {
        const videoDir = join(root, "videos", videoId);
        const required = gateMissing.has(videoId);
        const named = await listImportFilesForVideo(transcriptDir, videoId);
        if (named.length > 1)
            throw new Error(`Ambiguous transcript files for video ID ${videoId}`);
        if (!required && named.length === 0)
            continue;
        const metadata = VideoMetadataSchema.parse(await readJson(join(videoDir, "metadata.json")));
        const local = named[0] ??
            (required
                ? await findLocalTranscript(transcriptDir, videoId, metadata.title)
                : null);
        if (!local)
            throw new Error(`No unique SRT, VTT, or JSON3 transcript matched ${videoId} (expected ${videoId}.<lang>.vtt|srt, e.g. ${videoId}.fa.srt)`);
        const tag = languageTagFromImportFile(local, videoId);
        const captions = await readJson(join(videoDir, "captions.json")).catch(() => ({ tracks: [] }));
        const tracks = Array.isArray(captions?.tracks)
            ? captions.tracks
            : extractCaptionTracks(captions);
        // A matching YouTube track only supplies the ASR flag; it never decides the language.
        const sameLang = tag ? selectCaptionTrack(tracks, tag, "none").track : null;
        const languageName = languageLabel(tag);
        const languageCode = tag ?? "und";
        const extractionTimestamp = manifest.completed_at ?? manifest.started_at;
        const provenance = {
            schema_version: SCHEMA_VERSION,
            extractor_version: APP_VERSION,
            youtubei_version: YOUTUBEI_VERSION,
            node_version: process.version,
            run_id: manifest.run_id,
            extraction_timestamp: extractionTimestamp,
            video_id: videoId,
        };
        const parsed = await parseLocalTranscript(local, provenance, languageName, languageCode, sameLang?.is_auto_generated ?? null);
        const transcriptManifest = buildTranscriptManifest(provenance, {
            languages: tracks
                .map((track) => track.name ?? track.language_code ?? "")
                .filter(Boolean),
            selectedLanguage: languageName,
            languageCode,
            selectionReason: tag
                ? "deterministic_local_import:filename_language_tag"
                : "deterministic_local_import:language_undetermined",
            isAutoGenerated: sameLang?.is_auto_generated ?? null,
            segments: parsed.segments,
            durationSeconds: metadata.duration_seconds,
            sourceMethod: parsed.method,
            primaryMethodError: null,
            fallbackAttempts: [
                { method: parsed.method, status: "succeeded", reason: null },
            ],
            selectedTrackKind: sameLang?.kind ?? null,
            selectedTrackName: sameLang?.name ?? null,
            warnings: tag
                ? []
                : [
                    `Transcript language undetermined: name the file ${videoId}.<lang>.${local.split(".").pop()} to record it.`,
                ],
        });
        prepared.push({
            videoId,
            videoDir,
            segments: parsed.segments,
            method: parsed.method,
            transcriptManifest,
        });
    }
    if (!prepared.length)
        throw new Error(`No transcript files in ${transcriptDir} matched any video of this run.`);
    // ---- phase 2: commit ---------------------------------------------------
    const completenessImported = [];
    for (const item of prepared) {
        const { videoId, videoDir, segments, transcriptManifest } = item;
        const rawPath = join(videoDir, "metadata.raw.sanitized.json");
        try {
            const raw = await readJson(rawPath);
            await atomicJson(rawPath, sanitize(raw));
        }
        catch {
            // A missing raw debug artifact does not block deterministic import.
        }
        await Promise.all([
            atomicJson(join(videoDir, "transcript.json"), segments),
            atomicWrite(join(videoDir, "transcript.jsonl"), segments.map((segment) => JSON.stringify(segment)).join("\n") + "\n"),
            atomicWrite(join(videoDir, "transcript.txt"), transcriptText(segments)),
            atomicJson(join(videoDir, "transcript_manifest.json"), transcriptManifest),
        ]);
        const row = await loadCompleteness(root, manifest.run_id, videoId);
        row.transcript_status = "imported";
        row.transcript_language = transcriptManifest.selected_language;
        row.transcript_segment_count = segments.length;
        row.transcript_source_method = item.method;
        row.warning_count = Math.max(0, row.warning_count - 1);
        const parsedRow = CollectionCompletenessSchema.parse(row);
        completenessImported.push(parsedRow);
        const checkpointPath = join(root, "checkpoints", manifest.run_id, videoId, "video-complete.json");
        let checkpoint = {};
        try {
            checkpoint = await readJson(checkpointPath);
        }
        catch {
            // Older or copied packages may not include a checkpoint.
        }
        await atomicJson(checkpointPath, {
            ...checkpoint,
            completeness: parsedRow,
            transcript_imported: true,
            transcript_source_method: item.method,
        });
        const video = manifest.videos.find((entry) => entry.video_id === videoId);
        if (video)
            video.status =
                parsedRow.metadata_status === "complete" &&
                    parsedRow.comments_complete &&
                    parsedRow.error_count === 0
                    ? "complete"
                    : "partial";
    }
    const importedIds = prepared.map((item) => item.videoId);
    // Rebuild full completeness for combine
    const full = [];
    for (const videoId of manifest.input_video_ids) {
        const hit = completenessImported.find((row) => row.video_id === videoId);
        if (hit)
            full.push(hit);
        else
            full.push(await loadCompleteness(root, manifest.run_id, videoId));
    }
    manifest.extractor.version = APP_VERSION;
    manifest.node_version = process.version;
    manifest.status = manifest.videos.every((video) => video.status === "complete")
        ? "completed"
        : manifest.videos.every((video) => video.status === "failed")
            ? "failed"
            : "partial";
    await combine(root, manifest.input_video_ids, full);
    await atomicJson(manifestPath, manifest);
    await writeTranscriptGate(root);
    return { imported: importedIds.length, video_ids: importedIds };
}
export function conciseImportError(error) {
    return new Error(`Transcript import failed: ${errorMessage(error)}`, {
        cause: error,
    });
}
//# sourceMappingURL=importer.js.map