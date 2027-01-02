import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from 'three';import {getAssembly,assemblyInstances,getVehicle,validateAssembly,filterParts,DEFAULT_VEHICLE_ID as vid} from './vehicle-registry.js';
const parts=new Map(getVehicle(vid).parts.map(p=>[p.id,p]));const memo=new Map();
function box(i){let b=memo.get(i.partId);if(!b){let f=fs.readFileSync(parts.get(i.partId).asset),j=JSON.parse(f.subarray(20,20+f.readUInt32LE(12)));b=new T.Box3();function walk(k,parent){let n=j.nodes[k],m=n.matrix?new T.Matrix4().fromArray(n.matrix):new T.Matrix4().compose(new T.Vector3(...(n.translation||[0,0,0])),new T.Quaternion(...(n.rotation||[0,0,0,1])),new T.Vector3(...(n.scale||[1,1,1])));m.premultiply(parent);if(n.mesh!==undefined)for(let p of j.meshes[n.mesh].primitives){let a=j.accessors[p.attributes.POSITION];b.union(new T.Box3(new T.Vector3(...a.min),new T.Vector3(...a.max)).applyMatrix4(m))}for(let c of n.children||[])walk(c,m)}for(let k of j.scenes[j.scene||0].nodes)walk(k,new T.Matrix4());memo.set(i.partId,b)}return b.clone().applyMatrix4(new T.Matrix4().compose(new T.Vector3(...i.position),new T.Quaternion().setFromEuler(new T.Euler(...i.rotation)),new T.Vector3(1,1,1)))}


const a=getAssembly(vid,'vehicle_systems'),all=assemblyInstances(a);
const changed=all.filter(i=>i.id.startsWith('body-rear-belt-buckles/')||i.partId.match(/^body\.structure\.(floor_center_pan|rear_seat_cushion_pad|rear_seat_cushion_cover)$/)),result={};
for(const i of changed){const b=box(i);result[i.id]=all.filter(j=>j.id!==i.id&&box(j).intersectsBox(b)).map(j=>j.id);}
console.log(JSON.stringify(result));
