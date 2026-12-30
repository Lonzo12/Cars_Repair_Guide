import * as T from "three";
import { RoundedBoxGeometry } from "three/addons/geometries/RoundedBoxGeometry.js";
import {
  mergeGeometries,
  mergeVertices,
} from "three/addons/utils/BufferGeometryUtils.js";

// Millimetres in the modelling frame. +Z faces the radiator, -X the belt end.
export const finishes = {
  aluminum: [0x9d9d9a, 0.74, 0.48],
  bright: [0xd7d4cc, 0.78, 0.32],
  steel: [0x908f8a, 0.81, 0.36],
  iron: [0x444344, 0.66, 0.6],
  dark: [0x282626, 0.54, 0.5],
  polymer: [0x232324, 0.04, 0.4],
  rubber: [0x18171a, 0.02, 0.64],
  lead: [0x242222, 0.04, 0.35],
  bronze: [0xb88b46, 0.72, 0.38],
  ochre: [0xf79513, 0.08, 0.29],
  oxide: [0x574943, 0.65, 0.61],
  seal: [0x392723, 0.1, 0.79],
  porcelain: [0xdfd4ba, 0.1, 0.41],
  copper: [0xb35929, 0.72, 0.32],
  enamel: [0x19191b, 0.34, 0.26],
  blue: [0x172f4b, 0.38, 0.29],
  shield: [0xaba393, 0.68, 0.44],
  label: [0xf3c04e, 0.05, 0.65],
};
const groups = new Map();
export const X = [1, 0, 0],
  Y = [0, 1, 0],
  Z = [0, 0, 1],
  L = [-1, 0, 0],
  D = [0, -1, 0],
  B = [0, 0, -1];
export const point = (a, axis, h) => a.map((v, i) => v + h * axis[i]);
export function add(mat, g, pos = [0, 0, 0], axis = Y, rot) {
  if (!finishes[mat]) throw Error(mat);
  if (rot)
    g.applyMatrix4(new T.Matrix4().makeRotationFromEuler(new T.Euler(...rot)));
  g.applyQuaternion(
    new T.Quaternion().setFromUnitVectors(
      new T.Vector3(...Y),
      new T.Vector3(...axis).normalize(),
    ),
  );
  g.translate(...pos);
  g.deleteAttribute("uv");
  if (!groups.has(mat)) groups.set(mat, []);
  groups.get(mat).push(g.index ? g.toNonIndexed() : g);
}
export function box(c, pos, size, r = 1, rot) {
  add(
    c,
    r
      ? new RoundedBoxGeometry(...size, r > 8 ? 3 : 1, r)
      : new T.BoxGeometry(...size),
    pos,
    Y,
    rot,
  );
}
export function cyl(c, pos, r, h, axis = Y, n = r > 20 ? 48 : 20) {
  add(c, new T.CylinderGeometry(r, r, h, n), pos, axis);
}
export function ring(c, pos, r, t, axis = Y) {
  add(c, new T.TorusGeometry(r, t, 8, r > 24 ? 56 : 28), pos, axis, [
    -Math.PI / 2,
    0,
    0,
  ]);
}
export function turn(c, pos, axis, profile, n = 48) {
  add(
    c,
    new T.LatheGeometry(
      profile.map(([a, r]) => new T.Vector2(r, a)),
      n,
    ),
    pos,
    axis,
  );
}
export function hose(c, r, ...points) {
  if (!(r > 0 && points.length >= 2)) throw Error("Invalid tube");
  const path = new T.CatmullRomCurve3(points.map((p) => new T.Vector3(...p)));
  add(
    c,
    new T.TubeGeometry(
      path,
      points.length === 2 ? 1 : points.length * 5,
      r,
      r < 4 ? 8 : 14,
      false,
    ),
  );
  return path;
}
export function bolt(pos, axis = Z, r = 6) {
  cyl("dark", pos, r * 1.53, 1.5, axis, 18);
  cyl("steel", point(pos, axis, 1.4), r * 1.37, 2.4, axis, 20);
  cyl("bright", point(pos, axis, 2 + r * 0.46), r, r * 0.92, axis, 6);
  cyl("steel", point(pos, axis, 2.1 + r * 0.92), r * 0.61, 0.3, axis, 6);
}
export function plate(c, pos, outline, h, axis = Z, bev = 2, holes = []) {
  const path = (points) => new T.Shape(points.map((v) => new T.Vector2(...v)));
  const shape = path(outline);
  shape.holes = holes.map(path);
  const g = new T.ExtrudeGeometry(shape, {
    depth: h,
    bevelSize: bev,
    bevelThickness: bev,
    bevelSegments: 3,
    steps: 1,
  });
  g.translate(0, 0, -h / 2);
  if (axis === L) add(c, g, pos, Y, [0, -Math.PI / 2, 0]);
  else add(c, g, pos, axis, [-Math.PI / 2, 0, 0]);
}
export function finish() {
  const meshes = [];
  for (const [name, list] of groups) {
    const g = mergeVertices(mergeGeometries(list), 0.0001);
    meshes.push({
      name,
      p: g.attributes.position.array,
      n: g.attributes.normal.array,
      idx: g.index.array,
    });
  }
  return meshes;
}
