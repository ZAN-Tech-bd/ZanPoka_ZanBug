import { File } from 'expo-file-system';

export async function fileBytes(uri: string): Promise<Uint8Array<ArrayBuffer>> {
  return new Uint8Array(await new File(uri).bytes());
}
