/** What the app and a robot say to each other. Source: docs/ROBOT-APP-CONTRACT.md v0.2. */

export const PROTO = 1;

export const UUIDS = {
  service: '067c8093-5897-4564-bb8f-7e256579602c',
  cmd: '85fbf09d-1dc6-461a-889d-776461543c45',
  evt: '52cba62c-2d0b-4a08-97ae-25a14d56d0cf',
  data: '96d2bb3d-d1b0-4eb2-a484-4bd5d500717e',
} as const;

export const MAX_MESSAGE = 2048;
/** the largest value Bluetooth allows, whatever the MTU */
export const MAX_PACKET = 512;
export const MAX_MATS = 12;
export const REPLY_TIMEOUT_MS = 3000;

export type Heading = 0 | 90 | 180 | 270;
export type Move = 'F' | 'B' | 'L' | 'R' | 'P';
export type Charge = 'none' | 'charging' | 'full' | 'fault';
export type Run = 'idle' | 'driving' | 'paused' | 'sleeping' | 'stopped';
export type Volume = 0 | 1 | 2 | 3;
export type FileKind = 'mat' | 'sound' | 'fw';
export type ErrCode = 'bad' | 'busy' | 'full' | 'power' | 'missing' | 'hash' | 'sign' | 'proto';

export interface Cell {
  x: number;
  y: number;
}

export interface Pose extends Cell {
  h: Heading;
}

export interface MatOnRobot {
  mat: string;
  ver: number;
  /** of the map.json the robot holds; differs when a teacher changed a sound */
  sha256: string;
}

export interface HelloReply {
  name: string;
  fw: string;
  proto: number;
  free: number;
  volume: Volume;
  use: string | null;
  /** committed mats only */
  mats: MatOnRobot[];
}

type Nothing = Record<never, never>;

/** command name -> what it sends, what comes back */
export interface Commands {
  hello: { send: { proto: number }; get: HelloReply };
  identify: { send: Nothing; get: Nothing };
  setName: { send: { name: string }; get: Nothing };
  setVolume: { send: { level: Volume }; get: Nothing };
  useMat: { send: { mat: string }; get: Nothing };
  delMat: { send: { mat: string }; get: Nothing };
  setPlace: { send: Pose; get: Nothing };
  getProgram: { send: Nothing; get: { cmds: string } };
  eraseRecordings: { send: Nothing; get: Nothing };
  put: { send: { file: string; size: number; sha256: string; kind: FileKind }; get: { from: number; win: number } };
  commit: { send: { mat: string }; get: Nothing };
  abort: { send: Nothing; get: Nothing };
  reboot: { send: Nothing; get: Nothing };
}

export type RobotEvent =
  | { t: 'status'; bat: number; mv: number; charge: Charge; run: Run }
  | { t: 'place'; mat: string | null; x: number; y: number; h: Heading; sure: boolean }
  | { t: 'step'; i: number; n: number; cmd: Move; ms: number; to: Pose }
  | { t: 'program'; cmds: string }
  | { t: 'task'; i: number | null; done: boolean }
  | { t: 'ack'; file: string; at: number }
  | { t: 'fileDone'; file: string }
  | { t: 'fileFail'; file: string; err: ErrCode };

/** Robot error codes, plus what can go wrong on the phone's side. */
export type LinkProblem = ErrCode | 'bluetoothOff' | 'notAllowed' | 'notPaired' | 'notFound' | 'lost' | 'timeout' | 'cancelled';

export class LinkError extends Error {
  constructor(
    readonly problem: LinkProblem,
    message: string = problem,
  ) {
    super(message);
    this.name = 'LinkError';
  }
}

export interface FoundRobot {
  id: string;
  name: string;
  rssi: number | null;
}

/** Finds robots and opens a connection. Real Bluetooth and the simulated robot both provide one. */
export interface Finder {
  /** Reports each robot once per id, again when its name or signal changes. Returns a function that stops the search. */
  scan(onFound: (robot: FoundRobot) => void, onError: (error: LinkError) => void): () => void;
  /** Connects, pairs if needed, raises the MTU. Rejects with a LinkError. */
  connect(id: string): Promise<Transport>;
}

/** Carries packets. Knows nothing about messages or files. */
export interface Transport {
  /** Largest packet in bytes: the smaller of MTU − 3 and MAX_PACKET. At least 182. */
  readonly maxPacket: number;
  /** Resolves when the robot has received the packet. */
  writeCmd(packet: Uint8Array): Promise<void>;
  /** Resolves when the phone has queued the packet, which is not proof of arrival. */
  writeData(packet: Uint8Array): Promise<void>;
  onEvt(listener: (packet: Uint8Array) => void): () => void;
  /** Called once, also after close(). */
  onClose(listener: () => void): () => void;
  close(): Promise<void>;
}

/** A file on its way to the robot. */
export interface OutFile {
  file: string;
  kind: FileKind;
  size: number;
  sha256: string;
  read(offset: number, length: number): Promise<Uint8Array>;
}

export interface SendOptions {
  onProgress?: (stored: number, size: number) => void;
  signal?: AbortSignal;
}

/** One connected robot. Built by createClient(transport) in client.ts. */
export interface RobotClient {
  /** Rejects with LinkError: the robot's code, 'timeout' after 3 s, or 'lost'. */
  request<T extends keyof Commands>(t: T, fields: Commands[T]['send']): Promise<Commands[T]['get']>;
  on(listener: (event: RobotEvent) => void): () => void;
  onClose(listener: () => void): () => void;
  /** Resolves on fileDone. On 'lost' the caller reconnects and calls again: it resumes by itself. */
  sendFile(file: OutFile, options?: SendOptions): Promise<void>;
  close(): Promise<void>;
}

/** The simulated robot and the knobs tests and the demo screen turn. Built by createSimRobot() in sim.ts. */
export interface SimRobot {
  readonly finder: Finder;
  /** As if a child typed this program and pressed GO. Emits program, step, place, status. */
  play(cmds: string): void;
  /** Asks this task of the mat in use, or stops asking. Reaching the goal emits done = true. */
  ask(task: number | null): void;
  setCharge(charge: Charge): void;
  setBattery(percent: number): void;
  /** Lifts the robot: place events get sure = false. */
  lift(): void;
  /** Breaks the connection as if the phone walked away. */
  drop(): void;
  setFree(bytes: number): void;
  /** Damages the next file so that its hash check fails. */
  damageNextFile(): void;
  /** Everything stored, by contract file name. */
  readonly files: ReadonlyMap<string, Uint8Array>;
}

export interface SimOptions {
  name?: string;
  fw?: string;
  /** 1 = real time. Tests use a large number. */
  speed?: number;
  maxPacket?: number;
  win?: number;
}
