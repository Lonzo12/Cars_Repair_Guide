// Subdivide long spans before baking, sharing midpoints on adjacent triangles.
export function refine(mesh) {
  const p = Array.from(mesh.p),
    n = Array.from(mesh.n),
    out = [],
    cache = new Map();
  const length = (a, b) =>
    (p[3 * a] - p[3 * b]) ** 2 +
    (p[3 * a + 1] - p[3 * b + 1]) ** 2 +
    (p[3 * a + 2] - p[3 * b + 2]) ** 2;
  const middle = (a, b) => {
    const key = Math.min(a, b) * 1e7 + Math.max(a, b);
    if (cache.has(key)) return cache.get(key);
    const m = p.length / 3;
    cache.set(key, m);
    for (let j = 0; j < 3; j++) {
      p.push((p[3 * a + j] + p[3 * b + j]) * 0.5);
      n.push((n[3 * a + j] + n[3 * b + j]) * 0.5);
    }
    const r = Math.hypot(n[m * 3], n[m * 3 + 1], n[m * 3 + 2]) || 1;
    for (let j = 0; j < 3; j++) n[m * 3 + j] /= r;
    return m;
  };
  function triangle(a, b, c) {
    const ab = length(a, b),
      bc = length(b, c),
      ca = length(c, a);
    if (Math.max(ab, bc, ca) < 31 ** 2) {
      out.push(a, b, c);
      return;
    }
    if (bc > ab && bc >= ca) [a, b, c] = [b, c, a];
    else if (ca > ab && ca > bc) [a, b, c] = [c, a, b];
    const m = middle(a, b);
    triangle(a, m, c);
    triangle(m, b, c);
  }
  for (let i = 0; i < mesh.idx.length; i += 3)
    triangle(mesh.idx[i], mesh.idx[i + 1], mesh.idx[i + 2]);
  mesh.p = new Float32Array(p);
  mesh.n = new Float32Array(n);
  mesh.idx = new Uint32Array(out);
}

// Project into orthographic depth maps from a Fibonacci sphere. Integrate
// visible solid angle at every vertex offline. No runtime AO framebuffer.
export function bake(meshes, samples = 128) {
  const size = 1024,
    depth = new Float32Array(size * size);
  for (const g of meshes) {
    g.xyz = new Float32Array(g.p.length);
    g.ao = new Float32Array(g.p.length / 3);
  }
  for (let k = 0; k < samples; k++) {
    const y = (2 * k + 1) / samples - 1,
      r = Math.sqrt(1 - y * y),
      a = k * 2.39996323;
    const u = Math.cos(a),
      v = Math.sin(a),
      x = r * u,
      z = r * v;
    depth.fill(-1e6);
    for (const { p, idx, xyz: q } of meshes) {
      for (let i = 0; i < p.length; i += 3) {
        const X = p[i],
          Y = p[i + 1] - 300,
          Z = p[i + 2];
        q[i] = 512 + X * v - Z * u;
        q[i + 1] = 512 + r * Y - y * (u * X + v * Z);
        q[i + 2] = X * x + Y * y + Z * z;
      }
      for (let i = 0; i < idx.length; i += 3) {
        const I = 3 * idx[i],
          J = 3 * idx[i + 1],
          K = 3 * idx[i + 2];
        const ax = q[I],
          ay = q[I + 1],
          az = q[I + 2],
          bx = q[J],
          by = q[J + 1],
          cx = q[K],
          cy = q[K + 1];
        const dx = bx - ax,
          dy = by - ay,
          ex = cx - ax,
          ey = cy - ay,
          det = dx * ey - dy * ex;
        if (Math.abs(det) < 0.001) continue;
        const left = Math.ceil(Math.min(ax, bx, cx)),
          right = Math.floor(Math.max(ax, bx, cx));
        const hi = Math.floor(Math.max(ay, by, cy)),
          lo = Math.ceil(Math.min(ay, by, cy));
        const du = ey / det,
          dv = -dy / det,
          dz = q[J + 2] - az,
          ez = q[K + 2] - az;
        for (let j = lo; j <= hi; j++) {
          let A = ((left - ax) * ey - (j - ay) * ex) / det,
            B = ((j - ay) * dx - (left - ax) * dy) / det;
          for (let l = left; l <= right; l++, A += du, B += dv) {
            if (A < 0 || B < 0 || A + B > 1) continue;
            const d = az + A * dz + B * ez,
              index = j * size + l;
            if (d > depth[index]) depth[index] = d;
          }
        }
      }
    }
    for (const { xyz: q, n, ao } of meshes)
      for (let i = 0; i < n.length; i += 3) {
        const weight = n[i] * x + n[i + 1] * y + n[i + 2] * z;
        if (weight <= 0) continue;
        const gap =
          depth[Math.round(q[i]) + size * Math.round(q[i + 1])] - q[i + 2];
        if (gap < 1.6) ao[i / 3] += weight;
      }
  }
  for (const g of meshes) {
    g.colors = new Uint8Array(g.p.length);
    for (let j = 0; j < g.ao.length; j++) {
      const t = Math.min(1, (g.ao[j] * 4) / samples);
      const value = 0.085 + 0.915 * t ** 1.42;
      g.colors.fill(Math.round(255 * value), j * 3, j * 3 + 3);
    }
  }
}
