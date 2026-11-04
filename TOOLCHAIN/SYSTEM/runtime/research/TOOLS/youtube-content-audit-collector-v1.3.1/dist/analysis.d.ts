import type { CommentRecord, HeatmapMarker, TranscriptSegment } from "./schemas.js";
export declare const DEFAULT_HEATMAP_THRESHOLD = 0.75;
export interface HeatmapPeak {
    start_seconds: number;
    end_seconds: number;
    peak_seconds: number;
    peak_intensity: number;
    marker_count: number;
}
export declare function findHeatmapPeaks(markers: HeatmapMarker[], threshold?: number): HeatmapPeak[];
export declare function heatmapPeaks(root: string, videoId: string, threshold?: number): Promise<HeatmapPeak[]>;
export declare function commentInsights(root: string, videoId: string, top?: number): Promise<Record<string, unknown>>;
export type CommentSelection = "likes" | "stratified";
interface SelectedComment {
    comment: CommentRecord;
    selection_reasons: string[];
    owner_replies: CommentRecord[];
}
/** Retrieval diversity, not a classifier of truth, quality, or audience intent. */
export declare function selectBundleComments(comments: CommentRecord[], limit: number): SelectedComment[];
export declare function enrichHeatmapPeaks(peaks: HeatmapPeak[], transcript: TranscriptSegment[], contextSeconds?: number): {
    timestamp_hms: string;
    context_start_seconds: number;
    context_end_seconds: number;
    transcript_context_status: string;
    overlapping_cue_count: number;
    segment_indices: number[];
    transcript_context_truncated: boolean;
    transcript_window: string;
    start_seconds: number;
    end_seconds: number;
    peak_seconds: number;
    peak_intensity: number;
    marker_count: number;
}[];
export declare function buildLlmBundle(root: string, videoId: string, options?: {
    topComments?: number;
    heatmapThreshold?: number;
    commentSelection?: CommentSelection;
    path?: string;
}): Promise<string>;
export {};
