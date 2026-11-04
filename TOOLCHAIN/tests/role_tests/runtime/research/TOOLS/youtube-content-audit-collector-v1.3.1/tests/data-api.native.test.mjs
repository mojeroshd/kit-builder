import { URL } from "node:url";
import { Buffer } from "node:buffer";
/** Offline regression path, runnable with Node >=24 without dev dependencies. */
import assert from "node:assert/strict";
import { test } from "node:test";
import { mkdtemp, readFile, writeFile, rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { stripTypeScriptTypes } from "node:module";
import { createHash } from "node:crypto";
import { normalizeDataApiMetadata } from "../dist/data-api.js";
import { VideoMetadataSchema } from "../dist/schemas.js";
import { importTranscripts } from "../dist/importer.js";
import { validatePackage } from "../dist/validate.js";
import { buildTranscriptGate } from "../dist/transcript-gate.js";

let networkAttempts = 0;
globalThis.fetch = async () => {
  networkAttempts++;
  throw new Error("Network forbidden in offline tests");
};
const id = "gxaEcwIZv9I";
const at = "2026-01-01T00:00:00Z";
const context = {
  videoId: id,
  runId: "offline-api-test",
  normalizedAt: "2026-10-18T00:00:00Z",
};
const video = () => ({
  fetched_at: at,
  item: {
    kind: "youtube#video",
    id,
    snippet: {
      title: "Test fixture only",
      channelId: "UCfixture",
      liveBroadcastContent: "none",
    },
    contentDetails: { duration: "PT10S" },
    statistics: { viewCount: "123", commentCount: "0" },
  },
});
const channel = () => ({
  fetched_at: at,
  item: {
    kind: "youtube#channel",
    id: "UCfixture",
    statistics: { subscriberCount: "20" },
  },
});
const normalize = (v = video(), c) =>
  normalizeDataApiMetadata(
    JSON.stringify(v),
    context,
    c === undefined ? undefined : JSON.stringify(c),
  );

// Test-only helper is converted in memory; no installed/compiler dependencies.
const helperSource = await readFile(
  new URL("./helpers/pack.ts", import.meta.url),
  "utf8",
);
const helperJs = stripTypeScriptTypes(helperSource).replace(
  /(["'])\.\.\/\.\.\/src\/([^"']+)\1/g,
  (_, quote, path) =>
    `${quote}${new URL(`../dist/${path}`, import.meta.url).href}${quote}`,
);
const { buildFixturePack } = await import(
  `data:text/javascript;base64,${Buffer.from(helperJs).toString("base64")}`
);

test("official snapshots preserve original observation and exact byte digests", () => {
  const bytes = JSON.stringify(video(), null, 2);
  const result = normalizeDataApiMetadata(
    bytes,
    context,
    JSON.stringify(channel()),
  );
  assert.equal(result.source_method, "YouTubeDataAPI.v3.videos.list");
  assert.equal(result.api_provenance.videos_list.observed_at, at);
  assert.equal(
    result.api_provenance.videos_list.snapshot_sha256,
    createHash("sha256").update(bytes).digest("hex"),
  );
  assert.equal(result.extraction_timestamp, context.normalizedAt);
  assert.equal(result.subscriber_count_raw, "20");
  assert.equal(result.duration_seconds, 10);
  assert.equal(result.view_count, 123);
  assert.equal(result.comment_count_numeric, 0);
  assert.equal(result.merchandise_present, null);
  assert.equal(result.playability_status, null);
  assert.equal(result.may_be_incomplete, true);
});
test("missing counters remain null, not zero; hidden subscribers remain unknown", () => {
  const v = video();
  delete v.item.statistics;
  const c = channel();
  c.item.statistics.hiddenSubscriberCount = true;
  const result = normalize(v, c);
  assert.equal(result.view_count, null);
  assert.equal(result.comment_count_numeric, null);
  assert.equal(result.subscriber_count_raw, null);
  assert.equal(normalize().subscriber_count_raw, null);
});
test("invalid IDs, dates, counters, durations and channel associations fail fast", () => {
  const cases = [
    (v) => {
      v.item.id = "wrongwrongx";
    },
    (v) => {
      v.fetched_at = "yesterday";
    },
    (v) => {
      v.item.statistics.viewCount = "-1";
    },
    (v) => {
      v.item.statistics.viewCount = "9007199254740993";
    },
    (v) => {
      v.item.contentDetails.duration = "not-a-duration";
    },
    (v) => {
      v.item.contentDetails.duration = "PT";
    },
  ];
  for (const mutate of cases) {
    const v = video();
    mutate(v);
    assert.throws(() => normalize(v));
  }
  const c = channel();
  c.item.id = "UCother";
  assert.throws(() => normalize(video(), c), /channel ID/);
});
test("schema requires provenance, rejects source relabelling and unproven completeness", () => {
  const metadata = normalize();
  assert.equal(VideoMetadataSchema.safeParse(metadata).success, true);
  for (const bad of [
    { ...metadata, api_provenance: undefined },
    {
      ...metadata,
      api_provenance: {
        videos_list: { observed_at: at, snapshot_sha256: "fake" },
      },
    },
    { ...metadata, source_method: "Innertube.getInfo" },
    { ...metadata, may_be_incomplete: false },
    { ...metadata, subscriber_count_raw: "1000" },
  ])
    assert.equal(VideoMetadataSchema.safeParse(bad).success, false);
});
test("native importer and validator accept both legacy and official-API provenance", async () => {
  const root = await mkdtemp(join(tmpdir(), "api-import-"));
  try {
    await buildFixturePack(root, context.runId, [id]);
    const metadataPath = join(root, "videos", id, "metadata.json");
    const old = JSON.parse(await readFile(metadataPath, "utf8"));
    assert.equal(VideoMetadataSchema.safeParse(old).success, true);
    await writeFile(metadataPath, JSON.stringify(normalize()));
    const captions = join(root, "captions-import");
    const { mkdir } = await import("node:fs/promises");
    await mkdir(captions);
    await writeFile(
      join(captions, `${id}.en.srt`),
      "1\n00:00:00,000 --> 00:00:10,000\nFixture text only.\n",
    );
    assert.equal((await importTranscripts(root, captions)).imported, 1);
    assert.equal((await validatePackage(root)).integrity_valid, true);
    const gate = await buildTranscriptGate(root);
    assert.equal(gate.gate, "COMPLETE");
    assert.equal(gate.covered, 1);
    // Retain a protection: an overlong transcript must NOT validate cleanly.
    await writeFile(
      join(captions, `${id}.en.srt`),
      "1\n00:00:00,000 --> 00:00:20,000\nOverlong fixture.\n",
    );
    await importTranscripts(root, captions);
    assert.equal((await validatePackage(root)).integrity_valid, false);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
  assert.equal(networkAttempts, 0);
});

test("CSV formula escaping must not hide a legitimate hyphen-leading video ID", async () => {
  const root = await mkdtemp(join(tmpdir(), "hyphen-id-"));
  try {
    await buildFixturePack(root, "hyphen-test", ["-CN7P-uyd2M"]);
    const csv = await readFile(
      join(root, "combined", "collection_completeness.csv"),
      "utf8",
    );
    assert.match(csv, /'-CN7P-uyd2M/); // Spreadsheet safety stays enabled.
    assert.equal((await validatePackage(root)).integrity_valid, true);
  } finally {
    await rm(root, { recursive: true, force: true });
  }
  assert.equal(networkAttempts, 0);
});
