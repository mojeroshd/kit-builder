export class LimitError extends Error {}
export function measureText(text: string, fontKey: string, fontSize: number, letterSpacing?: number): number;
export function wrapText(text: string, fontKey: string, fontSize: number, maxWidth: number, letterSpacing?: number): string[] | null;
export function fitText(text: string, opts: {fontKey: string; startSize: number; minSize: number; maxWidth: number; maxLines: number; letterSpacing?: number}): {size: number; lines: string[]; width: number; height: number; lineHeight: number};
export function layoutShot(shot: any, env: {width: number; height: number; fps: number}): {shot_id: string; template: string; elements: any[]};
export function layoutShotList(shotlist: any, env: {width: number; height: number; fps: number}): any[];
