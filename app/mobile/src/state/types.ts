import type { FoundRobot, HelloReply, LinkProblem, Pose, RobotEvent, Volume } from '@zanbot/link';
import type { MatMap, SoundEdit, SoundProblem } from '@zanbot/lessons';
import type { StageStep } from '../stage/types';

/** none: no robot chosen · retrying: link broke, trying again by itself · lost: gave up, needs a tap */
export type Phase = 'none' | 'finding' | 'connecting' | 'ready' | 'retrying' | 'lost';

export type Trouble =
  | { what: LinkProblem | SoundProblem }
  | { what: 'noPack' | 'badPack' | 'offline' | 'oldFirmwareKept' }
  /** bytes missing on the robot */
  | { what: 'noSpace'; missing: number };

/** Something being sent to the robot; `part` runs from 0 to 1 over all its files. */
export interface Job {
  kind: 'mat' | 'fw';
  /** mat id, or the firmware version */
  name: string;
  part: number;
  state: 'sending' | 'done' | 'failed';
}

export type StatusEvent = Extract<RobotEvent, { t: 'status' }>;
export type PlaceEvent = Extract<RobotEvent, { t: 'place' }>;

/** Everything the screens show and do. Built by createRobotStore() in store.ts. Actions never reject: they set `trouble`. */
export interface RobotState {
  phase: Phase;
  found: FoundRobot[];
  robot: HelloReply | null;
  status: StatusEvent | null;
  place: PlaceEvent | null;
  step: StageStep | null;
  program: string;
  /** index of the move being driven */
  at: number | null;
  task: number | null;
  /** goes up by one each time a task's goal is reached */
  celebrate: number;
  /** mats on this phone, the teacher's own sounds put in */
  mats: MatMap[];
  job: Job | null;
  trouble: Trouble | null;

  load(): Promise<void>;
  find(): void;
  stopFinding(): void;
  connect(id: string): Promise<void>;
  leave(): Promise<void>;
  /** Takes every code the camera sees. Ignores foreign codes and repeats; fetches the mat and sends it when a robot is connected. */
  scanned(text: string): Promise<void>;
  sendMat(mat: string): Promise<void>;
  cancelJob(): void;
  useMat(mat: string): Promise<void>;
  removeMat(mat: string): Promise<void>;
  ownSounds(mat: string): Promise<SoundEdit[]>;
  setOwnSound(mat: string, x: number, y: number, bytes: Uint8Array): Promise<boolean>;
  clearOwnSound(mat: string, x: number, y: number): Promise<void>;
  putRobotAt(pose: Pose): Promise<void>;
  setName(name: string): Promise<void>;
  setVolume(level: Volume): Promise<void>;
  identify(): Promise<void>;
  eraseRecordings(): Promise<boolean>;
  updateFirmware(version: string, bytes: Uint8Array): Promise<void>;
  clearTrouble(): void;
}
