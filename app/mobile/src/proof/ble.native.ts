import { PermissionsAndroid, Platform } from 'react-native';
import BleManager, { ConnectionPriority } from 'react-native-ble-manager';

import { type Ble, CMD_UUID, DATA_UUID, EVT_UUID, SERVICE_UUID } from './ble.types';

const SCAN_SECONDS = 5;

async function askPermissions(): Promise<void> {
  if (Platform.OS !== 'android') return;
  const wanted =
    Number(Platform.Version) >= 31
      ? [PermissionsAndroid.PERMISSIONS.BLUETOOTH_SCAN, PermissionsAndroid.PERMISSIONS.BLUETOOTH_CONNECT]
      : [PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION];
  const result = await PermissionsAndroid.requestMultiple(wanted);
  if (wanted.some((p) => result[p] !== PermissionsAndroid.RESULTS.GRANTED)) {
    throw new Error('Bluetooth permission refused');
  }
}

export const ble: Ble = {
  async scan(onFound) {
    await askPermissions();
    await BleManager.start({ showAlert: false });
    await BleManager.enableBluetooth();
    const found = BleManager.onDiscoverPeripheral((p) => onFound({ id: p.id, name: p.name ?? '(no name)' }));
    try {
      await BleManager.scan({ serviceUUIDs: [SERVICE_UUID], seconds: SCAN_SECONDS });
      await new Promise((done) => setTimeout(done, SCAN_SECONDS * 1000));
    } finally {
      found.remove();
    }
    return 'scan finished';
  },

  // Not run against hardware yet: there is no robot to connect to.
  async prepare(id, onBytes) {
    await BleManager.stopScan();
    await BleManager.connect(id);
    // No PIN argument, so Android shows its own 6-digit passkey dialog.
    await BleManager.createBond(id);
    const mtu = await BleManager.requestMTU(id, 517);
    await BleManager.requestConnectionPriority(id, ConnectionPriority.high);
    await BleManager.retrieveServices(id, [SERVICE_UUID]);
    BleManager.onDidUpdateValueForCharacteristic((e) => {
      if (e.peripheral === id) onBytes(e.value);
    });
    await BleManager.startNotification(id, SERVICE_UUID, EVT_UUID);

    // The library splits writes at 20 bytes unless maxByteSize is given.
    const max = mtu - 3;
    const hello = [0, ...Array.from('{"id":1,"t":"hello","proto":1}', (c) => c.charCodeAt(0))];
    await BleManager.write(id, SERVICE_UUID, CMD_UUID, hello, max);
    // Resolves when queued, not when sent: file transfer must rely on the contract's ack/win.
    await BleManager.writeWithoutResponse(id, SERVICE_UUID, DATA_UUID, [0, 0, 0, 0], max);
    return `connected, mtu ${mtu}`;
  },
};
