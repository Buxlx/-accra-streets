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
    "no artificial 60fps frame gate": "TARGET_FRAME_MS" not in source and "lastAcceptedFrame" not in source,
    "60fps adaptive quality budget without a render gate": "qualityProfile.refreshFrameMs=sorted" in source and "const target60FrameBudgetMs=1000/60" in source and "p90>target60FrameBudgetMs*1.08" in source and "p99>target60FrameBudgetMs*2.04" in source,
    "no fixed 16.7ms frame seed": "frameMs:16.7" not in source and "frameP90Ms:16.7" not in source,
    "unthrottled requestAnimationFrame loop": "function animate(frameNow=performance.now()){requestAnimationFrame(animate);if(document.hidden)return;pollGpuFrameTimer();updatePerformance(frameNow);" in source,
    "non-blocking GPU timing": "EXT_disjoint_timer_query_webgl2" in source and "QUERY_RESULT_AVAILABLE" in source and "gpuFrameTimer.lastMs" in source,
    "mobile ambient visual scheduling": "mobileAmbientAccumulator" in source and "ambientVisualDt" in source and "updateAmbientVisuals" in source,
    "menu simulation suspension": "showcaseRenderer.render(showcaseScene,showcaseCamera);endGpuFrameTimer();lastFrameRenderSubmitMs=performance.now()-menuRenderStart;return;" in source,
    "CPU-aware crowd detail": "const cpu=lastFrameCpuMs||0" in source,
    "automatic quality mode": "qualityProfile.mode==='AUTO'" in source,
    "adaptive NPC detail budget": "function getCrowdDetailBudget()" in source and "qualityProfile.frameP90Ms" in source,
    "mobile shadow fallback": "renderer.shadowMap.enabled=!mobileDevice" in source,
    "desktop-only post FX": "if(!mobileDevice)" in source and "EffectComposer" in source,
    "render statistics": "renderer.info.render.calls" in source and "renderer.info.render.triangles" in source,
    "compressed architecture asset": "MeshoptDecoder" in source and "setMeshoptDecoder" in source,
    "crowd state is independent of mesh": "npcSchedules" in source and "neighbourhoodSocial" in source,
    "four original detailed crowd models restored": all(name in source for name in ("Accra_Crowd_Streetwear.glb", "Accra_Crowd_Campus.glb", "Accra_Crowd_Workshop.glb", "Accra_Crowd_Football.glb")),
    "two original spirit models": "Accra_TideWraith.glb" in source and "Accra_CopperGuardian.glb" in source,
    "honest FPS warm-up display": "WARMING UP" in source,
}
failed = [name for name, ok in checks.items() if not ok]
for name, ok in checks.items():
    print(f"{'PASS' if ok else 'FAIL'}: {name}")
if failed:
    raise SystemExit("Browser performance source audit failed: " + ", ".join(failed))
if "perfHud.textContent='60 FPS" in source or "qualityProfile.fps||60" in source:
    raise SystemExit("FPS HUD contains a fabricated 60 FPS fallback; show WARMING UP until samples exist.")
print("BROWSER_PERFORMANCE_SOURCE_AUDIT=PASS")
print("NOTE: static source audit only; device FPS requires runtime profiling.")
