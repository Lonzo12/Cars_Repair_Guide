import { Document, NodeIO } from "@gltf-transform/core";
import { ALL_EXTENSIONS } from "@gltf-transform/extensions";
import { meshopt } from "@gltf-transform/functions";
import { MeshoptEncoder } from "meshoptimizer";
import { longBlock, head } from "./long-block.mjs";
import { drive } from "./drive.mjs";
import { manifolds } from "./manifolds.mjs";
import { finish, finishes } from "./geometry.mjs";
import { refine, bake } from "./occlusion.mjs";
import { Color } from "three";
longBlock();
head();
drive();
manifolds();
const groups = finish();
groups.forEach(refine);
console.log(
  groups.reduce((a, b) => a + b.idx.length / 3, 0),
  "triangles",
);
bake(groups);
const doc = new Document(),
  scene = doc.createScene("Toyota 5E-FE"),
  buf = doc.createBuffer();
doc.getRoot().setDefaultScene(scene);
const attr = (a, type = "VEC3") =>
  doc.createAccessor().setType(type).setArray(a).setBuffer(buf);
for (const { name, p, n, colors, idx } of groups) {
  const [hex, metal, rough] = finishes[name];
  const mat = doc
    .createMaterial(name)
    .setBaseColorFactor([...new Color(hex).toArray(), 1])
    .setMetallicFactor(metal)
    .setRoughnessFactor(rough);
  const prim = doc
    .createPrimitive()
    .setAttribute("POSITION", attr(p.map((t) => t / 1000)))
    .setAttribute("NORMAL", attr(n))
    .setAttribute("COLOR_0", attr(colors).setNormalized(true))
    .setIndices(attr(idx, "SCALAR"))
    .setMaterial(mat);
  scene.addChild(
    doc.createNode(name).setMesh(doc.createMesh(name).addPrimitive(prim)),
  );
}
await MeshoptEncoder.ready;
await doc.transform(
  meshopt({ encoder: MeshoptEncoder, level: "high", quantizePosition: 16 }),
);
await new NodeIO()
  .registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ "meshopt.encoder": MeshoptEncoder })
  .write("public/5e-fe.glb", doc);
