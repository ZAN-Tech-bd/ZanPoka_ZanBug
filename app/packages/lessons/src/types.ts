/** Mats and lesson packs. Source: docs/ROBOT-APP-CONTRACT.md v0.2, sections 6 to 8. */

export type Heading = 0 | 90 | 180 | 270;

export interface TwoLanguages {
  bn: string;
  en: string;
}

export interface MatCell {
  x: number;
  y: number;
  label: string;
  pic?: string;
  /** sound file names, played in order; 0 to 4 */
  say: string[];
}

export interface MatTask {
  ask: string;
  goal: { x: number; y: number };
}

/** map.json */
export interface MatMap {
  mat: string;
  ver: number;
  title: TwoLanguages;
  cols: number;
  rows: number;
  start: { x: number; y: number; h: Heading };
  cells: MatCell[];
  tasks: MatTask[];
}

export interface PackFile {
  name: string;
  size: number;
  sha256: string;
}

/** pack.json */
export interface PackIndex {
  mat: string;
  ver: number;
  files: PackFile[];
}

/** Where packs come from: the samples inside the app now, our web address later. */
export interface PackSource {
  /** null when this source has no such mat */
  index(mat: string): Promise<PackIndex | null>;
  read(mat: string, name: string): Promise<Uint8Array>;
}

/** Files kept on the phone, by path such as "letters-bn-1/map.json". */
export interface FileStore {
  list(folder: string): Promise<string[]>;
  read(path: string): Promise<Uint8Array | null>;
  /** All or nothing: a crash never leaves half a file. */
  write(path: string, bytes: Uint8Array): Promise<void>;
  remove(path: string): Promise<void>;
}

/** A teacher's own sound for one cell. `file` follows the my-<8 hex>.aac or .mp3 rule. */
export interface SoundEdit {
  x: number;
  y: number;
  file: string;
}

export type Checked<T> = { ok: true; value: T } | { ok: false; problems: string[] };

/** One file the robot needs, in sending order. `file` is the name on the robot. */
export interface SyncFile {
  file: string;
  kind: 'mat' | 'sound';
  size: number;
  sha256: string;
  bytes: Uint8Array;
}

export interface SyncPlan {
  mat: string;
  /** sounds first, map.json last */
  files: SyncFile[];
  bytes: number;
  /** the robot already holds this exact map */
  upToDate: boolean;
}

export type SoundProblem = 'm4a' | 'notSound' | 'stereo' | 'tooBig' | 'damaged';
