export async function fileBytes(uri: string): Promise<Uint8Array<ArrayBuffer>> {
  const response = await fetch(uri);
  return new Uint8Array(await response.arrayBuffer());
}
