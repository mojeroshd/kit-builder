import { type CollectionCompleteness, type RunManifest } from "./schemas.js";
export interface CollectOptions {
    output: string;
    transcriptLanguage: string;
    transcriptFallback: "any" | "none";
    transcriptDir?: string;
    /** Set false to skip the yt-dlp transcript fallback (default: enabled when yt-dlp is installed). */
    enableYtDlp?: boolean;
    comments: "all" | "none";
    topCommentPages?: number;
    newestCommentPages?: number;
    maxComments?: number;
    includeReplies: boolean;
    maxReplyPages?: number;
    relatedLimit: number;
    delayMs: number;
    resume: boolean;
    refresh: boolean;
    downloadThumbnails: boolean;
    downloadStoryboards: boolean;
    related: boolean;
    verbose: boolean;
    includePublicAuthorMetadata: boolean;
    runId: string;
}
export interface CollectResult {
    manifest: RunManifest;
    completeness: CollectionCompleteness[];
    gate?: import("./transcript-gate.js").TranscriptGateDocument;
}
/**
 * YouTube only treats description timestamps as chapters when the first one is
 * 0:00, there are at least three, they ascend, and each lasts >= 10 s.
 */
export declare function validChapterList(chapters: {
    start_seconds: number;
}[]): boolean;
export declare function downloadAsset(url: string, path: string, options?: {
    timeoutMs?: number;
    retries?: number;
    maxBytes?: number;
}): Promise<{
    contentType: string;
}>;
export declare function downloadFirstAvailable(candidates: {
    url: string;
    width: number | null;
    height: number | null;
}[], path: string): Promise<{
    downloadedCandidate: (typeof candidates)[number] | null;
    failures: string[];
    contentType: string | null;
}>;
export declare function readCompleted(output: string, runId: string, videoId: string, requested?: Pick<CollectOptions, "comments">): Promise<CollectionCompleteness | null>;
export declare function combine(output: string, videoIds: string[], completeness: CollectionCompleteness[]): Promise<void>;
export declare function collect(videoIds: string[], options: CollectOptions): Promise<CollectResult>;
export declare function outputExistsComplete(output: string): Promise<boolean>;
export declare function checkWritable(path: string): Promise<void>;
