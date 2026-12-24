import { MeshoptDecoder } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/meshopt_decoder.module.js';
await MeshoptDecoder.ready;
self.postMessage({ ready: true });
self.onmessage = ({ data }) => {
  try {
    const output = new ArrayBuffer(data.count * data.stride);
    MeshoptDecoder.decodeGltfBuffer(
      new Uint8Array(output),
      data.count,
      data.stride,
      new Uint8Array(data.source),
      data.mode,
      data.filter
    );
    const decoded = new Uint8Array(output);
    self.postMessage({ id: data.id, output: decoded }, [decoded.buffer]);
  } catch (error) {
    self.postMessage({ id: data.id, error: String(error?.message || error) });
  }
};