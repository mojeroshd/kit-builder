import { describe, expect, it } from "vitest";
import { createYouTube } from "../src/youtube.js";

describe.skipIf(process.env.RUN_LIVE_SMOKE !== "1")(
  "live public smoke test",
  () => {
    it("loads one public video without authentication", async () => {
      const youtube = await createYouTube({ dataDir: ".smoke-data" });
      const info = await youtube.getInfo("dQw4w9WgXcQ");
      expect(info.basic_info.id).toBe("dQw4w9WgXcQ");
    }, 60_000);
  },
);
