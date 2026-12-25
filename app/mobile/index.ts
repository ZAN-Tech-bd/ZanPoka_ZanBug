import { registerRootComponent } from 'expo';
import { Platform } from 'react-native';

import App from './App';
import { Demo } from './src/stage';

const showDemo = Platform.OS === 'web' && globalThis.location?.search === '?demo';

registerRootComponent(showDemo ? Demo : App);
