import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { validateModelBytes, MODEL_CACHE } from "./model-assets.js";

// Standalone part viewer. It never creates the full body or engine model.
export function partViewer(host, url, options = {}) {
  let dead = false,
    model,
    box,
    homeDistance,
    renderer,
    controls,
    observer,
    loading;
  const abort = new AbortController();
  const loadedRoots = new Set();
  const assemblyNodes = new Map();
  let explode = 0;
  const isAssembly = Array.isArray(options.instances);
  const status = host.parentElement.querySelector(".part-view-status");
  const buttons = host.parentElement.querySelectorAll(
    ".part-view-controls button",
  );
  const scene = new T.Scene();
  const camera = new T.PerspectiveCamera(36, 1, 0.0001, 100);
  const studio = document.createElement("canvas");
  studio.width = 512;
  studio.height = 256;
  const ctx = studio.getContext("2d");
  ctx.fillStyle = "#3b3d44";
  ctx.fillRect(0, 0, 512, 256);
  ctx.fillStyle = "#b9c4d1";
  ctx.fillRect(0, 0, 512, 109);
  ctx.fillStyle = "#fff";
  ctx.fillRect(0, 70, 512, 17);
  for (const x of [10, 150, 300, 413]) ctx.fillRect(x, 33, 33, 98);
  const texture = new T.CanvasTexture(studio);
  texture.mapping = T.EquirectangularReflectionMapping;
  texture.colorSpace = T.SRGBColorSpace;
  scene.environment = texture;
  scene.environmentIntensity = 0.85;
  const light = new T.DirectionalLight(0xfff9ea, 2.5);
  light.position.set(-4, 7, 4);
  scene.add(light, new T.HemisphereLight(0xffffff, 0xb2b7cf, 0.87));
  const setStatus = (state, message) => {
    if (dead) return;
    host.dataset.partState = state;
    status.textContent = message;
    status.hidden = state === "ready";
    for (const b of buttons) b.disabled = state !== "ready";
  };
  function releaseModel(root) {
    root.traverse((o) => {
      o.geometry?.dispose();
      const materials = Array.isArray(o.material) ? o.material : [o.material];
      for (const m of materials)
        if (m) {
          for (const key of Object.keys(m))
            if (m[key]?.isTexture) m[key].dispose();
          m.dispose();
        }
    });
  }
  const render = () => {
    if (!dead) renderer?.render(scene, camera);
  };
  function fit(preserve = false) {
    if (
      !model ||
      !box ||
      box.isEmpty() ||
      !host.clientWidth ||
      !host.clientHeight
    )
      return;
    const sphere = box.getBoundingSphere(new T.Sphere()),
      r = Math.max(sphere.radius, 0.0001);
    const v = T.MathUtils.degToRad(camera.fov),
      h = 2 * Math.atan(Math.tan(v / 2) * camera.aspect);
    const direction =
      preserve && homeDistance
        ? camera.position.clone().sub(controls.target).normalize()
        : new T.Vector3(...(options.direction || [1, 0.72, 1.45])).normalize();
    homeDistance = (r / Math.sin(Math.min(v, h) / 2)) * 1.17;
    // For elongated exploded assemblies, a sphere wastes much of the canvas.
    // Fit the visible bounding-box corners in the current perspective instead.
    if (isAssembly) {
      const right = new T.Vector3()
        .crossVectors(camera.up, direction)
        .normalize();
      if (right.lengthSq() > 0.5) {
        const up = new T.Vector3().crossVectors(direction, right).normalize();
        let distance = r * 0.3;
        for (const x of [box.min.x, box.max.x])
          for (const y of [box.min.y, box.max.y])
            for (const z of [box.min.z, box.max.z]) {
              const point = new T.Vector3(x, y, z).sub(sphere.center);
              const depth = point.dot(direction);
              distance = Math.max(
                distance,
                depth + Math.abs(point.dot(right)) / (Math.tan(h / 2) * 0.82),
                depth + Math.abs(point.dot(up)) / (Math.tan(v / 2) * 0.82),
              );
            }
        homeDistance = distance;
      }
    }
    camera.near = Math.max(0.00005, r / 450);
    camera.far = Math.max(5, homeDistance * 12);
    camera.updateProjectionMatrix();
    controls.target.copy(sphere.center);
    camera.position
      .copy(sphere.center)
      .add(direction.multiplyScalar(homeDistance));
    controls.minDistance = r * 0.28;
    controls.maxDistance = homeDistance * 5;
    controls.update();
    render();
  }
  try {
    renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    renderer.domElement.setAttribute(
      "aria-label",
      options.label || "Интерактивная 3D-модель",
    );
    host.append(renderer.domElement);
    controls = new OrbitControls(camera, renderer.domElement);
    controls.enablePan = true;
    controls.addEventListener("change", render);
    observer = new ResizeObserver(() => {
      if (dead || !host.clientWidth || !host.clientHeight) return;
      renderer.setSize(host.clientWidth, host.clientHeight);
      const next = host.clientWidth / host.clientHeight;
      if (Math.abs(next - camera.aspect) > 0.01) {
        camera.aspect = next;
        camera.updateProjectionMatrix();
        if (model) fit();
      }
      render();
    });
    observer.observe(host);
    const zoom = (factor) => {
      if (!model) return;
      const offset = camera.position.clone().sub(controls.target);
      offset.setLength(
        T.MathUtils.clamp(
          offset.length() * factor,
          controls.minDistance,
          controls.maxDistance,
        ),
      );
      camera.position.copy(controls.target).add(offset);
      controls.update();
      render();
    };
    buttons[0].onclick = () => zoom(0.8);
    buttons[1].onclick = () => zoom(1.25);
    buttons[2].onclick = () => fit(false);
    setStatus("loading", "Загрузка 3D-модели…");
    async function loadModel(src) {
      const response = await fetch(src, { signal: abort.signal });
      if (!response.ok) throw new Error("HTTP " + response.status);
      const data = await response.arrayBuffer();
      try {
        await validateModelBytes(data, src);
      } catch (err) {
        if ("caches" in window) {
          const cache = await caches.open(MODEL_CACHE);
          await cache.delete(new URL(src, location.href).href);
        }
        throw err;
      }
      if (dead) throw new DOMException("Aborted", "AbortError");
      const gltf = await new GLTFLoader().parseAsync(
        data,
        new URL(".", response.url || location.href).href,
      );
      if (dead) {
        releaseModel(gltf.scene);
        throw new DOMException("Aborted", "AbortError");
      }
      loadedRoots.add(gltf.scene);
      return gltf.scene;
    }
    loading = (async () => {
      try {
        if (isAssembly) {
          const unique = [...new Set(options.instances.map((i) => i.url))],
            roots = new Map();
          // Limited number of simultaneous downloads/GLB decodes, reuse each
          // unique asset for all occurrences of a bolt, gear, brush or seal.
          for (let i = 0; i < unique.length; i += 4) {
            await Promise.all(
              unique
                .slice(i, i + 4)
                .map(async (key) => roots.set(key, await loadModel(key))),
            );
          }
          if (dead) return;
          model = new T.Group();
          for (const inst of options.instances) {
            const node = roots.get(inst.url).clone(true);
            node.name = inst.id;
            node.position.fromArray(inst.position);
            node.rotation.fromArray([...inst.rotation, "XYZ"]);
            model.add(node);
            assemblyNodes.set(inst.id, { node, inst });
          }
          host.dataset.assemblyInstances = String(assemblyNodes.size);
          host.dataset.visibleInstances = String(assemblyNodes.size);
          host.dataset.explode = "0";
        } else {
          model = await loadModel(url);
          if (options.rotation)
            model.rotation.fromArray([...options.rotation, "XYZ"]);
        }
        if (dead) return;
        scene.add(model);
        model.updateMatrixWorld(true);
        box = new T.Box3().setFromObject(model);
        if (box.isEmpty()) throw new Error("Empty model");
        fit();
        setStatus("ready", "");
        options.onReady?.();
        render();
      } catch (error) {
        if (dead || error.name === "AbortError") return;
        console.error("Part model:", error);
        setStatus(
          "error",
          navigator.onLine
            ? "Не удалось открыть модель. Попробуйте ещё раз."
            : "Модель ещё не сохранена для работы без интернета.",
        );
      }
    })();
  } catch (error) {
    console.error("Part viewer:", error);
    setStatus("error", "Для 3D нужен браузер с WebGL.");
  }
  const dispose = () => {
    dead = true;
    abort.abort();
    observer?.disconnect();
    controls?.dispose();
    for (const b of buttons) b.onclick = null;
    for (const root of loadedRoots) releaseModel(root);
    loadedRoots.clear();
    texture.dispose();
    renderer?.dispose();
    renderer?.forceContextLoss();
    renderer?.domElement.remove();
  };
  function reframe() {
    if (!model || dead) return;
    model.updateMatrixWorld(true);
    box = new T.Box3();
    for (const { node } of assemblyNodes.values())
      if (node.visible) box.union(new T.Box3().setFromObject(node));
    if (!box.isEmpty()) fit(true);
    else render();
  }
  dispose.setExplode = (value) => {
    if (!isAssembly || !model || dead) return;
    explode = T.MathUtils.clamp(Number(value) || 0, 0, 1);
    for (const { node, inst } of assemblyNodes.values())
      node.position
        .fromArray(inst.position)
        .addScaledVector(new T.Vector3(...inst.explode), explode);
    host.dataset.explode = String(explode);
    reframe();
  };
  dispose.setVisible = (visibleIds) => {
    if (!isAssembly || !model || dead) return;
    const selected = new Set(visibleIds);
    let count = 0;
    for (const [id, { node }] of assemblyNodes) {
      node.visible = selected.has(id);
      if (node.visible) count++;
    }
    host.dataset.visibleInstances = String(count);
    reframe();
  };
  return dispose;
}
