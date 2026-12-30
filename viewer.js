import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { raum } from "./raum.js";

export function viewer(host, id) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(36, 1, 0.02, 60);
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  host.append(renderer.domElement);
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
  let mode = 0;
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);
  const tabs = host.parentNode.querySelector(".modes");
  function reset() {
    renderer.shadowMap.needsUpdate = true;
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
    parts[id].traverse((o) => {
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
    const w = host.clientWidth,
      h = host.clientHeight;
    renderer.setSize(w, h);
    camera.aspect = w / h;
    camera.setViewOffset(w, h, 0, 40, w, h);
    reset();
  });
  observer.observe(host);
  return () => {
    observer.disconnect();
    controls.dispose();
    scene.traverse((o) => {
      o.geometry?.dispose();
      o.material?.map?.dispose();
      o.material?.dispose();
    });
    light.shadow.dispose();
    scene.environment.dispose();
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
