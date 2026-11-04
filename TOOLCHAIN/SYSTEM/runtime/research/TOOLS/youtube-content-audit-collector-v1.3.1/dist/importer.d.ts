export interface ImportTranscriptsResult {
    imported: number;
    video_ids: string[];
}
/**
 * Import operator-supplied transcripts into an existing pack.
 *
 * Two phases so a failure can never leave a half-imported pack:
 *   1. parse + validate every target file in memory (nothing is written);
 *   2. write artefacts, checkpoints, combined files, manifest and gate.
 *
 * Targets: every video whose transcript is missing in the gate (a file is
 * mandatory for those) plus any other video for which an explicitly named
 * `<video_id>[.<lang>].(srt|vtt|json3)` file is supplied (replaces it).
 * Language comes from the `<lang>` filename tag, otherwise `und` — it is never
 * assumed to be English.
 */
export declare function importTranscripts(root: string, transcriptDir: string): Promise<ImportTranscriptsResult>;
export declare function conciseImportError(error: unknown): Error;
