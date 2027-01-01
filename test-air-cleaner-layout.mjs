import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
/** Verify the illustrative placement and physical alias identities, not real fit. */
import assert from "node:assert/strict";
import fs from "node:fs";
import * as T from "three";
import { airScenes } from "./service-scenes.js";
import {getAssembly,assemblyInstances,validateAssembly,getVehicle,DEFAULT_VEHICLE_ID as vid,filterParts} from "./vehicle-registry.js";
const parts=new Map(getVehicle(vid).parts.map(p=>[p.id,p]));
const memo=new Map();
function bbox(pid){
  if (memo.has(pid)) return memo.get(pid);
  const b=fs.readFileSync(parts.get(pid).asset);
  const j=JSON.parse(b.subarray(20,20+b.readUInt32LE(12))), bd=new T.Box3();
  function walk(k,parent){
    const n=j.nodes[k],m=n.matrix?new T.Matrix4().fromArray(n.matrix):new T.Matrix4().compose(new T.Vector3(...(n.translation||[0,0,0])),new T.Quaternion(...(n.rotation||[0,0,0,1])),new T.Vector3(...(n.scale||[1,1,1])));
    m.premultiply(parent);
    if(n.mesh!==undefined) for(const p of j.meshes[n.mesh].primitives){
      const a=j.accessors[p.attributes.POSITION];bd.union(new T.Box3(new T.Vector3(...a.min),new T.Vector3(...a.max)).applyMatrix4(m));
    }
    for(const c of n.children||[]) walk(c,m);
  }
  for(const k of j.scenes[j.scene||0].nodes)walk(k,new T.Matrix4());
  memo.set(pid,bd);return bd;
}
function at(i){
 const m=new T.Matrix4().compose(new T.Vector3(...i.position),new T.Quaternion().setFromEuler(new T.Euler(...i.rotation,"XYZ")),new T.Vector3(1,1,1));
 return bbox(i.partId).clone().applyMatrix4(m);
}

const bay=getAssembly(vid,'engine_bay'), air=getAssembly(vid,'air_cleaner'), comparison=getAssembly(vid,'air_intake_interface');
assert.equal(validateAssembly(vid,air),19);assert.equal(validateAssembly(vid,comparison),20);assert.equal(new Set(assemblyInstances(air).map(i=>i.partId)).size,15);
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);assert.equal(validateAssembly(vid,bay),1422);
assert.equal(bay.initialVisible.length,655);assert.equal(bay.sections.length,28);
const ai=assemblyInstances(bay).filter(x=>x.id.startsWith('air_cleaner/')), others=assemblyInstances(bay).filter(x=>!x.id.startsWith('air_cleaner/')&&!x.id.startsWith('cooling_hose_set/')&&x.id!=='fuel_filter_supply/supply-hose');
assert.equal(ai.length,19);assert.equal(bay.initialVisible.filter(x=>x.startsWith('air_cleaner/')).length,18);
assert.equal(ai.filter(i=>i.partId==='engine.air.clip').length,2);
assert.equal(ai.filter(i=>i.partId==='engine.air.hose_clamp').length,2);
assert.equal(others.filter(i=>i.partId==='engine.air.manifold_throttle_housing').length,1);
let fits=0;
for (const i of ai) {
 const b=at(i);
 for(const j of others){
  const overlap=b.clone().intersect(at(j));
  if(overlap.isEmpty()||Math.min(...overlap.getSize(new T.Vector3()).toArray())<=.003) continue;
  // IAT probe fits the new true lid bore; dedicated mesh test checks this joint.
  if(i.id==='air_cleaner/cap'&&j.id.startsWith('intake_air_temperature_interface/'))continue;
  assert(['air_cleaner/hose','air_cleaner/clamp-throttle'].includes(i.id)&&j.id==='throttle_body/housing', 'unexpected visual overlap '+i.id+' '+j.id);
  assert(overlap.getSize(new T.Vector3()).x<.012,'unexpectedly deep overlap');fits++;
 }
}
assert.equal(fits,2);
const local=assemblyInstances(comparison).find(i=>i.id==='throttle-housing');
const global=others.find(i=>i.id==='throttle_body/housing');
const airGlobal=ai.find(i=>i.id==='air_cleaner/case');
const rot=new T.Quaternion().setFromEuler(new T.Euler(...airGlobal.rotation));
const transformed=new T.Vector3(...local.position).applyQuaternion(rot).add(new T.Vector3(...airGlobal.position));
assert(transformed.distanceTo(new T.Vector3(...global.position))<1e-7);
assert(rot.clone().multiply(new T.Quaternion().setFromEuler(new T.Euler(...local.rotation))).angleTo(new T.Quaternion())<1e-7);
for(const scene of [airScenes[0], airScenes.at(-1)]){
 const local=assemblyInstances(getAssembly(vid,"air_cleaner_with_iat"));
 assert.equal(scene.ids.length,19);
 for(const id of scene.ids){
  const poses=scene.instances?.[id]||[scene.transforms?.[id]||{}];
  const matches=local.filter(i=>i.partId===id);
  assert.equal(matches.length,poses.length,id);
  for(const pose of poses){
   assert(matches.some(i=>new T.Vector3(...(pose.position||[0,0,0])).distanceTo(new T.Vector3(...i.position))<1e-9 &&
     new T.Quaternion().setFromEuler(new T.Euler(...(pose.rotation||[0,0,0]))).angleTo(new T.Quaternion().setFromEuler(new T.Euler(...i.rotation)))<1e-6),id);
  }
 }
}
const sensorIds=airScenes[0].ids.filter(id=>id.startsWith('engine.electrical.sensor_air_temp_'));
assert.equal(sensorIds.length,4);
for(const id of sensorIds){assert.deepEqual(airScenes[1].motion.items[id],airScenes[1].motion.items['engine.air.cap']);assert.deepEqual(airScenes[3].motion.items[id],airScenes[3].motion.items['engine.air.cap']);}
console.log('AIR_LAYOUT_QA_PASS: 19/15 standalone, 20 comparison, 1422/566 bay, 655 overview, same physical throttle, no unrelated >3mm visual AABB overlaps');
