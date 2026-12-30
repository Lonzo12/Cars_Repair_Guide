import {
  box,
  cyl,
  ring,
  turn,
  hose,
  bolt,
  plate,
  X,
  Y,
  Z,
  L,
  B,
  D,
} from "./geometry.mjs";
const stations = [-133, -45, 43, 131];
export function longBlock() {
  // Crankcase casting, core plugs, oil galleries and pan flange.
  box("iron", [0, 237, 0], [370, 206, 180], 19);
  box("dark", [0, 151, 0], [390, 79, 227], 23);
  box("iron", [0, 124, 0], [389, 25, 238], 7);
  for (const s of [-1, 1]) {
    const axis = s === 1 ? Z : B;
    for (const x of stations) {
      cyl("iron", [x, 263, s * 51], 52, 147);
      cyl("dark", [x, 277, s * 98], 19, 11, axis);
      cyl("bronze", [x, 277, s * 104], 15, 3, axis);
      ring("iron", [x, 277, s * 106], 16, 2, axis);
    }
    for (const x of [-174, -87, 0, 87, 174]) {
      box("iron", [x, 225, s * 91], [13, 185, 37], 4);
      for (const y of [160, 319]) {
        cyl("iron", [x, y, 106 * s], 14, 17, axis);
        bolt([x, y, 115 * s], axis, 8);
      }
    }
    for (const y of [177, 312, 334])
      box("iron", [0, y, 96 * s], [366, 9, 18], 2);
  }
  for (const [c, y, h] of [
    ["iron", 340, 11],
    ["seal", 347, 4],
    ["aluminum", 357, 16],
  ])
    box(c, [0, y, 0], [392, h, 217], 3);
  box("aluminum", [0, 405, 0], [388, 84, 203], 9);
  box("aluminum", [0, 447, 0], [402, 21, 229], 5);
  for (const s of [-1, 1]) {
    for (const x of [-179, -88, 0, 88, 179]) {
      box("aluminum", [x, 402, s * 99], [20, 82, 17], 6);
      cyl("aluminum", [x, 425, s * 108], 12, 18, Z);
      bolt([x, 425, s * 117], s === 1 ? Z : B);
    }
    for (const x of stations) {
      box("aluminum", [x, 390, s * 109], [69, 51, 36], 9);
      cyl("aluminum", [x, 379, s * 125], 18, 14, Z);
    }
  }
  // Pressed steel sump, drain, spot-weld seam and stamped ribs.
  box("seal", [0, 110, 0], [394, 5, 231], 2);
  box("enamel", [0, 99, 0], [398, 17, 236], 8);
  box("enamel", [0, 81, 0], [376, 42, 214], 16);
  box("enamel", [-52, 52, 0], [263, 98, 204], 30);
  for (let i = -3; i <= 3; i++)
    box("enamel", [-52 + i * 31, 15, 0], [16, 29, 158], 7);
  for (let x = -175; x < 188; x += 40)
    for (const z of [-111, 111]) bolt([x, 92, z], D, 5);
  bolt([-101, 34, 102], Z, 11);
  // Crankcase cross bracing, reinforcement webs and dowels
  for (const s of [-1, 1]) {
    for (let i = -2; i < 2; i++) {
      const x = i * 87 + 43.5;
      for (const j of [-1, 1])
        box("iron", [x + j * 20, 221, s * 102], [7, 84, 14], 1, [
          0,
          0,
          j * 0.445,
        ]);
    }
  }
  // Rear main seal and flywheel with starter ring teeth.
  const center = [194, 162, 0];
  turn(
    "iron",
    center,
    X,
    [
      [0, 0],
      [0, 121],
      [5, 138],
      [15, 138],
      [15, 128],
      [23, 128],
      [23, 0],
    ],
    72,
  );
  turn(
    "steel",
    center,
    X,
    [
      [18, 63],
      [25, 65],
      [25, 125],
      [20, 125],
      [18, 63],
    ],
    72,
  );
  cyl("dark", [220, 162, 0], 48, 11, X);
  cyl("steel", [227, 162, 0], 23, 7, X);
  cyl("rubber", [231, 162, 0], 13, 1, X);
  for (let i = 0; i < 108; i++) {
    const a = (i * Math.PI) / 54;
    box(
      "steel",
      [205, 162 + 139 * Math.cos(a), 139 * Math.sin(a)],
      [11, 6, 4],
      0,
      [a, 0, 0],
    );
    if (i % 18 === 0)
      bolt([226, 162 + 35 * Math.cos(a), 35 * Math.sin(a)], X, 7);
  }
  // Oil filter and pressure sender.
  cyl("aluminum", [95, 219, 107], 43, 44, Z);
  cyl("iron", [95, 219, 134], 42, 11, Z);
  turn("blue", [95, 219, 139], Z, [
    [0, 0],
    [0, 42],
    [5, 42],
    [7, 39],
    [62, 39],
    [67, 37],
    [71, 32],
    [71, 0],
  ]);
  for (let i = 0; i < 12; i++) {
    const a = (i * Math.PI) / 6;
    box(
      "blue",
      [95 + 37 * Math.cos(a), 219 + 37 * Math.sin(a), 192],
      [6, 9, 25],
      2,
      [0, 0, a],
    );
  }
  for (let j = 0; j < 3; j++)
    ring("porcelain", [95, 219, 163 + j * 3], 39, 0.71, Z);
  cyl("bronze", [153, 249, 118], 11, 29, Z, 6);
  cyl("polymer", [153, 249, 141], 8, 18, Z);
}
export function head() {
  // Shoulder of the cast cover slopes down towards the timing case.
  box("seal", [0, 460, 0], [405, 6, 230], 2);
  box("aluminum", [0, 467, 0], [409, 12, 232], 6);
  plate(
    "aluminum",
    [0, 0, 0],
    [
      [-195, 475],
      [-174, 504],
      [-165, 510],
      [180, 510],
      [195, 504],
      [195, 474],
    ],
    186,
    Z,
    9,
  );
  for (const z of [-63, 66]) box("aluminum", [10, 506, z], [369, 31, 75], 14);
  for (let i = 0; i < 5; i++) {
    const z = 43 + i * 9;
    box("bright", [-73, 522, z], [157, 3.5, 2.5], 1);
    box("bright", [153, 522, z], [51, 3.5, 2.5], 1);
  }
  for (const x of [-124, 24, 175]) {
    cyl("iron", [x, 523, 62], 11, 4);
    bolt([x, 526, 62], Y, 7);
  }
  for (const x of [-187, -95, 0, 95, 188])
    for (const s of [-1, 1]) {
      cyl("aluminum", [x, 473, s * 107], 11, 13);
      bolt([x, 479, s * 107], Y, 5);
    }
  // Raised lettering cast into the ribbed face.
  const strokes = {
    T: [
      [
        [0, 1],
        [1, 1],
      ],
      [
        [0.5, 1],
        [0.5, 0],
      ],
    ],
    O: [
      [
        [0.2, 0],
        [0.8, 0],
        [1, 0.2],
        [1, 0.8],
        [0.8, 1],
        [0.2, 1],
        [0, 0.8],
        [0, 0.2],
        [0.2, 0],
      ],
    ],
    Y: [
      [
        [0, 1],
        [0.5, 0.52],
        [1, 1],
      ],
      [
        [0.5, 0.52],
        [0.5, 0],
      ],
    ],
    A: [
      [
        [0, 0],
        [0.5, 1],
        [1, 0],
      ],
      [
        [0.26, 0.42],
        [0.74, 0.42],
      ],
    ],
  };
  for (const [i, char] of [..."TOYOTA"].entries())
    for (const line of strokes[char])
      for (let j = 1; j < line.length; j++) {
        const f = ([u, v]) => [43 + i * 14 + 10 * u, 522, 70 - 16 * v];
        hose("bright", 1.43, f(line[j - 1]), f(line[j]));
      }
  for (const i of [0, 1, 2, 3, 4])
    box("bright", [11, 522, 44 + i * 9], [28, 3.5, 2], 0.6);
  // Filler, finger scallops and spark plug wells.
  cyl("aluminum", [-154, 522, -60], 34, 12);
  cyl("rubber", [-154, 531, -60], 32, 8);
  turn("polymer", [-154, 532, -60], Y, [
    [0, 0],
    [0, 34],
    [12, 34],
    [17, 31],
    [18, 0],
  ]);
  for (let i = 0; i < 16; i++) {
    const a = (i * Math.PI) / 8;
    cyl(
      "polymer",
      [-154 + 33 * Math.cos(a), 540, -60 + 33 * Math.sin(a)],
      3,
      14,
      Y,
      10,
    );
  }
  box("polymer", [-154, 553, -60], [53, 8, 12], 4, [0, 0.38, 0]);
  for (const [i, x] of stations.entries()) {
    box("rubber", [x, 521, 1], [46, 12, 44], 5);
    cyl("lead", [x, 528, 1], 14, 10);
    const z = -33 - i * 8;
    hose(
      "lead",
      4.2,
      [x, 531, 0],
      [x, 544, -9],
      [x + 12, 548, z],
      [x + 32, 548, z],
      [182, 546, z],
      [196 + i * 4, 529, z],
      [221 + i * 5, 475, z],
      [240, 441, -12 + i * 15],
    );
  }
  for (const [i, x] of [-70, 15, 103, 170].entries()) {
    box("polymer", [x, 546, -33 - i * 4], [8, 12, 13 + i * 8], 2);
    box("polymer", [x, 530, -33 - i * 4], [7, 23, 9], 2);
  }
  // Loom follows the plug wires back to the ignition connectors.
  const loom = hose(
    "polymer",
    7,
    [30, 493, -100],
    [95, 491, -122],
    [170, 499, -110],
    [213, 490, -83],
    [231, 430, -54],
    [240, 384, -61],
    [224, 363, -97],
    [209, 306, -109],
  );
  for (let i = 0; i < 66; i++) {
    const u = (i + 0.25) / 66;
    ring(
      "rubber",
      loom.getPointAt(u).toArray(),
      7,
      1.35,
      loom.getTangentAt(u).toArray(),
    );
  }
  for (const x of [-92, 3, 96]) {
    box("aluminum", [x, 412, 103], [11, 47, 11], 3);
    bolt([x, 407, 113], Z, 5);
  }
  // Ignition housing and coolant outlet at the flywheel end.
  cyl("aluminum", [204, 422, 0], 52, 42, X);
  cyl("polymer", [244, 419, 0], 49, 54, X);
  for (let j = 0; j < 4; j++) {
    const a = (j * Math.PI) / 2;
    cyl("lead", [266, 419 + 34 * Math.cos(a), 34 * Math.sin(a)], 13, 37, X);
    bolt([273, 419 + 23 * Math.cos(a), 23 * Math.sin(a)], X, 4);
  }
  box("aluminum", [210, 368, 66], [51, 58, 53], 9);
  turn("aluminum", [210, 366, 78], Z, [
    [0, 20],
    [55, 20],
    [56, 22],
    [60, 22],
    [61, 20],
    [65, 20],
    [65, 16],
    [0, 16],
  ]);
  cyl("dark", [210, 366, 94], 16, 2, Z);
}
