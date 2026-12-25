# Browser validation policy

The supported browser gate is `.github/workflows/quality-gate.yml`.

It validates:
- ES module syntax.
- Every bundled GLB header, version and declared byte length.
- Player bootstrap and shared WebGL context.
- Resident simulation initialisation.
- Crowd asset streaming is deferred until district entry.
- Game entry, finite renderer telemetry, scene budgets and player physics.

GitHub-hosted headless Chromium uses SwiftShader, a CPU software renderer. Its measured FPS is retained as diagnostic telemetry only; it is not a hardware-GPU performance benchmark and must not be used to claim or reject a 60 FPS target.

The legacy `preview-fast-check.yml` and `preview-smoke.yml` routes are manual-only. Hardware performance must be measured on a real GPU/device using sustained gameplay captures, with frame-time percentiles and GPU timing where supported.
