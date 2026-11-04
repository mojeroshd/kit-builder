#!/usr/bin/env node
import "dotenv/config";
import { Command, InvalidArgumentError, Option } from "commander";
import { resolve } from "node:path";
import { access, constants, readFile, stat } from "node:fs/promises";
import {
  collect,
  outputExistsComplete,
  type CollectOptions,
} from "./collector.js";
import { createRunId } from "./util.js";
import { createInterface } from "node:readline/promises";
import { APP_VERSION } from "./constants.js";
import { doctor } from "./doctor.js";
import { loadInputFile, normalizeInputs } from "./input.js";
import { validatePackage } from "./validate.js";
import { RunManifestSchema } from "./schemas.js";
import { generateReport } from "./report.js";
import { conciseImportError, importTranscripts } from "./importer.js";
import {
  DEFAULT_HEATMAP_THRESHOLD,
  buildLlmBundle,
  commentInsights,
  heatmapPeaks,
} from "./analysis.js";
import {
  EXIT_TRANSCRIPT_GATE_BLOCKED,
  assertGateAllowsDownstream,
  exitCodeFor,
  formatGateSummary,
  loadTranscriptGate,
  writeTranscriptGate,
  waiveTranscripts,
  type TranscriptGateDocument,
} from "./transcript-gate.js";

function positive(value: string): number {
  const parsed = Number(value);
  if (!Number.isInteger(parsed) || parsed < 1)
    throw new InvalidArgumentError("Expected a positive integer.");
  return parsed;
}

function probability(value: string): number {
  const parsed = Number(value);
  if (!Number.isFinite(parsed) || parsed < 0 || parsed > 1)
    throw new InvalidArgumentError("Expected a number between 0 and 1.");
  return parsed;
}

function choice<T extends string>(allowed: readonly T[]) {
  return (value: string): T => {
    if (!allowed.includes(value as T))
      throw new InvalidArgumentError(`Expected one of: ${allowed.join(", ")}.`);
    return value as T;
  };
}

