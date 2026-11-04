/** Offline adapter for held official API snapshots. Never fetches or reads keys. */
import { createHash } from "node:crypto";
import { z } from "zod";
import { APP_VERSION, SCHEMA_VERSION, YOUTUBEI_VERSION } from "./constants.js";
import { VideoMetadataSchema } from "./schemas.js";
const timestamp = z.iso.datetime({ offset: true });
const count = z.string().regex(/^\d+$/).optional();
const SnapshotSchema = z.object({
    fetched_at: timestamp,
    item: z.object({
        kind: z.literal("youtube#video"),
        id: z.string().regex(/^[A-Za-z0-9_-]{11}$/),
        snippet: z
            .object({
            title: z.string().optional(),
            description: z.string().optional(),
            channelId: z.string().optional(),
            channelTitle: z.string().optional(),
            publishedAt: timestamp.optional(),
            tags: z.array(z.string()).optional(),
            defaultAudioLanguage: z.string().optional(),
            liveBroadcastContent: z.enum(["live", "upcoming", "none"]).optional(),
            thumbnails: z
                .record(z.string(), z.object({
                url: z.url(),
                width: z.number().nonnegative().optional(),
                height: z.number().nonnegative().optional(),
            }))
                .optional(),
        })
            .optional(),
        contentDetails: z.object({ duration: z.string().optional() }).optional(),
        statistics: z
            .object({ viewCount: count, likeCount: count, commentCount: count })
            .optional(),
        status: z
            .object({
            privacyStatus: z.enum(["public", "private", "unlisted"]).optional(),
        })
            .optional(),
    }),
});
const ChannelSnapshotSchema = z.object({
    fetched_at: timestamp,
    item: z.object({
        kind: z.literal("youtube#channel"),
        id: z.string().min(1),
        statistics: z
            .object({
            subscriberCount: count,
            hiddenSubscriberCount: z.boolean().optional(),
        })
            .optional(),
    }),
});
function snapshotReceipt(bytes, observedAt) {
    return {
        observed_at: observedAt,
        snapshot_sha256: createHash("sha256").update(bytes, "utf8").digest("hex"),
    };
}
function numeric(value) {
    if (value === undefined)
        return null;
    const parsed = Number(value);
    if (!Number.isSafeInteger(parsed))
        throw new Error("API counter exceeds safe integer precision");
    return parsed;
}
function durationSeconds(value) {
    if (value === undefined)
        return null;
    const match = /^P(?:(\d+)D)?(?:T(?:(\d+)H)?(?:(\d+)M)?(?:(\d+(?:\.\d+)?)S)?)?$/.exec(value);
    if (!match ||
        !match.slice(1).some((part) => part !== undefined) ||
        value.endsWith("T"))
        throw new Error(`Unsupported API duration: ${value}`);
    const seconds = Number(match[1] ?? 0) * 86400 +
        Number(match[2] ?? 0) * 3600 +
        Number(match[3] ?? 0) * 60 +
        Number(match[4] ?? 0);
    if (!Number.isFinite(seconds) || seconds > Number.MAX_SAFE_INTEGER)
        throw new Error("API duration exceeds safe precision");
    return seconds;
}
/** Hashes exact supplied UTF-8 snapshot bytes, not re-serialized API objects.
 * fetched_at is the original observation; normalizedAt is local derivation time.
 * A checksum binds bytes; it does not authenticate the original HTTP exchange.
 */
export function normalizeDataApiMetadata(videoSnapshotBytes, context, channelSnapshotBytes) {
    timestamp.parse(context.normalizedAt);
    if (!context.runId.trim())
        throw new Error("A non-empty derived run ID is required");
    const snapshot = SnapshotSchema.parse(JSON.parse(videoSnapshotBytes));
    const { item } = snapshot;
    if (item.id !== context.videoId)
        throw new Error("API video ID does not match import context");
    const snippet = item.snippet;
    const thumbs = Object.values(snippet?.thumbnails ?? {}).map((t) => ({
        url: t.url,
        width: t.width ?? null,
        height: t.height ?? null,
    }));
    const selected = thumbs.reduce((best, t) => !best ||
        (t.width ?? 0) * (t.height ?? 0) > (best.width ?? 0) * (best.height ?? 0)
        ? t
        : best, null);
    let subscribers = null;
    const apiProvenance = {
        videos_list: snapshotReceipt(videoSnapshotBytes, snapshot.fetched_at),
    };
    if (channelSnapshotBytes !== undefined) {
        const channel = ChannelSnapshotSchema.parse(JSON.parse(channelSnapshotBytes));
        if (!snippet?.channelId || channel.item.id !== snippet.channelId)
            throw new Error("API channel ID does not match video channel");
        apiProvenance.channels_list = snapshotReceipt(channelSnapshotBytes, channel.fetched_at);
        if (channel.item.statistics?.hiddenSubscriberCount !== true) {
            const raw = channel.item.statistics?.subscriberCount;
            numeric(raw);
            subscribers = raw ?? null;
        }
    }
    const privacy = item.status?.privacyStatus;
    const live = snippet?.liveBroadcastContent;
    return VideoMetadataSchema.parse({
        schema_version: SCHEMA_VERSION,
        extractor_version: APP_VERSION,
        youtubei_version: YOUTUBEI_VERSION,
        node_version: process.version,
        run_id: context.runId,
        extraction_timestamp: context.normalizedAt,
        video_id: item.id,
        canonical_url: `https://www.youtube.com/watch?v=${item.id}`,
        title: snippet?.title ?? null,
        author: snippet?.channelTitle ?? null,
        channel_id: snippet?.channelId ?? null,
        channel_url: snippet?.channelId
            ? `https://www.youtube.com/channel/${snippet.channelId}`
            : null,
        subscriber_count_raw: subscribers,
        description: snippet?.description ?? null,
        publication_date_raw: snippet?.publishedAt ?? null,
        relative_publication_date: null,
        duration_seconds: durationSeconds(item.contentDetails?.duration),
        view_count: numeric(item.statistics?.viewCount),
        like_count: numeric(item.statistics?.likeCount),
        comment_count_raw: item.statistics?.commentCount ?? null,
        comment_count_numeric: numeric(item.statistics?.commentCount),
        keywords: snippet?.tags ?? [],
        category: null,
        default_audio_language: snippet?.defaultAudioLanguage ?? null,
        caption_languages: [],
        thumbnails: thumbs,
        selected_thumbnail: selected,
        flags: {
            is_live: live === undefined ? null : live === "live",
            is_upcoming: live === undefined ? null : live === "upcoming",
            is_private: privacy === undefined ? null : privacy === "private",
            is_unlisted: privacy === undefined ? null : privacy === "unlisted",
        },
        playability_status: null,
        age_restricted: null,
        badges: [],
        merchandise_present: null,
        playlist_context: null,
        source_method: "YouTubeDataAPI.v3.videos.list",
        api_provenance: apiProvenance,
        warnings: [
            "Offline normalization of held official API snapshots; no fresh request or Innertube.getInfo call.",
            "youtubei_version identifies the installed compatibility library, not the acquisition method.",
            "Caption languages, badges, playability, age restriction, merchandise, category label and playlist context were not collected; empty arrays/nulls are not evidence of absence.",
            "Counts are lifetime totals observed at each snapshot's original fetched_at, not current velocity or historical publication-time counts.",
        ],
        may_be_incomplete: true,
    });
}
//# sourceMappingURL=data-api.js.map