import { readdir, readFile, rename, rm, stat } from "node:fs/promises";
import { basename, join } from "node:path";
import { APP_NAME, APP_VERSION, HEATMAP_NOTICE, SCHEMA_VERSION, YOUTUBEI_GIT_COMMIT, YOUTUBEI_VERSION, } from "./constants.js";
import { buildCommentsManifest, buildThread, deduplicateComments, normalizeComment, paginate, } from "./comments.js";
import { ChapterSchema, CollectionCompletenessSchema, HeatmapMarkerSchema, RunManifestSchema, VideoMetadataSchema, } from "./schemas.js";
import { buildTranscriptManifest, transcriptText, } from "./transcript.js";
import { acquireTranscript } from "./transcript-sources.js";
import { atomicJson, atomicWrite, backoffDelayMs, ensureDir, errorMessage, isRetryable, nowIso, numOrNull, parsePublicCount, parseRetryAfter, retry, sanitize, sleep, text, toCsv, } from "./util.js";
import { writeTranscriptGate } from "./transcript-gate.js";
import { createYouTube } from "./youtube.js";
function provenance(runId, videoId) {
    return {
        schema_version: SCHEMA_VERSION,
        extractor_version: APP_VERSION,
        youtubei_version: YOUTUBEI_VERSION,
        node_version: process.version,
        run_id: runId,
        extraction_timestamp: nowIso(),
        video_id: videoId,
    };
}
function array(value) {
    return Array.isArray(value) ? value : value ? [...value] : [];
}
function thumbs(value) {
    return array(value)
        .map((item) => ({
        url: String(item?.url ?? ""),
        width: numOrNull(item?.width),
        height: numOrNull(item?.height),
    }))
        .filter((item) => item.url);
}
function captionTracks(info) {
    return array(info?.captions?.caption_tracks ?? info?.captions?.captionTracks);
}
function extractLinks(descriptionObject, description) {
    const runs = array(descriptionObject?.runs);
    const links = runs
        .map((run) => ({
        label: text(run?.text) ?? "",
        url: text(run?.endpoint?.metadata?.url ??
            run?.navigationEndpoint?.urlEndpoint?.url) ?? "",
    }))
        .filter((link) => link.url);
    if (links.length)
        return links;
    return [...description.matchAll(/https?:\/\/[^\s)>\]]+/g)].map((match) => ({
        label: match[0],
        url: match[0],
    }));
}
const CHAPTER_LINE = /^\s*(?:[-•*▶►]\s*)?[[(]?((?:\d{1,2}:)?\d{1,2}:\d{2})[\])]?\s*(?:[-–—:|.]\s*)?(.+?)\s*$/;
/**
 * YouTube only treats description timestamps as chapters when the first one is
 * 0:00, there are at least three, they ascend, and each lasts >= 10 s.
 */
export function validChapterList(chapters) {
    if (chapters.length < 3 || chapters[0].start_seconds !== 0)
        return false;
    for (let i = 1; i < chapters.length; i++)
        if (chapters[i].start_seconds - chapters[i - 1].start_seconds < 10)
            return false;
    return true;
}
function parseDescriptionChapters(description, base) {
    const output = [];
    for (const line of description.split(/\r?\n/)) {
        const match = line.match(CHAPTER_LINE);
        if (!match)
            continue;
        const units = match[1].split(":").map(Number);
        const seconds = units.length === 3
            ? units[0] * 3600 + units[1] * 60 + units[2]
            : units[0] * 60 + units[1];
        output.push(ChapterSchema.parse({
            ...base,
            title: match[2],
            start_ms: seconds * 1000,
            start_seconds: seconds,
            thumbnail_urls: [],
            chapter_order: output.length,
            source: "description_timestamp",
        }));
    }
    return validChapterList(output) ? output : [];
}
function extractChapters(info, description, base) {
    const bar = info?.player_overlays?.decorated_player_bar?.player_bar;
    // Prefer the marker-map chapters; the flat `chapters` list is only a fallback
    // (concatenating both duplicated every chapter).
    const fromMaps = array(bar?.markers_map).flatMap((map) => array(map?.value?.chapters));
    const typed = fromMaps.length ? fromMaps : array(bar?.chapters);
    if (!typed.length)
        return parseDescriptionChapters(description, base);
    const seen = new Set();
    const unique = typed.filter((chapter) => {
        const key = `${chapter?.time_range_start_millis}|${text(chapter?.title)}`;
        if (seen.has(key))
            return false;
        seen.add(key);
        return true;
    });
    return unique.map((chapter, index) => {
        const startMs = numOrNull(chapter?.time_range_start_millis) ?? 0;
        return ChapterSchema.parse({
            ...base,
            title: text(chapter?.title) ?? "",
            start_ms: startMs,
            start_seconds: startMs / 1000,
            thumbnail_urls: thumbs(chapter?.thumbnail).map((thumbnail) => thumbnail.url),
            chapter_order: index,
            source: "youtube_chapter_node",
        });
    });
}
function extractHeatmap(info, base) {
    // A marker with a non-numeric field is skipped instead of aborting the video.
    return array(info?.heat_map?.heat_markers).flatMap((marker) => {
        const start = numOrNull(marker?.time_range_start_millis);
        const duration = numOrNull(marker?.marker_duration_millis);
        const score = numOrNull(marker?.heat_marker_intensity_score_normalized);
        if (start == null || duration == null || score == null)
            return [];
        return [
            HeatmapMarkerSchema.parse({
                ...base,
                time_range_start_millis: start,
                marker_duration_millis: duration,
                heat_marker_intensity_score_normalized: score,
                notice: HEATMAP_NOTICE,
            }),
        ];
    });
}
function relatedVideos(info, limit) {
    return array(info?.watch_next_feed)
        .filter((item) => item?.video_id || item?.id)
        .slice(0, limit)
        .map((item, position) => ({
        video_id: text(item.video_id ?? item.id),
        title: text(item.title),
        channel: text(item.author?.name ?? item.author),
        duration: text(item.duration?.text ?? item.duration),
        displayed_views: text(item.view_count ?? item.short_view_count),
        publication_text: text(item.published),
        position,
        filter_context: null,
        caveat: "Related/watch-next results are environment- and session-dependent.",
    }));
}
/**
 * Age gate from the playability status, not from `is_family_safe` (which is a
 * different YouTube flag and says nothing about age restriction).
 */
