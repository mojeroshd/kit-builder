/** Throws unless `id` is a bare 11-character YouTube video ID (path-safe). */
export declare function assertVideoId(id: string): string;
export declare function normalizeVideoInput(input: string): string;
export declare function normalizeInputs(inputs: string[]): string[];
export declare function loadInputFile(path: string): Promise<string[]>;
