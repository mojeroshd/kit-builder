import { readFile } from "node:fs/promises";
const VIDEO_ID = /^[A-Za-z0-9_-]{11}$/;
/** Throws unless `id` is a bare 11-character YouTube video ID (path-safe). */
export function assertVideoId(id) {
    if (!VIDEO_ID.test(id))
        throw new Error(`Invalid video ID "${id}": expected 11 characters from A-Z a-z 0-9 _ -.`);
    return id;
}
export function normalizeVideoInput(input) {
    const value = input.trim();
    if (VIDEO_ID.test(value))
        return value;
    let url;
    try {
        url = new URL(value);
    }
    catch {
        throw new Error(`Invalid YouTube video input: ${input}`);
    }
    const hostname = url.hostname.toLowerCase().replace(/^www\./, "");
    let candidate = null;
    if (hostname === "youtu.be")
        candidate = url.pathname.split("/").filter(Boolean)[0] ?? null;
    if (hostname === "youtube.com" ||
        hostname === "m.youtube.com" ||
        hostname === "music.youtube.com") {
        if (url.pathname === "/watch")
            candidate = url.searchParams.get("v");
        const match = url.pathname.match(/^\/(?:shorts|embed|live)\/([^/?#]+)/);
        if (match)
            candidate = match[1] ?? null;
    }
    if (!candidate || !VIDEO_ID.test(candidate))
        throw new Error(`Invalid YouTube video input: ${input}`);
    return candidate;
}
export function normalizeInputs(inputs) {
    const ids = [];
    const seen = new Map();
    for (const input of inputs) {
        const id = normalizeVideoInput(input);
        if (seen.has(id))
            throw new Error(`Duplicate video input "${input}" resolves to ${id} (already supplied as "${seen.get(id)}")`);
        seen.set(id, input);
        ids.push(id);
    }
    return ids;
}
export async function loadInputFile(path) {
    const lines = (await readFile(path, "utf8"))
        .replace(/^\uFEFF/, "")
        .split(/\r?\n/);
    const inputs = [];
    const errors = [];
    lines.forEach((line, index) => {
        const trimmed = line.trim();
        if (!trimmed || trimmed.startsWith("#"))
            return;
        try {
            normalizeVideoInput(trimmed);
            inputs.push(trimmed);
        }
        catch (error) {
            errors.push(`line ${index + 1}: ${error instanceof Error ? error.message : String(error)}`);
        }
    });
    if (errors.length)
        throw new Error(`Malformed input file:\n${errors.join("\n")}`);
    if (!inputs.length)
        throw new Error("Input file contains no video IDs or URLs.");
    return normalizeInputs(inputs);
}
//# sourceMappingURL=input.js.map