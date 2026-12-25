/** The functions the app uses. Each stub is replaced by the real one, same name and signature. */
import type { Checked, FileStore, MatCell, MatMap, PackSource, SoundEdit, SoundProblem, SyncPlan } from './types';

const todo = (name: string): never => {
  throw new Error(`${name} is not built yet`);
};

/** Mat id from a QR code, or null for any other code. `webHost` is our address without https://, once known. */
export function matFromQr(_text: string, _webHost?: string): string | null {
  return todo('matFromQr');
}

/** Checks a map.json completely; problems are short English sentences for the log. */
export function checkMap(_json: unknown): Checked<MatMap> {
  return todo('checkMap');
}

/** The exact bytes sent to the robot. The same map always gives the same bytes. */
export function encodeMap(_map: MatMap): Uint8Array {
  return todo('encodeMap');
}

export function cellAt(_map: MatMap, _x: number, _y: number): MatCell | undefined {
  return todo('cellAt');
}

/** Every sound the map names, once each, cells first and then tasks. */
export function soundsOf(_map: MatMap): string[] {
  return todo('soundsOf');
}

/** The map with the teacher's own sounds put in. Edits for cells that no longer exist are skipped. */
export function applyEdits(_map: MatMap, _edits: readonly SoundEdit[]): MatMap {
  return todo('applyEdits');
}

/** Reads the first frames of a file: mono MP3 or mono ADTS AAC up to 1 MB pass. */
export function checkSound(_bytes: Uint8Array): { ok: true; ext: 'mp3' | 'aac'; ms: number } | { ok: false; problem: SoundProblem } {
  return todo('checkSound');
}

/** What the robot still needs. `files` holds sound bytes by name; `onRobot` comes from hello. */
export function planSync(
  _map: MatMap,
  _files: ReadonlyMap<string, Uint8Array>,
  _onRobot: readonly { mat: string; sha256: string }[],
): Checked<SyncPlan> {
  return todo('planSync');
}

/** The mats kept on this phone. */
export interface Library {
  /** After a scan: fetches the pack if it is new or newer, checks all of it, then keeps it. */
  add(mat: string, onProgress?: (done: number, total: number) => void): Promise<Checked<MatMap>>;
  /** All mats, the teacher's own sounds put in, sorted by title. */
  mats(): Promise<MatMap[]>;
  map(mat: string): Promise<MatMap | null>;
  file(mat: string, name: string): Promise<Uint8Array | null>;
  /** Cells of this mat that carry a teacher's own sound. */
  edits(mat: string): Promise<SoundEdit[]>;
  setSound(mat: string, x: number, y: number, bytes: Uint8Array): Promise<Checked<MatMap>>;
  clearSound(mat: string, x: number, y: number): Promise<Checked<MatMap>>;
  plan(mat: string, onRobot: readonly { mat: string; sha256: string }[]): Promise<Checked<SyncPlan>>;
  remove(mat: string): Promise<void>;
}

export function createLibrary(_store: FileStore, _sources: readonly PackSource[]): Library {
  return todo('createLibrary');
}

/** A FileStore in memory, for tests and the web preview. */
export function memoryStore(): FileStore {
  return todo('memoryStore');
}

/** Three small mats that ship inside the app. */
export const samples: PackSource = {
  index: async () => todo('samples'),
  read: async () => todo('samples'),
};

export const sampleMats: readonly string[] = ['letters-bn-1', 'numbers-1', 'animals-1'];
