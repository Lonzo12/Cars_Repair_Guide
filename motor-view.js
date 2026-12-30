import * as T from "three";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";
import { MeshoptDecoder } from "three/addons/libs/meshopt_decoder.module.js";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";

// A neutral photographic sweep with broad overhead and narrow side reflectors.
// Keep radiance above one so rough cast metal and machined surfaces read differently.
function studio() {
  const w = 512,
    h = 256,
    pixels = new Float32Array(w * h * 4);
  for (let j = 0; j < h; j++)
    for (let i = 0; i < w; i++) {
      const a = (i / w - 0.5) * 2 * Math.PI,
        b = (j / h - 0.5) * Math.PI;
      const x = Math.cos(a) * Math.cos(b),
        y = Math.sin(b),
        z = Math.sin(a) * Math.cos(b);
      const top = y > 0.78 && Math.abs(x) < 0.5 ? 3.3 : 0;
      const soft = x < -0.58 && y > 0.09 && z > 0.08 && z < 0.73 ? 6 : 0;
      const rim = z < -0.62 && y > 0.16 && y < 0.62 ? 5 : 0;
      const base =
        0.095 +
        0.22 * Math.max(y, 0) +
        (x > 0.72 && y > -0.18 && Math.abs(z) < 0.23 ? 3 : 0);
      pixels.set(
        [
          base + top + soft + rim * 0.68,
          base + top + soft * 0.94 + rim * 0.84,
          base + top + soft * 0.86 + rim,
          1,
        ],
        (j * w + i) * 4,
      );
    }
  const texture = new T.DataTexture(pixels, w, h, T.RGBAFormat, T.FloatType);
  texture.mapping = T.EquirectangularReflectionMapping;
  texture.needsUpdate = true;
  return texture;
}

function surfaceFinish(mat) {
  const cast = ["aluminum", "iron", "shield", "oxide"].includes(mat.name);
  const strength = cast ? "1.0" : "0.32";
  mat.customProgramCacheKey = () => strength;
  mat.onBeforeCompile = (shader) => {
    shader.vertexShader =
      "varying vec3 metric;\n" +
      shader.vertexShader.replace(
        "#include <begin_vertex>",
        "#include <begin_vertex>\nmetric=(modelMatrix*vec4(position,1.)).xyz;",
      );
    shader.fragmentShader =
      `
 varying vec3 metric;
 float hash3(vec3 p){
 p=fract(p*vec3(.1031,.1030,.0973));
 p+=dot(p,p.yzx+33.33);
 return fract((p.x+p.y)*p.z);
 }
 float noise3(vec3 p){
 vec3 i=floor(p),t=fract(p); t=t*t*(3.-2.*t);
 vec3 h=vec3(1.,0.,0.);
 return mix(mix(mix(hash3(i),hash3(i+h),t.x),mix(hash3(i+h.yxy),hash3(i+h+h.yxy),t.x),t.y),
 mix(mix(hash3(i+h.yyx),hash3(i+h+h.yyx),t.x),mix(hash3(i+h.yxx),hash3(i+1.),t.x),t.y),t.z);
 }
 ` +
      shader.fragmentShader
        .replace(
          "#include <color_fragment>",
          `
 #include <color_fragment>
 float grain=hash3(floor(metric*1230.))-.5;
 float patina=noise3(metric*48.)-.5;
 float mottling=noise3(metric*150.)-.5;
 diffuseColor.rgb*=1.+${strength}*(.115*grain+.23*patina+.18*mottling);
 `,
        )
        .replace(
          "#include <roughnessmap_fragment>",
          `
 #include <roughnessmap_fragment>
 roughnessFactor=clamp(roughnessFactor+${strength}*(.07*grain+.18*mottling),.16,.96);
 `,
        );
  };
}
const angles = {
  "Общий вид": [-0.88, 0.905, 1.58],
  Выпуск: [0, 0.13, 1],
  Ремень: [-1, 0.1, 0.01],
  Впуск: [0.13, 0.36, -1],
  Сверху: [0, 1, 0.001],
};
function release(group) {
  group.traverse((obj) => {
    obj.geometry?.dispose();
    obj.material?.dispose();
  });
}
export function showEngine(root) {
  const host = root.querySelector(".motor-canvas"),
    notice = host.querySelector("span");
  const renderer = new T.WebGLRenderer({ alpha: true, antialias: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = T.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.04;
  const camera = new T.PerspectiveCamera(30, 1, 0.015, 14),
    scene = new T.Scene();
  scene.environment = studio();
  scene.environmentIntensity = 0.88;
  host.appendChild(renderer.domElement);
  const ctrl = new OrbitControls(camera, renderer.domElement);
  ctrl.screenSpacePanning = true;
  ctrl.zoomToCursor = true;
  const key = new T.DirectionalLight(0xffecda, 2.4);
  key.position.set(-3, 5, 3);
  const rim = new T.DirectionalLight(0xc4ddff, 2.1);
  rim.position.set(1, 3, -4);
  scene.add(key, rim, new T.HemisphereLight(0xf9fcff, 0xdabda9, 0.46));
  let dead = false,
    loaded = false,
    active = Object.keys(angles)[0];
  const render = () => {
    if (loaded && !dead) renderer.render(scene, camera);
  };
  const buttons = root.querySelector(".motor-views");
  function select(name) {
    active = name;
    ctrl.target.set(-0.012, 0.312, 0.006);
    const distance =
      (camera.aspect < 0.85 ? 0.754 : 0.837) /
      Math.tan((camera.fov * Math.PI) / 360) /
      2 /
      Math.min(camera.aspect, 1);
    camera.position
      .copy(ctrl.target)
      .add(new T.Vector3(...angles[name]).setLength(distance));
    ctrl.minDistance = 0.39;
    ctrl.maxDistance = distance * 2.7;
    ctrl.update();
    for (const b of buttons.children)
      b.setAttribute("aria-pressed", b.textContent === name);
    render();
  }
  for (const name of Object.keys(angles)) {
    const b = document.createElement("button");
    b.textContent = name;
    b.onclick = () => select(name);
    buttons.append(b);
  }
  ctrl.addEventListener("change", render);
  ctrl.addEventListener("start", () => {
    for (const b of buttons.children) b.setAttribute("aria-pressed", "false");
  });
  const resize = new ResizeObserver(() => {
    const w = host.clientWidth,
      h = host.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    select(active);
  });
  resize.observe(host);
  function zoom(scale) {
    const dir = camera.position.clone().sub(ctrl.target).multiplyScalar(scale);
    camera.position.copy(ctrl.target).add(dir);
    ctrl.update();
  }
  const [plus, minus, home] = root.querySelectorAll(".motor-zoom button");
  plus.onclick = () => zoom(0.8);
  minus.onclick = () => zoom(1.25);
  home.onclick = () => select("Общий вид");
  new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).load(
    "/5e-fe.glb",
    ({ scene: model }) => {
      if (dead) {
        release(model);
        return;
      }
      model.traverse((obj) => {
        if (obj.isMesh) surfaceFinish(obj.material);
      });
      scene.add(model);
      loaded = true;
      select(active);
      notice.remove();
      host.dataset.ready = "true";
    },
    undefined,
    (err) => {
      console.error(err);
      notice.textContent = "Не удалось загрузить 5E-FE. Обновите страницу.";
    },
  );
  return () => {
    dead = true;
    resize.disconnect();
    ctrl.dispose();
    release(scene);
    scene.environment.dispose();
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
