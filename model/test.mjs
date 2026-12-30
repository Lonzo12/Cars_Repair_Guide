import assert from "node:assert/strict";
import { NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { MeshoptDecoder } from "meshoptimizer";
import { hose, finish } from "./geometry.mjs";
import { head } from "./long-block.mjs";

// Check the swept cross-section and both endpoints, not just its centreline.
hose("lead", 4, [0, 0, 0], [0, 0, 25], [0, 0, 50]);
let [tube] = finish();
assert(tube.idx.length > 0);
let min = Infinity,
  max = -Infinity;
for (let i = 0; i < tube.p.length; i += 3) {
  const [x, y, z] = tube.p.subarray(i, i + 3);
  assert(Math.abs(Math.hypot(x, y) - 4) < 0.001);
  min = Math.min(z, min);
  max = Math.max(z, max);
}
assert.equal(min, 0);
assert.equal(max, 50);
head();
const leads = finish().find((m) => m.name === "lead");
// Each wire must rise from its own spark plug boot above the cover.
for (const x of [-133, -45, 43, 131]) {
  assert(
    leads.p.some(
      (u, i) =>
        i % 3 === 0 &&
        Math.abs(u - x) < 8 &&
        leads.p[i + 1] > 539 &&
        Math.abs(leads.p[i + 2]) < 17,
    ),
  );
}
await MeshoptDecoder.ready;
const doc = await new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.decoder": MeshoptDecoder })
  .read("public/5e-fe.glb");
const meshes = doc.getRoot().listMeshes();
for (const name of ["lead", "aluminum", "rubber", "shield", "copper", "iron"])
  assert(meshes.some((m) => m.getName() === name));
for (const mesh of meshes) {
  const [prim] = mesh.listPrimitives();
  const count = prim.getAttribute("POSITION").getCount();
  assert(count > 0);
  assert.equal(prim.getAttribute("COLOR_0").getCount(), count);
  assert.equal(prim.getAttribute("NORMAL").getCount(), count);
  assert(
    prim
      .getIndices()
      .getArray()
      .every((x) => x < count),
  );
}
console.log("Tube profile, spark plug leads and compressed GLB buffers OK");
