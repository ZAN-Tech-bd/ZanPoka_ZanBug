import type { Ble } from './ble.types';

// The browser preview has no Bluetooth; it stands in one pretend robot.
export const ble: Ble = {
  async scan(onFound) {
    onFound({ id: 'sim', name: 'ZanBot-SIM0' });
    return 'pretend scan finished';
  },
  async prepare() {
    return 'pretend robot: nothing to connect to';
  },
};
