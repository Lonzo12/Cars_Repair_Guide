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


const bay=getAssembly(vid,'engine_bay'), filter=getAssembly(vid,'fuel_filter'), feed=getAssembly(vid,'fuel_filter_supply'), pump=getAssembly(vid,'fuel_pump'), ret=getAssembly(vid,'fuel_return_pipe');
assert.equal(validateAssembly(vid,filter),14);
assert.equal(validateAssembly(vid,feed),23);assert.equal(new Set(assemblyInstances(feed).map(i=>i.partId)).size,18);
assert.equal(validateAssembly(vid,pump),32);assert.equal(new Set(assemblyInstances(pump).map(i=>i.partId)).size,25);
assert.equal(validateAssembly(vid,ret),4);assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
assert.equal(validateAssembly(vid,bay),1422);assert.equal(bay.initialVisible.length,655);assert.equal(bay.sections.length,28);
const all=assemblyInstances(bay),own=all.filter(i=>i.id.startsWith('fuel_filter_supply/')),other=all.filter(i=>!i.id.startsWith('fuel_filter_supply/')&&!i.id.startsWith('cooling_hose_set/'));
assert.equal(own.length,20);assert.equal(bay.sections.find(s=>s.id==='fuel_filter_supply').sharedInstanceIds.length,3);
for(const id of ['rail','damper','regulator']){
 const canon=bay.physicalAliases['fuel_filter_supply/shared-'+id];assert.equal(canon,'fuel_delivery/'+id);
 const p=other.find(i=>i.id===canon),local=assemblyInstances(feed).find(i=>i.id==='shared-'+id);
 assert(new T.Vector3(...p.position).distanceTo(new T.Vector3(...local.position).add(new T.Vector3(-.390,.150,-.300)))<1e-8);
}
const f=assemblyInstances(filter).filter(i=>['shell','base','outlet'].includes(i.id));
const envelope=new T.Box3();f.forEach(i=>envelope.union(at(i)));const sz=envelope.getSize(new T.Vector3()).multiplyScalar(1000);
assert(Math.abs(sz.y-122)<.4&&Math.abs(sz.x-71)<.4);
for(const i of own.filter(i=>i.id!=='fuel_filter_supply/supply-hose')){
 const b=at(i);
 for(const j of other){const overlap=b.clone().intersect(at(j));assert(overlap.isEmpty()||Math.min(...overlap.getSize(new T.Vector3()).toArray())<.003,'Unexpected filter solid overlap '+i.id+' '+j.id);}
}
assert.equal(assemblyInstances(pump).filter(i=>i.partId==='engine.fuel.pump_magnet').length,2);
assert.equal(assemblyInstances(pump).filter(i=>i.partId==='engine.fuel.pump_brush').length,2);
assert.equal(assemblyInstances(pump).filter(i=>i.partId==='engine.fuel.pump_hose_clip').length,2);
console.log('FUEL_LAYOUT_PASS: 14 filter, 23 feed, 32 pump, 4 return, 1422/566 bay, 655 overview, 3 canonical rail parts, external analogue 71×122mm');
