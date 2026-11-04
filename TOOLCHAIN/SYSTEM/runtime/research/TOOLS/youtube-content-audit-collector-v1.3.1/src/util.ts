import { createHash, randomBytes } from "node:crypto";
import { mkdir, open, readFile, rename, rm, writeFile } from "node:fs/promises";
import { dirname, join } from "node:path";

const SECRET_KEYS =
  /cookie|authorization|po[_-]?token|visitor[_-]?data|credential|set-cookie/i;
const SECRET_VALUES = [
  /https?:\/\/[^\s"'<>]*(?:timedtext|caption)[^\s"'<>]*/gi,
  /https?:\/\/[^\s"'<>]*[?&](?:expire|sig|signature|lsig)=[^\s"'<>]*/gi,
  /SAPISIDHASH\s+\S+/gi,
  /(?:__Secure-\dPAPISID|SAPISID|APISID|SID|HSID|SSID)=([^;\s]+)/gi,
  /Bearer\s+[A-Za-z0-9._~+/-]+=*/gi,
  /(?:po[_-]?token|visitor[_-]?data)\s*[:=]\s*["']?[^"',\s}]+/gi,
];

export function nowIso(): string {
  return new Date().toISOString();
}

export function createRunId(date = new Date()): string {
  return `${date
    .toISOString()
    .replace(/[-:.TZ]/g, "")
    .slice(0, 14)}-${randomBytes(4).toString("hex")}`;
}

export async function ensureDir(path: string): Promise<void> {
  await mkdir(path, { recursive: true });
}

export async function atomicWrite(
  path: string,
  data: string | Uint8Array,
): Promise<void> {
  await ensureDir(dirname(path));
  const temp = join(
    dirname(path),
    `.${createHash("sha256").update(path).digest("hex").slice(0, 8)}.${process.pid}.${randomBytes(4).toString("hex")}.tmp`,
  );
  try {
    await writeFile(temp, data);
    await rename(temp, path);
  } finally {
    await rm(temp, { force: true }).catch(() => undefined);
  }
}

export async function atomicJson(path: string, value: unknown): Promise<void> {
  await atomicWrite(path, `${JSON.stringify(value, null, 2)}\n`);
}

export async function appendJsonl(path: string, value: unknown): Promise<void> {
  await ensureDir(dirname(path));
  const handle = await open(path, "a");
  try {
    await handle.write(`${JSON.stringify(value)}\n`);
    await handle.sync();
  } finally {
    await handle.close();
  }
}

export async function readJson<T>(path: string): Promise<T> {
  return JSON.parse(await readFile(path, "utf8")) as T;
}

export function text(value: unknown): string | null {
  if (value == null) return null;
  if (typeof value === "string") return value;
  if (typeof value === "number" || typeof value === "boolean")
    return String(value);
  if (typeof value === "object") {
    const object = value as Record<string, unknown>;
    if (typeof object.toString === "function") {
      const rendered = object.toString();
      if (rendered !== "[object Object]") return rendered;
    }
    if (typeof object.text === "string") return object.text;
  }
  return null;
}

/** Finite number or null. Unlike Number(x), null/""/undefined never become 0. */
export function numOrNull(value: unknown): number | null {
  if (value == null || value === "" || typeof value === "boolean") return null;
  const n = typeof value === "number" ? value : Number(value);
  return Number.isFinite(n) ? n : null;
}

const COUNT_UNIT_WORDS =
  "comments?|views?|likes?|subscribers?|replies|reply|watching|shares?";

/**
 * Parse a public counter such as "1.2K", "3,456 comments", "1 234 views" or "1,2 M".
 * The whole string must be a count: relative dates ("2 months ago") and
 * arbitrary words ("5 bots") return null instead of a wrong number.
 */
export function parsePublicCount(raw: unknown): number | null {
  const value = text(raw);
  if (!value) return null;
  const match = value
    .replace(/[\u00a0\u202f]/g, " ")
    .trim()
    .match(
      new RegExp(
        `^(\\d[\\d.,\\s]*)\\s*([KMB])?(?:\\s+(?:${COUNT_UNIT_WORDS}))?$`,
        "i",
      ),
    );
  if (!match) return null;
  const token = match[1]!.trim();
  const suffix = match[2]?.toUpperCase() as "K" | "M" | "B" | undefined;
  let base: number;
  if (/^\d+$/.test(token)) base = Number(token);
  else if (!suffix && /^\d{1,3}(?:[ ,.]\d{3})+$/.test(token))
    base = Number(token.replace(/[ ,.]/g, ""));
  else if (/^\d+[.,]\d+$/.test(token)) base = Number(token.replace(",", "."));
  else return null;
  if (!Number.isFinite(base)) return null;
  const multiplier = suffix ? { K: 1e3, M: 1e6, B: 1e9 }[suffix] : 1;
  return Math.round(base * multiplier);
}

export function redactSecrets(input: string): string {
  let result = input;
  for (const pattern of SECRET_VALUES)
    result = result.replace(pattern, "[REDACTED]");
  return result;
}

function isTemporarySignedUrl(value: string): boolean {
  try {
    const url = new URL(value);
    return (
      /(?:timedtext|caption)/i.test(url.pathname) ||
      ["expire", "sig", "signature", "lsig"].some((key) =>
        url.searchParams.has(key),
      )
    );
  } catch {
    return false;
  }
}

export function sanitize(
  value: unknown,
  seen = new WeakSet<object>(),
): unknown {
  if (
    value == null ||
    typeof value === "string" ||
    typeof value === "number" ||
    typeof value === "boolean"
  ) {
    return typeof value === "string" ? redactSecrets(value) : value;
  }
  if (typeof value === "bigint") return value.toString();
  if (typeof value === "function") return undefined;
  if (value instanceof Date)
    return Number.isNaN(value.getTime()) ? null : value.toISOString();
  if (Array.isArray(value)) {
    if (seen.has(value)) return "[Circular]";
    seen.add(value);
    try {
      return value
        .map((item) => sanitize(item, seen))
        .filter((item) => item !== undefined);
    } finally {
      seen.delete(value);
    }
  }
  if (typeof value === "object") {
    // `seen` tracks only the current ancestor chain: a shared (non-circular)
    // reference is serialised normally, only true cycles become "[Circular]".
    if (seen.has(value)) return "[Circular]";
    seen.add(value);
    try {
      const output: Record<string, unknown> = {};
      for (const [key, item] of Object.entries(value)) {
        if (SECRET_KEYS.test(key)) {
          output[key] = "[REDACTED]";
        } else if (
          typeof item === "string" &&
          (/url/i.test(key) || /^https?:\/\//i.test(item)) &&
          (/(?:googlevideo|videoplayback)/i.test(item) ||
            isTemporarySignedUrl(item))
        ) {
          output[key] = "[SIGNED_TEMPORARY_URL_REMOVED]";
        } else {
          const sanitized = sanitize(item, seen);
          if (sanitized !== undefined) output[key] = sanitized;
        }
      }
      return output;
    } finally {
      seen.delete(value);
    }
  }
  return undefined;
}

export async function sleep(ms: number): Promise<void> {
  if (ms > 0) await new Promise((resolve) => setTimeout(resolve, ms));
}

const MAX_BACKOFF_MS = 60_000;

export async function retry<T>(
  operation: () => Promise<T>,
  options: {
    retries?: number;
    delayMs?: number;
    onRetry?: (error: unknown, count: number) => void;
  } = {},
): Promise<{ value: T; retries: number }> {
  const retries = options.retries ?? 0;
  const delayMs = options.delayMs ?? 1000;
  let last: unknown;
  for (let attempt = 0; attempt <= retries; attempt++) {
    try {
      return { value: await operation(), retries: attempt };
    } catch (error) {
      last = error;
      if (attempt === retries || !isRetryable(error)) throw error;
      options.onRetry?.(error, attempt + 1);
      const jitter = Math.floor(Math.random() * Math.max(100, delayMs / 2));
      await sleep(
        backoffDelayMs(delayMs, attempt, retryAfterMs(error)) + jitter,
      );
    }
  }
  throw last;
}

/** Exponential back-off, capped; a server-provided Retry-After wins when larger. */
export function backoffDelayMs(
  baseMs: number,
  attempt: number,
  retryAfter: number | null = null,
): number {
  const exponential = Math.min(
    MAX_BACKOFF_MS,
    Math.max(0, baseMs) * 2 ** attempt,
  );
  return Math.min(MAX_BACKOFF_MS, Math.max(exponential, retryAfter ?? 0));
}

/**
 * Parse a Retry-After header (delta-seconds or HTTP date). A missing header is
 * null — never 0, which used to cause an immediate retry.
 */
export function parseRetryAfter(
  header: string | null | undefined,
  now = Date.now(),
): number | null {
  if (header == null || !header.trim()) return null;
  const seconds = Number(header);
  if (Number.isFinite(seconds)) return Math.max(0, seconds) * 1000;
  const date = Date.parse(header);
  return Number.isNaN(date) ? null : Math.max(0, date - now);
}

function retryAfterMs(error: unknown): number | null {
  const value = (error as { retryAfterMs?: unknown } | null)?.retryAfterMs;
  return typeof value === "number" && Number.isFinite(value) ? value : null;
}

export function httpStatusOf(error: unknown): number | null {
  const e = error as {
    status?: unknown;
    statusCode?: unknown;
    info?: { status_code?: unknown };
    response?: { status?: unknown };
  } | null;
  for (const candidate of [
    e?.status,
    e?.statusCode,
    e?.info?.status_code,
    e?.response?.status,
  ]) {
    const n = Number(candidate);
    if (Number.isInteger(n) && n >= 100 && n <= 599) return n;
  }
  return null;
}

export function isRetryable(error: unknown): boolean {
  const status = httpStatusOf(error);
  if (status != null) return status === 408 || status === 429 || status >= 500;
  const message = error instanceof Error ? error.message : String(error);
  // Only structured status phrases ("HTTP 503", "status code 429") and
  // well-known transient network errors; never a bare number in free text.
  return (
    /\b(?:HTTP|status(?:\s+code)?|code)[\s:=]+(?:408|429|5\d\d)\b/i.test(
      message,
    ) ||
    /\b(?:429|50[0234])\s+(?:Too Many Requests|Internal Server Error|Bad Gateway|Service Unavailable|Gateway Time-?out)/i.test(
      message,
    ) ||
    /ECONNRESET|ETIMEDOUT|ECONNREFUSED|EAI_AGAIN|UND_ERR_|fetch failed|socket hang up|network\s+(?:error|request failed)/i.test(
      message,
    )
  );
}

export function errorMessage(error: unknown): string {
  return redactSecrets(error instanceof Error ? error.message : String(error));
}

/**
 * CSV cell encoding. String cells that a spreadsheet would interpret as a
 * formula (= + - @ TAB CR) get a leading apostrophe (OWASP CSV-injection
 * guidance). JSONL files remain the lossless source of truth.
 */
export function csvEscape(value: unknown): string {
  if (value == null) return "";
  let rendered = typeof value === "string" ? value : JSON.stringify(value);
  if (typeof value === "string" && /^[=+\-@\t\r]/.test(rendered))
    rendered = `'${rendered}`;
  return /[",\r\n]/.test(rendered)
    ? `"${rendered.replace(/"/g, '""')}"`
    : rendered;
}

export function toCsv(
  rows: Record<string, unknown>[],
  columns?: string[],
): string {
  const names = columns ?? [
    ...new Set(rows.flatMap((row) => Object.keys(row))),
  ];
  return `${names.map(csvEscape).join(",")}\n${rows
    .map((row) => names.map((name) => csvEscape(row[name])).join(","))
    .join("\n")}${rows.length ? "\n" : ""}`;
}

export function formatTimestamp(milliseconds: number): string {
  const seconds = Math.floor(milliseconds / 1000);
  const h = Math.floor(seconds / 3600);
  const m = Math.floor((seconds % 3600) / 60);
  const s = seconds % 60;
  return [h, m, s].map((part) => String(part).padStart(2, "0")).join(":");
}

/** RFC-4180-style CSV parser (quoted fields, embedded commas/newlines). */
export function parseCsv(content: string): Record<string, string>[] {
  const matrix: string[][] = [];
  let row: string[] = [];
  let field = "";
  let quoted = false;
  for (let index = 0; index < content.length; index++) {
    const character = content[index]!;
    if (character === '"') {
      if (quoted && content[index + 1] === '"') {
        field += '"';
        index++;
      } else quoted = !quoted;
    } else if (character === "," && !quoted) {
      row.push(field);
      field = "";
    } else if (character === "\n" && !quoted) {
      row.push(field.replace(/\r$/, ""));
      if (row.some((value) => value.length)) matrix.push(row);
      row = [];
      field = "";
    } else field += character;
  }
  if (field || row.length) {
    row.push(field);
    matrix.push(row);
  }
  const headers = matrix.shift() ?? [];
  return matrix.map((values) =>
    Object.fromEntries(
      headers.map((header, index) => [header, values[index] ?? ""]),
    ),
  );
}
