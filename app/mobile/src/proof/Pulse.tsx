import { useEffect } from 'react';
import Animated, { useAnimatedProps, useSharedValue, withRepeat, withTiming } from 'react-native-reanimated';
import Svg, { Circle } from 'react-native-svg';

const AnimatedCircle = Animated.createAnimatedComponent(Circle);

export function Pulse() {
  const radius = useSharedValue(16);
  useEffect(() => {
    radius.set(withRepeat(withTiming(34, { duration: 700 }), -1, true));
  }, [radius]);
  const animatedProps = useAnimatedProps(() => ({ r: radius.get() }));

  return (
    <Svg width={80} height={80} viewBox="0 0 80 80">
      <AnimatedCircle cx={40} cy={40} fill="#f5b400" animatedProps={animatedProps} />
    </Svg>
  );
}
