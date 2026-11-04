export interface ValidationIssue {
    severity: "error" | "warning";
    file: string;
    message: string;
}
export interface ValidationReport {
    valid: boolean;
    integrity_valid: boolean;
    collection_status: "completed" | "partial" | "interrupted" | "failed" | "unknown";
    validated_at: string;
    path: string;
    files_checked: number;
    issues: ValidationIssue[];
}
export declare function validatePackage(root: string, writeReport?: boolean): Promise<ValidationReport>;
