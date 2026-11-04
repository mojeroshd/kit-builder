/** Exit code for mandatory transcript gate block (distinct from integrity=2). */
export declare const EXIT_TRANSCRIPT_GATE_BLOCKED = 3;
/**
 * Exit-code precedence (documented in README): 2 integrity failure
 * outranks 3 transcript gate BLOCKED, which outranks 0.
 */
export declare function exitCodeFor(integrityValid: boolean, gate: string): number;
export declare const COVERED_TRANSCRIPT_STATUSES: Set<string>;
export type GateTranscriptStatus = "available" | "imported"
/** Transcript exists but coverage looks off (outro, music intro, live VOD, unknown duration). Covered, flagged for human review. */
 | "needs_review" | "bot_wall" | "no_captions" | "captions_disabled" | "private_or_removed" | "rate_limited" | "error";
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
export declare function youtubeWatchUrl(videoId: string): string;
export declare function classifyTranscriptFailure(raw: string | null | undefined): GateTranscriptStatus;
export declare function mapCompletenessToGateStatus(completenessStatus: string | null | undefined, sourceMethod: string | null | undefined, errorText: string | null | undefined, importedFlag?: boolean, segmentCount?: number | null): GateTranscriptStatus;
export declare function isCoveredStatus(status: string): boolean;
export declare function gatePath(root: string): string;
export declare function waiverDir(root: string): string;
export declare function formatGateSummary(doc: TranscriptGateDocument): string;
export declare function reportHeaderLines(doc: TranscriptGateDocument): string[];
export declare function buildTranscriptGate(root: string, opts?: {
    preserveWaiver?: boolean;
}): Promise<TranscriptGateDocument>;
export declare function writeTranscriptGate(root: string, doc?: TranscriptGateDocument): Promise<TranscriptGateDocument>;
export declare function loadTranscriptGate(root: string): Promise<TranscriptGateDocument>;
export declare function assertGateAllowsDownstream(root: string): Promise<TranscriptGateDocument>;
export declare function createWaiverId(): string;
export declare function waiveTranscripts(options: {
    root: string;
    runId: string;
    videos: string;
    operator: string;
    reason: string;
}): Promise<TranscriptGateDocument>;
/**
 * `<video_id>` or `<video_id>.<lang>` where <lang> is a BCP-47-like tag
 * (en, pt-BR, zh-Hans, es-419). Video IDs are case-sensitive.
 */
export declare function matchImportStem(stem: string, videoId: string): boolean;
export declare function parseImportStem(stem: string, videoId: string): {
    matched: boolean;
    languageTag: string | null;
};
/** Match import files: <video_id>.vtt|srt|json3 or <video_id>.<lang>.vtt|srt|json3 */
export declare function matchImportFilename(name: string, videoId: string): boolean;
/** Language tag from `<video_id>.<lang>.<ext>`, or null when not present. */
export declare function languageTagFromImportFile(path: string, videoId: string): string | null;
export declare function listImportFilesForVideo(transcriptDir: string, videoId: string): Promise<string[]>;
export declare function shaFile(path: string): Promise<string>;
export declare function pathExists(path: string): Promise<boolean>;
