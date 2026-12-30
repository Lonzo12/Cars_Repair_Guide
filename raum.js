import { formCorners, detailing } from "./exterior.js";
import { cockpit, markings, upholstery } from "./cabin.js";
import { engine } from "./engine.js";
import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import { mergeGeometries } from "three/addons/utils/BufferGeometryUtils.js";

// GF-EXZ10, metres. X points towards the tail, Y up, Z towards the passenger door.
// Toyota dimensions and references in README. Intermediate sections are estimates.
export const specs = {
  length: 4.045,
  width: 1.685,
  height: 1.535,
  base: 2.52,
  tracks: [1.4, 1.395],
};
export function raum() {
  const shell = new T.Group(),
    frame = new T.Group(),
    parts = {};
  const part = (name, x, y, z) => {
    const p = (parts[name] = new T.Group());
    p.position.set(x, y, z);
    return p;
  };
  const paint = 0xbec6ce,
    rubber = 0x161619,
    trim = 0x34353b,
    glass = 0x24303c,
    alloy = 0x929ba4,
    chrome = 0xe2e6eb,
    red = 0xaf1016;
  const material = (color) =>
    new T.MeshStandardMaterial({
      color,
      side: T.DoubleSide,
      metalness:
        color === paint
          ? 0.52
          : color === chrome
            ? 0.73
            : color === alloy
              ? 0.48
              : 0.08,
      roughness:
        color === glass
          ? 0.13
          : color === paint
            ? 0.26
            : color === chrome
              ? 0.21
              : 0.57,
    });
  function mesh(parent, c, g, x = 0, y = 0, z = 0) {
    const o = new T.Mesh(g, material(c));
    o.position.set(x, y, z);
    parent.add(o);
    return o;
  }
  function box(p, c, x, y, z, w, h, d, r = 0.012) {
    return mesh(
      p,
      c,
      Math.min(w, h, d) < 0.011
        ? new T.BoxGeometry(w, h, d)
        : new RoundedBoxGeometry(w, h, d, 1, r),
      x,
      y,
      z,
    );
  }
  function disk(p, c, x, y, z, r, d, axis = "z") {
    const o = mesh(p, c, new T.CylinderGeometry(r, r, d, 36), x, y, z);
    if (axis === "z") o.rotation.x = Math.PI / 2;
    if (axis === "x") o.rotation.z = Math.PI / 2;
    return o;
  }
  function pipe(p, c, r, ...points) {
    const curve = new T.CatmullRomCurve3(
      points.map((v) => new T.Vector3(...v)),
    );
    return mesh(
      p,
      c,
      new T.TubeGeometry(curve, points.length * 4, r, 7, false),
    );
  }
  // Parametric patches share edge samples at the belt line and arches.
  function surface(p, c, m, n, f) {
    const xyz = [],
      indices = [];
    for (let j = 0; j <= n; j++)
      for (let i = 0; i <= m; i++) {
        xyz.push(...f(i / m, j / n));
        const a = j * (m + 1) + i,
          b = a + m + 1;
        if (i < m && j < n) indices.push(a, b, a + 1, b, b + 1, a + 1);
      }
    const g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(xyz, 3));
    g.setIndex(indices);
    g.computeVertexNormals();
    return mesh(p, c, g);
  }
  const mix = T.MathUtils.lerp;
  const axles = [-1.235, -1.235 + specs.base];
  const half = specs.length / 2;
  const width = (x) =>
    specs.width / 2 - 0.119 * Math.pow(Math.abs(x) / half, 9);
  const belt = (x) =>
    0.974 + 0.018 * x - 0.18 * Math.pow(Math.max(0, -x - 0.98), 1.5);
  const side = (x, y) =>
    width(x) -
    0.049 * ((y - 0.62) / 0.42) ** 2 -
    0.009 * Math.exp(-(((y - 0.547) / 0.032) ** 2)) -
    0.012 * Math.exp(-(((y - 0.264) / 0.036) ** 2));
  const arch = (x) => Math.min(...axles.map((a) => Math.abs(a - x)));
  function sill(x) {
    const d = arch(x);
    return d < 0.35 ? 0.3 + Math.sqrt(0.35 ** 2 - d * d) : 0.19;
  }
  const nose = (z) => -half + 0.134 * z * z;
  const tail = (z) => half - 0.083 * z * z;
  for (const s of [-1, 1]) {
    surface(shell, paint, 340, 16, (u, v) => {
      const x = mix(-1.949, 1.977, u),
        y = mix(sill(x), belt(x), v);
      return [x, y, s * side(x, y)];
    });
    for (const a of axles) {
      const edge = Array.from({ length: 31 }, (_, i) => {
        const t = (i * Math.PI) / 30,
          x = a + 0.35 * Math.cos(t),
          y = 0.3 + 0.35 * Math.sin(t);
        return [x, y, s * (side(x, y) - 0.0085)];
      });
      pipe(shell, paint, 0.009, ...edge);
      surface(shell, rubber, 40, 2, (u, v) => [
        a + 0.35 * Math.cos(Math.PI * u),
        0.3 + 0.35 * Math.sin(Math.PI * u),
        s * mix(0.61, 0.824, v),
      ]);
    }
    box(shell, trim, 0.022, 0.203, 0.789 * s, 1.82, 0.044, 0.057);
    box(shell, alloy, 0.02, 0.584, 0.829 * s, 1.81, 0.061, 0.027);
    pipe(
      shell,
      trim,
      0.014,
      ...[1.294, 1.52, 1.71, 1.88].map((x) => [
        x,
        0.666,
        s * (side(x, 0.666) - 0.011),
      ]),
    );
    for (const x of [-0.87, 0.03, 0.934]) {
      pipe(
        shell,
        trim,
        0.0035,
        ...[0.225, 0.4, 0.56, 0.62, 0.66, 0.83, 0.964].map((y) => {
          const q = x + (x === 0.934 ? 0.22 : 0) * Math.max(0, y - 0.66);
          return [q, y, s * Math.min(side(q, y) + 0.0005, 0.838)];
        }),
      );
    }
    for (const x of [-0.088, 0.154]) {
      box(shell, trim, x, 0.883, 0.818 * s, 0.176, 0.042, 0.024);
      box(shell, alloy, x, 0.89, 0.83 * s, 0.136, 0.018, 0.024);
    }
    box(shell, 0xdd8619, -1.02, 0.719, 0.835 * s, 0.071, 0.032, 0.012);
    box(shell, trim, -0.737, 1.015, 0.829 * s, 0.123, 0.046, 0.146);

    box(shell, glass, -0.676, 1.081, 0.925 * s, 0.012, 0.109, 0.179);
  }
  // Low bonnet, raked screen, crowned roof and curved hatch.
  const pane = (x, y, z) => [
    x,
    y,
    z * (0.798 - 0.226 * (y - 0.95) + 0.013 * Math.sin((y - 0.95) * 5.7)),
  ];
  const roofEdge = specs.height - 0.035;
  const bonnet = new T.Group();
  const hoodPoint = (t, v) => {
    const x = mix(-2.005 + 0.059 * t * t, -1.126 + 0.058 * t * t, v);
    return [
      x,
      mix(
        0.77 - 0.009 * t * t,
        belt(x) + 0.032 * (1 - t * t),
        Math.min(1, v * 6),
      ),
      t * side(x, belt(x)),
    ];
  };
  const split = (v) => 0.585 + 0.299 * Math.sin((v * Math.PI) / 2);
  surface(bonnet, paint, 48, 24, (u, v) =>
    hoodPoint((u * 2 - 1) * split(v), v),
  );
  for (const s of [-1, 1]) {
    surface(shell, paint, 14, 24, (u, v) =>
      hoodPoint(s * mix(split(v), 1, u), v),
    );
    pipe(
      shell,
      trim,
      0.0026,
      ...Array.from({ length: 25 }, (_, j) =>
        hoodPoint(s * split(j / 24), j / 24),
      ),
    );
    pipe(
      bonnet,
      paint,
      0.018,
      ...[0.12, 0.39, 0.63, 0.84, 0.94].map((v) => {
        const [x, y, z] = hoodPoint(s * split(v) * 0.76, v);
        return [x, y - 0.019, z];
      }),
    );
  }
  surface(shell, glass, 40, 15, (u, v) => {
    const t = 2 * u - 1,
      y = mix(0.952, roofEdge, v);
    return pane(
      mix(-1.134, -0.43, v) +
        0.065 * t * t -
        0.033 * Math.sin(Math.PI * v) * (1 - t * t),
      y + 0.032 * (1 - t * t),
      t,
    );
  });
  surface(shell, paint, 42, 34, (u, v) => {
    const t = 2 * u - 1,
      x = mix(-0.43 + 0.065 * t * t, 1.695 - 0.023 * t * t, v);
    return [x, roofEdge + 0.035 * (1 - t * t), t * 0.675];
  });
  surface(shell, glass, 42, 18, (u, v) => {
    const t = 2 * u - 1,
      y = mix(1.005, roofEdge, v);
    return pane(
      mix(1.966, 1.698, v) - 0.039 * t * t,
      y + 0.031 * (1 - t * t),
      t,
    );
  });
  for (const s of [-1, 1]) {
    const point = (x, y) => pane(x, y, s);
    const strip = (c, a, b, d, e, y0 = 0.947, y1 = 1.504) => {
      surface(shell, c, 10, 10, (u, v) =>
        pane(
          mix(mix(a, b, v), mix(d, e, v), u),
          mix(y0, y1, v),
          s * (c === glass ? 1 : c === trim ? 1.006 : 1.012),
        ),
      );
    };
    strip(paint, -1.1, -0.39, -0.94, -0.309);
    strip(glass, -0.94, -0.309, 1.946, 1.675);
    strip(paint, 1.047, 1.152, 1.239, 1.335);
    strip(trim, -0.015, 0.048, 0.07, 0.137);
    strip(trim, 0.81, 0.825, 0.83, 0.85);
    strip(paint, -1.112, -1.028, 1.944, 1.919, 0.946, 1.008);
    strip(paint, -0.432, -0.38, 1.718, 1.684, 1.465, 1.505);
    pipe(
      shell,
      trim,
      0.012,
      point(-0.96, 1.004),
      point(0.14, 1.004),
      point(1.06, 1.004),
    );
    pipe(
      shell,
      paint,
      0.022,
      point(-1.07, 0.953),
      point(-0.72, 1.232),
      point(-0.366, 1.494),
    );
    pipe(
      shell,
      paint,
      0.012,
      [-0.3, 1.507, s * 0.618],
      [0.5, 1.51, s * 0.618],
      [1.616, 1.506, s * 0.618],
    );
    // Rear corner lamp stack
    for (const [y, c, r] of [
      [1.347, red, 0.079],
      [1.197, 0xf19532, 0.058],
      [1.073, chrome, 0.051],
    ]) {
      const x = 1.932 - (y - 1.008) * 0.54,
        z = s * (0.679 - (y - 1) * 0.16);
      disk(shell, trim, x, y, z, r + 0.012, 0.078, "x");
      disk(shell, c, x + 0.044, y, z, r, 0.031, "x");
    }
  }
  // End panels and impact strips wrap around the corners.
  for (const end of [-1, 1]) {
    const face = end < 0 ? nose : tail;
    surface(shell, paint, 52, 20, (u, v) => {
      const t = 2 * u - 1,
        y = mix(0.202, end < 0 ? 0.78 - 0.017 * t * t : 1.028, v);
      const z = t * side(end < 0 ? -1.949 : 1.977, y);
      return [
        mix(
          face(z) - end * (0.012 + 0.19 * (y - 0.53) ** 2),
          end < 0 ? -1.949 : 1.977,
          t ** 12,
        ),
        y,
        z,
      ];
    });
    surface(shell, trim, 52, 6, (u, v) => {
      const z = (u * 2 - 1) * 0.754;
      return [
        face(z) - end * 0.004 * Math.abs(2 * v - 1),
        0.494 + v * 0.086,
        z,
      ];
    });
    for (const s of [-1, 1]) {
      const q = end < 0 ? -1.949 : 1.977;
      pipe(
        shell,
        trim,
        0.035,
        [face(0.728), 0.538, s * 0.718],
        [q, 0.538, s * 0.757],
        [end * 1.844, 0.538, s * 0.789],
        [end * 1.69, 0.538, s * 0.807],
      );
    }
  }
  for (const s of [-1, 1]) {
    box(shell, paint, -2.014, 0.361, s * 0.298, 0.014, 0.141, 0.023);
    box(shell, red, 1.973, 0.406, s * 0.602, 0.025, 0.044, 0.134);
    pipe(
      shell,
      trim,
      0.004,
      [1.967, 0.571, s * 0.652],
      [1.962, 0.89, s * 0.664],
      [1.944, 1.019, s * 0.66],
    );
  }
  box(shell, rubber, -2.005, 0.674, 0, 0.022, 0.114, 0.717);
  for (const h of [0.643, 0.682, 0.723])
    box(shell, chrome, -2.014, h, 0, 0.014, 0.009, 0.704);
  box(shell, rubber, -2.002, 0.36, 0, 0.024, 0.142, 0.97);
  box(shell, alloy, -2.016, 0.352, 0, 0.012, 0.016, 0.964);
  box(shell, chrome, -2.014, 0.387, 0, 0.017, 0.161, 0.332);
  box(shell, trim, 1.983, 0.718, 0, 0.053, 0.218, 0.478);
  box(shell, chrome, 2.013, 0.727, 0, 0.013, 0.163, 0.34);
  box(shell, trim, 2.011, 0.898, 0.438, 0.022, 0.04, 0.226);
  box(shell, trim, 2.006, 0.992, 0.084, 0.018, 0.021, 0.61).rotation.x = 0.05;
  box(shell, red, 1.736, 1.479, 0, 0.018, 0.034, 0.483);
  const lamp = part("lamp", -1.93, 0.701, 0),
    wiper = part("wiper", -1.03, 1.056, 0);
  for (const s of [-1, 1]) {
    const lens = (u, v) => {
      const z =
        0.368 + 0.353 * u + 0.045 * v + (1 - 2 * u) * 0.041 * (2 * v - 1) ** 4;
      return [
        nose(z) + -0.009 + 0.007 * v * v - 0.007 * Math.sin(Math.PI * u) + 1.93,
        0.593 + 0.014 * u + v * (0.131 + 0.051 * u) - 0.701,
        s * z,
      ];
    };
    surface(lamp, 0xa2b2c5, 24, 9, lens);
    for (const v of [0, 1])
      pipe(
        lamp,
        trim,
        0.004,
        ...Array.from({ length: 9 }, (_, i) => lens(i / 8, v)),
      );
    for (const u of [0, 1])
      pipe(
        lamp,
        trim,
        0.006,
        ...Array.from({ length: 7 }, (_, i) => lens(u, i / 6)),
      );
    for (const u of [0.407, 0.81]) {
      const [x, y, z] = lens(u, 0.496);
      const r = u < 0.6 ? 0.056 : 0.038;
      disk(lamp, chrome, x - 0.004, y, z, r, 0.016, "x");
      disk(lamp, alloy, x - 0.013, y, z, r * 0.72, 0.007, "x");
      disk(
        lamp,
        u < 0.6 ? 0xfff9ce : 0xf6b050,
        x - 0.019,
        y,
        z,
        0.014,
        0.014,
        "x",
      );
      const ring = mesh(
        lamp,
        chrome,
        new T.TorusGeometry(r, 0.006, 6, 32),
        x - 0.013,
        y,
        z,
      );
      ring.rotation.y = 1.75;
      disk(lamp, trim, x + 0.065, y, z, r * 0.92, 0.115, "x");
      disk(lamp, rubber, x + 0.125, y, z, r * 0.524, 0.065, "x");
    }
    for (let i = 1; i < 16; i++)
      pipe(
        lamp,
        i > 13 ? 0xfab24b : chrome,
        0.002,
        lens(i / 16, 0.06),
        lens(i / 16, 0.51),
        lens(i / 16, 0.91),
      );
    const blade = Array.from({ length: 11 }, (_, i) => {
      const z = s * 0.335 + (i - 5) * 0.058;
      return [-0.066 + 0.112 * z * z, -0.025 + 0.039 * z, z];
    });
    pipe(wiper, rubber, 0.008, ...blade);
    pipe(wiper, trim, 0.006, blade[1], [-0.073, -0.011, s * 0.333], blade[9]);

    pipe(
      wiper,
      trim,
      0.009,
      [0.04, -0.064, s * 0.32 - 0.24],
      [0, -0.025, s * 0.32 - 0.13],
      [-0.073, -0.011, s * 0.333],
    );
  }
  // Rounded tyre shoulders and recessed multi-spoke wheel covers.
  for (const [i, x] of axles.entries())
    for (const s of [-1, 1]) {
      const z = (s * specs.tracks[i]) / 2,
        y = 0.295;
      const profile = [
        [0.174, -0.08],
        [0.248, -0.091],
        [0.28, -0.079],
        [0.295, -0.059],
        [0.295, 0.059],
        [0.28, 0.079],
        [0.248, 0.091],
        [0.174, 0.08],
        [0.174, -0.08],
      ];
      mesh(
        frame,
        rubber,
        new T.LatheGeometry(
          profile.map((a) => new T.Vector2(...a)),
          56,
        ),
        x,
        y,
        z,
      ).rotation.x = Math.PI / 2;
      disk(frame, trim, x, y, z, 0.181, 0.148);
      for (const [r, d, c] of [
        [0.172, 0.012, chrome],
        [0.194, 0.003, trim],
        [0.25, 0.003, trim],
      ]) {
        mesh(frame, c, new T.TorusGeometry(r, d, 8, 48), x, y, z + s * 0.086);
      }
      for (let k = 0; k < 7; k++) {
        const a = (2 * Math.PI * k) / 7;
        box(
          frame,
          paint,
          x + 0.111 * Math.cos(a),
          y + 0.111 * Math.sin(a),
          z + s * 0.084,
          0.132,
          0.058,
          0.023,
        ).rotation.z = a;
      }
      disk(frame, paint, x, y, z + s * 0.09, 0.084, 0.023);
      for (let k = 0; k < 4; k++)
        disk(
          frame,
          trim,
          x + 0.055 * Math.cos((k * Math.PI) / 2),
          y + 0.055 * Math.sin((k * Math.PI) / 2),
          z + s * 0.103,
          0.012,
          0.006,
        );
      disk(frame, alloy, x, y, z + s * 0.1, 0.03, 0.011);
    }
  // Cabin and underbody
  box(frame, trim, -0.84, 0.493, 0, 0.105, 0.47, 1.485);
  box(frame, trim, 0.132, 0.305, 0, 1.94, 0.06, 1.5);
  for (const s of [-1, 1]) {
    box(shell, 0x565454, 0.025, 0.633, s * 0.751, 1.865, 0.689, 0.078, 0.035);
    box(shell, trim, -0.363, 0.716, s * 0.682, 0.52, 0.081, 0.108, 0.033);
  }
  box(frame, trim, 0.043, 0.248, 0, 3.65, 0.135, 1.185);
  for (const a of axles) disk(frame, rubber, a, 0.29, 0, 0.048, 1.42);
  box(frame, trim, 1.484, 0.4, 0, 0.789, 0.161, 1.17);
  for (const s of [-1, 1])
    for (const x of [-0.249, 0.716]) {
      const z = s * 0.348;
      box(frame, trim, x, 0.372, z, 0.405, 0.147, 0.42);
      box(frame, 0x747371, x, 0.531, z, 0.537, 0.186, 0.591, 0.082);
      box(
        frame,
        0x747371,
        x + 0.25,
        0.826,
        z,
        0.171,
        0.641,
        0.59,
        0.078,
      ).rotation.z = 0.153;
      box(
        frame,
        0x92918c,
        x + 0.157,
        0.824,
        z,
        0.028,
        0.471,
        0.352,
      ).rotation.z = 0.153;
      for (const d of [-1, 1]) {
        box(
          frame,
          0x625f60,
          x + 0.165,
          0.792,
          z + d * 0.226,
          0.112,
          0.52,
          0.108,
          0.05,
        ).rotation.z = 0.153;
        disk(frame, chrome, x + 0.293, 1.174, z + d * 0.089, 0.009, 0.122, "y");
      }
      box(frame, 0x747371, x + 0.31, 1.275, z, 0.151, 0.183, 0.307, 0.067);
    }
  cockpit({
    frame,
    shell,
    box,
    disk,
    pipe,
    mesh,
    surface,
    trim,
    rubber,
    alloy,
    chrome,
    red,
  });
  engine({
    frame,
    part,
    box,
    disk,
    pipe,
    paint,
    chrome,
    alloy,
    trim,
    rubber,
    red,
  });
  detailing({
    shell,
    frame,
    box,
    disk,
    pipe,
    mesh,
    paint,
    chrome,
    trim,
    rubber,
    alloy,
    axles,
    tracks: specs.tracks,
  });
  // Batch fixed meshes by surface finish and visibility group for mobile.
  for (const parent of [shell, frame, bonnet, ...Object.values(parts)]) {
    const batches = new Map();
    for (const obj of [...parent.children]) {
      obj.updateMatrix();
      const g = obj.geometry.index ? obj.geometry.toNonIndexed() : obj.geometry;
      g.deleteAttribute("uv");
      g.applyMatrix4(obj.matrix);
      if (parent === shell || parent === bonnet || parent === lamp)
        formCorners(g, parent.position);
      const key = obj.material.color.getHex();
      if (!batches.has(key)) batches.set(key, []);
      batches.get(key).push(g);
      parent.remove(obj);
    }
    for (const [c, gs] of batches) mesh(parent, c, mergeGeometries(gs));
  }
  if (typeof document !== "undefined") {
    markings(frame);
    upholstery(frame);
  }
  const glazing = shell.children.find(
    (m) => m.material.color.getHex() === glass,
  );
  Object.assign(glazing.material, {
    transparent: true,
    opacity: 0.68,
    depthWrite: false,
    roughness: 0.085,
    metalness: 0.14,
  });
  const hinge = new T.Group();
  hinge.position.set(-1.11, 0.948, 0);
  bonnet.position.copy(hinge.position).negate();
  hinge.add(bonnet);
  shell.add(hinge);
  return { shell, frame, parts, hinge };
}
