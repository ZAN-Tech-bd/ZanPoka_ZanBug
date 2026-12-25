import { sha256 } from '@noble/hashes/sha2.js';
import { bytesToHex } from '@noble/hashes/utils.js';
import { CryptoDigestAlgorithm, digest } from 'expo-crypto';

import { fileBytes } from './fileBytes';

/** Size, first two bytes (an ADTS file starts fff1 or fff9) and SHA-256 worked out two ways. */
export async function describeFile(uri: string): Promise<string> {
  const bytes = await fileBytes(uri);
  const native = bytesToHex(new Uint8Array(await digest(CryptoDigestAlgorithm.SHA256, bytes)));
  const js = bytesToHex(sha256(bytes));
  const head = bytesToHex(bytes.slice(0, 2));
  return `${bytes.length} bytes, head ${head}, sha256 ${js.slice(0, 12)} ${native === js ? 'ok' : 'MISMATCH'}`;
}
