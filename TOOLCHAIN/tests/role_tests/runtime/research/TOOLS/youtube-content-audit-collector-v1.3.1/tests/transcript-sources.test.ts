import { afterEach, describe, expect, it, vi } from "vitest";
import {
  acquireTranscript,
  fetchTimedText,
  parseJson3,
  parseSrt,
  parseTimedText,
  parseVtt,
  selectCaptionTrack,
} from "../src/transcript-sources.js";

const provenance = {
  schema_version: "1.0" as const,
  extractor_version: "1.1.0",
  youtubei_version: "18.1.0",
  node_version: "v24",
  run_id: "run",
  extraction_timestamp: "2026-01-01T00:00:00.000Z",
  video_id: "gxaEcwIZv9I",
};

const json3 = JSON.stringify({
  events: [
    { tStartMs: 0, dDurationMs: 1200, segs: [{ utf8: "Hello &amp; hi" }] },
    { tStartMs: 1200, dDurationMs: 800, segs: [{ utf8: "world" }] },
  ],
});

afterEach(() => {
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
});

describe("caption parsers and selection", () => {
  it("prefers a manual language-code match over ASR", () => {
    const selected = selectCaptionTrack(
      [
        {
          language_code: "en",
          name: "English (auto-generated)",
          kind: "asr",
          is_auto_generated: true,
        },
        {
          language_code: "en-US",
          name: "English (United States)",
          kind: null,
          is_auto_generated: false,
        },
      ],
      "en",
      "any",
    );
    expect(selected.track?.name).toBe("English (United States)");
  });

  it("parses SRT, VTT, JSON3, srv3, and original XML", () => {
    expect(
      parseSrt("1\n00:00:00,000 --> 00:00:01,000\nA &amp; B\n"),
    ).toMatchObject([{ startMs: 0, endMs: 1000, text: "A & B" }]);
    expect(parseVtt("WEBVTT\n\n00:00.000 --> 00:01.000\nHello\n")).toHaveLength(
      1,
    );
    expect(parseJson3(json3)).toHaveLength(2);
    expect(
      parseTimedText('<transcript><p t="0" d="900">Hi</p></transcript>'),
    ).toHaveLength(1);
    expect(
      parseTimedText(
        '<transcript><text start="0.5" dur="1.25">Hi</text></transcript>',
      ),
    ).toMatchObject([{ startMs: 500, endMs: 1750 }]);
  });
});

describe("layered acquisition and retries", () => {
  it("uses getTranscript when it succeeds", async () => {
    const info = {
      captions: { caption_tracks: [] },
      getTranscript: vi.fn(async () => ({
        languages: ["English"],
        selectedLanguage: "English",
        transcript: {
          content: {
            body: {
              initial_segments: [
                {
                  type: "TranscriptSegment",
                  start_ms: "0",
                  end_ms: "1000",
                  snippet: "primary",
                },
              ],
            },
          },
        },
      })),
    };
    const result = await acquireTranscript(info, provenance, 1, "Title", {
      preferredLanguage: "en",
      fallback: "any",
      enableYtDlp: false,
    });
    expect(result.manifest.source_method).toBe("VideoInfo.getTranscript");
    expect(result.segments).toHaveLength(1);
  });

  it("falls back from HTTP 400 to timedtext JSON3", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response(json3, { status: 200 })),
    );
    const info = {
      captions: {
        caption_tracks: [
          {
            base_url:
              "https://www.youtube.com/api/timedtext?v=abc&signature=secret",
            language_code: "en",
            name: "English (auto-generated)",
            kind: "asr",
          },
        ],
      },
      getTranscript: vi.fn(async () => {
        throw new Error("failed with status code 400");
      }),
    };
    const result = await acquireTranscript(info, provenance, 2, "Title", {
      preferredLanguage: "en",
      fallback: "any",
      enableYtDlp: false,
    });
    expect(result.manifest.source_method).toBe("caption_track_timedtext");
    expect(result.manifest.primary_method_error).toContain("400");
    expect(result.segments).toHaveLength(2);
    expect(JSON.stringify(result.manifest)).not.toContain("signature=secret");
  });

  it("rejects empty and malformed successful responses", async () => {
    vi.stubGlobal(
      "fetch",
      vi.fn(async () => new Response("", { status: 200 })),
    );
    await expect(
      fetchTimedText(
        {
          base_url: "https://example.test/timedtext?v=x",
          language_code: "en",
          name: "English",
          kind: null,
          is_auto_generated: false,
        },
        { preferredLanguage: "en", fallback: "any", retryCount: 0 },
      ),
    ).rejects.toThrow(/formats failed/);
    expect(() => parseJson3("{bad")).toThrow(/malformed/);
    expect(() => parseTimedText("<transcript>bad</transcript>")).toThrow(
      /no parseable cues/,
    );
  });

  it.each([429, 500])("retries transient HTTP %s", async (status) => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(new Response("busy", { status }))
      .mockResolvedValueOnce(new Response(json3, { status: 200 }));
    vi.stubGlobal("fetch", fetchMock);
    const result = await fetchTimedText(
      {
        base_url: "https://example.test/timedtext?v=x",
        language_code: "en",
        name: "English",
        kind: null,
        is_auto_generated: false,
      },
      {
        preferredLanguage: "en",
        fallback: "any",
        retryCount: 1,
        retryDelayMs: 1,
      },
    );
    expect(result.cues).toHaveLength(2);
    expect(fetchMock).toHaveBeenCalledTimes(2);
  });

  it("does not retry a permanent HTTP 400 within each format", async () => {
    const fetchMock = vi.fn(async () => new Response("bad", { status: 400 }));
    vi.stubGlobal("fetch", fetchMock);
    await expect(
      fetchTimedText(
        {
          base_url: "https://example.test/timedtext?v=x",
          language_code: "en",
          name: "English",
          kind: null,
          is_auto_generated: false,
        },
        {
          preferredLanguage: "en",
          fallback: "any",
          retryCount: 3,
          retryDelayMs: 1,
        },
      ),
    ).rejects.toThrow();
    expect(fetchMock).toHaveBeenCalledTimes(3);
  });
});