function ageRestricted(info) {
    const status = String(info?.playability_status?.status ?? "").toUpperCase();
    const reason = String(info?.playability_status?.reason ?? "");
    if (status === "LOGIN_REQUIRED" && /\bage\b/i.test(reason))
        return true;
    if (status === "OK")
        return false;
    return null;
}
function normalizeMetadata(info, base) {
    const basic = info.basic_info ?? {};
    const primary = info.primary_info ?? {};
    const secondary = info.secondary_info ?? {};
    const allThumbnails = thumbs(basic.thumbnail);
    const selected = [...allThumbnails].sort((a, b) => (b.width ?? 0) * (b.height ?? 0) - (a.width ?? 0) * (a.height ?? 0))[0] ?? null;
    const commentCountRaw = text(info.comments_entry_point_header?.comment_count);
    return VideoMetadataSchema.parse({
        ...base,
        canonical_url: basic.url_canonical ?? `https://www.youtube.com/watch?v=${base.video_id}`,
        title: text(basic.title ?? primary.title),
        author: text(basic.author ?? basic.channel?.name ?? secondary.owner?.author?.name),
        channel_id: text(basic.channel_id ?? basic.channel?.id),
        channel_url: text(basic.channel?.url),
        subscriber_count_raw: text(secondary.owner?.subscriber_count),
        description: text(secondary.description ?? basic.short_description),
        publication_date_raw: text(primary.published),
        relative_publication_date: text(primary.relative_date),
        duration_seconds: numOrNull(basic.duration),
        view_count: numOrNull(basic.view_count),
        like_count: numOrNull(basic.like_count),
        comment_count_raw: commentCountRaw,
        comment_count_numeric: parsePublicCount(commentCountRaw),
        keywords: array(basic.keywords ?? basic.tags).map(String),
        category: text(basic.category),
        default_audio_language: text(info?.page?.[0]?.video_details?.default_audio_language),
        caption_languages: captionTracks(info)
            .map((track) => text(track?.name) ?? text(track?.language_code) ?? "")
            .filter(Boolean),
        thumbnails: allThumbnails,
        selected_thumbnail: selected,
        flags: {
            is_live: typeof basic.is_live === "boolean" ? basic.is_live : null,
            is_upcoming: typeof basic.is_upcoming === "boolean" ? basic.is_upcoming : null,
            is_private: typeof basic.is_private === "boolean" ? basic.is_private : null,
            is_unlisted: typeof basic.is_unlisted === "boolean" ? basic.is_unlisted : null,
        },
        playability_status: sanitize(info.playability_status) ?? null,
        age_restricted: ageRestricted(info),
        badges: array(primary.badges)
            .map((badge) => text(badge?.label ?? badge))
            .filter(Boolean),
        merchandise_present: Boolean(info.merchandise),
        playlist_context: sanitize(info.playlist) ?? null,
        source_method: "Innertube.getInfo",
        warnings: [],
        may_be_incomplete: false,
    });
}
class PermanentDownloadError extends Error {
}
async function readBounded(response, maxBytes) {
    // Enforce the size limit while streaming: never buffer an unbounded body.
    if (!response.body) {
        const bytes = new Uint8Array(await response.arrayBuffer());
        if (bytes.byteLength > maxBytes)
            throw new PermanentDownloadError("Media response exceeded the size limit");
        return bytes;
    }
    const reader = response.body.getReader();
    const chunks = [];
    let total = 0;
    while (true) {
        const { done, value } = await reader.read();
        if (done)
            break;
        total += value.byteLength;
        if (total > maxBytes) {
            await reader.cancel().catch(() => undefined);
            throw new PermanentDownloadError("Media response exceeded the size limit");
        }
        chunks.push(value);
    }
    const bytes = new Uint8Array(total);
    let offset = 0;
    for (const chunk of chunks) {
        bytes.set(chunk, offset);
        offset += chunk.byteLength;
    }
    return bytes;
}
export async function downloadAsset(url, path, options = {}) {
    const timeoutMs = options.timeoutMs ?? 15_000;
    const retries = options.retries ?? 0;
    const maxBytes = options.maxBytes ?? 20 * 1024 * 1024;
    let last;
    for (let attempt = 0; attempt <= retries; attempt++) {
        try {
            const response = await fetch(url, {
                signal: AbortSignal.timeout(timeoutMs),
            });
            if (!response.ok) {
                const retryable = response.status === 408 ||
                    response.status === 429 ||
                    (response.status >= 500 && response.status <= 599);
                const error = new Error(`HTTP ${response.status} downloading public image`);
                if (!retryable || attempt === retries)
                    throw new PermanentDownloadError(error.message);
                last = error;
                await sleep(backoffDelayMs(500, attempt, parseRetryAfter(response.headers.get("retry-after"))));
                continue;
            }
            const contentType = response.headers.get("content-type") ?? "";
            if (contentType && !contentType.toLowerCase().startsWith("image/"))
                throw new PermanentDownloadError(`Unexpected media content type: ${contentType}`);
            const declaredHeader = response.headers.get("content-length");
            const declared = declaredHeader == null ? NaN : Number(declaredHeader);
            if (Number.isFinite(declared) && declared > maxBytes)
                throw new PermanentDownloadError("Media response exceeded the size limit");
            const bytes = await readBounded(response, maxBytes);
            if (!bytes.byteLength)
                throw new PermanentDownloadError("Media response was empty");
            await atomicWrite(path, bytes);
            return { contentType };
        }
        catch (error) {
            last = error;
            // Deterministic failures (4xx, wrong type, oversize, empty) are never retried.
            if (error instanceof PermanentDownloadError || attempt === retries)
                throw error;
            await sleep(backoffDelayMs(500, attempt));
        }
    }
    throw last;
}
export async function downloadFirstAvailable(candidates, path) {
    const ordered = [...candidates].sort((a, b) => (b.width ?? 0) * (b.height ?? 0) - (a.width ?? 0) * (a.height ?? 0));
    const failures = [];
    for (const candidate of ordered) {
        try {
            const { contentType } = await downloadAsset(candidate.url, path);
            return { downloadedCandidate: candidate, failures, contentType };
        }
        catch (error) {
            failures.push(errorMessage(error));
        }
    }
    return { downloadedCandidate: null, failures, contentType: null };
}
function imageExtension(contentType) {
    const type = (contentType ?? "").toLowerCase();
    if (type.includes("png"))
        return "png";
    if (type.includes("webp"))
        return "webp";
    if (type.includes("gif"))
        return "gif";
    return "jpg";
}
function rawPageRecords(page) {
    return array(page?.contents);
}
async function collectReplies(sourceThread, top, options, base, sort, sourcePage, skipped) {
    if (!options.includeReplies || !sourceThread?.has_replies) {
        return {
            records: [],
            thread: buildThread(top, [], {
                replies_complete: options.includeReplies ? true : null,
                reply_stop_reason: options.includeReplies
                    ? "no_replies"
                    : "reply_collection_disabled",
            }),
        };
    }
    const records = [];
    const recordIds = new Set();
    const seen = new Set();
    let pageCount = 0;
    let stopReason;
    let container = sourceThread;
    const addReplyNode = (node, parentId, position) => {
        if (!node?.comment)
            return;
        let record;
        try {
            record = normalizeComment(node.comment, {
                provenance: base,
                sort,
                page: sourcePage,
                position,
                rootId: top.comment_id,
                parentId,
                threadId: top.comment_id,
                includeAuthorMetadata: options.includePublicAuthorMetadata,
                hasReplies: Boolean(node.has_replies),
                renderingPriority: text(node.rendering_priority),
            });
        }
        catch (error) {
            // One malformed reply must not discard the rest of the thread.
            skipped.push(`reply:${errorMessage(error)}`);
            return;
        }
        if (!recordIds.has(record.comment_id)) {
            recordIds.add(record.comment_id);
            records.push(record);
        }
        array(node.replies).forEach((child, childPosition) => addReplyNode(child, record.comment_id, childPosition));
    };
    try {
        if (!sourceThread.is_prepopulated) {
            await sleep(options.delayMs);
            container = (await retry(() => sourceThread.getReplies(), {
                delayMs: options.delayMs,
            })).value;
        }
        while (true) {
            pageCount++;
            const nodes = array(container?.replies);
            const ids = nodes
                .map((node) => text(node?.comment?.comment_id) ?? "")
                .filter(Boolean);
            const fingerprint = ids.join("|");
            if (ids.length && seen.has(fingerprint)) {
                stopReason = "repeated_reply_batch_detected";
                break;
            }
            seen.add(fingerprint);
            for (let position = 0; position < nodes.length; position++) {
                addReplyNode(nodes[position], top.comment_id, position);
            }
            if (!container?.has_continuation) {
                stopReason = "no_continuation_remained";
                break;
            }
            if (options.maxReplyPages && pageCount >= options.maxReplyPages) {
                stopReason = "configured_reply_page_limit_reached";
                break;
            }
            await sleep(options.delayMs);
            container = (await retry(() => container.getContinuation(), {
                delayMs: options.delayMs,
            })).value;
        }
    }
    catch (error) {
        stopReason = `reply_error:${errorMessage(error)}`;
    }
    const complete = stopReason === "no_continuation_remained";
    top.has_channel_owner_replied = records.some((reply) => reply.author_is_channel_owner === true);
    return {
        records,
        thread: buildThread(top, records, {
            replies_complete: complete,
            reply_stop_reason: stopReason,
            reply_pages_fetched: pageCount,
        }),
    };
}
async function collectCommentSort(youtube, videoId, sort, options, base, knownThreads) {
    const records = [];
    const threads = [];
    let retryCount = 0;
    const first = (await retry(() => youtube.getComments(videoId, sort), {
        delayMs: options.delayMs,
        onRetry: () => retryCount++,
    })).value;
    const pageLimit = sort === "TOP_COMMENTS"
        ? options.topCommentPages
        : options.newestCommentPages;
    let maxReached = false;
    let topLevelCount = 0;
    const skipped = [];
    const result = await paginate({
        first,
        ids: (page) => rawPageRecords(page)
            .map((thread) => text(thread?.comment?.comment_id) ?? "")
            .filter(Boolean),
        hasContinuation: (page) => !maxReached && Boolean(page?.has_continuation),
        continuation: async (page) => {
            const retried = await retry(() => page.getContinuation(), {
                delayMs: options.delayMs,
                onRetry: () => retryCount++,
            });
            return retried.value;
        },
        maxPages: pageLimit,
        delayMs: options.delayMs,
        onPage: async (page, pageNumber) => {
            const nodes = rawPageRecords(page);
            for (let position = 0; position < nodes.length; position++) {
                const sourceThread = nodes[position];
                if (!sourceThread?.comment)
                    continue;
                if (options.maxComments && topLevelCount >= options.maxComments) {
                    maxReached = true;
                    break;
                }
                let top;
                try {
                    top = normalizeComment(sourceThread.comment, {
                        provenance: base,
                        sort,
                        page: pageNumber,
                        position,
                        includeAuthorMetadata: options.includePublicAuthorMetadata,
                        hasReplies: Boolean(sourceThread.has_replies),
                        renderingPriority: text(sourceThread.rendering_priority),
                    });
                }
                catch (error) {
                    // An id-less/malformed comment is skipped and logged, never fatal.
                    skipped.push(`comment:${errorMessage(error)}`);
                    continue;
                }
                records.push(top);
                topLevelCount++;
                // A thread already collected under the other sort keeps its replies
                // and thread record; only this sort's observation of the top-level
                // comment is added (no duplicate thread, no second reply crawl).
                if (knownThreads.has(top.comment_id))
                    continue;
                knownThreads.add(top.comment_id);
                const replies = await collectReplies(sourceThread, top, options, base, sort, pageNumber, skipped);
                records.push(...replies.records);
                threads.push(replies.thread);
            }
            // Limit reached exactly at the end of this page: stop only if YouTube
            // still has more; otherwise the chain genuinely ended.
            if (options.maxComments &&
                topLevelCount >= options.maxComments &&
                page?.has_continuation)
                maxReached = true;
        },
    });
    return {
        records,
        threads,
        manifest: {
            pages_fetched: result.pagesFetched,
            top_level_observations: topLevelCount,
            continuation_exhausted: !maxReached && result.stopReason === "no_continuation_remained",
            stop_reason: maxReached
                ? "configured_comment_limit_reached"
                : result.stopReason,
            retry_count: retryCount,
            warnings: skipped.slice(0, 50),
        },
    };
}
async function writeCommentOutputs(videoDir, all, threads, manifest) {
    const commentsDir = join(videoDir, "comments");
    await ensureDir(commentsDir);
    const topRaw = all.filter((record) => record.source_sort === "TOP_COMMENTS");
    const newestRaw = all.filter((record) => record.source_sort === "NEWEST_FIRST");
    const deduped = deduplicateComments(all);
    await Promise.all([
        atomicWrite(join(commentsDir, "top_comments.raw.jsonl"), topRaw.map((record) => JSON.stringify(record)).join("\n") +
            (topRaw.length ? "\n" : "")),
        atomicWrite(join(commentsDir, "newest_first.raw.jsonl"), newestRaw.map((record) => JSON.stringify(record)).join("\n") +
            (newestRaw.length ? "\n" : "")),
        atomicWrite(join(commentsDir, "comments_deduplicated.jsonl"), deduped.map((record) => JSON.stringify(record)).join("\n") +
            (deduped.length ? "\n" : "")),
        atomicWrite(join(commentsDir, "comments_flat.csv"), toCsv(deduped)),
        atomicJson(join(commentsDir, "threads_nested.json"), threads),
        atomicJson(join(commentsDir, "comments_manifest.json"), manifest),
    ]);
}
async function collectVideo(youtube, videoId, inputIndex, options) {
    const videoDir = join(options.output, "videos", videoId);
    const checkpointDir = join(options.output, "checkpoints", options.runId, videoId);
    await Promise.all([ensureDir(videoDir), ensureDir(checkpointDir)]);
    const errors = [];
    const warnings = [];
    const base = provenance(options.runId, videoId);
    let metadata;
    let metadataFailed = false;
    let transcriptManifest;
    let commentsManifest;
    let chapters = [];
    let heatmap = [];
    let thumbnailStatus = "unavailable";
    let relatedStatus = options.related ? "unavailable" : "disabled";
    /** Record a failed stage without touching anything that was already written. */
    const stageFailed = (stage, error, retryCount = 0) => {
        const message = errorMessage(error);
        errors.push({
            schema_version: SCHEMA_VERSION,
            run_id: options.runId,
            video_id: videoId,
            stage,
            timestamp: nowIso(),
            name: error instanceof Error ? error.name : "Error",
            message,
            retryable: isRetryable(error),
            retry_count: retryCount,
        });
        warnings.push(`${stage}:${message}`);
    };
    // ---- Stage 1: metadata. Only a failure HERE means "video unavailable". ----
    let info;
    let infoRetries = 0;
    try {
        info = (await retry(() => youtube.getInfo(videoId), {
            delayMs: options.delayMs,
            onRetry: () => infoRetries++,
        })).value;
        metadata = normalizeMetadata(info, base);
    }
    catch (error) {
        metadataFailed = true;
        const message = errorMessage(error);
        stageFailed("video", error, infoRetries);
        metadata = VideoMetadataSchema.parse({
            ...base,
            canonical_url: `https://www.youtube.com/watch?v=${videoId}`,
            title: null,
            author: null,
            channel_id: null,
            channel_url: null,
            subscriber_count_raw: null,
            description: null,
            publication_date_raw: null,
            relative_publication_date: null,
            duration_seconds: null,
            view_count: null,
            like_count: null,
            comment_count_raw: null,
            comment_count_numeric: null,
            keywords: [],
            category: null,
            default_audio_language: null,
            caption_languages: [],
            thumbnails: [],
            selected_thumbnail: null,
            flags: {
                is_live: null,
                is_upcoming: null,
                is_private: null,
                is_unlisted: null,
            },
            playability_status: null,
            age_restricted: null,
            badges: [],
            merchandise_present: false,
            playlist_context: null,
            source_method: "Innertube.getInfo",
            warnings: [message],
            may_be_incomplete: true,
        });
        transcriptManifest = buildTranscriptManifest(base, {
            languages: [],
            selectedLanguage: null,
            selectionReason: null,
            segments: [],
            durationSeconds: null,
            errors: [message],
        });
        commentsManifest = buildCommentsManifest(base, {
            TOP_COMMENTS: unavailableSort(`video_unavailable:${message}`),
            NEWEST_FIRST: unavailableSort(`video_unavailable:${message}`),
        }, []);
        await writeUnavailableArtifacts(videoDir, base, message, metadata, transcriptManifest, commentsManifest);
    }
    if (!metadataFailed) {
        // ---- Stage 2: derived structures (never fatal, never overwrite) --------
        const description = metadata.description ?? "";
        let links = [];
        try {
            links = extractLinks(info.secondary_info?.description, description);
        }
        catch (error) {
            stageFailed("description_links", error);
        }
        try {
            chapters = extractChapters(info, description, base);
        }
        catch (error) {
            chapters = [];
            stageFailed("chapters", error);
        }
        try {
            heatmap = extractHeatmap(info, base);
        }
        catch (error) {
            heatmap = [];
            stageFailed("heatmap", error);
        }
        let captions = [];
        try {
            captions = captionTracks(info).map((track) => ({
                language_code: text(track.language_code),
                name: text(track.name),
                is_translatable: typeof track.is_translatable === "boolean"
                    ? track.is_translatable
                    : null,
                is_auto_generated: typeof track.is_auto_generated === "boolean"
                    ? track.is_auto_generated
                    : /\b(asr|auto-generated)\b/i.test(String(track.kind ?? track.name ?? ""))
                        ? true
                        : null,
            }));
        }
        catch (error) {
            stageFailed("captions_list", error);
        }
        let related = [];
        try {
            related = options.related
                ? relatedVideos(info, options.relatedLimit)
                : [];
        }
        catch (error) {
            stageFailed("related", error);
        }
        relatedStatus = options.related
            ? related.length
                ? "available"
                : "unavailable"
            : "disabled";
        // ---- Stage 3: metadata artefacts --------------------------------------
        try {
            await Promise.all([
                atomicJson(join(videoDir, "metadata.json"), metadata),
                atomicJson(join(videoDir, "metadata.raw.sanitized.json"), {
                    ...base,
                    source_method: "Innertube.getInfo",
                    sanitized: true,
                    response: sanitize(info.page),
                }),
                atomicWrite(join(videoDir, "description.txt"), `${description}${description ? "\n" : ""}`),
                atomicJson(join(videoDir, "description_links.json"), {
                    ...base,
                    links,
                }),
                atomicJson(join(videoDir, "thumbnails.json"), {
                    ...base,
                    thumbnails: metadata.thumbnails,
                    selected: metadata.selected_thumbnail,
                }),
                atomicJson(join(videoDir, "chapters.json"), chapters),
                atomicJson(join(videoDir, "captions.json"), {
                    ...base,
                    tracks: captions,
                }),
                atomicJson(join(videoDir, "public_replay_heatmap.json"), {
                    ...base,
                    notice: HEATMAP_NOTICE,
                    status: heatmap.length ? "available" : "unavailable",
                    markers: heatmap,
                }),
                atomicJson(join(videoDir, "cards.json"), {
                    ...base,
                    status: info.cards ? "available" : "unavailable",
                    data: sanitize(info.cards) ?? null,
                }),
                atomicJson(join(videoDir, "annotations.json"), {
                    ...base,
                    status: info.annotations ? "available" : "unavailable",
                    data: sanitize(info.annotations) ?? null,
                }),
                atomicJson(join(videoDir, "endscreen.json"), {
                    ...base,
                    status: info.endscreen ? "available" : "unavailable",
                    data: sanitize(info.endscreen) ?? null,
                }),
                atomicJson(join(videoDir, "storyboards.json"), {
                    ...base,
                    status: info.storyboards ? "available" : "unavailable",
                    data: sanitize(info.storyboards) ?? null,
                }),
                atomicJson(join(videoDir, "related_videos.json"), {
                    ...base,
                    status: relatedStatus,
                    caveat: "Related/watch-next results are environment- and session-dependent and are not a search dataset.",
                    items: related,
                }),
            ]);
        }
        catch (error) {
            stageFailed("metadata_artifacts", error);
        }
        // ---- Stage 4: thumbnail / storyboards ---------------------------------
        try {
            if (options.downloadThumbnails && metadata.thumbnails.length) {
                const { downloadedCandidate, failures, contentType } = await downloadFirstAvailable(metadata.thumbnails, join(videoDir, "thumbnail.jpg"));
                let thumbnailFile = null;
                if (downloadedCandidate) {
                    const extension = imageExtension(contentType);
                    thumbnailFile = `thumbnail.${extension}`;
                    if (extension !== "jpg")
                        await rename(join(videoDir, "thumbnail.jpg"), join(videoDir, thumbnailFile));
                    thumbnailStatus = "downloaded";
                }
                else {
                    warnings.push(`thumbnail:${failures.join("; ")}`);
                    thumbnailStatus = "failed";
                }
                await atomicJson(join(videoDir, "thumbnails.json"), {
                    ...base,
                    thumbnails: metadata.thumbnails,
                    selected: metadata.selected_thumbnail,
                    downloaded_candidate: downloadedCandidate,
                    downloaded_file: thumbnailFile,
                    download_failures: failures,
                });
            }
            else
                thumbnailStatus = options.downloadThumbnails
                    ? "unavailable"
                    : "disabled";
        }
        catch (error) {
            thumbnailStatus = "failed";
            stageFailed("thumbnail", error);
        }
        try {
            const storyboardBoards = array(info.storyboards?.boards);
            if (options.downloadStoryboards && storyboardBoards.length) {
                let boardIndex = 0;
                for (const board of storyboardBoards) {
                    const template = text(board.template_url);
                    if (!template)
                        continue;
                    try {
                        await downloadAsset(template.replace("$L", "0").replace("$N", String(boardIndex)), join(videoDir, `storyboard-${boardIndex}.jpg`));
                    }
                    catch (error) {
                        warnings.push(`storyboard:${boardIndex}:${errorMessage(error)}`);
                    }
                    boardIndex++;
                }
            }
        }
        catch (error) {
            stageFailed("storyboards", error);
        }
        // ---- Stage 5: transcript ----------------------------------------------
        const preserved = await readImportedTranscript(videoDir, checkpointDir);
        if (preserved) {
            // An operator-supplied transcript is never overwritten by a re-collect.
            transcriptManifest = preserved;
        }
        else {
            let segments = [];
            try {
                const transcript = await acquireTranscript(info, base, metadata.duration_seconds, metadata.title, {
                    preferredLanguage: options.transcriptLanguage,
                    fallback: options.transcriptFallback,
                    transcriptDir: options.transcriptDir,
                    enableYtDlp: options.enableYtDlp,
                });
                transcriptManifest = transcript.manifest;
                segments = transcript.segments;
                if (!segments.length)
                    warnings.push(`transcript:${transcript.manifest.extraction_errors.join("; ")}`);
            }
            catch (error) {
                stageFailed("transcript", error);
                transcriptManifest = buildTranscriptManifest(base, {
                    languages: [],
                    selectedLanguage: null,
                    selectionReason: null,
                    segments: [],
                    durationSeconds: metadata.duration_seconds,
                    errors: [errorMessage(error)],
                });
            }
            try {
                await Promise.all([
                    atomicJson(join(videoDir, "transcript.json"), segments),
                    atomicWrite(join(videoDir, "transcript.jsonl"), segments.map((segment) => JSON.stringify(segment)).join("\n") +
                        (segments.length ? "\n" : "")),
                    atomicWrite(join(videoDir, "transcript.txt"), transcriptText(segments)),
                    atomicJson(join(videoDir, "transcript_manifest.json"), transcriptManifest),
                ]);
            }
            catch (error) {
                stageFailed("transcript_artifacts", error);
            }
        }
        // ---- Stage 6: comments ------------------------------------------------
        try {
            if (options.comments === "all") {
                const collected = [];
                const threads = [];
                const knownThreads = new Set();
                const sorts = {};
                for (const sort of ["TOP_COMMENTS", "NEWEST_FIRST"]) {
                    try {
                        const result = await collectCommentSort(youtube, videoId, sort, options, base, knownThreads);
                        collected.push(...result.records);
                        threads.push(...result.threads);
                        sorts[sort] = result.manifest;
                    }
                    catch (error) {
                        sorts[sort] = unavailableSort(`network_api_error:${errorMessage(error)}`);
                        warnings.push(`${sort}:${errorMessage(error)}`);
                    }
                }
                commentsManifest = buildCommentsManifest(base, sorts, collected);
                for (const [sort, value] of Object.entries(sorts)) {
                    if (!value.continuation_exhausted)
                        warnings.push(`${sort}:${value.stop_reason}`);
                }
                await writeCommentOutputs(videoDir, collected, threads, commentsManifest);
            }
            else {
                commentsManifest = buildCommentsManifest(base, {
                    TOP_COMMENTS: unavailableSort("disabled"),
                    NEWEST_FIRST: unavailableSort("disabled"),
                }, []);
                await writeCommentOutputs(videoDir, [], [], commentsManifest);
            }
        }
        catch (error) {
            stageFailed("comments", error);
            if (!commentsManifest)
                commentsManifest = buildCommentsManifest(base, {
                    TOP_COMMENTS: unavailableSort(`comments_error:${errorMessage(error)}`),
                    NEWEST_FIRST: unavailableSort(`comments_error:${errorMessage(error)}`),
                }, []);
            await writeCommentOutputs(videoDir, [], [], commentsManifest).catch(() => undefined);
        }
    }
    await atomicJson(join(videoDir, "errors.json"), errors);
    const completeness = CollectionCompletenessSchema.parse({
        schema_version: SCHEMA_VERSION,
        video_id: videoId,
        metadata_status: metadataFailed
            ? "failed"
            : metadata
                ? "complete"
                : "failed",
        transcript_status: transcriptManifest?.completeness_status ?? "unavailable",
        transcript_language: transcriptManifest?.selected_language ?? null,
        transcript_segment_count: transcriptManifest?.segment_count ?? 0,
        transcript_source_method: transcriptManifest?.source_method ?? null,
        comments_top_pages: commentsManifest?.sorts?.TOP_COMMENTS?.pages_fetched ?? 0,
        comments_newest_pages: commentsManifest?.sorts?.NEWEST_FIRST?.pages_fetched ?? 0,
        unique_top_level_comments: commentsManifest?.unique_top_level_comments ?? 0,
        unique_replies: commentsManifest?.unique_replies ?? 0,
        displayed_comment_count: metadata?.comment_count_numeric ?? null,
        comments_complete: commentsManifest?.sorts?.TOP_COMMENTS?.continuation_exhausted === true &&
            commentsManifest?.sorts?.NEWEST_FIRST?.continuation_exhausted === true,
        comments_stop_reason: commentsManifest
            ? `${commentsManifest.sorts.TOP_COMMENTS.stop_reason};${commentsManifest.sorts.NEWEST_FIRST.stop_reason}`
            : "not_started",
        chapters_status: chapters.length ? "available" : "unavailable",
        heatmap_status: heatmap.length ? "available" : "unavailable",
        thumbnail_status: thumbnailStatus,
        related_status: relatedStatus,
        warning_count: warnings.length,
        error_count: errors.length,
    });
    await atomicJson(join(checkpointDir, "video-complete.json"), {
        input_index: inputIndex,
        completeness,
        warnings,
        completed_at: nowIso(),
    });
    return completeness;
}
function unavailableSort(stopReason) {
    return {
        pages_fetched: 0,
        top_level_observations: 0,
        continuation_exhausted: false,
        stop_reason: stopReason,
        retry_count: 0,
        warnings: [],
    };
}
/**
 * If a previous run recorded an operator import for this video, return its
 * transcript manifest so the re-collect keeps the imported files untouched.
 */
