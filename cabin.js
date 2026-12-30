import * as T from "three";

// Draw the markings in local coordinates, then mount each face on its housing.
// No photographs or online textures are used at runtime.
export function markings(frame) {
  function panel(x, y, z, w, h, draw) {
    const canvas = document.createElement("canvas");
    canvas.width = 768;
    canvas.height = Math.round((768 * h) / w);
    const ctx = canvas.getContext("2d");
    ctx.scale(768 / ((1000 * w) / h), canvas.height / 1000);
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    function rect(c, x, y, w, h) {
      ctx.fillStyle = c;
      ctx.fillRect(x, y, w, h);
    }
    function text(c, font, str, x, y) {
      ctx.fillStyle = c;
      ctx.font = "bold " + font + "px Arial";
      ctx.fillText(str, x, y);
    }
    function arc(c, width, x, y, r, a = 0, b = 2 * Math.PI) {
      ctx.strokeStyle = c;
      ctx.lineWidth = width;
      ctx.beginPath();
      ctx.arc(x, y, r, a, b);
      ctx.stroke();
    }
    draw({ ctx, text, rect, arc, width: (1000 * w) / h });
    const map = new T.CanvasTexture(canvas);
    map.colorSpace = T.SRGBColorSpace;
    map.anisotropy = 4;
    const plane = new T.Mesh(
      new T.PlaneGeometry(w, h),
      new T.MeshBasicMaterial({ map }),
    );
    plane.rotation.y = Math.PI / 2;
    plane.position.set(x, y, z);
    frame.add(plane);
  }
  const white = "#eae4d1",
    amber = "#ffbf79",
    black = "#101219";
  panel(
    -0.525,
    0.952,
    -0.379,
    0.337,
    0.143,
    ({ ctx, rect, arc, text, width }) => {
      rect("#090c11", 0, 0, width, 1000);
      const cx = width * 0.49;
      arc("#403934", 11, cx, 609, 565, -3.48, 0.34);
      for (let i = 0; i <= 36; i++) {
        const a = (i / 36 - 0.5) * 3.74;
        ctx.save();
        ctx.translate(cx, 609);
        ctx.rotate(a);
        rect(amber, -5, -553, i % 4 ? 7 : 12, i % 4 ? 29 : 57);
        ctx.restore();
        if (i % 4 === 0)
          text(
            amber,
            71,
            i * 5,
            cx + Math.sin(a) * 438,
            609 - Math.cos(a) * 438,
          );
      }
      text(white, 43, "km/h", cx, 361);
      rect("#423f2c", cx - 165, 786, 330, 83);
      text("#ead599", 55, "085 241", cx, 832);
      ctx.save();
      ctx.translate(cx, 609);
      ctx.rotate(-1.87);
      rect("#e2441b", -10, -488, 20, 524);
      ctx.restore();
      arc("#454245", 36, cx, 609, 28);
      for (let i = 0; i < 6; i++)
        text(i ? "#aaa597" : amber, 64, "PRND2L"[i], 352, 173 + i * 117);
      for (let j = 0; j < 2; j++) {
        let y = 385 + j * 404;
        arc(white, 6, 1990, y, 163, -2.67, -0.47);
        text(amber, 57, j ? "C         H" : "E         F", 1990, y - 11);
        ctx.save();
        ctx.translate(1990, y);
        ctx.rotate(j ? -0.81 : 0.28);
        rect("#ff7645", -6, -146, 12, 140);
        ctx.restore();
      }
    },
  );
  panel(-0.512, 0.958, 0, 0.237, 0.099, ({ rect, text, arc, width }) => {
    rect("#9d9c93", 0, 0, width, 1000);
    rect(black, 180, 66, width - 360, 79);
    rect("#283430", 410, 246, 1550, 345);
    text("#c1d6ba", 154, "FM 1   83.0", 1160, 418);
    for (let i = 0; i < 6; i++) {
      rect("#434647", 455 + i * 247, 690, 215, 135);
      text(white, 73, i + 1, 558 + i * 247, 755);
    }
    for (const x of [213, width - 213]) {
      arc("#545659", 84, x, 445, 113);
      arc("#d5d5cb", 42, x, 445, 76);
      text(black, 56, x === 213 ? "VOL" : "TUNE", x, 730);
    }
  });
  panel(-0.514, 0.731, 0, 0.28, 0.099, ({ rect, text, arc, width }) => {
    rect("#22262b", 0, 0, width, 1000);
    for (const [i, label] of ["MODE", "0   1   2   3   4", "TEMP"].entries()) {
      const x = width / 2 + (i - 1) * 909;
      arc("#676969", 15, x, 511, 404);
      text(white, 71, label, x, 82);
      for (let k = 0; k < 17; k++) {
        const a = k * 0.277 - 3.79;
        arc(
          i === 2 ? (k < 9 ? "#3a9dff" : "#e04937") : white,
          i === 2 ? 39 : 20,
          x,
          511,
          439,
          a,
          a + (i === 2 ? 0.265 : 0.045),
        );
      }
    }
  });
}

