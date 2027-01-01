import * as T from "three";

// Only one 3D view is mounted in the application at a time. Retain one
// WebGL context for the lifetime of the document instead of synchronously
// destroying and recreating it on every route change. Large vehicle scenes
// can make WEBGL_lose_context stall on real or software GPU drivers.
// A lease owns the canvas attachment and per-view settings; individual
// viewers still dispose their scene assets, controls, and observers.
let sharedRenderer = null;
let activeLease = null;

export function acquireRenderer(host, label = "Интерактивная 3D-модель") {
  if (activeLease) throw new Error("Previous 3D viewer has not released its renderer");
  if (!sharedRenderer) {
    sharedRenderer = new T.WebGLRenderer({ alpha: true, antialias: true });
    sharedRenderer.domElement.dataset.sharedWebgl = "true";
  }
  const renderer = sharedRenderer;
  renderer.resetState();
  renderer.setRenderTarget(null);
  renderer.renderLists.dispose();
  renderer.info.reset();
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.setClearColor(0x000000, 0);
  renderer.outputColorSpace = T.SRGBColorSpace;
  renderer.toneMapping = T.NoToneMapping;
  renderer.toneMappingExposure = 1;
  renderer.shadowMap.enabled = false;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = true;
  renderer.shadowMap.needsUpdate = false;
  renderer.autoClear = true;
  renderer.domElement.setAttribute("aria-label", label);
  host.append(renderer.domElement);

  const lease = {
    renderer,
    release() {
      if (activeLease !== lease) return;
      // The actual models, geometry, textures and controls are disposed by
      // their owners before release. Don't force a driver context loss here;
      // the document owns the context, and the browser reclaims it on unload.
      renderer.renderLists.dispose();
      renderer.domElement.remove();
      activeLease = null;
    },
  };
  activeLease = lease;
  return lease;
}
