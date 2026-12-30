#!/usr/bin/env python3
"""Static regression guard for Accra Streets browser crowd/rendering budgets.

This is a source audit only. It does not claim runtime FPS or GPU performance.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HTML = ROOT / "Preview" / "index.html"
source = HTML.read_text(encoding="utf-8")

checks = {
    "instanced crowd": "new THREE.InstancedMesh" in source and "buildInstancedCrowd()" in source,
    "crowd distance gate": "Math.hypot(pos.x-player.position.x,pos.z-player.position.z)<48" in source,
    "dynamic pixel ratio": "renderer.setPixelRatio(qualityProfile.scale)" in source,
    "frame-time sampling": "frameP90Ms" in source and "frameP99Ms" in source,
    "automatic quality mode": "qualityProfile.mode==='AUTO'" in source,
    "mobile shadow fallback": "renderer.shadowMap.enabled=!mobileDevice" in source,
    "desktop-only post FX": "if(!mobileDevice)" in source and "EffectComposer" in source,
    "render statistics": "renderer.info.render.calls" in source and "renderer.info.render.triangles" in source,
    "compressed architecture asset": "MeshoptDecoder" in source and "setMeshoptDecoder" in source,
    "crowd state is independent of mesh": "npcSchedules" in source and "neighbourhoodSocial" in source,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
if failed:
    raise SystemExit("Browser performance source audit failed: " + ", ".join(failed))
if "perfHud.textContent='60 FPS" in source:
    print("WARN: performance HUD starts with a hard-coded 60 FPS placeholder; replace with WARMING UP until measured.")
print("BROWSER_PERFORMANCE_SOURCE_AUDIT=PASS")
print("NOTE: static source audit only; device FPS requires runtime profiling.")
