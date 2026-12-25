import type { Charge, Move, Pose, Run } from '@zanbot/link';
import type { MatMap } from '@zanbot/lessons';

export interface StageStep {
  /** new number for every move, so the same move twice still animates twice */
  key: number;
  cmd: Move;
  ms: number;
  to: Pose;
}

export interface MatStageProps {
  map: MatMap;
  /** picture file name -> address the Image component can load */
  pictures?: Record<string, string>;
  /** null = position unknown: the robot waits beside the mat */
  pose: Pose | null;
  /** false = the robot was lifted: it wobbles and shows a question mark */
  sure: boolean;
  /** the move in progress; the robot reaches `to` after `ms` */
  step: StageStep | null;
  run: Run;
  charge: Charge;
  bat: number;
  /** plays the celebration once each time this number changes; 0 = never yet */
  celebrate?: number;
  onCellPress?: (x: number, y: number) => void;
}

export type Mood = 'happy' | 'driving' | 'charging' | 'sleepy' | 'worried';

export interface RobotAvatarProps {
  mood: Mood;
  size: number;
}

export interface BatteryPetProps {
  bat: number;
  charge: Charge;
  size: number;
}

export interface ProgramStripProps {
  cmds: string;
  /** index of the move being driven, null when idle */
  at: number | null;
}

export interface SendProgressProps {
  title: string;
  /** 0 to 1 */
  part: number;
  state: 'sending' | 'done' | 'failed';
}
