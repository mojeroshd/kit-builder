import { access, constants } from "node:fs/promises";
import { checkWritable } from "./collector.js";
import { YOUTUBEI_VERSION } from "./constants.js";
import { createYouTube, defaultCacheDir } from "./youtube.js";
import { errorMessage } from "./util.js";
import { extractCaptionTracks, getYtDlpVersion } from "./transcript-sources.js";

export interface DoctorResult {
  ok: boolean;
  node_version: string;
  operating_system: string;
  youtubei_version: string;
  configuration_valid: boolean;
  output_directory_writable: boolean;
  cache_available: boolean;
  optional_environment: Record<string, boolean>;
  session_creation: "ok" | "failed";
  yt_dlp: { available: boolean; version: string | null };
  transcript_import_directory: {
    configured: boolean;
    readable: boolean | null;
  };
  transcript_smoke_test: {
    status: "healthy" | "degraded" | "failed";
    caption_tracks_exposed: boolean;
    get_transcript_succeeded: boolean;
    reason: string | null;
  };
  errors: string[];
}

export async function doctor(
  output: string,
  transcriptDir?: string,
): Promise<DoctorResult> {
  const errors: string[] = [];
  const smokeVideoId = process.env.YT_AUDIT_SMOKE_VIDEO_ID || "dQw4w9WgXcQ";
  const timezone = process.env.YT_AUDIT_TIMEZONE ?? "America/New_York";
  let configurationValid = true;
  try {
    new Intl.DateTimeFormat("en-US", { timeZone: timezone });
  } catch {
    configurationValid = false;
    errors.push(`YT_AUDIT_TIMEZONE is not a valid IANA time zone: ${timezone}`);
  }
  let writable = false;
  let cache = false;
  let session: DoctorResult["session_creation"] = "failed";
  let transcriptDirectoryReadable: boolean | null = null;
  const smoke: DoctorResult["transcript_smoke_test"] = {
    status: "failed",
    caption_tracks_exposed: false,
    get_transcript_succeeded: false,
    reason: null,
  };
  const ytDlpVersion = await getYtDlpVersion();
  if (transcriptDir) {
    try {
      await access(transcriptDir, constants.R_OK);
      transcriptDirectoryReadable = true;
    } catch {
      transcriptDirectoryReadable = false;
    }
  }
  try {
    await checkWritable(output);
    writable = true;
  } catch (error) {
    errors.push(
      `Output directory: ${error instanceof Error ? error.message : String(error)}`,
    );
  }
  try {
    const youtube = await createYouTube({ dataDir: output });
    session = "ok";
    await access(defaultCacheDir(output), constants.R_OK | constants.W_OK);
    cache = true;
    try {
      const info = await youtube.getInfo(smokeVideoId);
      smoke.caption_tracks_exposed = extractCaptionTracks(info).length > 0;
      try {
        const transcript = await info.getTranscript();
        smoke.get_transcript_succeeded = Boolean(transcript);
        smoke.status = smoke.caption_tracks_exposed ? "healthy" : "degraded";
      } catch (error) {
        smoke.status = smoke.caption_tracks_exposed ? "degraded" : "failed";
        smoke.reason = errorMessage(error);
      }
    } catch (error) {
      smoke.status = "failed";
      smoke.reason = errorMessage(error);
    }
  } catch (error) {
    errors.push(
      `Session creation: ${error instanceof Error ? error.message : String(error)}`,
    );
  }
  return {
    ok:
      writable &&
      session === "ok" &&
      configurationValid &&
      transcriptDirectoryReadable !== false &&
      smoke.status !== "failed",
    node_version: process.version,
    operating_system: `${process.platform}-${process.arch}`,
    youtubei_version: YOUTUBEI_VERSION,
    configuration_valid: configurationValid,
    output_directory_writable: writable,
    cache_available: cache,
    optional_environment: {
      YOUTUBE_COOKIE: Boolean(process.env.YOUTUBE_COOKIE),
      YOUTUBE_PO_TOKEN: Boolean(process.env.YOUTUBE_PO_TOKEN),
      YOUTUBE_VISITOR_DATA: Boolean(process.env.YOUTUBE_VISITOR_DATA),
      YT_DLP_COOKIE_FILE: Boolean(process.env.YT_DLP_COOKIE_FILE),
    },
    session_creation: session,
    yt_dlp: { available: ytDlpVersion != null, version: ytDlpVersion },
    transcript_import_directory: {
      configured: Boolean(transcriptDir),
      readable: transcriptDirectoryReadable,
    },
    transcript_smoke_test: smoke,
    errors,
  };
}
