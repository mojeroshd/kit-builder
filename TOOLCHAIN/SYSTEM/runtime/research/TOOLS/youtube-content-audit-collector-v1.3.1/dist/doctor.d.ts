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
    yt_dlp: {
        available: boolean;
        version: string | null;
    };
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
export declare function doctor(output: string, transcriptDir?: string): Promise<DoctorResult>;
