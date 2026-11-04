import { describe, expect, it } from "vitest";
import {
  backoffDelayMs,
  csvEscape,
  isRetryable,
  numOrNull,
  parseCsv,
  parsePublicCount,
  parseRetryAfter,
  sanitize,
  toCsv,
} from "../src/util.js";
import { parseSrt, parseVtt } from "../src/transcript-sources.js";
import { paginate } from "../src/comments.js";
import { assertVideoId } from "../src/input.js";
import {
  languageTagFromImportFile,
  matchImportFilename,
} from "../src/transcript-gate.js";
import { validChapterList } from "../src/collector.js";

describe("parsePublicCount (AUD-015)", () => {
  it.each([
    ["1.2K", 1200],
    ["3,456", 3456],
    ["1.5M views", 1500000],
    ["1 234 views", 1234],
    ["1,2 M", 1200000],
    ["12", 12],
    ["2B", 2e9],
  ])("%s → %s", (raw, expected) =>
    expect(parsePublicCount(raw)).toBe(expected),
  );
  it.each(["2 months ago", "5 bots", "No comments", "", null, "3 weeks ago"])(
    "%s → null",
    (raw) => expect(parsePublicCount(raw)).toBeNull(),
  );
});

describe("numOrNull (AUD-014)", () => {
  it("never turns missing values into 0", () => {
    expect(numOrNull(null)).toBeNull();
    expect(numOrNull(undefined)).toBeNull();
    expect(numOrNull("")).toBeNull();
    expect(numOrNull("abc")).toBeNull();
    expect(numOrNull("42")).toBe(42);
    expect(numOrNull(0)).toBe(0);
  });
});

describe("retry helpers (AUD-014)", () => {
  it("treats a missing Retry-After as null, not 0", () => {
    expect(parseRetryAfter(null)).toBeNull();
    expect(parseRetryAfter("")).toBeNull();
    expect(parseRetryAfter("7")).toBe(7000);
    expect(
      parseRetryAfter(
        "Wed, 21 Oct 2026 07:28:10 GMT",
        Date.parse("2026-10-21T07:28:00Z"),
      ),
    ).toBe(10000);
  });
  it("caps and honours back-off", () => {
    expect(backoffDelayMs(1000, 0)).toBe(1000);
    expect(backoffDelayMs(1000, 20)).toBe(60000);
    expect(backoffDelayMs(1000, 0, 5000)).toBe(5000);
    expect(backoffDelayMs(1000, 0, 9e9)).toBe(60000);
  });
  it("retries structured status codes only", () => {
    expect(isRetryable(Object.assign(new Error("x"), { status: 503 }))).toBe(
      true,
    );
    expect(isRetryable(Object.assign(new Error("x"), { status: 403 }))).toBe(
      false,
    );
    expect(isRetryable(new Error("Request failed with HTTP 429"))).toBe(true);
    expect(isRetryable(new Error("found 512 items in network graph"))).toBe(
      false,
    );
    expect(isRetryable(new Error("socket label mismatch"))).toBe(false);
    expect(isRetryable(new Error("read ECONNRESET"))).toBe(true);
  });
});

describe("CSV safety (AUD-050)", () => {
  it("neutralises spreadsheet formulas in string cells only", () => {
    expect(csvEscape("=HYPERLINK(1)")).toBe("'=HYPERLINK(1)");
    expect(csvEscape("-5 dollars")).toBe("'-5 dollars");
    expect(csvEscape("@x")).toBe("'@x");
    expect(csvEscape(-5)).toBe("-5");
    expect(csvEscape("plain")).toBe("plain");
  });
  it("round-trips quotes, commas and newlines", () => {
    const rows = [{ a: 'he said "hi", ok', b: "line1\nline2" }];
    expect(parseCsv(toCsv(rows))).toEqual(rows);
  });
});

describe("sanitize (AUD-050)", () => {
  it("serialises shared non-circular references and Dates", () => {
    const shared = { x: 1 };
    const out = sanitize({
      a: shared,
      b: shared,
      d: new Date("2026-01-01T00:00:00Z"),
    }) as any;
    expect(out.a).toEqual({ x: 1 });
    expect(out.b).toEqual({ x: 1 });
    expect(out.d).toBe("2026-01-01T00:00:00.000Z");
  });
  it("still breaks real cycles", () => {
    const loop: any = { name: "n" };
    loop.self = loop;
    expect((sanitize(loop) as any).self).toBe("[Circular]");
  });
});

