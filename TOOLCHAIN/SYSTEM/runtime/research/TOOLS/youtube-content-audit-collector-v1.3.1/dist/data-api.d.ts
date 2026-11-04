import { type VideoMetadata } from "./schemas.js";
export interface DataApiImportContext {
    videoId: string;
    runId: string;
    normalizedAt: string;
}
/** Hashes exact supplied UTF-8 snapshot bytes, not re-serialized API objects.
 * fetched_at is the original observation; normalizedAt is local derivation time.
 * A checksum binds bytes; it does not authenticate the original HTTP exchange.
 */
export declare function normalizeDataApiMetadata(videoSnapshotBytes: string, context: DataApiImportContext, channelSnapshotBytes?: string): VideoMetadata;
