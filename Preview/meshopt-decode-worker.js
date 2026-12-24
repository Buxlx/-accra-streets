import { MeshoptDecoder } from 'https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/libs/meshopt_decoder.module.js';
await MeshoptDecoder.ready;
self.postMessage({ ready: true });
self.onmessage = ({ data }) => {
  const jobs = Array.isArray(data.jobs) ? data.jobs : [data];
  const results = [];
  const transfers = [];
  for (const job of jobs) {
    try {
      const output = new ArrayBuffer(job.count * job.stride);
      MeshoptDecoder.decodeGltfBuffer(
        new Uint8Array(output),
        job.count,
        job.stride,
        new Uint8Array(job.source),
        job.mode,
        job.filter
      );
      const decoded = new Uint8Array(output);
      results.push({ id: job.id, output: decoded });
      transfers.push(decoded.buffer);
    } catch (error) {
      results.push({ id: job.id, error: String(error?.message || error) });
    }
  }
  self.postMessage({ results }, transfers);
};