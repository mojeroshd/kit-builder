import { Innertube, UniversalCache, ClientType } from "youtubei.js";
import type { Innertube as InnertubeType } from "youtubei.js";
import { homedir } from "node:os";
import { join } from "node:path";
import { ensureDir } from "./util.js";

export interface SessionConfig {
  dataDir: string;
  timezone?: string;
  generateSessionLocally?: boolean;
}

export async function createYouTube(
  config: SessionConfig,
): Promise<InnertubeType> {
  // Session/visitor data must never live inside the evidence pack that gets
  // zipped and handed to an AI. Default to the OS cache directory.
  const cacheDir = defaultCacheDir(config.dataDir);
  await ensureDir(cacheDir);
  const cache = new UniversalCache(true, cacheDir);
  return Innertube.create({
    lang: "en",
    location: "US",
    timezone:
      config.timezone ?? process.env.YT_AUDIT_TIMEZONE ?? "America/New_York",
    enable_session_cache: true,
    generate_session_locally:
      config.generateSessionLocally ??
      process.env.YT_AUDIT_GENERATE_SESSION_LOCALLY?.toLowerCase() === "true",
    client_type: ClientType.WEB,
    cache,
    cookie: process.env.YOUTUBE_COOKIE || undefined,
    po_token: process.env.YOUTUBE_PO_TOKEN || undefined,
    visitor_data: process.env.YOUTUBE_VISITOR_DATA || undefined,
  });
}

export function defaultCacheDir(_packDir?: string): string {
  if (process.env.YT_AUDIT_CACHE_DIR) return process.env.YT_AUDIT_CACHE_DIR;
  const base =
    process.platform === "win32"
      ? (process.env.LOCALAPPDATA ?? join(homedir(), "AppData", "Local"))
      : (process.env.XDG_CACHE_HOME ?? join(homedir(), ".cache"));
  return join(base, "yt-audit-cache");
}
