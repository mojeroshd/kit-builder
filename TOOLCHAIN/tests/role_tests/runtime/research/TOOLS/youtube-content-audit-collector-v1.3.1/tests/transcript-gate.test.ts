import { mkdtemp, mkdir, writeFile, readFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import {
  assertGateAllowsDownstream,
  buildTranscriptGate,
  EXIT_TRANSCRIPT_GATE_BLOCKED,
  formatGateSummary,
  matchImportFilename,
  reportHeaderLines,
  waiveTranscripts,
  writeTranscriptGate,
} from "../src/transcript-gate.js";
import { importTranscripts } from "../src/importer.js";
import { generateReport } from "../src/report.js";
import { HEATMAP_NOTICE, SCHEMA_VERSION } from "../src/constants.js";

async function seedPack(
  root: string,
  runId: string,
  videos: Array<{
    id: string;
    transcript?: "missing" | "complete" | "imported";
  }>,
) {
  await mkdir(join(root, "combined"), { recursive: true });
  await mkdir(join(root, "waivers"), { recursive: true });
  const ids = videos.map((v) => v.id);
  const manifest = {
    schema_version: SCHEMA_VERSION,
    extractor: { name: "youtube-content-audit-collector", version: "1.3.1" },
    youtubei: { version: "18.1.0", git_commit: null },
    node_version: process.version,
    platform: "test",
    run_id: runId,
    started_at: "2026-10-09T00:00:00.000Z",
    completed_at: "2026-10-09T00:01:00.000Z",
    input_video_ids: ids,
    options: { transcriptLanguage: "en" },
    status: "partial",
    videos: ids.map((video_id) => ({
      video_id,
      status: "partial",
      warnings: [],
      errors: 0,
    })),
    heatmap_notice: HEATMAP_NOTICE,
  };
  await writeFile(
    join(root, "manifest.json"),
    JSON.stringify(manifest, null, 2),
  );
  const completeness: any[] = [];
  for (const v of videos) {
    const vd = join(root, "videos", v.id);
    await mkdir(vd, { recursive: true });
    await mkdir(join(root, "checkpoints", runId, v.id), { recursive: true });
    await writeFile(
      join(vd, "metadata.json"),
      JSON.stringify({
        schema_version: SCHEMA_VERSION,
        extractor_version: "1.3.1",
        youtubei_version: "18.1.0",
        node_version: process.version,
        run_id: runId,
        extraction_timestamp: "2026-10-09T00:00:00.000Z",
        video_id: v.id,
        canonical_url: `https://www.youtube.com/watch?v=${v.id}`,
        title: `Title ${v.id}`,
        author: "x",
        channel_id: null,
        channel_url: null,
        subscriber_count_raw: null,
        description: null,
        publication_date_raw: null,
        relative_publication_date: null,
        duration_seconds: 10,
        view_count: 1,
        like_count: 1,
        comment_count_raw: null,
        comment_count_numeric: 0,
        keywords: [],
        category: null,
        default_audio_language: "en",
        caption_languages: [],
        thumbnails: [],
        selected_thumbnail: null,
        flags: {
          is_live: false,
          is_upcoming: false,
          is_private: false,
          is_unlisted: false,
        },
        playability_status: null,
        age_restricted: false,
        badges: [],
        merchandise_present: false,
        playlist_context: null,
        source_method: "Innertube.getInfo",
        warnings: [],
        may_be_incomplete: false,
      }),
    );
    await writeFile(join(vd, "captions.json"), JSON.stringify({ tracks: [] }));
    await writeFile(join(vd, "errors.json"), JSON.stringify([]));
    const mode = v.transcript ?? "missing";
    if (mode === "missing") {
      await writeFile(
        join(vd, "transcript_manifest.json"),
        JSON.stringify({
          schema_version: SCHEMA_VERSION,
          extractor_version: "1.3.1",
          youtubei_version: "18.1.0",
          node_version: process.version,
          run_id: runId,
          extraction_timestamp: "2026-10-09T00:00:00.000Z",
          video_id: v.id,
          available_languages: [],
          selected_language: null,
          language_code: null,
          selection_reason: null,
          is_auto_generated: null,
          asr_status_determinable: false,
          segment_count: 0,
          first_timestamp_ms: null,
          last_timestamp_ms: null,
          coverage_ratio: null,
          empty_segment_count: 0,
          missing_segment_count: 0,
          extraction_errors: ["No captions: bot check"],
          completeness_status: "unavailable",
          source_method: "VideoInfo.getTranscript",
          primary_method_error: "Sign in to confirm you are not a bot",
          fallback_attempts: [],
          warnings: [],
        }),
      );
      completeness.push({
        schema_version: SCHEMA_VERSION,
        video_id: v.id,
        metadata_status: "complete",
        transcript_status: "unavailable",
        transcript_language: null,
        transcript_segment_count: 0,
        transcript_source_method: null,
        comments_top_pages: 0,
        comments_newest_pages: 0,
        unique_top_level_comments: 0,
        unique_replies: 0,
        displayed_comment_count: 0,
        comments_complete: true,
        comments_stop_reason: "n/a",
        chapters_status: "unavailable",
        heatmap_status: "unavailable",
        thumbnail_status: "skipped",
        related_status: "skipped",
        warning_count: 1,
        error_count: 0,
      });
    } else {
      await writeFile(
        join(vd, "transcript_manifest.json"),
        JSON.stringify({
          schema_version: SCHEMA_VERSION,
          extractor_version: "1.3.1",
          youtubei_version: "18.1.0",
          node_version: process.version,
          run_id: runId,
          extraction_timestamp: "2026-10-09T00:00:00.000Z",
          video_id: v.id,
          available_languages: ["en"],
          selected_language: "English",
          language_code: "en",
          selection_reason: "test",
          is_auto_generated: false,
          asr_status_determinable: true,
          segment_count: 1,
          first_timestamp_ms: 0,
          last_timestamp_ms: 1000,
          coverage_ratio: 1,
          empty_segment_count: 0,
          missing_segment_count: 0,
          extraction_errors: [],
          completeness_status: "complete",
          source_method:
            mode === "imported"
              ? "local_vtt_import"
              : "VideoInfo.getTranscript",
          primary_method_error: null,
          fallback_attempts: [],
          warnings: [],
        }),
      );
      await writeFile(
        join(vd, "transcript.json"),
        JSON.stringify([
          {
            schema_version: SCHEMA_VERSION,
            extractor_version: "1.3.1",
            youtubei_version: "18.1.0",
            node_version: process.version,
            run_id: runId,
            extraction_timestamp: "2026-10-09T00:00:00.000Z",
            video_id: v.id,
            selected_language: "English",
            language_code: "en",
            is_auto_generated: false,
            segment_index: 0,
            start_ms: 0,
            end_ms: 1000,
            start_seconds: 0,
            end_seconds: 1,
            text: "Hello",
            segment_type: "transcript_segment",
          },
        ]),
      );
      await writeFile(join(vd, "transcript.jsonl"), "{}\n");
      await writeFile(join(vd, "transcript.txt"), "Hello\n");
      completeness.push({
        schema_version: SCHEMA_VERSION,
        video_id: v.id,
        metadata_status: "complete",
        transcript_status: mode === "imported" ? "imported" : "complete",
        transcript_language: "English",
        transcript_segment_count: 1,
        transcript_source_method:
          mode === "imported" ? "local_vtt_import" : "VideoInfo.getTranscript",
        comments_top_pages: 0,
        comments_newest_pages: 0,
        unique_top_level_comments: 0,
        unique_replies: 0,
        displayed_comment_count: 0,
        comments_complete: true,
        comments_stop_reason: "n/a",
        chapters_status: "unavailable",
        heatmap_status: "unavailable",
        thumbnail_status: "skipped",
        related_status: "skipped",
        warning_count: 0,
        error_count: 0,
      });
      if (mode === "imported") {
        await writeFile(
          join(root, "checkpoints", runId, v.id, "video-complete.json"),
          JSON.stringify({
            completeness: completeness.at(-1),
            transcript_imported: true,
          }),
        );
      }
    }
  }
  const header =
    "schema_version,video_id,metadata_status,transcript_status,transcript_language,transcript_segment_count,transcript_source_method,comments_top_pages,comments_newest_pages,unique_top_level_comments,unique_replies,displayed_comment_count,comments_complete,comments_stop_reason,chapters_status,heatmap_status,thumbnail_status,related_status,warning_count,error_count\n";
  const rows = completeness
    .map(
      (r) =>
        `${r.schema_version},${r.video_id},${r.metadata_status},${r.transcript_status},${r.transcript_language ?? ""},${r.transcript_segment_count},${r.transcript_source_method ?? ""},0,0,0,0,0,true,n/a,unavailable,unavailable,skipped,skipped,0,0`,
    )
    .join("\n");
  await writeFile(
    join(root, "combined", "collection_completeness.csv"),
    header + rows + "\n",
  );
}

describe("transcript gate", () => {
  it("matchImportFilename accepts video_id.lang.vtt", () => {
    expect(matchImportFilename("dQw4w9WgXcQ.en.vtt", "dQw4w9WgXcQ")).toBe(true);
    expect(matchImportFilename("dQw4w9WgXcQ.vtt", "dQw4w9WgXcQ")).toBe(true);
    expect(matchImportFilename("other.en.vtt", "dQw4w9WgXcQ")).toBe(false);
  });

  it("blocked run writes gate json and summary", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-block-"));
    const runId = "run-block-1";
    await seedPack(root, runId, [
      { id: "AAAAAAAAAAA", transcript: "missing" },
      { id: "BBBBBBBBBBB", transcript: "complete" },
    ]);
    const gate = await writeTranscriptGate(root);
    expect(gate.gate).toBe("BLOCKED");
    expect(gate.covered).toBe(1);
    expect(gate.total_videos).toBe(2);
    expect(gate.missing.map((m) => m.video_id)).toEqual(["AAAAAAAAAAA"]);
    expect(gate.missing[0]!.status).toBe("bot_wall");
    const raw = JSON.parse(
      await readFile(join(root, "transcript_gate.json"), "utf8"),
    );
    expect(raw.gate).toBe("BLOCKED");
    const summary = formatGateSummary(gate);
    expect(summary).toContain("TRANSCRIPT GATE: BLOCKED");
    expect(summary).toContain("AAAAAAAAAAA");
    expect(summary).toContain(String(EXIT_TRANSCRIPT_GATE_BLOCKED));
  });

  it("downstream refuses while blocked", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-down-"));
    await seedPack(root, "run-down-1", [
      { id: "CCCCCCCCCCC", transcript: "missing" },
    ]);
    await writeTranscriptGate(root);
    await expect(assertGateAllowsDownstream(root)).rejects.toMatchObject({
      exitCode: EXIT_TRANSCRIPT_GATE_BLOCKED,
    });
  });

  it("import full clears gate to COMPLETE", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-imp-"));
    const runId = "run-imp-1";
    const vid = "DDDDDDDDDDD";
    await seedPack(root, runId, [{ id: vid, transcript: "missing" }]);
    await writeTranscriptGate(root);
    const tdir = await mkdtemp(join(tmpdir(), "tg-vtt-"));
    await writeFile(
      join(tdir, `${vid}.en.vtt`),
      "WEBVTT\n\n00:00.000 --> 00:01.000\nHello world\n",
    );
    const result = await importTranscripts(root, tdir);
    expect(result.imported).toBe(1);
    const gate = await buildTranscriptGate(root);
    expect(gate.gate).toBe("COMPLETE");
    expect(gate.covered).toBe(1);
  });

  it("import partial leaves gate BLOCKED", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-part-"));
    const runId = "run-part-1";
    const a = "EEEEEEEEEEE";
    const b = "FFFFFFFFFFF";
    await seedPack(root, runId, [
      { id: a, transcript: "missing" },
      { id: b, transcript: "missing" },
    ]);
    await writeTranscriptGate(root);
    const tdir = await mkdtemp(join(tmpdir(), "tg-vtt2-"));
    await writeFile(
      join(tdir, `${a}.en.vtt`),
      "WEBVTT\n\n00:00.000 --> 00:01.000\nOnly A\n",
    );
    // import only has file for A; importer throws on B missing
    await expect(importTranscripts(root, tdir)).rejects.toThrow(/FFFFFFFFFFF/);
    // Atomic: nothing was written for A either, and the gate stays BLOCKED.
    const gate = await buildTranscriptGate(root);
    expect(gate.gate).toBe("BLOCKED");
    expect(gate.missing.map((m) => m.video_id).sort()).toEqual([a, b].sort());
  });

  it("waiver for specific IDs only; wrong run rejected", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-wav-"));
    const runId = "run-wav-1";
    await seedPack(root, runId, [
      { id: "GGGGGGGGGGG", transcript: "missing" },
      { id: "HHHHHHHHHHH", transcript: "missing" },
    ]);
    await writeTranscriptGate(root);
    await expect(
      waiveTranscripts({
        root,
        runId,
        videos: "GGGGGGGGGGG",
        operator: "op",
        reason: "partial waiver attempt",
      }),
    ).rejects.toThrow(/Still missing/);
    const gate = await waiveTranscripts({
      root,
      runId,
      videos: "all-missing",
      operator: "op",
      reason: "bot wall temporary",
    });
    expect(gate.gate).toBe("WAIVED");
    expect(gate.waiver?.videos.sort()).toEqual(
      ["GGGGGGGGGGG", "HHHHHHHHHHH"].sort(),
    );
    await expect(
      waiveTranscripts({
        root,
        runId: "other-run",
        videos: "all-missing",
        operator: "op",
        reason: "no reason given here",
      }),
    ).rejects.toThrow(/never carry across runs|Run ID mismatch/);
  });

  it("report header lines present", async () => {
    const root = await mkdtemp(join(tmpdir(), "tg-rep-"));
    await seedPack(root, "run-rep-1", [
      { id: "IIIIIIIIIII", transcript: "complete" },
    ]);
    const report = await generateReport(root);
    expect(report).toMatch(/Transcript coverage: 1\/1/);
    expect(report).toMatch(/Transcript gate: COMPLETE/);
    const gate = await writeTranscriptGate(root);
    expect(reportHeaderLines(gate)[1]).toBe("Transcript gate: COMPLETE");
  });

  it("emits contract-exact review and waiver grammars", () => {
    const waived: any = {
      gate: "WAIVED",
      covered: 2,
      total_videos: 4,
      needs_review: ["REVIEW00001", "REVIEW00002"],
      waiver: {
        waiver_id: "waiver-7",
        operator: "operator",
        timestamp: "2026-10-09T12:34:56.000Z",
        reason: "approved",
        videos: ["WAIVED00001", "WAIVED00002"],
        run_id: "run-1",
      },
    };
    expect(reportHeaderLines(waived)).toEqual([
      "Transcript coverage: 2/4",
      "Transcript gate: WAIVED (waiver-7, 2026-10-09, WAIVED00001,WAIVED00002)",
      "Transcript review: 2 need review (REVIEW00001,REVIEW00002)",
    ]);
    const complete = { ...waived, gate: "COMPLETE", waiver: null };
    expect(reportHeaderLines(complete)[2]).toMatch(
      /^Transcript review: 2 need review \(REVIEW00001,REVIEW00002\)$/,
    );
  });
});
