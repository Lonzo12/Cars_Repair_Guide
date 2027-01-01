import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
/** Verify the illustrative placement and physical alias identities, not real fit. */
import assert from "node:assert/strict";
import fs from "node:fs";
import * as T from "three";
import { ignitionScenes } from "./service-scenes.js";
import {
  getAssembly,
  assemblyInstances,
  validateAssembly,
  getVehicle,
  DEFAULT_VEHICLE_ID as vid,
  filterParts,
} from "./vehicle-registry.js";
const parts = new Map(getVehicle(vid).parts.map((p) => [p.id, p]));
const memo = new Map();
function bbox(pid) {
  if (memo.has(pid)) return memo.get(pid);
  const b = fs.readFileSync(parts.get(pid).asset);
  const j = JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12))),
    bd = new T.Box3();
  function walk(k, parent) {
    const n = j.nodes[k],
      m = n.matrix
        ? new T.Matrix4().fromArray(n.matrix)
        : new T.Matrix4().compose(
            new T.Vector3(...(n.translation || [0, 0, 0])),
            new T.Quaternion(...(n.rotation || [0, 0, 0, 1])),
            new T.Vector3(...(n.scale || [1, 1, 1])),
          );
    m.premultiply(parent);
    if (n.mesh !== undefined)
      for (const p of j.meshes[n.mesh].primitives) {
        const a = j.accessors[p.attributes.POSITION];
        bd.union(
          new T.Box3(
            new T.Vector3(...a.min),
            new T.Vector3(...a.max),
          ).applyMatrix4(m),
        );
      }
    for (const c of n.children || []) walk(c, m);
  }
  for (const k of j.scenes[j.scene || 0].nodes) walk(k, new T.Matrix4());
  memo.set(pid, bd);
  return bd;
}
function at(i) {
  const m = new T.Matrix4().compose(
    new T.Vector3(...i.position),
    new T.Quaternion().setFromEuler(new T.Euler(...i.rotation, "XYZ")),
    new T.Vector3(1, 1, 1),
  );
  return bbox(i.partId).clone().applyMatrix4(m);
}

const bay = getAssembly(vid, "engine_bay"),
  ign = getAssembly(vid, "ignition_system"),
  head = getAssembly(vid, "ignition_on_head");
assert.equal(validateAssembly(vid, ign), 26);
assert.equal(validateAssembly(vid, head), 27);
assert.equal(new Set(assemblyInstances(ign).map((i) => i.partId)).size, 16);
assert.equal(filterParts(getVehicle(vid)).length, GLOBAL_COUNTS.catalog);
assert.equal(validateAssembly(vid, bay), 1422);
assert.equal(bay.initialVisible.length, 655);
assert.equal(bay.sections.length, 28);
const all = assemblyInstances(bay),
  own = all.filter((i) => i.id.startsWith("ignition_system/")),
  others = all.filter(
    (i) =>
      !i.id.startsWith("ignition_system/") &&
      !i.id.startsWith("cooling_hose_set/"),
  );
assert.equal(own.length, 22);
assert.equal(
  own.filter((i) => i.partId === "engine.ignition.tower_holder").length,
  4,
);
assert.equal(
  own.filter((i) => i.partId === "engine.ignition.coil_mount_bolt").length,
  4,
);
assert.equal(
  own.filter((i) => i.partId === "engine.ignition.bracket_bolt").length,
  2,
);
const sec = bay.sections.find((x) => x.id === "ignition_system");
assert.equal(sec.sharedInstanceIds.length, 4);
for (let n = 1; n <= 4; n++) {
  const canonical = bay.physicalAliases["ignition_system/plug-" + n];
  assert.equal(canonical, "engine_core/cylinderhead/spark_plug_" + (5 - n));
  const i = all.find((v) => v.id === canonical),
    plug = assemblyInstances(ign).find((v) => v.id === "plug-" + n),
    lead = own.find((v) => v.id === "ignition_system/lead-" + n);
  assert.deepEqual(plug.position, i.position);
  assert.equal(lead.position[0], plug.position[0]);
  assert(Math.abs(lead.position[1] - plug.position[1] - 0.152) < 1e-9);
}
const poses = ignitionScenes[0].instances;
assert.equal(
  Object.values(poses).reduce((n, arr) => n + arr.length, 0),
  27,
);
for (const i of assemblyInstances(head)) {
  assert(
    poses[i.partId].some(
      (p) =>
        p.position.every((v, j) => v === i.position[j]) &&
        p.rotation.every((v, j) => v === i.rotation[j]),
    ),
  );
}
// Broad-phase checks for solid housings/bracket and non-wire hardware.
// Exclude narrow, explicitly intended bolted contacts in the visual model.
for (const i of own.filter((i) => !i.id.includes("/lead-"))) {
  const b = at(i);
  for (const j of others) {
    const over = b.clone().intersect(at(j));
    if (
      over.isEmpty() ||
      Math.min(...over.getSize(new T.Vector3()).toArray()) < 0.003
    )
      continue;
    const intentional =
      (i.id.includes("clamp-") && j.partId === "engine.oil.head_cover") ||
      ((i.id.includes("bracket-bolt") || i.id.includes("bracket-stud")) &&
        j.id === "engine_core/cylinderhead/casting");
    assert(intentional, "Unexpected visual AABB overlap " + i.id + " " + j.id);
  }
}
console.log(
  "IGNITION_LAYOUT_PASS: 26/16, 27 comparison, 1422/566 engine bay, 655 overview, 4 canonical plugs with correct cylinder order",
);
