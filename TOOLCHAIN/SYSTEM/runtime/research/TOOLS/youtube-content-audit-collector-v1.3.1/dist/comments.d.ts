import type { CommentRecord, CommentThread, CommentsManifest } from "./schemas.js";
import type { Provenance } from "./transcript.js";
export type CommentSort = "TOP_COMMENTS" | "NEWEST_FIRST";
export interface NormalizeCommentOptions {
    provenance: Provenance;
    sort: CommentSort;
    page: number;
    position: number;
    rootId?: string;
    parentId?: string | null;
    threadId?: string;
    includeAuthorMetadata?: boolean;
    hasReplies?: boolean;
    renderingPriority?: string | null;
}
export declare function normalizeComment(comment: any, options: NormalizeCommentOptions): CommentRecord;
export declare function deduplicateComments(records: CommentRecord[], videoOrder?: Map<string, number>): CommentRecord[];
export interface PageLoopState<T> {
    page: T;
    pageNumber: number;
    seenFingerprints: Set<string>;
    pagesFetched: number;
    stopReason: string;
}
export declare function paginate<T>(options: {
    first: T;
    ids: (page: T) => string[];
    hasContinuation: (page: T) => boolean;
    continuation: (page: T) => Promise<T>;
    maxPages?: number;
    delayMs?: number;
    onPage: (page: T, pageNumber: number) => Promise<void>;
}): Promise<{
    pagesFetched: number;
    stopReason: string;
}>;
export declare function buildThread(topLevel: CommentRecord, replies: CommentRecord[], state?: Partial<CommentThread>): CommentThread;
export declare function buildCommentsManifest(provenance: Provenance, sorts: CommentsManifest["sorts"], records: CommentRecord[]): CommentsManifest;
