import * as T from "three";

// Round the front/rear plan view across panel boundaries. Deform the lamp
// assemblies in the same coordinates. Inverse-transpose keeps smooth normals.
export function formCorners(g, origin) {
  const { position: P, normal: N } = g.attributes;
  const n = new T.Vector3();
  for (let i = 0; i < P.count; i++) {
    const x = P.getX(i) + origin.x,
      y = P.getY(i),
      z = P.getZ(i) + origin.z;
    const sx = Math.sign(x),
      sz = Math.sign(z);
    const u = Math.max(0, (Math.abs(x) - 1.694) / 0.32),
      v = Math.max(0, (Math.abs(z) - 0.48) / 0.28);
    if (!u || !v) continue;
    const a = 0.057 * u * u * v * v,
      b = 0.051 * u * u * v * v;
    const dx = 1 - (2 * a) / (u * 0.32),
      dz = 1 - (2 * b) / (v * 0.28);
    const crossX = (-sx * sz * 2 * a) / (v * 0.28),
      crossZ = (-sx * sz * 2 * b) / (u * 0.32);
    const nx = N.getX(i),
      nz = N.getZ(i);
    n.set(
      dz * nx - crossZ * nz,
      (dx * dz - crossX * crossZ) * N.getY(i),
      dx * nz - crossX * nx,
    ).normalize();
    N.setXYZ(i, n.x, n.y, n.z);
    P.setXYZ(i, x - sx * a - origin.x, y, z - sz * b - origin.z);
  }
}
export function detailing({
  shell,
  frame,
  box: b,
  disk: d,
  pipe: p,
  mesh,
  paint,
  chrome,
  trim,
  rubber,
  alloy,
  axles,
  tracks,
}) {
  // Sloping black surround behind the tail light cluster.
  for (const s of [-1, 1]) {
    b(
      shell,
      rubber,
      1.804,
      1.241,
      s * 0.632,
      0.065,
      0.49,
      0.202,
      0.032,
    ).rotation.z = 0.488;
    for (const [y, r] of [
      [1.347, 0.079],
      [1.197, 0.058],
      [1.073, 0.051],
    ]) {
      const x = 1.932 - (y - 1.008) * 0.54,
        z = s * (0.679 - (y - 1) * 0.16);
      for (let k = 1; k <= 3; k++) {
        const ring = mesh(
          shell,
          k === 3 ? trim : 0x87342a,
          new T.TorusGeometry((r * k) / 3, 0.002, 5, 32),
          x + 0.06,
          y,
          z,
        );
        ring.rotation.y = Math.PI / 2;
      }
    }
    b(shell, paint, 1.995, 0.295, s * 0.469, 0.024, 0.036, 0.39);
    b(shell, paint, -1.969, 0.282, s * 0.565, 0.024, 0.028, 0.25);
    // Door seals and window weather strips.
    p(
      shell,
      rubber,
      0.009,
      [-0.912, 1.025, s * 0.786],
      [-0.694, 1.204, s * 0.745],
      [-0.349, 1.456, s * 0.688],
      [-0.111, 1.462, s * 0.687],
      [0.819, 1.462, s * 0.687],
      [1.108, 1.439, s * 0.692],
    );
    p(
      shell,
      trim,
      0.006,
      [0.035, 0.961, s * 0.807],
      [0.049, 1.24, s * 0.742],
      [0.079, 1.48, s * 0.687],
    );
    p(
      shell,
      paint,
      0.013,
      [-0.841, 0.229, s * 0.802],
      [0, 0.229, s * 0.805],
      [0.914, 0.229, s * 0.802],
    );
    b(shell, paint, -0.752, 1.087, 0.921 * s, 0.124, 0.137, 0.226, 0.062);
    for (const [i, a] of axles.entries()) {
      const z = (s * tracks[i]) / 2;
      for (const off of [-0.048, -0.016, 0.016, 0.048]) {
        mesh(
          frame,
          0x090a0c,
          new T.TorusGeometry(0.292, 0.003, 5, 48),
          a,
          0.295,
          z + off,
        );
      }
      for (let j = 0; j < 4; j++) {
        const theta = (j * Math.PI) / 2;
        d(
          frame,
          chrome,
          a + 0.055 * Math.cos(theta),
          0.295 + 0.055 * Math.sin(theta),
          z + s * 0.107,
          0.008,
          0.01,
        );
      }
      // Strut, spring, control arm and CV boot, visible through the cutaway.
      const t = s * (i ? 0.513 : 0.49);
      d(frame, trim, a, 0.489, t, 0.027, 0.429, "y");
      d(frame, alloy, a, 0.638, t, 0.016, 0.192, "y");
      const helix = Array.from({ length: 66 }, (_, k) => [
        a + 0.064 * Math.cos(k * 0.57),
        0.423 + k * 0.0046,
        t + 0.064 * Math.sin(k * 0.57),
      ]);
      p(frame, rubber, 0.008, ...helix);
      p(
        frame,
        trim,
        0.035,
        [a - 0.148, 0.237, 0.323 * s],
        [a, 0.208, 0.565 * s],
        [a + 0.164, 0.24, 0.321 * s],
      );
      if (i === 0)
        for (let j = 0; j < 6; j++)
          d(
            frame,
            rubber,
            a,
            0.294,
            s * (0.487 + j * 0.019),
            0.055 + 0.003 * j,
            0.012,
          );
    }
  }
  // Lower grille fins, chrome lip and crest
  for (let j = -9; j <= 9; j++)
    b(shell, trim, -2.016, 0.353, 0.05 * j, 0.005, 0.122, 0.007);
  p(
    shell,
    chrome,
    0.005,
    [-2.001, 0.733, -0.389],
    [-2.004, 0.626, -0.301],
    [-2.013, 0.612, 0],
    [-2.004, 0.626, 0.301],
    [-2.001, 0.733, 0.389],
  );
  b(shell, chrome, -2.019, 0.675, 0, 0.007, 0.076, 0.054);
  b(shell, trim, -2.022, 0.675, 0, 0.001, 0.052, 0.036);
  b(shell, chrome, -2.022, 0.675, 0, 0.001, 0.047, 0.009).rotation.x = 0.39;
  // Rear fuel flap, hatch badge and exhaust system
  p(
    shell,
    trim,
    0.003,
    ...[
      [1.067, 0.798],
      [1.088, 0.771],
      [1.218, 0.771],
      [1.24, 0.794],
      [1.24, 0.902],
      [1.215, 0.921],
      [1.085, 0.921],
      [1.067, 0.901],
      [1.067, 0.798],
    ].map(([x, y]) => [
      x,
      y,
      0.8425 - 0.119 * (x / 2.0225) ** 9 - 0.049 * ((y - 0.62) / 0.42) ** 2,
    ]),
  );
  for (const [y, w, h] of [
    [0.909, 0.056, 0.036],
    [0.908, 0.016, 0.033],
    [0.923, 0.045, 0.013],
  ]) {
    const ring = mesh(
      shell,
      chrome,
      new T.TorusGeometry(1, 0.08, 6, 40),
      2.003,
      y,
      0,
    );
    ring.rotation.y = Math.PI / 2;
    ring.scale.set(w, h, 0.04);
  }
  p(
    frame,
    alloy,
    0.027,
    [-1.54, 0.23, -0.11],
    [-1.28, 0.14, -0.1],
    [0.65, 0.14, -0.1],
    [1.04, 0.172, -0.346],
    [1.35, 0.193, -0.443],
    [1.962, 0.184, -0.458],
  );
  d(frame, iron, 1.548, 0.195, -0.451, 0.077, 0.452, "x");
  d(frame, rubber, 1.964, 0.184, -0.458, 0.021, 0.004, "x");
}
const iron = 0x64605b;
