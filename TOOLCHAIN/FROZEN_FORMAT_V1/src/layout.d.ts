export class LimitError extends Error {}
export function measureText(text: string, fontKey: string, fontSize: number, letterSpacing?: number): number;
export function wrapText(text: string, fontKey: string, fontSize: number, maxWidth: number, letterSpacing?: number): string[] | null;
export function fitText(text: string, opts: {fontKey: string; startSize: number; minSize: number; maxWidth: number; maxLines: number; letterSpacing?: number}): {size: number; lines: string[]; width: number; height: number; lineHeight: number};
export function registrationFor(shot: any, elements: any[]): {registration: any[]; registration_residuals: any[]};
export function chartRegistration(shot: any, chartEl: any): {records: any[]; residuals: any[]};
export function assertRegistrationComplete(shotId: string, elements: any[], registration: any[], residuals: any[]): void;
export function assertRegistrationClearance(shotId: string, registration: any[]): void;
export function layoutShot(shot: any, env: {width: number; height: number; fps: number}): {shot_id: string; template: string; elements: any[]};
export function layoutShotList(shotlist: any, env: {width: number; height: number; fps: number}): any[];