async function readImportedTranscript(videoDir, checkpointDir) {
    try {
        const checkpoint = JSON.parse(await readFile(join(checkpointDir, "video-complete.json"), "utf8"));
        if (!checkpoint?.transcript_imported)
            return null;
        const manifest = JSON.parse(await readFile(join(videoDir, "transcript_manifest.json"), "utf8"));
        return String(manifest?.source_method ?? "").startsWith("local_")
            ? manifest
            : null;
    }
    catch {
        return null;
    }
}
async function writeUnavailableArtifacts(videoDir, base, message, metadata, transcriptManifest, commentsManifest) {
    await Promise.all([
        atomicJson(join(videoDir, "metadata.json"), metadata),
        atomicJson(join(videoDir, "metadata.raw.sanitized.json"), {
            ...base,
            source_method: "Innertube.getInfo",
            sanitized: true,
            status: "unavailable",
            error: message,
        }),
        atomicWrite(join(videoDir, "description.txt"), ""),
        atomicJson(join(videoDir, "description_links.json"), {
            ...base,
            links: [],
        }),
        atomicJson(join(videoDir, "thumbnails.json"), {
            ...base,
            thumbnails: [],
            selected: null,
        }),
        atomicJson(join(videoDir, "chapters.json"), []),
        atomicJson(join(videoDir, "captions.json"), { ...base, tracks: [] }),
        atomicJson(join(videoDir, "transcript.json"), []),
        atomicWrite(join(videoDir, "transcript.jsonl"), ""),
        atomicWrite(join(videoDir, "transcript.txt"), ""),
        atomicJson(join(videoDir, "transcript_manifest.json"), transcriptManifest),
        atomicJson(join(videoDir, "public_replay_heatmap.json"), {
            ...base,
            notice: HEATMAP_NOTICE,
            status: "unavailable",
            markers: [],
        }),
        ...["cards", "annotations", "endscreen", "storyboards"].map((name) => atomicJson(join(videoDir, `${name}.json`), {
            ...base,
            status: "unavailable",
            data: null,
        })),
        atomicJson(join(videoDir, "related_videos.json"), {
            ...base,
            status: "unavailable",
            caveat: "Related/watch-next results are environment- and session-dependent and are not a search dataset.",
            items: [],
        }),
        writeCommentOutputs(videoDir, [], [], commentsManifest),
    ]);
}
/**
 * Per-video transcript states that `resume` may reuse as-is: a finished
 * transcript, or one the operator imported (overwriting it would destroy work).
 * "unavailable"/"unknown"/"apparently_partial" are re-tried.
 */