describe("caption parsers (AUD-013)", () => {
  it("keeps cue text that starts with 'Note'", () => {
    const vtt =
      "WEBVTT\n\n00:00:00.000 --> 00:00:02.000\nNote that this matters\n\n00:00:02.000 --> 00:00:04.000\nNotebook time\n";
    expect(parseVtt(vtt).map((c) => c.text)).toEqual([
      "Note that this matters",
      "Notebook time",
    ]);
  });
  it("skips real NOTE blocks", () => {
    const vtt =
      "WEBVTT\n\nNOTE this is a comment\nsecond line\n\n00:00:00.000 --> 00:00:02.000\nHello\n";
    expect(parseVtt(vtt).map((c) => c.text)).toEqual(["Hello"]);
  });
  it("does not crash on absurd numeric entities and keeps plain angle brackets", () => {
    const srt =
      "1\n00:00:00,000 --> 00:00:02,000\nbad &#99999999; ok x <3 y > z <i>it</i>\n";
    expect(parseSrt(srt)[0]!.text).toBe("bad &#99999999; ok x <3 y > z it");
  });
});

describe("pagination (AUD-019)", () => {
  it("does not call two consecutive empty pages a repeated batch", async () => {
    const pages = [
      { ids: [] as string[], more: true },
      { ids: [] as string[], more: false },
    ];
    let i = 0;
    const result = await paginate({
      first: pages[0]!,
      ids: (p) => p.ids,
      hasContinuation: (p) => p.more,
      continuation: async () => pages[++i]!,
      onPage: async () => undefined,
    });
    expect(result.stopReason).toBe("no_continuation_remained");
  });
  it("still detects a genuinely repeated non-empty batch", async () => {
    const page = { ids: ["a"], more: true };
    const result = await paginate({
      first: page,
      ids: (p) => p.ids,
      hasContinuation: (p) => p.more,
      continuation: async () => page,
      onPage: async () => undefined,
    });
    expect(result.stopReason).toBe("repeated_comment_batch_detected");
  });
});

describe("video ID safety (AUD-020)", () => {
  it("rejects path traversal", () => {
    expect(() => assertVideoId("../../etc")).toThrow();
    expect(() => assertVideoId("abc")).toThrow();
    expect(assertVideoId("gxaEcwIZv9I")).toBe("gxaEcwIZv9I");
    expect(assertVideoId("-xaEcwIZv9I")).toBe("-xaEcwIZv9I");
  });
});

describe("import filenames (AUD-010/016)", () => {
  it("matches <id>.<lang>.<ext>, is case-sensitive and extracts the tag", () => {
    expect(matchImportFilename("gxaEcwIZv9I.fa.srt", "gxaEcwIZv9I")).toBe(true);
    expect(matchImportFilename("gxaEcwIZv9I.pt-BR.vtt", "gxaEcwIZv9I")).toBe(
      true,
    );
    expect(matchImportFilename("gxaecwizv9i.en.srt", "gxaEcwIZv9I")).toBe(
      false,
    );
    expect(matchImportFilename("gxaEcwIZv9Ixen.srt", "gxaEcwIZv9I")).toBe(
      false,
    );
    expect(
      languageTagFromImportFile("/x/gxaEcwIZv9I.fa.srt", "gxaEcwIZv9I"),
    ).toBe("fa");
    expect(
      languageTagFromImportFile("/x/gxaEcwIZv9I.srt", "gxaEcwIZv9I"),
    ).toBeNull();
  });
});

describe("chapter validation (AUD-051)", () => {
  it("follows YouTube's chapter rules", () => {
    const c = (...s: number[]) => s.map((start_seconds) => ({ start_seconds }));
    expect(validChapterList(c(0, 30, 90))).toBe(true);
    expect(validChapterList(c(5, 30, 90))).toBe(false);
    expect(validChapterList(c(0, 30))).toBe(false);
    expect(validChapterList(c(0, 5, 90))).toBe(false);
  });
});
