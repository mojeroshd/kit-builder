import { describe, expect, it } from "vitest";
import {
  buildTranscriptManifest,
  convertTranscriptSegments,
  selectTranscriptLanguage,
} from "../src/transcript.js";

const provenance = {
  schema_version: "1.0" as const,
  extractor_version: "1",
  youtubei_version: "18.1.0",
  node_version: "v24",
  run_id: "run",
  extraction_timestamp: "2026-01-01T00:00:00.000Z",
  video_id: "gxaEcwIZv9I",
};

describe("transcripts", () => {
  it("honours the preferred language code before anything else", () => {
    expect(
      selectTranscriptLanguage(["English", "Español", "Deutsch"], "es"),
    ).toEqual({ language: "Español", reason: "preferred_language:es" });
    expect(
      selectTranscriptLanguage(["Spanish", "English"], "es").language,
    ).toBe("Spanish");
  });
  it("prefers the label of the already-selected caption track", () => {
    expect(
      selectTranscriptLanguage(
        ["English", "English (auto-generated)"],
        "en",
        "any",
        "English (auto-generated)",
      ),
    ).toEqual({
      language: "English (auto-generated)",
      reason: "selected_caption_track",
    });
  });
  it("selects English labels when English is preferred", () => {
    expect(
      selectTranscriptLanguage(["Deutsch", "English (United States)"], "en")
        .language,
    ).toBe("English (United States)");
  });
  it("uses accurately labelled fallback", () => {
    expect(selectTranscriptLanguage(["Deutsch"], "en", "any").language).toBe(
      "Deutsch",
    );
  });
  it("preserves segments and section headers", () => {
    const info = {
      transcript: {
        content: {
          body: {
            initial_segments: [
              {
                type: "TranscriptSectionHeader",
                start_ms: "0",
                end_ms: "1000",
                snippet: { toString: () => "Intro" },
              },
              {
                type: "TranscriptSegment",
                start_ms: "1000",
                end_ms: "2500",
                snippet: { toString: () => " Um, hello " },
              },
            ],
          },
        },
      },
    };
    const rows = convertTranscriptSegments(info, provenance, "English");
    expect(rows[0]?.segment_type).toBe("section_header");
    expect(rows[1]).toMatchObject({
      text: " Um, hello ",
      start_seconds: 1,
      end_seconds: 2.5,
    });
  });
  it("marks unavailable transcripts", () => {
    expect(
      buildTranscriptManifest(provenance, {
        languages: [],
        selectedLanguage: null,
        selectionReason: null,
        segments: [],
        durationSeconds: 10,
        errors: ["disabled"],
      }).completeness_status,
    ).toBe("unavailable");
  });
});
