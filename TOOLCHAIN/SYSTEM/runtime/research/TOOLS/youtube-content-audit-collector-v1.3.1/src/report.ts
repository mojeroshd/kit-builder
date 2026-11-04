import { readFile } from "node:fs/promises";
import { join } from "node:path";
import type { RunManifest } from "./schemas.js";
import { atomicWrite, parseCsv } from "./util.js";
import { buildTranscriptGate, reportHeaderLines } from "./transcript-gate.js";

function cell(value: unknown): string {
  return String(value ?? "")
    .replace(/\|/g, "\\|")
    .replace(/\r?\n/g, " ");
}

export async function generateReport(root: string): Promise<string> {
  const manifest = JSON.parse(
    await readFile(join(root, "manifest.json"), "utf8"),
  ) as RunManifest;
  let rows: Record<string, string>[] = [];
  try {
    rows = parseCsv(
      await readFile(
        join(root, "combined", "collection_completeness.csv"),
        "utf8",
      ),
    );
  } catch {
    // A report can still describe the run manifest when combined CSV is absent.
  }
  const completed = manifest.videos.filter(
    (video) => video.status === "complete",
  ).length;
  const partial = manifest.videos.filter(
    (video) => video.status === "partial",
  ).length;
  const failed = manifest.videos.filter(
    (video) => video.status === "failed",
  ).length;
  // Read-only with respect to transcript_gate.json: the report only reflects it.
  const gate = await buildTranscriptGate(root);
  const gateHeaders = reportHeaderLines(gate);
  const lines = [
    "# YouTube public source collection summary",
    "",
    `- Run ID: \`${manifest.run_id}\``,
    `- Videos requested: ${manifest.input_video_ids.length}`,
    `- Videos completed: ${completed}`,
    `- Videos partially completed: ${partial}`,
    `- Videos failed: ${failed}`,
    ...gateHeaders.map((line) => `- ${line}`),
    "",
    "## Per-video completeness",
    "",
    "| Video | Transcript | Source | Language | Segments | Top pages | Newest pages | Top-level | Replies | Chapters | Public replay heatmap | Stop reason |",
    "|---|---:|---|---|---:|---:|---:|---:|---:|---|---|---|",
  ];
  for (const row of rows) {
    lines.push(
      `| ${[row.video_id, row.transcript_status, row.transcript_source_method || "—", row.transcript_language || "—", row.transcript_segment_count, row.comments_top_pages, row.comments_newest_pages, row.unique_top_level_comments, row.unique_replies, row.chapters_status, row.heatmap_status, row.comments_stop_reason].map(cell).join(" | ")} |`,
    );
  }
  lines.push(
    "",
    "## Interpretation",
    "",
    "- “Continuation exhausted” means the retrieved public continuation chain ended. It does not prove YouTube exposed every existing comment.",
    "- Comment counts are a deduplicated union of TOP_COMMENTS and NEWEST_FIRST observations.",
    "- Related/watch-next results are environment- and session-dependent.",
    "- This is YouTube’s publicly exposed replay/heatmap signal. It is not private audience-retention data.",
    "- Transcript absence is never treated as optional evidence. See transcript_gate.json.",
    "",
  );
  const report = lines.join("\n");
  await atomicWrite(join(root, "run_summary.md"), report);
  return report;
}
