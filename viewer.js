import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { serviceParts } from "./service-scenes.js";
import { DEFAULT_VEHICLE_ID } from "./vehicle-registry.js";
import { modelUrl } from "./model-assets.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { raum } from "./raum.js";
import { acquireRenderer } from "./renderer-pool.js";

export function viewer(host, id) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(36, 1, 0.02, 60);
  const rendererLease = acquireRenderer(host, "3D-инструкция");
  const renderer = rendererLease.renderer;
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false;
  // Studio softboxes reflected in the glazing and curved panels.
  const studio = document.createElement("canvas");
  studio.width = 512;
  studio.height = 256;
  const sky = studio.getContext("2d");
  sky.fillStyle = "#25252a";
  sky.fillRect(0, 0, 512, 256);
  sky.fillStyle = "#b0bccf";
  sky.fillRect(0, 0, 512, 109);
  sky.fillStyle = "#fff";
  sky.fillRect(0, 73, 512, 19);
  for (const x of [10, 150, 300, 413]) sky.fillRect(x, 33, 33, 98);
  scene.environment = new T.CanvasTexture(studio);
  scene.environment.mapping = T.EquirectangularReflectionMapping;
  scene.environment.colorSpace = T.SRGBColorSpace;
  scene.environmentIntensity = 0.82;
  const light = new T.DirectionalLight(0xfff9ee, 2.64);
  light.position.set(-4, 7, 4);
  scene.add(light, new T.HemisphereLight(0xffffff, 0xb2b7cf, 0.84));
  const { shell, frame, parts, hinge } = raum();
  scene.add(shell, frame, ...Object.values(parts));
  // Shadows only need a new depth pass when geometry or visibility changes.
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = T.PCFShadowMap;
  renderer.shadowMap.autoUpdate = false;
  light.castShadow = true;
  light.shadow.mapSize.set(1024, 1024);
  Object.assign(light.shadow.camera, {
    left: -2.6,
    right: 2.6,
    top: 2.6,
    bottom: -2.6,
    near: 4,
    far: 13,
  });
  light.shadow.normalBias = 0.006;
  light.shadow.bias = -0.00018;
  light.shadow.radius = 2;
  scene.traverse((o) => {
    if (o.isMesh && !o.material.transparent) {
      o.castShadow = true;
      o.receiveShadow = true;
    }
  });
  const shade = document.createElement("canvas");
  shade.width = shade.height = 128;
  const ctx = shade.getContext("2d"),
    gradient = ctx.createRadialGradient(64, 64, 0, 64, 64, 64);
  gradient.addColorStop(0, "#200f07a0");
  gradient.addColorStop(0.58, "#200f0760");
  gradient.addColorStop(1, "#200f0700");
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, 128, 128);
  const shadow = new T.Mesh(
    new T.PlaneGeometry(5.8, 2.62),
    new T.MeshBasicMaterial({
      transparent: true,
      map: new T.CanvasTexture(shade),
      depthWrite: false,
    }),
  );
  shadow.rotation.x = -Math.PI / 2;
  frame.add(shadow);
  const modes = ["Кузов", "Внутри", "Салон", "Мотор", "Деталь"];
  let mode = 0,
    stepSpec = null,
    stageToken = 0,
    dead = false,
    single = "all",
    motionProgress = 0;
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder),
    assetCache = new Map(),
    stage = new T.Group();
  stage.visible = false;
  scene.add(stage);
  const footer = host.parentNode.querySelector("footer");
  const originalFooter = footer.innerHTML;
  const disposeModel = (root) =>
    root.traverse((o) => {
      o.geometry?.dispose();
      const mats = Array.isArray(o.material) ? o.material : [o.material];
      mats.forEach((m) => {
        m?.map?.dispose();
        m?.dispose();
      });
    });
  function asset(key) {
    const vehicleId = stepSpec?.vehicleId || DEFAULT_VEHICLE_ID;
    const cacheKey = vehicleId + "::" + key;
    if (!assetCache.has(cacheKey)) {
      const path = modelUrl(vehicleId, key);
      const pending = loader
        .loadAsync(path)
        .then((gltf) => {
          if (dead) {
            disposeModel(gltf.scene);
            return null;
          }
          return gltf.scene;
        })
        .catch((e) => {
          assetCache.delete(cacheKey);
          throw e;
        });
      assetCache.set(cacheKey, pending);
    }
    return assetCache.get(cacheKey);
  }
  function applyStageMotion(progress) {
    const motion = single === "all" ? stepSpec?.motion : null;
    for (const part of stage.children) {
      const base = part.userData.stageTransform;
      if (!base) continue;
      const action =
        motion?.items[part.name] || motion?.items[part.userData.partId];
      part.visible =
        !action ||
        (progress >= (action.visibleFrom ?? 0) &&
          progress <= (action.visibleTo ?? 1));
      part.position.fromArray(base.position);
      part.rotation.fromArray([...base.rotation, "XYZ"]);
      // Successive local offsets allow a collar to clear its post vertically
      // before moving aside, instead of drawing it through solid geometry.
      for (const segment of action?.segments || (action ? [action] : [])) {
        const phaseStart = segment.from ?? 0;
        const phaseEnd = segment.to ?? 1;
        const phase = T.MathUtils.clamp(
          (progress - phaseStart) / Math.max(0.001, phaseEnd - phaseStart),
          0,
          1,
        );
        if (segment.offset)
          part.position.addScaledVector(
            new T.Vector3(...segment.offset),
            phase,
          );
        if (segment.rotation) {
          part.rotation.x += segment.rotation[0] * phase;
          part.rotation.y += segment.rotation[1] * phase;
          part.rotation.z += segment.rotation[2] * phase;
        }
      }
    }
    stage.updateMatrixWorld(true);
  }
  function stageBounds() {
    const focus = single === "all" ? stepSpec?.localFocus : null;
    if (!focus) return new T.Box3().setFromObject(stage);
    const detail = new T.Box3();
    let found = false;
    for (const part of stage.children) {
      if (focus.exclude?.includes(part.userData.partId)) continue;
      if (part.userData.partId !== focus.part)
        detail.union(new T.Box3().setFromObject(part));
      else
        part.traverse((node) => {
          if (node.isMesh && node.name.includes(focus.node)) {
            detail.union(new T.Box3().setFromObject(node));
            found = true;
          }
        });
    }
    if (!found) return new T.Box3().setFromObject(stage);
    host.dataset.stageFocus = focus.node;
    return detail.expandByScalar(focus.padding || 0.005);
  }
  function frameStage() {
    const box = stageBounds();
    // Fit the complete motion range once; neither end of the teaching action clips.
    if (single === "all" && stepSpec?.motion && stage.children.length) {
      // Include every segment boundary as well as quarter points: short
      // remove/reinsert phases can reach their furthest travel between samples.
      const times = new Set([0, 0.25, 0.5, 0.75, 1]);
      for (const action of Object.values(stepSpec.motion.items || {})) {
        for (const segment of action.segments || [action]) {
          times.add(segment.from ?? 0);
          times.add(segment.to ?? 1);
        }
      }
      for (const progress of times) {
        applyStageMotion(progress);
        box.union(stageBounds());
      }
      applyStageMotion(motionProgress);
    }
    if (stepSpec?.focusNode) {
      const detail = new T.Box3();
      stage.traverse((node) => {
        if (node.isMesh && node.name.includes(stepSpec.focusNode))
          detail.union(new T.Box3().setFromObject(node));
      });
      if (!detail.isEmpty()) {
        box.copy(detail).expandByScalar(0.002);
        host.dataset.stageFocus = stepSpec.focusNode;
      }
    }
    if (box.isEmpty()) return;
    const sphere = box.getBoundingSphere(new T.Sphere());
    const fov = T.MathUtils.degToRad(camera.fov);
    const fit = Math.min(fov, 2 * Math.atan(Math.tan(fov / 2) * camera.aspect));
    const dist =
      (sphere.radius / Math.sin(fit / 2)) * (stepSpec.fitScale || 1.68);
    controls.target.copy(sphere.center);
    controls.minDistance = dist * 0.28;
    controls.maxDistance = dist * 4;
    camera.position
      .fromArray(
        (single !== "all" && stepSpec.partDirections?.[single]) ||
          stepSpec.direction || [1, 1, 2],
      )
      .normalize()
      .multiplyScalar(dist)
      .add(sphere.center);
    controls.maxPolarAngle = Math.PI;
    camera.near = 0.00005;
    camera.far = 60;
    camera.updateProjectionMatrix();
    controls.update();
    draw();
  }
  async function populateStage(spec, chosen) {
    const token = ++stageToken;
    stage.clear();
    // Display orientation can differ from the shared mechanical datum;
    // original local part geometry and motion transforms remain unchanged.
    stage.rotation.fromArray([
      ...(chosen === "all"
        ? spec.displayRotation || [0, 0, 0]
        : spec.partRotations?.[chosen] || [0, 0, 0]),
      "XYZ",
    ]);
    stage.scale.x = spec.displayMirrorX === true && (chosen === "all" || spec.mirroredParts?.includes(chosen)) ? -1 : 1;
    delete host.dataset.stageFocus;
    host.dataset.stageState = "loading";
    footer.textContent = "Загрузка 3D-деталей…";
    draw();
    const keys = chosen === "all" ? spec.ids : [chosen];
    try {
      const models = await Promise.all(keys.map(asset));
      if (dead || token !== stageToken || mode !== 5) return;
      for (let i = 0; i < keys.length; i++) {
        const root = models[i];
        if (!root) return;
        const key = keys[i];
        const poses =
          chosen === "all"
            ? spec.instances?.[key] || [spec.transforms?.[key]]
            : [null];
        for (const [index, pose] of poses.entries()) {
          const group = root.clone(true);
          group.name = poses.length > 1 ? `${key}#${index + 1}` : key;
          group.userData.partId = key;
          // Isolated parts are always shown at their original local origin.
          group.userData.stageTransform = {
            position: pose?.position || [0, 0, 0],
            rotation: pose?.rotation || [0, 0, 0],
          };
          stage.add(group);
        }
      }
      host.dataset.stageInstances = String(stage.children.length);
      applyStageMotion(motionProgress);
      host.dataset.stageMotion = String(motionProgress);
      host.dataset.stageState = "ready";
      host.dataset.stageParts = keys.join(",");
      footer.textContent = spec.focusNode
        ? "Метки щупа (условный вид)"
        : chosen === "all"
          ? "Вращайте и приближайте • отдельные детали"
          : serviceParts[chosen].title;
      frameStage();
    } catch (err) {
      if (dead || token !== stageToken || mode !== 5) return;
      console.error(err);
      host.dataset.stageState = "error";
      footer.textContent =
        "Не удалось загрузить 3D-детали. Выберите шаг повторно.";
    }
  }
  const draw = () => { if (!dead) renderer.render(scene, camera); };
  controls.addEventListener("change", draw);
  const tabs = host.parentNode.querySelector(".modes");
  function reset() {
    renderer.shadowMap.needsUpdate = true;
    // New catalogue-only guides need no fake placeholder in the legacy car.
    // The Detail tab opens their stage; when the guide is complete, use
    // the engine overview rather than reading a missing legacy object.
    if (mode === 4 && !parts[id]) {
      mode = stepSpec?.mode === 5 ? 5 : 3;
    }
    const visual = mode === 5;
    stage.visible = visual;
    host.parentElement.classList.toggle("service-stage", visual);
    if (visual) {
      host.parentElement.classList.remove("cabin", "engine");
      shell.visible = frame.visible = false;
      Object.values(parts).forEach((p) => (p.visible = false));
      camera.fov = 32;
      if (host.clientWidth && host.clientHeight)
        camera.setViewOffset(
          host.clientWidth,
          host.clientHeight,
          0,
          Math.min(38, host.clientHeight * 0.09),
          host.clientWidth,
          host.clientHeight,
        );
      camera.updateProjectionMatrix();
      scene.environmentIntensity = 0.95;
      light.intensity = 2.64;
      renderer.shadowMap.enabled = false;
      Array.from(tabs.children).forEach((b) => (b.className = ""));
      frameStage();
      return;
    }
    ++stageToken;
    stage.clear();
    delete host.dataset.stageState;
    delete host.dataset.stageParts;
    delete host.dataset.stageMotion;
    delete host.dataset.stageInstances;
    delete host.dataset.stageFocus;
    footer.innerHTML = originalFooter;
    renderer.shadowMap.enabled = true;
    camera.near = 0.02;
    const w = host.clientWidth,
      h = host.clientHeight;
    if (w && h) camera.setViewOffset(w, h, 0, 40, w, h);
    camera.updateProjectionMatrix();
    const cabin = mode === 2;
    host.parentElement.classList.toggle("cabin", cabin);
    camera.fov = cabin ? 88 : 32;
    camera.updateProjectionMatrix();
    const engine = mode === 3,
      detail = mode === 4,
      cutaway = mode === 1;
    host.parentElement.classList.toggle("engine", engine);
    scene.environmentIntensity = cabin ? 1.42 : 0.82;
    light.intensity = cabin ? 1.39 : 2.64;
    hinge.rotation.z = engine ? -1.17 : 0;
    shell.visible = !detail && !cutaway;
    frame.visible = !detail;
    for (const [key, p] of Object.entries(parts)) {
      const exterior = ["lamp", "wiper"].includes(key);
      p.visible = detail ? key === id : engine || exterior || cutaway;
      if (cutaway && exterior && key !== id) p.visible = false;
    }
    parts[id]?.traverse((o) => {
      if (o.material) o.material.emissive.set(cutaway ? 0xa43400 : 0);
    });
    const target = detail
      ? parts[id].position
      : engine
        ? new T.Vector3(-1.456, 0.724, 0)
        : new T.Vector3(0, 0.8, 0);
    controls.target.copy(target);
    const size = detail
      ? {
          lamp: 1.92,
          wiper: 1.44,
          oil: 0.74,
          battery: 0.52,
          filter: 0.48,
          washer: 0.57,
        }[id]
      : engine
        ? 1.77
        : 4.8;
    const dist =
      (size * (mode === 1 ? 2.21 : 1.86)) / Math.min(camera.aspect, 1.23);
    controls.minDistance = dist * 0.18;
    controls.maxDistance = dist * 2.5;
    camera.position
      .set(-1.45, mode === 1 ? 2.2 : 0.431, 1.65)
      .setLength(dist)
      .add(target);
    if (engine) {
      camera.position.set(-1.17, 1.78, -0.164).setLength(dist).add(target);
      controls.maxPolarAngle = 1.35;
    } else controls.maxPolarAngle = Math.PI;
    if (cabin) {
      controls.minDistance = 0.27;
      controls.maxDistance = 0.61;
      controls.target.set(-0.55, 0.868, -0.174);
      camera.position.set(-0.092, 1.18, -0.185);
    }
    controls.update();
    Array.from(tabs.children).forEach(
      (b, i) => (b.className = i === mode ? "active" : ""),
    );
    draw();
  }
  modes.forEach((name, i) => {
    const b = document.createElement("button");
    b.textContent = name;
    b.onclick = () => {
      mode = i;
      reset();
      if (mode === 5 && stepSpec) populateStage(stepSpec, single);
    };
    tabs.append(b);
  });
  const [plus, minus, home] =
    host.parentNode.querySelectorAll(".controls button");
  function zoom(f) {
    camera.position.sub(controls.target).multiplyScalar(f).add(controls.target);
    controls.update();
  }
  plus.onclick = () => zoom(0.8);
  minus.onclick = () => zoom(1.25);
  home.onclick = reset;
  const observer = new ResizeObserver(() => {
    if (dead) return;
    const w = host.clientWidth,
      h = host.clientHeight;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    if (w && h && mode !== 5) camera.setViewOffset(w, h, 0, 40, w, h);
    reset();
  });
  observer.observe(host);
  const dispose = () => {
    dead = true;
    ++stageToken;
    stage.clear();
    assetCache.forEach((p) =>
      p
        .then((root) => {
          if (root) disposeModel(root);
        })
        .catch(() => {}),
    );
    observer.disconnect();
    controls.dispose();
    scene.traverse((o) => {
      o.geometry?.dispose();
      o.material?.map?.dispose();
      o.material?.dispose();
    });
    light.shadow.dispose();
    scene.environment.dispose();
    rendererLease.release();
  };
  dispose.setStep = (spec, chosen = "all") => {
    if (dead) return;
    stepSpec = spec;
    single = chosen;
    motionProgress = 0;
    mode = spec?.mode ?? 0;
    reset();
    if (mode === 5) populateStage(spec, single);
  };
  dispose.setMotion = (progress) => {
    if (dead || mode !== 5 || single !== "all" || !stepSpec?.motion) return;
    motionProgress = T.MathUtils.clamp(Number(progress) || 0, 0, 1);
    applyStageMotion(motionProgress);
    host.dataset.stageMotion = String(motionProgress);
    draw();
  };
  return dispose;
}