const TRANSCRIPT_REUSABLE = new Set(["complete", "imported"]);
export async function readCompleted(output, runId, videoId, requested) {
    try {
        const value = JSON.parse(await readFile(join(output, "checkpoints", runId, videoId, "video-complete.json"), "utf8"));
        const completeness = CollectionCompletenessSchema.parse(value.completeness);
        if (completeness.metadata_status !== "complete")
            return null;
        if (!TRANSCRIPT_REUSABLE.has(completeness.transcript_status))
            return null;
        if (requested?.comments === "all" && !completeness.comments_complete)
            return null;
        return completeness;
    }
    catch {
        return null;
    }
}
export async function combine(output, videoIds, completeness) {
    const combined = join(output, "combined");
    await ensureDir(combined);
    const videos = [];
    const transcripts = [];
    const comments = [];
    const chapters = [];
    const heatmaps = [];
    for (const videoId of videoIds) {
        const dir = join(output, "videos", videoId);
        try {
            videos.push(JSON.parse(await readFile(join(dir, "metadata.json"), "utf8")));
        }
        catch {
            // A missing per-video artifact is represented by the completeness row.
        }
        for (const [file, target] of [
            ["transcript.jsonl", transcripts],
            [join("comments", "comments_deduplicated.jsonl"), comments],
        ]) {
            try {
                const lines = (await readFile(join(dir, file), "utf8")).trim();
                if (lines)
                    target.push(...lines.split("\n").map((line) => JSON.parse(line)));
            }
            catch {
                // Missing optional/failed artifact: continue combining partial successes.
            }
        }
        try {
            chapters.push(...JSON.parse(await readFile(join(dir, "chapters.json"), "utf8")));
        }
        catch {
            // Missing optional/failed chapter artifact.
        }
        try {
            const data = JSON.parse(await readFile(join(dir, "public_replay_heatmap.json"), "utf8"));
            heatmaps.push(...(data.markers ?? []));
        }
        catch {
            // Missing optional/failed heatmap artifact.
        }
    }
    await Promise.all([
        atomicWrite(join(combined, "videos.csv"), toCsv(videos)),
        atomicWrite(join(combined, "transcripts.jsonl"), transcripts.map((item) => JSON.stringify(item)).join("\n") +
            (transcripts.length ? "\n" : "")),
        atomicWrite(join(combined, "comments.jsonl"), comments.map((item) => JSON.stringify(item)).join("\n") +
            (comments.length ? "\n" : "")),
        atomicWrite(join(combined, "chapters.csv"), toCsv(chapters)),
        atomicWrite(join(combined, "heatmap_markers.csv"), toCsv(heatmaps)),
        atomicWrite(join(combined, "collection_completeness.csv"), toCsv(completeness)),
    ]);
}
/** Refuse to mix videos of a different ID set into one pack. */
async function assertNoForeignVideos(output, videoIds, options) {
    if (options.refresh)
        return;
    const existing = await readdir(join(output, "videos")).catch(() => null);
    if (!existing)
        return;
    const wanted = new Set(videoIds);
    const foreign = existing.filter((name) => !wanted.has(name));
    if (foreign.length)
        throw new Error(`Output already contains videos that are not part of this run (${foreign.slice(0, 3).join(", ")}${foreign.length > 3 ? ", …" : ""}). Use --refresh or a clean --output directory.`);
}
export async function collect(videoIds, options) {
    if (options.refresh) {
        // Remove every derived artefact, including the transcript gate and waivers:
        // a stale COMPLETE/WAIVED gate must never survive a refresh.
        await Promise.all([
            "videos",
            "combined",
            "checkpoints",
            "waivers",
            "analysis",
            "transcript_gate.json",
            "run_summary.md",
            "validation_report.json",
            "extraction_notes.txt",
        ].map((name) => rm(join(options.output, name), { recursive: true, force: true })));
    }
    await ensureDir(options.output);
    await assertNoForeignVideos(options.output, videoIds, options);
    await ensureDir(join(options.output, "logs"));
    const manifestPath = join(options.output, "manifest.json");
    const logPath = join(options.output, "logs", `${options.runId}.log`);
    let previousManifest = null;
    let previousLog = "";
    if (options.resume && !options.refresh) {
        try {
            const candidate = RunManifestSchema.parse(JSON.parse(await readFile(manifestPath, "utf8")));
            if (candidate.run_id === options.runId)
                previousManifest = candidate;
            previousLog = await readFile(logPath, "utf8");
        }
        catch {
            // A first run has no prior manifest or log.
        }
    }
    const manifest = RunManifestSchema.parse({
        schema_version: SCHEMA_VERSION,
        extractor: { name: APP_NAME, version: APP_VERSION },
        youtubei: { version: YOUTUBEI_VERSION, git_commit: YOUTUBEI_GIT_COMMIT },
        node_version: process.version,
        platform: `${process.platform}-${process.arch}`,
        run_id: options.runId,
        started_at: previousManifest?.started_at ?? nowIso(),
        completed_at: null,
        input_video_ids: videoIds,
        options: { ...options, output: basename(options.output) },
        status: "running",
        videos: videoIds.map((video_id) => ({
            video_id,
            status: "pending",
            warnings: [],
            errors: 0,
        })),
        heatmap_notice: HEATMAP_NOTICE,
    });
    await atomicJson(manifestPath, manifest);
    await atomicWrite(logPath, previousLog
        ? `${previousLog}${nowIso()} INFO run_resumed run_id=${options.runId}\n`
        : `${manifest.started_at} INFO run_started run_id=${options.runId} videos=${videoIds.length}\n`);
    const youtube = await createYouTube({ dataDir: options.output });
    const completeness = [];
    let interrupted = false;
    const interrupt = () => {
        interrupted = true;
    };
    process.once("SIGINT", interrupt);
    process.once("SIGTERM", interrupt);
    try {
        for (let index = 0; index < videoIds.length; index++) {
            const videoId = videoIds[index];
            if (interrupted)
                break;
            const existing = options.resume && !options.refresh
                ? await readCompleted(options.output, options.runId, videoId, options)
                : null;
            const row = existing ?? (await collectVideo(youtube, videoId, index, options));
            completeness.push(row);
            const entry = manifest.videos[index];
            entry.status =
                row.metadata_status === "failed"
                    ? "failed"
                    : row.error_count ||
                        !TRANSCRIPT_REUSABLE.has(row.transcript_status) ||
                        (options.comments === "all" && !row.comments_complete)
                        ? "partial"
                        : "complete";
            entry.errors = row.error_count;
            await atomicJson(manifestPath, manifest);
            const existingLog = await readFile(logPath, "utf8");
            await atomicWrite(logPath, `${existingLog}${nowIso()} INFO video_finished video_id=${videoId} status=${entry.status}\n`);
        }
    }
    finally {
        process.removeListener("SIGINT", interrupt);
        process.removeListener("SIGTERM", interrupt);
    }
    await combine(options.output, videoIds, completeness);
    manifest.completed_at = nowIso();
    manifest.status = interrupted
        ? "interrupted"
        : manifest.videos.every((video) => video.status === "failed")
            ? "failed"
            : manifest.videos.some((video) => video.status === "failed" || video.status === "partial")
                ? "partial"
                : "completed";
    await atomicJson(manifestPath, manifest);
    const finalLog = await readFile(logPath, "utf8");
    await atomicWrite(logPath, `${finalLog}${manifest.completed_at} INFO run_finished status=${manifest.status}\n`);
    await atomicWrite(join(options.output, "extraction_notes.txt"), `${HEATMAP_NOTICE}\nContinuation exhaustion means only that the retrieved public chain ended; it does not prove global exhaustiveness.\n`);
    const gate = await writeTranscriptGate(options.output);
    return { manifest, completeness, gate };
}
export async function outputExistsComplete(output) {
    try {
        const manifest = RunManifestSchema.parse(JSON.parse(await readFile(join(output, "manifest.json"), "utf8")));
        return manifest.status === "completed" || manifest.status === "partial";
    }
    catch {
        return false;
    }
}
export async function checkWritable(path) {
    await ensureDir(path);
    await stat(path);
    const probe = join(path, `.write-test-${process.pid}`);
    await atomicWrite(probe, "");
    await rm(probe, { force: true });
}
//# sourceMappingURL=collector.js.map