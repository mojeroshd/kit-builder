export declare function nowIso(): string;
export declare function createRunId(date?: Date): string;
export declare function ensureDir(path: string): Promise<void>;
export declare function atomicWrite(path: string, data: string | Uint8Array): Promise<void>;
export declare function atomicJson(path: string, value: unknown): Promise<void>;
export declare function appendJsonl(path: string, value: unknown): Promise<void>;
export declare function readJson<T>(path: string): Promise<T>;
export declare function text(value: unknown): string | null;
/** Finite number or null. Unlike Number(x), null/""/undefined never become 0. */
export declare function numOrNull(value: unknown): number | null;
/**
 * Parse a public counter such as "1.2K", "3,456 comments", "1 234 views" or "1,2 M".
 * The whole string must be a count: relative dates ("2 months ago") and
 * arbitrary words ("5 bots") return null instead of a wrong number.
 */
export declare function parsePublicCount(raw: unknown): number | null;
export declare function redactSecrets(input: string): string;
export declare function sanitize(value: unknown, seen?: WeakSet<object>): unknown;
export declare function sleep(ms: number): Promise<void>;
export declare function retry<T>(operation: () => Promise<T>, options?: {
    retries?: number;
    delayMs?: number;
    onRetry?: (error: unknown, count: number) => void;
}): Promise<{
    value: T;
    retries: number;
}>;
/** Exponential back-off, capped; a server-provided Retry-After wins when larger. */
export declare function backoffDelayMs(baseMs: number, attempt: number, retryAfter?: number | null): number;
/**
 * Parse a Retry-After header (delta-seconds or HTTP date). A missing header is
 * null — never 0, which used to cause an immediate retry.
 */
export declare function parseRetryAfter(header: string | null | undefined, now?: number): number | null;
export declare function httpStatusOf(error: unknown): number | null;
export declare function isRetryable(error: unknown): boolean;
export declare function errorMessage(error: unknown): string;
/**
 * CSV cell encoding. String cells that a spreadsheet would interpret as a
 * formula (= + - @ TAB CR) get a leading apostrophe (OWASP CSV-injection
 * guidance). JSONL files remain the lossless source of truth.
 */
export declare function csvEscape(value: unknown): string;
export declare function toCsv(rows: Record<string, unknown>[], columns?: string[]): string;
export declare function formatTimestamp(milliseconds: number): string;
/** RFC-4180-style CSV parser (quoted fields, embedded commas/newlines). */
export declare function parseCsv(content: string): Record<string, string>[];
