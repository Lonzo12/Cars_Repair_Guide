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
  scene.environmentIntensity = 1.25;
  const light = new T.DirectionalLight(0xfff9ee, 2.15);
  light.position.set(-4, 7, 4);
  scene.add(light, new T.HemisphereLight(0xffffff, 0xb2b7cf, 1.12));
  const { shell, frame, parts } = raum();
  scene.add(shell, frame, ...Object.values(parts));
  const orange = 0xff5900;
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
  parts[id].traverse((o) => {
    if (o.material) {
      o.material.color.lerp(new T.Color(orange), 0.58);
      o.material.emissive.set(0x471500);
    }
  });
  let mode = 0;
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);
  const tabs = host.parentNode.querySelector(".modes");
  function reset() {
    const cabin = mode === 2;
    host.parentElement.classList.toggle("cabin", cabin);
    camera.fov = cabin ? 94 : 36;
    camera.updateProjectionMatrix();
    shell.visible = mode === 0 || cabin;
    frame.visible = mode !== 3;
    for (const [k, p] of Object.entries(parts))
      p.visible =
        mode === 3
          ? k === id
          : mode === 1
            ? !["lamp", "wiper"].includes(k) || k === id
            : ["lamp", "wiper"].includes(k);
    const target = mode === 3 ? parts[id].position : new T.Vector3(0, 0.8, 0);
    controls.target.copy(target);
    const size =
      mode === 3 ? { lamp: 2, wiper: 1.55, oil: 1 }[id] || 0.75 : 4.8;
    const dist =
      (size * (mode === 1 ? 1.98 : 1.67)) / Math.min(camera.aspect, 1.23);
    controls.minDistance = dist * 0.18;
    controls.maxDistance = dist * 2.5;
    camera.position
      .set(-1.45, mode === 1 ? 2.2 : 0.55, 1.65)
      .setLength(dist)
      .add(target);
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
  ["Кузов", "Внутри", "Салон", "Деталь"].forEach((name, i) => {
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
    scene.environment.dispose();
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