// Blue-grey moulded dash, separate binnacle and four-spoke wheel.
export function cockpit({
  frame: f,
  shell,
  box: b,
  disk: d,
  pipe: p,
  mesh,
  surface,
  trim,
  rubber,
  alloy,
  chrome,
  red,
}) {
  const dash = 0x323d48,
    vinyl = 0x555e67;
  b(f, vinyl, -0.798, 0.709, 0, 0.343, 0.383, 1.426, 0.115);
  surface(f, dash, 48, 32, (u, v) => {
    const z = (u - 0.5) * 1.45,
      t = v * 2.99;
    const brow = Math.exp(-(((z + 0.381) / 0.208) ** 4));
    return [
      -0.867 + (0.261 + 0.069 * brow) * Math.sin(t) + 0.083 * z * z,
      0.826 + (0.17 + 0.09 * brow) * Math.cos(t) - 0.036 * z * z,
      z,
    ];
  });
  b(f, vinyl, -0.625, 0.701, 0.383, 0.14, 0.234, 0.464, 0.07);
  p(
    f,
    trim,
    0.004,
    [-0.61, 0.803, 0.606],
    [-0.564, 0.808, 0.405],
    [-0.602, 0.803, 0.165],
  );
  b(f, trim, -0.549, 0.755, 0.388, 0.017, 0.025, 0.084);
  b(f, rubber, -0.612, 0.95, -0.379, 0.169, 0.217, 0.405, 0.052);
  surface(f, dash, 35, 12, (u, v) => {
    const a = (u - 0.5) * Math.PI;
    return [
      -0.755 + 0.256 * v,
      0.964 + (0.122 - 0.026 * (1 - v) ** 2) * Math.cos(a),
      -0.379 + 0.214 * Math.sin(a),
    ];
  });
  b(f, dash, -0.611, 0.839, 0, 0.178, 0.427, 0.315, 0.046);
  b(f, rubber, -0.534, 0.955, 0, 0.039, 0.131, 0.263, 0.014);
  for (const z of [-0.625, 0.598, -0.076, 0.076]) {
    const x = Math.abs(z) > 0.5 ? -0.58 : -0.513;
    b(f, rubber, x, 0.841, z, 0.023, 0.082, 0.117);
    for (let i = -2; i <= 2; i++)
      b(f, vinyl, x + 0.015, 0.841 + i * 0.013, z, 0.011, 0.005, 0.105);
    b(f, alloy, x + 0.021, 0.844, z, 0.007, 0.013, 0.023);
  }
  b(f, trim, -0.503, 0.844, 0, 0.019, 0.039, 0.029);
  b(f, red, -0.491, 0.844, 0, 0.006, 0.019, 0.019).rotation.x = 0.78;
  for (const z of [-0.09, 0, 0.09]) {
    d(f, vinyl, -0.509, 0.731, z, 0.038, 0.017, "x");
    d(f, rubber, -0.493, 0.731, z, 0.032, 0.019, "x");
    b(f, chrome, -0.482, 0.751, z, 0.006, 0.014, 0.003);
  }
  for (const z of [-0.345, -0.502]) {
    p(
      f,
      alloy,
      0.011,
      [-0.724, 0.555, z],
      [-0.698, 0.49, z],
      [-0.632, 0.416, z],
    );
    b(
      f,
      rubber,
      -0.627,
      0.414,
      z,
      0.024,
      z < -0.4 ? 0.108 : 0.053,
      z < -0.4 ? 0.049 : 0.11,
    ).rotation.z = 0.27;
  }
  const wheel = new T.Group();
  f.add(wheel);
  wheel.position.set(-0.375, 0.899, -0.381);
  wheel.rotation.z = 0.397;
  mesh(wheel, rubber, new T.TorusGeometry(0.17, 0.016, 14, 72)).rotation.y =
    Math.PI / 2;
  b(wheel, trim, 0.005, 0.001, 0, 0.07, 0.155, 0.173, 0.035);
  b(wheel, rubber, 0.041, 0.015, 0, 0.004, 0.002, 0.151);
  for (const s of [-1, 1]) {
    b(
      wheel,
      trim,
      -0.004,
      0.033,
      0.113 * s,
      0.047,
      0.071,
      0.102,
      0.023,
    ).rotation.x = s * 0.15;
    b(
      wheel,
      trim,
      -0.006,
      -0.091,
      0.082 * s,
      0.037,
      0.135,
      0.056,
      0.018,
    ).rotation.x = -s * 0.443;
    b(wheel, rubber, 0.025, 0.037, 0.089 * s, 0.013, 0.045, 0.028);
    p(
      wheel,
      rubber,
      0.009,
      [-0.121, 0, 0],
      [-0.111, 0.003, 0.131 * s],
      [-0.093, 0.017, 0.224 * s],
    );
    d(wheel, trim, -0.093, 0.017, 0.217 * s, 0.017, 0.059);
  }
  for (const [y, w, h] of [
    [0.041, 0.023, 0.015],
    [0.039, 0.007, 0.014],
    [0.045, 0.019, 0.006],
  ]) {
    const ring = mesh(
      wheel,
      alloy,
      new T.TorusGeometry(1, 0.074, 6, 42),
      0.042,
      y,
      0,
    );
    ring.rotation.y = Math.PI / 2;
    ring.scale.set(w, h, 0.013);
  }
  d(wheel, trim, -0.122, 0, 0, 0.059, 0.214, "x");
  d(wheel, alloy, -0.1, -0.049, -0.071, 0.023, 0.069);
  d(wheel, rubber, -0.1, -0.049, -0.107, 0.015, 0.007);
  p(
    wheel,
    trim,
    0.012,
    [-0.146, 0.013, 0.047],
    [-0.128, 0.119, 0.131],
    [-0.098, 0.196, 0.196],
  );
  b(
    wheel,
    rubber,
    -0.098,
    0.183,
    0.192,
    0.046,
    0.086,
    0.044,
    0.022,
  ).rotation.x = 0.534;
  while (wheel.children.length) f.attach(wheel.children[0]);
  f.remove(wheel);
  b(shell, trim, -0.483, 1.407, 0, 0.053, 0.024, 0.048);
  p(
    shell,
    rubber,
    0.011,
    [-0.484, 1.406, 0],
    [-0.48, 1.346, 0],
    [-0.443, 1.327, 0],
  );
  b(shell, trim, -0.434, 1.337, 0, 0.029, 0.078, 0.232);
  b(shell, alloy, -0.419, 1.337, 0, 0.005, 0.063, 0.214);
  for (const s of [-1, 1]) {
    b(shell, vinyl, -0.245, 1.463, s * 0.377, 0.166, 0.032, 0.422);
    b(shell, vinyl, -0.373, 0.647, s * 0.713, 0.888, 0.588, 0.056, 0.024);
    b(shell, trim, -0.387, 0.869, s * 0.679, 0.162, 0.074, 0.035);
    b(shell, alloy, -0.379, 0.866, s * 0.654, 0.094, 0.018, 0.018);
    b(shell, rubber, -0.395, 0.754, s * 0.638, 0.23, 0.011, 0.055);
    for (const x of [-0.231, 0.714]) {
      b(f, trim, x + 0.071, 0.561, s * 0.071, 0.053, 0.136, 0.046).rotation.z =
        0.15;
      b(f, red, x + 0.059, 0.629, s * 0.071, 0.043, 0.018, 0.031);
      p(
        f,
        trim,
        0.0015,
        [x - 0.177, 0.62, s * 0.183],
        [x, 0.623, s * 0.183],
        [x + 0.145, 0.616, s * 0.183],
      );
    }
    b(f, rubber, 0.581, 0.855, s * 0.687, 0.05, 0.049, 0.021);
    p(
      f,
      trim,
      0.013,
      [0.836, 1.36, s * 0.674],
      [0.81, 1.152, s * 0.567],
      [0.736, 0.628, s * 0.126],
    );
    b(f, 0x747371, 0.7, 0.529, s * 0.087, 0.52, 0.175, 0.19, 0.052);
  }
}

