import type { Innertube as InnertubeType } from "youtubei.js";
export interface SessionConfig {
    dataDir: string;
    timezone?: string;
    generateSessionLocally?: boolean;
}
export declare function createYouTube(config: SessionConfig): Promise<InnertubeType>;
export declare function defaultCacheDir(_packDir?: string): string;
