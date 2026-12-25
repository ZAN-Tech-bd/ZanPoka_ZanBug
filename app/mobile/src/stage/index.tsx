/** Plain stand-ins with the final names and props. The stage agent replaces them. */
import { Text } from 'react-native';
import type { BatteryPetProps, MatStageProps, ProgramStripProps, RobotAvatarProps, SendProgressProps } from './types';

export * from './types';

/** Every state of the stage with buttons, no robot needed. Open the web page with ?demo. */
export function Demo() {
  return <Text>Demo</Text>;
}

export function MatStage({ map, pose }: MatStageProps) {
  return <Text>{`${map.title.en} ${pose ? `${pose.x},${pose.y},${pose.h}` : '?'}`}</Text>;
}

export function RobotAvatar({ mood }: RobotAvatarProps) {
  return <Text>{mood}</Text>;
}

export function BatteryPet({ bat, charge }: BatteryPetProps) {
  return <Text>{`${bat}% ${charge}`}</Text>;
}

export function ProgramStrip({ cmds, at }: ProgramStripProps) {
  return <Text>{`${cmds} ${at ?? ''}`}</Text>;
}

export function SendProgress({ title, part, state }: SendProgressProps) {
  return <Text>{`${title} ${Math.round(part * 100)}% ${state}`}</Text>;
}
