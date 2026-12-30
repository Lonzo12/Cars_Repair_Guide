import {
  box,
  cyl,
  ring,
  turn,
  hose,
  bolt,
  plate,
  X,
  L,
  Y,
  Z,
} from "./geometry.mjs";
const tau = Math.PI * 2;
function pulley(y, z, r, hub) {
  const pos = [-277, y, z];
  cyl("dark", pos, r, 34, X, 56);
  for (const x of [-296, -259]) cyl("steel", [x, y, z], r + 1, 3, X, 56);
  for (let i = -3; i <= 3; i++) ring("iron", [-277 + i * 4, y, z], r, 1.4, X);
  turn("iron", pos, L, [
    [18, r],
    [25, r],
    [26, r - 5],
    [21, r - 10],
    [21, hub],
    [31, hub],
    [31, 0],
  ]);
  for (let i = 0; i < 6 && r > 43; i++) {
    const a = (tau * i) / 6;
    cyl(
      "rubber",
      [-299, y + 0.66 * r * Math.cos(a), z + 0.66 * r * Math.sin(a)],
      r * 0.137,
      2,
      X,
    );
  }
  bolt([-309, y, z], L, hub * 0.48);
}
// External tangents and arc segments for a continuous, constant-width belt.
function belt(wheels, offset = -277, width = 27) {
  const angles = wheels.map(([y, z, r], i) => {
    const [yy, zz, rr] = wheels[(i + 1) % wheels.length];
    return (
      Math.atan2(zz - z, yy - y) -
      Math.acos((r - rr) / Math.hypot(yy - y, zz - z))
    );
  });
  const path = [];
  for (const [i, [y, z, r]] of wheels.entries()) {
    const a = angles[(i + wheels.length - 1) % wheels.length],
      span = (angles[i] - a + tau) % tau;
    for (let j = 0; j <= 24; j++)
      path.push([
        y + (r + 3) * Math.cos(a + (span * j) / 24),
        z + (r + 3) * Math.sin(a + (span * j) / 24),
      ]);
  }
  path.forEach(([y, z], i) => {
    const [yy, zz] = path[(i + 1) % path.length];
    box(
      "rubber",
      [offset, (y + yy) / 2, (z + zz) / 2],
      [width, Math.hypot(yy - y, zz - z) + 0.65, 4],
      0,
      [Math.atan2(zz - z, yy - y), 0, 0],
    );
  });
}
export function drive() {
  // Timing case profile in the YZ plane. Local x maps to +Z for a -X extrusion.
  const outline = [
    [-92, 113],
    [-94, 183],
    [-85, 290],
    [-113, 415],
    [-112, 463],
    [-94, 497],
    [-59, 514],
    [49, 514],
    [85, 504],
    [105, 481],
    [108, 430],
    [92, 313],
    [78, 245],
    [77, 135],
    [54, 103],
    [-50, 103],
  ];
  plate("polymer", [-220, 0, 0], outline, 39, L, 6);
  plate(
    "rubber",
    [-245, 0, 0],
    outline.map(([z, y]) => [z * 0.938, 313 + (y - 313) * 0.963]),
    3,
    L,
    2,
  );
  for (const [y, z] of [
    [442, -50],
    [442, 50],
    [317, 33],
    [226, -9],
  ]) {
    const r = y === 442 ? 48 : 39;
    cyl("polymer", [-249, y, z], r, 7, X);
    ring("lead", [-253, y, z], r - 4, 3, X);
  }
  for (const [z, y] of [
    [-88, 456],
    [86, 461],
    [71, 356],
    [-80, 370],
    [56, 227],
    [-64, 151],
    [49, 125],
    [0, 498],
  ])
    bolt([-248, y, z], L);
  box("porcelain", [-217, 521, 0], [28, 1, 94], 0.4);
  for (let i = 0; i < 19; i++)
    box("iron", [-218, 522, 3 * i - 29], [17, 0.3, i % 3 ? 1 : 2], 0);
  // Water pump and external belt drive.
  cyl("aluminum", [-219, 313, 60], 56, 62, X);
  const wheels = [
    [159, 0, 75, 27],
    [345, 54, 58, 21],
    [296, 181, 32, 14],
  ];
  wheels.forEach((w) => pulley(...w));
  belt(wheels);
  // Secondary belt runs inboard on the compressor clutch.
  cyl("iron", [-249, 159, 0], 67, 18, X);
  belt(
    [
      [159, 0, 67],
      [145, 173, 56],
    ],
    -249,
    14,
  );
  // Alternator with a visible copper stator behind open cast ribs.
  const y = 296,
    z = 181;
  cyl("steel", [-171, y, z], 56, 157, X);
  for (let i = 0; i < 25; i++) {
    const a = (i * tau) / 25;
    cyl(
      "copper",
      [-165, y + 53 * Math.sin(a), z + 53 * Math.cos(a)],
      8,
      82,
      X,
      10,
    );
  }
  for (const x of [-225, -123]) {
    turn("aluminum", [x, y, z], X, [
      [-11, 0],
      [-11, 43],
      [-6, 61],
      [-3, 68],
      [5, 68],
      [9, 62],
      [9, 0],
    ]);
    for (let j = 0; j < 16; j++) {
      const a = (j * tau) / 16;
      box(
        "aluminum",
        [x + (x < -200 ? 17 : -17), y + 63 * Math.cos(a), z + 63 * Math.sin(a)],
        [34, 9, 7],
        2,
        [a, 0, 0],
      );
    }
  }
  cyl("iron", [-174, y, z], 66, 36, X);
  cyl("polymer", [-103, y, z], 52, 29, X);
  cyl("bronze", [-81, y + 17, z + 29], 8, 26, X, 6);
  for (const a of [0, 2.1, 4.2]) {
    const h = y + 61 * Math.cos(a),
      d = z + 61 * Math.sin(a);
    cyl("aluminum", [-176, h, d], 8, 119, X);
    bolt([-235, h, d], L);
  }
  for (const x of [-210, -123]) {
    box("aluminum", [x, 280, 127], [22, 39, 89], 6, [-0.35, 0, 0]);
    bolt([x, 300, 114], Y, 8);
  }
  // Mounting ear, B+ stud with boot, and ventilated end cap
  for (let j = 0; j < 10; j++) {
    const a = (j * tau) / 10;
    box(
      "dark",
      [-236, y + 47 * Math.cos(a), z + 47 * Math.sin(a)],
      [3, 16, 9],
      1.3,
      [a, 0, 0],
    );
  }
  box("aluminum", [-166, 348, 159], [114, 27, 31], 8);
  bolt([-225, 349, 159], L, 7);
  cyl("rubber", [-90, 316, 212], 14, 28, X);
  hose(
    "rubber",
    6,
    [-81, 316, 212],
    [-63, 306, 211],
    [-53, 265, 176],
    [-77, 237, 151],
    [-93, 230, 120],
  );
  for (let i = 0; i < 6; i++) ring("iron", [-77 - 2 * i, 316, 212], 14, 1.1, X);
  // Compressor housing, clutch and mounting bracket.
  cyl("aluminum", [-175, 145, 173], 59, 142, X);
  for (const x of [-236, -217, -133, -109])
    cyl("steel", [x, 145, 173], 62, 6, X);
  for (let j = 0; j < 8; j++) {
    const a = (tau * j) / 8;
    const h = 145 + 58 * Math.sin(a),
      d = 173 + 58 * Math.cos(a);
    cyl("aluminum", [-175, h, d], 6, 143, X, 10);
    bolt([-248, h, d], L, 5);
  }
  cyl("iron", [-255, 145, 173], 56, 24, X);
  for (let i = 0; i < 5; i++) ring("steel", [-247 - i * 4, 145, 173], 55, 1, X);
  cyl("dark", [-270, 145, 173], 48, 7, X);
  bolt([-276, 145, 173], L, 11);
  box("aluminum", [-168, 161, 111], [122, 72, 62], 7);
  box("iron", [-157, 202, 178], [51, 20, 43], 5);
  for (const x of [-170, -144]) cyl("aluminum", [x, 215, 178], 10, 15);
  // Curved compressor pipes with rolled collars
  for (const [i, x] of [-170, -144].entries()) {
    const z = 232 + 27 * i;
    hose(
      "steel",
      8,
      [x, 215, 178],
      [x, 241, 191],
      [x + 5, 235, z],
      [x + 35, 192, z],
      [x + 69, 192, z],
    );
    turn(
      "steel",
      [x + 61, 192, z],
      X,
      [
        [0, 11],
        [21, 11],
        [22, 8],
        [0, 8],
      ],
      20,
    );
    cyl("rubber", [x + 67, 192, z], 8, 1, X);
  }
  // Dipstick tube and pull ring.
  hose(
    "steel",
    4,
    [-159, 138, 83],
    [-155, 187, 116],
    [-131, 270, 143],
    [-150, 392, 138],
    [-151, 444, 149],
  );
  cyl("ochre", [-151, 449, 149], 8, 19);
  ring("ochre", [-151, 467, 149], 13, 4.7, Z);
}
