// Storytelling registry (owner 2027-01-01). Lists every component
// exported by ./components.ts — adding a component never edits this
// file. See README.md.
import * as components from './components';
import type { StorytellingEntry } from './contract';

export * from './contract';

export const STORYTELLING_REGISTRY: Readonly<Record<string, StorytellingEntry>> =
  Object.freeze(Object.fromEntries(
    Object.values(components as Record<string, StorytellingEntry>).map((e) => [e.id, e]),
  ));

export const storytellingIds = (): string[] => Object.keys(STORYTELLING_REGISTRY).sort();
