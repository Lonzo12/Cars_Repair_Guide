import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
/** Verify the illustrative placement and physical alias identities, not real fit. */
import assert from "node:assert/strict";
import fs from "node:fs";
import * as T from "three";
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
const bay=getAssembly(vid,"engine_bay"),sec=getAssembly(vid,"secondary_accessory_drive"),dual=getAssembly(vid,"dual_accessory_drive");
assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
assert.equal(validateAssembly(vid,bay),1422);
assert.equal(validateAssembly(vid,sec),4);
assert.equal(validateAssembly(vid,dual),8);
assert.equal(bay.initialVisible.length,655);
assert.equal(new Set(assemblyInstances(bay).map(i=>i.partId)).size,566);
assert.equal(Object.keys(bay.physicalAliases).length,18);
const map=new Map(assemblyInstances(bay).map(i=>[i.id,i]));
for (const [alias,canon] of Object.entries(bay.physicalAliases)){
 assert(!map.has(alias));assert(map.has(canon));
 const [route,name]=alias.split("/");
 const original=assemblyInstances(getAssembly(vid,route)).find(i=>i.id===name);
 assert.equal(map.get(canon).partId,original.partId);
}
const driveSec=bay.sections.find(s=>s.id==="secondary_accessory_drive");
assert.equal(driveSec.sharedInstanceIds.length,3);
for(const i of driveSec.sharedInstanceIds) assert(bay.initialVisible.includes(i));
const wheelIds=driveSec.sharedInstanceIds;
const wheels=wheelIds.map(id=>map.get(id));
const x=sec.beltDatum.visualPlaneX;
for(const i of wheels)assert(Math.abs(i.position[0]-x)<1e-6);
assert(wheels.find(i=>i.partId==="engine.pspump.pulley").position[2]<0);
assert(wheels.find(i=>i.partId==="engine.aircon.clutch_rotor").position[2]<0);
const primary=map.get("engine_core/timing_drive/engine.shortblock.crank_pulley"),secondary=wheels.find(i=>i.partId==="engine.shortblock.crank_pulley_secondary");
assert(at(primary).max.x < at(secondary).min.x);
const primaryBelt=map.get("accessory_drive/belt"),secondBelt=map.get("secondary_accessory_drive/belt");
assert(at(primaryBelt).max.x < at(secondBelt).min.x);
const mm=1e-3;
const newParts=assemblyInstances(bay).filter(i=>i.id.startsWith("ac_compressor/")||i.id.startsWith("power_steering_pump_core/"));
const oldParts=assemblyInstances(bay).filter(i=>!i.id.startsWith("ac_compressor/")&&!i.id.startsWith("power_steering_pump_core/")&&!i.id.startsWith("secondary_accessory_drive/")&&!i.id.startsWith("cooling_hose_set/"));
for(const i of newParts){
 const box=at(i);
 for(const j of oldParts){
  const over=box.clone().intersect(at(j));
  if(!over.isEmpty()) assert(Math.min(...over.getSize(new T.Vector3()).toArray())<3*mm, "Illustrative bulk AABB collision: "+i.id+" / "+j.id);
 }
}
console.log("SECONDARY_LAYOUT_QA_PASS 1422/566, 18 canonical shared physical links, 655 overview, two separate planes and no >3mm visual AABB overlap of added assemblies with existing placed parts");