// Project the upholstery pattern in metres so it continues across joined cushions.
export function upholstery(frame) {
  const fabric = new Set([0x747371, 0x625f60, 0x92918c]);
  let seed = 9824;
  function noise() {
    seed = (1664525 * seed + 1013904223) >>> 0;
    return seed / 4294967296;
  }
  const canvas = document.createElement("canvas");
  canvas.width = canvas.height = 256;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "#d0d1d5";
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 11500; i++) {
    const value = Math.floor(155 + noise() * 98);
    ctx.fillStyle = "rgb(" + value + "," + value + "," + (value + 4) + ")";
    ctx.fillRect(
      noise() * 256,
      noise() * 256,
      1 + noise() * 4,
      1 + noise() * 6,
    );
  }
  const map = new T.CanvasTexture(canvas);
  map.wrapS = map.wrapT = T.RepeatWrapping;
  map.colorSpace = T.SRGBColorSpace;
  for (const mesh of frame.children) {
    if (!fabric.has(mesh.material.color.getHex())) continue;
    const position = mesh.geometry.attributes.position,
      uv = [];
    for (let i = 0; i < position.count; i++)
      uv.push(position.getZ(i) * 5, (position.getX(i) - position.getY(i)) * 5);
    mesh.geometry.setAttribute("uv", new T.Float32BufferAttribute(uv, 2));
    mesh.material.color.set(0x999fa7);
    mesh.material.map = map;
    mesh.material.roughness = 0.98;
  }
}
