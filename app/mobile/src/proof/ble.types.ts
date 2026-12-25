// From docs/ROBOT-APP-CONTRACT.md section 2.
export const SERVICE_UUID = '067c8093-5897-4564-bb8f-7e256579602c';
export const CMD_UUID = '85fbf09d-1dc6-461a-889d-776461543c45';
export const EVT_UUID = '52cba62c-2d0b-4a08-97ae-25a14d56d0cf';
export const DATA_UUID = '96d2bb3d-d1b0-4eb2-a484-4bd5d500717e';

export type Found = { id: string; name: string };

export type Ble = {
  scan: (onFound: (device: Found) => void) => Promise<string>;
  prepare: (id: string, onBytes: (bytes: number[]) => void) => Promise<string>;
};