function language(value: string): string {
  if (!/^[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*$/.test(value))
    throw new InvalidArgumentError(
      "Expected a language code such as en or en-US.",
    );
  return value;
}

async function readableDirectory(path: string): Promise<string> {
  const resolved = resolve(path);
  const details = await stat(resolved).catch(() => null);
  if (!details?.isDirectory())
    throw new Error(`Directory does not exist: ${resolved}`);
  await access(resolved, constants.R_OK);
  return resolved;
}

async function finishCollectLike(
  output: string,
  result: {
    manifest: { run_id: string; status: string };
    gate?: TranscriptGateDocument;
  },
) {
  await generateReport(output);
  const gate = result.gate ?? (await writeTranscriptGate(output));
  console.log(formatGateSummary(gate));
  const validation = await validatePackage(output);
  console.log(
    JSON.stringify(
      {
        run_id: result.manifest.run_id,
        collection_status: result.manifest.status,
        integrity_valid: validation.integrity_valid,
        transcript_gate: gate.gate,
        transcript_coverage: `${gate.covered}/${gate.total_videos}`,
      },
      null,
      2,
    ),
  );
  process.exitCode = exitCodeFor(validation.integrity_valid, gate.gate);
}

async function requireOpenGate(root: string): Promise<boolean> {
  try {
    await assertGateAllowsDownstream(root);
    return true;
  } catch (error: any) {
    console.error(error?.message ?? String(error));
    process.exitCode = error?.exitCode ?? EXIT_TRANSCRIPT_GATE_BLOCKED;
    return false;
  }
}

/** Defaults for manifests written by older versions that lack some options. */
const RESUME_DEFAULTS: Partial<CollectOptions> = {
  transcriptLanguage: "en",
  transcriptFallback: "any",
  comments: "all",
  includeReplies: true,
  relatedLimit: 20,
  delayMs: 1250,
  downloadThumbnails: true,
  downloadStoryboards: false,
  related: true,
  verbose: false,
  includePublicAuthorMetadata: false,
};

const program = new Command()
  .name("yt-audit")
  .description("Read-only public YouTube evidence collector")
  .version(APP_VERSION);

program
  .command("doctor")
  .option(
    "-o, --output <directory>",
    "directory to test",
    "./youtube_audit_source_pack",
  )
  .option("--transcript-dir <directory>", "local transcript directory to check")
  .action(async ({ output, transcriptDir }) => {
    const result = await doctor(
      resolve(output),
      transcriptDir ? resolve(transcriptDir) : undefined,
    );
    console.log(JSON.stringify(result, null, 2));
    process.exitCode = result.ok ? 0 : 1;
  });

program
  .command("collect")
  .argument("[videos...]", "video IDs or URLs")
  .option("-i, --input <file>", "input text file")
  .requiredOption("-o, --output <directory>", "output package directory")
  .option(
    "--transcript-language <language>",
    "preferred transcript language code",
    language,
    "en",
  )
  .option(
    "--transcript-fallback <mode>",
    "any or none",
    choice(["any", "none"] as const),
    "any",
  )
  .option("--transcript-dir <directory>", "local SRT, VTT, or JSON3 directory")
  .option("--no-yt-dlp", "owner-supplied transcript policy; automatic acquisition disabled", false)
  .option(
    "--comments <mode>",
    "all or none",
    choice(["all", "none"] as const),
    "all",
  )
  .option(
    "--top-comment-pages <number>",
    "TOP_COMMENTS page safety limit",
    positive,
  )
  .option(
    "--newest-comment-pages <number>",
    "NEWEST_FIRST page safety limit",
    positive,
  )
  .option(
    "--max-comments <number>",
    "top-level comment limit per sort",
    positive,
  )
  .option("--include-replies", "include reply continuations", true)
  .option("--no-include-replies", "do not collect replies")
  .option("--max-reply-pages <number>", "reply page safety limit", positive)
  .option("--related-limit <number>", "related/watch-next limit", positive, 20)
  .option(
    "--delay-ms <number>",
    "delay between continuation requests",
    positive,
    1250,
  )
  .option("--resume", "resume or reuse completed checkpoints", true)
  .option("--no-resume", "disable resume")
  .option("--refresh", "overwrite completed output", false)
  .option(
    "--download-thumbnails",
    "download highest-resolution thumbnail",
    true,
  )
  .option("--no-download-thumbnails", "do not download thumbnail")
  .option("--download-storyboards", "download storyboard images", false)
  .option("--no-related", "disable related/watch-next items")
  .option(
    "--include-public-author-metadata",
    "include public commenter identity fields",
    false,
  )
  .option("--verbose", "verbose logging", false)
  .action(async (videos: string[], raw) => {
    const output = resolve(raw.output);
    if (
      raw.comments === "none" &&
      (raw.topCommentPages ||
        raw.newestCommentPages ||
        raw.maxComments ||
        raw.maxReplyPages)
    )
      throw new Error(
        "Comment page/limit options cannot be used with --comments none.",
      );
    const transcriptDir = raw.transcriptDir
      ? await readableDirectory(raw.transcriptDir)
      : undefined;
    const supplied = [
      ...videos,
      ...(raw.input ? await loadInputFile(resolve(raw.input)) : []),
    ];
    if (!supplied.length)
      throw new Error("Supply at least one VIDEO_ID/URL or --input file.");
    const ids = normalizeInputs(supplied);
    if ((await outputExistsComplete(output)) && !raw.refresh)
      throw new Error(
        "Output already contains a finalized run. Use --refresh to overwrite it, or use the resume command with that run ID.",
      );
    let runId = createRunId();
    if (raw.resume) {
      try {
        const previous = JSON.parse(
          await readFile(resolve(output, "manifest.json"), "utf8"),
        );
        if (
          previous.status === "running" ||
          previous.status === "interrupted"
        ) {
          const previousIds = new Set<string>(previous.input_video_ids ?? []);
          const same =
            previousIds.size === ids.length &&
            ids.every((id) => previousIds.has(id));
          if (!same)
            throw new Error(
              "Output holds an unfinished run for a different set of videos. Use --refresh to start over, or choose another --output directory.",
            );
          runId = previous.run_id;
        }
      } catch (error) {
        if (error instanceof Error && /unfinished run/.test(error.message))
          throw error;
        // No resumable manifest exists; a new run ID is correct.
      }
    }
    const options: CollectOptions = {
      output,
      transcriptLanguage: raw.transcriptLanguage,
      transcriptFallback: raw.transcriptFallback,
      transcriptDir,
      enableYtDlp: false,
      comments: raw.comments,
      topCommentPages: raw.topCommentPages,
      newestCommentPages: raw.newestCommentPages,
      maxComments: raw.maxComments,
      includeReplies: raw.includeReplies,
      maxReplyPages: raw.maxReplyPages,
      relatedLimit: raw.relatedLimit,
      delayMs: raw.delayMs,
      resume: raw.resume,
      refresh: raw.refresh,
      downloadThumbnails: raw.downloadThumbnails,
      downloadStoryboards: raw.downloadStoryboards,
      related: raw.related,
      verbose: raw.verbose,
      includePublicAuthorMetadata: raw.includePublicAuthorMetadata,
      runId,
    };
    const result = await collect(ids, options);
    await finishCollectLike(output, result);
  });

program
  .command("resume")
  .argument("<run-id>")
  .option(
    "-o, --output <directory>",
    "output package directory",
    "./youtube_audit_source_pack",
  )
  .option("--transcript-dir <directory>", "local SRT, VTT, or JSON3 directory")
  .action(async (runId, raw) => {
    const output = resolve(raw.output);
    const manifest = RunManifestSchema.parse(
      JSON.parse(await readFile(resolve(output, "manifest.json"), "utf8")),
    );
    if (manifest.run_id !== runId)
      throw new Error(`Run ID ${runId} does not match ${manifest.run_id}.`);
    const options = {
      ...RESUME_DEFAULTS,
      ...(manifest.options as Partial<CollectOptions>),
    } as CollectOptions;
    const transcriptDir = raw.transcriptDir
      ? await readableDirectory(raw.transcriptDir)
      : options.transcriptDir;
    const result = await collect(manifest.input_video_ids, {
      ...options,
      output,
      runId,
      transcriptDir,
      resume: true,
      refresh: false,
    });
    await finishCollectLike(output, result);
  });

program
  .command("import-transcripts")
  .argument("<output>", "existing audit source-pack directory")
  .requiredOption(
    "--transcript-dir <directory>",
    "directory containing SRT, VTT, or JSON3 files",
  )
  .action(async (output, raw) => {
    const root = await readableDirectory(output);
    const transcriptDir = await readableDirectory(raw.transcriptDir);
    try {
      const result = await importTranscripts(root, transcriptDir);
      await generateReport(root);
      const gate = await loadTranscriptGate(root);
      console.log(formatGateSummary(gate));
      const validation = await validatePackage(root);
      console.log(
        JSON.stringify(
          {
            ...result,
            collection_status: validation.collection_status,
            integrity_valid: validation.integrity_valid,
            transcript_gate: gate.gate,
            transcript_coverage: `${gate.covered}/${gate.total_videos}`,
          },
          null,
          2,
        ),
      );
      process.exitCode = exitCodeFor(validation.integrity_valid, gate.gate);
    } catch (error) {
      throw conciseImportError(error);
    }
  });

program
  .command("waive-transcripts")
  .requiredOption("--run <run-id>", "run id (must match pack manifest)")
  .requiredOption("-o, --output <directory>", "audit source-pack directory")
  .requiredOption(
    "--videos <ids|all-missing>",
    "comma-separated video IDs or all-missing (never implied)",
  )
  .requiredOption("--operator <name>", "operator name for the waiver record")
  .requiredOption(
    "--reason <text>",
    "explicit reason for continuing without transcripts",
  )
  .action(async (raw) => {
    const root = await readableDirectory(raw.output);
    {
      if (!process.stdin.isTTY)
        throw new Error(
          "Waiving transcripts requires an owner-operated interactive terminal. Agent automation cannot waive transcripts.",
        );
      const rl = createInterface({
        input: process.stdin,
        output: process.stdout,
      });
      const answer = await rl.question(
        `Waive transcripts (${raw.videos}) for run ${raw.run}? Type WAIVE to confirm: `,
      );
      rl.close();
      if (answer.trim() !== "WAIVE") throw new Error("Waiver cancelled.");
    }
    const gate = await waiveTranscripts({
      root,
      runId: raw.run,
      videos: raw.videos,
      operator: raw.operator,
      reason: raw.reason,
    });
    await generateReport(root);
    console.log(formatGateSummary(gate));
    console.log(
      JSON.stringify(
        {
          transcript_gate: gate.gate,
          waiver: gate.waiver,
          transcript_coverage: `${gate.covered}/${gate.total_videos}`,
        },
        null,
        2,
      ),
    );
    process.exitCode =
      gate.gate === "BLOCKED" ? EXIT_TRANSCRIPT_GATE_BLOCKED : 0;
  });

program
  .command("validate")
  .argument("<path>")
  .action(async (path) => {
    const report = await validatePackage(resolve(path));
    console.log(JSON.stringify(report, null, 2));
    process.exitCode = report.integrity_valid ? 0 : 2;
  });

program
  .command("report")
  .argument("<path>")
  .action(async (path) => {
    const root = resolve(path);
    if (!(await requireOpenGate(root))) return;
    console.log(await generateReport(root));
  });

program
  .command("bundle")
  .argument("<video-id>")
  .option(
    "-o, --output <directory>",
    "audit source-pack directory",
    "./youtube_audit_source_pack",
  )
  .option(
    "--top-comments <number>",
    "comments ordered by public likes",
    positive,
    50,
  )
  .addOption(
    new Option(
      "--comment-selection <mode>",
      "likes (legacy default) or stratified 40/30/30 heuristic sample",
    )
      .choices(["likes", "stratified"])
      .default("likes"),
  )
  .option(
    "--heatmap-threshold <number>",
    "minimum replay intensity",
    probability,
    DEFAULT_HEATMAP_THRESHOLD,
  )
  .option("--write <file>", "bundle output path")
  .action(async (videoId, raw) => {
    const root = resolve(raw.output);
    if (!(await requireOpenGate(root))) return;
    const path = await buildLlmBundle(root, videoId, {
      topComments: raw.topComments,
      commentSelection: raw.commentSelection,
      heatmapThreshold: raw.heatmapThreshold,
      path: raw.write ? resolve(raw.write) : undefined,
    });
    console.log(path);
  });

program
  .command("heatmap-peaks")
  .argument("<video-id>")
  .option(
    "-o, --output <directory>",
    "audit source-pack directory",
    "./youtube_audit_source_pack",
  )
  .option(
    "--threshold <number>",
    "minimum replay intensity",
    probability,
    DEFAULT_HEATMAP_THRESHOLD,
  )
  .action(async (videoId, raw) => {
    const root = resolve(raw.output);
    if (!(await requireOpenGate(root))) return;
    console.log(
      JSON.stringify(await heatmapPeaks(root, videoId, raw.threshold), null, 2),
    );
  });

program
  .command("comment-insights")
  .argument("<video-id>")
  .option(
    "-o, --output <directory>",
    "audit source-pack directory",
    "./youtube_audit_source_pack",
  )
  .option("--top <number>", "maximum records per category", positive, 20)
  .action(async (videoId, raw) => {
    const root = resolve(raw.output);
    if (!(await requireOpenGate(root))) return;
    console.log(
      JSON.stringify(await commentInsights(root, videoId, raw.top), null, 2),
    );
  });

program.parseAsync().catch((error) => {
  console.error(error instanceof Error ? error.message : String(error));
  const code = (error as any)?.exitCode;
  process.exitCode = typeof code === "number" ? code : 1;
});
