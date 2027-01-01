import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { validateModelBytes, MODEL_CACHE } from "./model-assets.js";
import { acquireRenderer } from "./renderer-pool.js";

// Standalone part viewer. It never creates the full body or engine model.
export function partViewer(host, url, options = {}) {
  let dead = false,
    model,
    box,
    homeDistance,
    renderer,
    rendererLease,
    controls,
    observer,
    loading;
  const abort = new AbortController();
  const loadedRoots = new Set();
  const assemblyNodes = new Map();
  let explode = 0,
    explodeMode = options.explodeMode || "parts",
    selectAssembly;
  const isAssembly = Array.isArray(options.instances);
  const progressive = isAssembly && Array.isArray(options.initialVisible);
  // A complete vehicle contains thousands of distinct meshes and may
  // exceed ten million triangles. Rendering hundreds of intermediate
  // selections during decoding floods a software or low-end GPU with
  // redundant commands. Keep progress/visibility reporting live and submit
  // a single complete frame once each large selection has settled.
  const heavyAssembly = progressive && options.instances.length >= 1000;
  let settlingHeavySelection = false;
  const mirrorX = isAssembly && options.mirrorX === true;
  let homeDirection = options.direction || [1, .72, 1.45];
  const orientAssembly = (root) => { if (mirrorX) root.scale.x = -1; };
  if (mirrorX) { host.dataset.vehicleFrame = 'rh-negative-x'; host.dataset.vehicleForward = '+Z'; }
  // Asset roots are decoded once per viewer, even when many physical
  // instances of the same fastener are selected or hidden repeatedly.
  const assemblyRoots = new Map();
  const assemblyBounds = new Map();
  // Logical physical instances keep their own transform, visibility and ID.
  // Repeated static opaque meshes may share GPU draw calls through instancing.
  // Transparent, skinned, animated/morph or negatively scaled meshes retain
  // the original clone path; selection and framing remain identical.
  const batches = new Map();
  const repeatCounts = new Map();
  if (progressive)
    for (const i of options.instances)
      repeatCounts.set(i.url, (repeatCounts.get(i.url) || 0) + 1);
  let batchesDirty = false;
  const matrix = new T.Matrix4();
  function batchFor(url, root) {
    if (batches.has(url)) return batches.get(url);
    const capacity = repeatCounts.get(url) || 0;
    if (capacity < 3) return null;
    const meshes = [];
    let compatible = root.scale.x * root.scale.y * root.scale.z > 0;
    root.updateMatrixWorld(true);
    const inverse = root.matrixWorld.clone().invert();
    root.traverse((o) => {
      if (!o.visible) compatible = false;
      if (!o.isMesh) return;
      const local = new T.Matrix4().multiplyMatrices(inverse, o.matrixWorld);
      const materials = Array.isArray(o.material) ? o.material : [o.material];
      if (
        o.isSkinnedMesh ||
        o.isInstancedMesh ||
        o.morphTargetInfluences?.length ||
        local.determinant() <= 0 ||
        materials.some((m) => !m || m.transparent || m.transmission > 0)
      )
        compatible = false;
      meshes.push({ object: o, local });
    });
    if (!compatible || !meshes.length) {
      batches.set(url, null);
      return null;
    }
    const gpu = meshes.map(({ object, local }) => {
      const mesh = new T.InstancedMesh(
        object.geometry,
        object.material,
        capacity,
      );
      mesh.name = "batch:" + object.name;
      mesh.count = 0;
      mesh.frustumCulled = false; // dynamic transforms and count
      mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);
      model.add(mesh);
      return { mesh, local };
    });
    const entry = { gpu, nodes: [] };
    batches.set(url, entry);
    return entry;
  }
  function syncBatches() {
    if (!batchesDirty) return;
    batchesDirty = false;
    let batchedVisible = 0,
      avoided = 0;
    for (const batch of batches.values()) {
      if (!batch) continue;
      const visible = batch.nodes.filter((n) => n.visible);
      batchedVisible += visible.length;
      avoided += Math.max(0, visible.length - 1) * batch.gpu.length;
      for (let j = 0; j < visible.length; j++) {
        const n = visible[j];
        n.updateMatrix();
        for (const { mesh, local } of batch.gpu)
          mesh.setMatrixAt(j, matrix.multiplyMatrices(n.matrix, local));
      }
      for (const { mesh } of batch.gpu) {
        mesh.count = visible.length;
        mesh.visible = visible.length > 0;
        mesh.instanceMatrix.needsUpdate = true;
      }
    }
    host.dataset.batchedVisible = String(batchedVisible);
    host.dataset.avoidedMeshDraws = String(avoided);
  }
  let selectionVersion = 0;
  const explodeVector = (inst) =>
    explodeMode === "sections" && inst.sectionExplode
      ? inst.sectionExplode
      : inst.explode;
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
  let scheduledFrame = 0;
  const render = () => {
    if (dead || settlingHeavySelection) return;
    if (!progressive) {
      renderer?.render(scene, camera);
      return;
    }
    // Large hierarchies can receive multiple camera, visibility and fit
    // updates in one tick. Render at most once per browser frame.
    if (scheduledFrame) return;
    scheduledFrame = requestAnimationFrame(() => {
      scheduledFrame = 0;
      if (!dead && renderer && !settlingHeavySelection) {
        syncBatches();
        renderer.render(scene, camera);
        host.dataset.renderCalls = String(renderer.info.render.calls);
        host.dataset.renderTriangles = String(renderer.info.render.triangles);
      }
    });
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
        : new T.Vector3(...homeDirection).normalize();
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
    rendererLease = acquireRenderer(host, options.label);
    renderer = rendererLease.renderer;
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
      // The first catalogue navigation can precede service-worker control.
      // Persist already validated versioned bytes even in that case. This
      // also completes the cache write before declaring the model ready.
      // Storage denial/quota failure must not prevent an online inspection.
      const absolute = new URL(src, location.href);
      if (
        absolute.origin === location.origin &&
        /^[a-f0-9]{64}$/.test(absolute.searchParams.get("v") || "") &&
        "caches" in window
      ) {
        try {
          const cache = await caches.open(MODEL_CACHE);
          if (!(await cache.match(absolute.href)))
            await cache.put(
              absolute.href,
              new Response(data, {
                headers: { "Content-Type": "model/gltf-binary" },
              }),
            );
        } catch {
          // Cache persistence is best effort in restricted browsers.
        }
      }
      if (dead) throw new DOMException("Aborted", "AbortError");
      const gltf = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).parseAsync(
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
    function rootFor(src) {
      if (!assemblyRoots.has(src)) {
        const work = loadModel(src)
          .then((root) => {
            root.updateMatrixWorld(true);
            // Compute the bounds in root-local space once, independent of
            // subsequent instance transforms.
            const inv = root.matrixWorld.clone().invert();
            const bounds = new T.Box3();
            root.traverse((o) => {
              if (!o.isMesh || !o.geometry) return;
              o.geometry.computeBoundingBox();
              if (o.geometry.boundingBox)
                bounds.union(
                  o.geometry.boundingBox
                    .clone()
                    .applyMatrix4(
                      new T.Matrix4().multiplyMatrices(inv, o.matrixWorld),
                    ),
                );
            });
            return { root, bounds };
          })
          .catch((error) => {
            // Missing cached optional parts can be retried after reconnect.
            assemblyRoots.delete(src);
            throw error;
          });
        assemblyRoots.set(src, work);
      }
      return assemblyRoots.get(src);
    }
    if (progressive) {
      const instanceIndex = new Map(options.instances.map((i) => [i.id, i]));
      let first = true;
      model = new T.Group();
      orientAssembly(model);
      scene.add(model);
      host.dataset.assemblyInstances = String(instanceIndex.size);
      host.dataset.visibleInstances = "0";
      host.dataset.loadedInstances = "0";
      host.dataset.explode = "0";
      host.dataset.explodeMode = explodeMode;
      selectAssembly = async (visibleIds) => {
        if (dead) return;
        const version = ++selectionVersion;
        const requested = new Set(
          [...visibleIds].filter((id) => instanceIndex.has(id)),
        );
        const remaining = [...requested].filter((id) => !assemblyNodes.has(id));
        const byUrl = new Map();
        for (const id of remaining) {
          const inst = instanceIndex.get(id);
          if (!byUrl.has(inst.url)) byUrl.set(inst.url, []);
          byUrl.get(inst.url).push(inst);
        }
        function report(state, failed = 0) {
          if (dead || version !== selectionVersion) return;
          let visible = 0;
          for (const [id, { node }] of assemblyNodes) {
            node.visible = requested.has(id);
            if (node.visible) visible++;
          }
          batchesDirty = true;
          host.dataset.visibleInstances = String(visible);
          host.dataset.loadedInstances = String(assemblyNodes.size);
          host.dataset.selectionState = state;
          options.onProgress?.({
            selected: requested.size,
            visible,
            loaded: assemblyNodes.size,
            total: instanceIndex.size,
            state,
            failed,
          });
          return visible;
        }
        const urls = [...byUrl.keys()];
        let failed = 0;
        settlingHeavySelection = heavyAssembly && urls.length > 0;
        if (settlingHeavySelection && scheduledFrame) {
          cancelAnimationFrame(scheduledFrame);
          scheduledFrame = 0;
        }
        report(urls.length ? "loading" : "ready");
        if (urls.length && !first) {
          status.hidden = false;
          status.textContent = "Загрузка выбранных деталей…";
          render();
        }
        for (let j = 0; j < urls.length; j += 4) {
          if (dead || version !== selectionVersion) return;
          const batch = urls.slice(j, j + 4);
          // Failed offline assets do not erase the geometry already loaded.
          const results = await Promise.allSettled(batch.map(rootFor));
          if (dead || version !== selectionVersion) return;
          let added = 0;
          for (let k = 0; k < batch.length; k++) {
            const insts = byUrl.get(batch[k]);
            const result = results[k];
            if (result.status === "rejected") {
              failed += insts.length;
              continue;
            }
            const { root, bounds } = result.value;
            const renderBatch = batchFor(batch[k], root);
            for (const inst of insts) {
              if (assemblyNodes.has(inst.id)) continue;
              const node = renderBatch ? new T.Group() : root.clone(true);
              if (renderBatch) {
                node.scale.copy(root.scale);
                renderBatch.nodes.push(node);
              }
              node.name = inst.id;
              node.position
                .fromArray(inst.position)
                .addScaledVector(
                  new T.Vector3(...explodeVector(inst)),
                  explode,
                );
              node.rotation.fromArray([...inst.rotation, "XYZ"]);
              model.add(node);
              assemblyNodes.set(inst.id, { node, inst });
              assemblyBounds.set(inst.id, bounds);
              added++;
            }
          }
          report("loading", failed);
          if (!settlingHeavySelection) {
            if (added && !homeDistance) reframe();
            else if (added && (j % 16 === 0 || j + 4 >= urls.length)) render();
          }
        }
        if (dead || version !== selectionVersion) return;
        settlingHeavySelection = false;
        report(failed ? "partial" : "ready", failed);
        if (first) {
          first = false;
          setStatus("ready", "");
          options.onReady?.();
        }
        status.hidden = !failed;
        status.textContent = failed
          ? failed +
            " деталей недоступно. Остальные можно изучать. Повторите выбор после подключения."
          : "";
        reframe();
      };
      loading = selectAssembly(options.initialVisible).catch((error) => {
        if (dead || error.name === "AbortError") return;
        settlingHeavySelection = false;
        console.error("Progressive assembly:", error);
        setStatus("error", "Не удалось открыть сборку. Попробуйте ещё раз.");
      });
    } else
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
            orientAssembly(model);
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
    if (scheduledFrame) cancelAnimationFrame(scheduledFrame);
    scheduledFrame = 0;
    abort.abort();
    observer?.disconnect();
    controls?.dispose();
    for (const b of buttons) b.onclick = null;
    // Instance buffers are owned by the InstancedMesh, while source geometry
    // and materials are owned by the decoded roots.
    for (const batch of batches.values()) {
      if (!batch) continue;
      for (const { mesh } of batch.gpu) {
        mesh.removeFromParent();
        mesh.dispose();
      }
    }
    batches.clear();
    for (const root of loadedRoots) releaseModel(root);
    loadedRoots.clear();
    assemblyRoots.clear();
    assemblyBounds.clear();
    assemblyNodes.clear();
    model?.clear();
    scene.clear();
    texture.dispose();
    rendererLease?.release();
    rendererLease = null;
    renderer = null;
  };
  function reframe() {
    if (!model || dead) return;
    model.updateMatrixWorld(true);
    if (mirrorX) {
      for (const [key, id] of [['driverPedalX','pedals/brake/arm'],['driverAcceleratorX','pedals/accelerator/rod'],['driverRackX','steering-rack/pinion'],['driverWheelX','steering-column/wheel-frame'],['leftHubX','wheelends/lh/knuckle'],['rightHubX','wheelends/rh/knuckle']]) {
        const node = assemblyNodes.get(id)?.node;
        if (node) host.dataset[key] = String(node.getWorldPosition(new T.Vector3()).x);
      }
    }
    box = new T.Box3();
    for (const [id, { node }] of assemblyNodes)
      if (node.visible) {
        const local = assemblyBounds.get(id);
        box.union(
          local
            ? local.clone().applyMatrix4(node.matrixWorld)
            : new T.Box3().setFromObject(node),
        );
      }
    if (!box.isEmpty()) fit(true);
    else render();
  }
  dispose.setVehicleView = (name) => {
    const vector = options.vehicleViews?.[name];
    if (!model || dead || !vector) return;
    homeDirection = vector;
    host.dataset.vehicleView = name;
    fit(false);
  };
  if (mirrorX) host.dataset.vehicleView = 'default';
  dispose.setExplode = (value, mode = explodeMode) => {
    if (!isAssembly || !model || dead) return;
    const nextExplode = T.MathUtils.clamp(Number(value) || 0, 0, 1);
    const nextMode = mode === "sections" ? "sections" : "parts";
    if (progressive && explode === nextExplode && explodeMode === nextMode)
      return;
    explode = nextExplode;
    explodeMode = nextMode;
    for (const { node, inst } of assemblyNodes.values())
      node.position
        .fromArray(inst.position)
        .addScaledVector(new T.Vector3(...explodeVector(inst)), explode);
    host.dataset.explode = String(explode);
    host.dataset.explodeMode = explodeMode;
    batchesDirty = true;
    reframe();
  };
  dispose.setVisible = (visibleIds) => {
    if (!isAssembly || !model || dead) return;
    if (progressive) {
      return selectAssembly?.(visibleIds).catch((error) => {
        if (!dead && error.name !== "AbortError") {
          settlingHeavySelection = false;
          console.error("Progressive selection:", error);
          status.textContent =
            "Не удалось загрузить выбранные детали. Повторите выбор.";
          status.hidden = false;
          host.dataset.selectionState = "partial";
        }
      });
    }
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
