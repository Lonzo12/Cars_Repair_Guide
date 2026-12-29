import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";

export function viewer(host, id) {
  const scene = new T.Scene(),
    camera = new T.PerspectiveCamera(36, 1, 0.02, 60);
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  host.append(renderer.domElement);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enablePan = false;
  const light = new T.DirectionalLight(0xfff9ee, 2.6);
  light.position.set(-4, 7, 4);
  scene.add(light, new T.HemisphereLight(0xffffff, 0xb2b7cf, 1.9));
  const shell = new T.Group(),
    frame = new T.Group(),
    parts = {};
  scene.add(shell, frame);
  const silver = 0xd8dce1,
    glass = 0x354556,
    dark = 0x23252a,
    metal = 0x808991,
    orange = 0xff5600;
  function mesh(group, geometry, color, x, y, z) {
    const obj = new T.Mesh(
      geometry,
      new T.MeshStandardMaterial({ color, roughness: 0.55, metalness: 0.17 }),
    );
    group.add(obj);
    obj.position.set(x, y, z);
    return obj;
  }
  function box(group, c, x, y, z, w, h, d, r = 0.03) {
    return mesh(group, new RoundedBoxGeometry(w, h, d, 2, r), c, x, y, z);
  }
  function disk(group, c, x, y, z, r, d) {
    const o = mesh(group, new T.CylinderGeometry(r, r, d, 36), c, x, y, z);
    o.rotation.x = Math.PI / 2;
    return o;
  }
  function part(key, x, y, z) {
    const group = new T.Group();
    group.position.set(x, y, z);
    scene.add(group);
    parts[key] = group;
    return group;
  }
  box(frame, dark, 0, 0.32, 0, 3.78, 0.16, 1.4);
  box(shell, silver, 0, 0.65, 0, 4.02, 0.73, 1.67, 0.19);
  box(shell, silver, -1.52, 0.96, 0, 0.93, 0.13, 1.48, 0.06).rotation.z = 0.09;
  box(shell, silver, 0.56, 1.28, 0, 2.5, 0.64, 1.55, 0.18);
  box(shell, silver, 0.53, 1.59, 0, 2.54, 0.09, 1.46, 0.04);
  const slope = new T.Shape();
  slope.moveTo(-1.26, 1);
  slope.lineTo(-0.65, 1.58);
  slope.lineTo(-0.63, 1);
  slope.closePath();
  mesh(
    shell,
    new T.ExtrudeGeometry(slope, { depth: 1.51, bevelEnabled: false }),
    glass,
    0,
    0,
    -0.755,
  );
  for (const side of [-1, 1]) {
    box(shell, silver, -0.99, 1.3, side * 0.75, 0.07, 0.86, 0.064).rotation.z =
      -0.79;
  }
  box(shell, glass, -0.99, 1.3, 0, 0.09, 0.84, 1.46).rotation.z = -0.79;
  box(shell, glass, 1.81, 1.3, 0, 0.06, 0.52, 1.38);
  box(shell, dark, -2, 0.75, 0, 0.05, 0.18, 0.71);
  for (let i = 0; i < 4; i++)
    box(shell, metal, -2.03, 0.69 + 0.04 * i, 0, 0.02, 0.014, 0.68);
  for (let s of [-1, 1]) {
    box(shell, silver, s * 1.92, 0.44, 0, 0.25, 0.25, 1.66, 0.09);
    box(shell, dark, s * 2.04, 0.5, 0, 0.03, 0.06, 1.47);
    box(shell, 0xfff7e2, s * 2.06, 0.49, 0, 0.02, 0.15, 0.36);
    box(shell, 0xc83626, 1.96, 0.84, s * 0.69, 0.08, 0.29, 0.21);
    box(shell, dark, 0.08, 0.61, s * 0.836, 3.64, 0.06, 0.018);
    box(shell, silver, -0.86, 1.07, s * 0.902, 0.22, 0.14, 0.18, 0.06);
    for (let [x, w] of [
      [-0.3, 0.69],
      [0.61, 0.99],
      [1.44, 0.54],
    ]) {
      box(shell, glass, x, 1.29, s * 0.772, w, 0.51, 0.045, 0.02);
      if (x < 1) {
        box(
          shell,
          metal,
          x + w / 2 - 0.13,
          0.896,
          s * 0.84,
          0.17,
          0.045,
          0.025,
        );
        box(shell, metal, x + w / 2 + 0.02, 0.68, s * 0.835, 0.009, 0.56, 0.01);
      }
    }
    for (let x of [-1.29, 1.29]) {
      disk(frame, dark, x, 0.34, s * 0.79, 0.34, 0.205);
      disk(frame, metal, x, 0.34, s * 0.898, 0.225, 0.02);
      disk(frame, dark, x, 0.34, s * 0.914, 0.181, 0.02);
      for (let i = 0; i < 6; i++)
        box(frame, silver, x, 0.34, s * 0.93, 0.395, 0.034, 0.018).rotation.z =
          (i * Math.PI) / 6;
      disk(frame, silver, x, 0.34, s * 0.95, 0.077, 0.02);
    }
    for (let x of [-0.24, 0.78]) {
      box(frame, 0x635d57, x, 0.57, s * 0.36, 0.55, 0.2, 0.56, 0.08);
      box(
        frame,
        0x635d57,
        x + 0.28,
        0.89,
        s * 0.36,
        0.16,
        0.71,
        0.56,
        0.08,
      ).rotation.z = 0.12;
      box(frame, dark, x + 0.31, 1.28, s * 0.36, 0.16, 0.18, 0.32);
    }
  }
  box(frame, metal, -0.73, 0.82, 0, 0.21, 0.31, 1.41);
  mesh(
    frame,
    new T.TorusGeometry(0.17, 0.023, 12, 32),
    dark,
    -0.57,
    1.05,
    -0.38,
  ).rotation.y = 1.27;
  box(frame, metal, -1.31, 0.64, 0, 0.66, 0.48, 0.72);
  box(frame, dark, -1.8, 0.6, 0, 0.09, 0.42, 1.2);
  for (let z = -0.55; z < 0.56; z += 0.06)
    box(frame, metal, -1.86, 0.6, z, 0.02, 0.36, 0.016);
  const oil = part("oil", -1.32, 0.88, 0);
  box(oil, metal, 0, 0, 0, 0.49, 0.12, 0.7);
  for (let i = -2; i <= 2; i++)
    box(oil, silver, i * 0.066, 0.07, 0, 0.025, 0.03, 0.61);
  disk(oil, dark, -0.12, 0.1, 0.2, 0.075, 0.064).rotation.x = 0;
  const battery = part("battery", -1.52, 0.74, 0.54);
  box(battery, dark, 0, 0, 0, 0.37, 0.33, 0.26);
  for (let s of [-1, 1])
    disk(
      battery,
      s > 0 ? 0xce3535 : metal,
      s * 0.12,
      0.18,
      0,
      0.03,
      0.04,
    ).rotation.x = 0;
  const filter = part("filter", -1.2, 0.78, -0.54);
  box(filter, dark, 0, 0, 0, 0.46, 0.24, 0.3);
  for (let i = -4; i <= 4; i++)
    box(filter, metal, i * 0.045, 0.13, 0, 0.022, 0.04, 0.26);
  const washer = part("washer", -1, 0.74, 0.55);
  box(washer, 0xe7f7ff, 0, 0, 0, 0.24, 0.35, 0.22);
  disk(washer, 0x458acc, 0, 0.19, 0, 0.071, 0.05).rotation.x = 0;
  const lamp = part("lamp", -1.975, 0.79, 0),
    wiper = part("wiper", -1.2, 1.15, 0);
  for (let s of [-1, 1]) {
    box(lamp, 0xfff8da, 0, 0, s * 0.575, 0.08, 0.164, 0.4);
    box(wiper, dark, 0, 0, s * 0.326, 0.05, 0.036, 0.6).rotation.x = 0.09;
  }
  parts[id].traverse((o) => {
    if (o.material) {
      o.material.color.set(orange);
      o.material.emissive.set(0x8c2600);
    }
  });
  let mode = 0;
  const draw = () => renderer.render(scene, camera);
  controls.addEventListener("change", draw);
  const tabs = host.parentNode.querySelector(".modes");
  function reset() {
    shell.visible = mode === 0;
    frame.visible = mode !== 2;
    for (const [k, p] of Object.entries(parts))
      p.visible =
        mode === 2
          ? k === id
          : mode === 1
            ? k !== "wiper" || id === "wiper"
            : ["lamp", "wiper"].includes(k);
    const target = mode === 2 ? parts[id].position : new T.Vector3(0, 0.8, 0);
    controls.target.copy(target);
    const size =
      mode === 2 ? { lamp: 2, wiper: 1.55, oil: 1 }[id] || 0.75 : 4.8;
    const dist =
      (size * (mode === 1 ? 1.91 : 1.74)) / Math.min(camera.aspect, 1.23);
    controls.minDistance = dist * 0.18;
    controls.maxDistance = dist * 2.5;
    camera.position
      .set(-1.15, mode === 1 ? 2.2 : 0.64, 1.65)
      .setLength(dist)
      .add(target);
    controls.update();
    Array.from(tabs.children).forEach(
      (b, i) => (b.className = i === mode ? "active" : ""),
    );
    draw();
  }
  ["Кузов", "Внутри", "Деталь"].forEach((name, i) => {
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
      o.material?.dispose();
    });
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
