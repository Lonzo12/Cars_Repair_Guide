import { GLOBAL_COUNTS } from "./test-vehicle-counts.mjs";
import fs from 'node:fs';import assert from 'node:assert/strict';import * as T from 'three';import {getAssembly,assemblyInstances,getVehicle,validateAssembly,filterParts,DEFAULT_VEHICLE_ID as vid} from './vehicle-registry.js';
const parts=new Map(getVehicle(vid).parts.map(p=>[p.id,p]));const memo=new Map();
function box(i){let b=memo.get(i.partId);if(!b){let f=fs.readFileSync(parts.get(i.partId).asset),j=JSON.parse(f.subarray(20,20+f.readUInt32LE(12)));b=new T.Box3();function walk(k,parent){let n=j.nodes[k],m=n.matrix?new T.Matrix4().fromArray(n.matrix):new T.Matrix4().compose(new T.Vector3(...(n.translation||[0,0,0])),new T.Quaternion(...(n.rotation||[0,0,0,1])),new T.Vector3(...(n.scale||[1,1,1])));m.premultiply(parent);if(n.mesh!==undefined)for(let p of j.meshes[n.mesh].primitives){let a=j.accessors[p.attributes.POSITION];b.union(new T.Box3(new T.Vector3(...a.min),new T.Vector3(...a.max)).applyMatrix4(m))}for(let c of n.children||[])walk(c,m)}for(let k of j.scenes[j.scene||0].nodes)walk(k,new T.Matrix4());memo.set(i.partId,b)}return b.clone().applyMatrix4(new T.Matrix4().compose(new T.Vector3(...i.position),new T.Quaternion().setFromEuler(new T.Euler(...i.rotation)),new T.Vector3(1,1,1)))}

const a=getAssembly(vid,'vehicle_systems'),all=assemblyInstances(a),visible=all.filter(i=>a.initialVisible.includes(i.id));
const under=getAssembly(vid,'underbody_fuel_exhaust'),linesAssembly=getAssembly(vid,'fuel_long_lines');
assert.equal(validateAssembly(vid,a),GLOBAL_COUNTS.physical);assert.equal(new Set(all.map(i=>i.partId)).size,GLOBAL_COUNTS.unique);
assert.equal(a.initialVisible.length,GLOBAL_COUNTS.overview);assert.equal(a.sections.length,GLOBAL_COUNTS.sections);assert.equal(Object.keys(a.physicalAliases).length,GLOBAL_COUNTS.aliases);
assert.equal(validateAssembly(vid,under),272);assert.equal(under.initialVisible.length,203);assert.equal(under.sections.length,5);
assert.equal(validateAssembly(vid,linesAssembly),56);assert.equal(filterParts(getVehicle(vid)).length,GLOBAL_COUNTS.catalog);
assert.equal(all.filter(i=>i.partId==='engine.exhaust.manifold_exhaust_casting').length,1);
for(const [alias,canon] of Object.entries(a.physicalAliases)){assert(!all.find(i=>i.id===alias));assert(all.find(i=>i.id===canon))}
assert.equal(a.sections.find(q=>q.id==='exhaust_system').sharedInstanceIds.length,10);
const cap=all.find(i=>i.id==='fuel_tank/cap');const p=cap.position.map(x=>x*1000);const old=[-1430-p[2],361+p[1],-106-p[0]];
assert(Math.abs(old[0]-1150)<10);assert(Math.abs(old[1]-846)<10);assert(old[2]>790&&old[2]<843);
const capBox=box(cap);assert(-106-capBox.min.x*1000<843,'cap grip beyond illustrative vehicle width');
const lines=visible.filter(i=>i.id.startsWith('fuel_long_lines/')&&(/-tube$|-hose$/.test(i.id)));
const results={}; const routePairs=[];const guardPairs=[];for(const i of lines){const b=box(i);results[i.id]=visible.filter(j=>!j.id.startsWith('fuel_long_lines/')&&box(j).intersectsBox(b)).map(j=>j.id)}
const tank=visible.filter(i=>i.id.startsWith('fuel_tank/')),exhaust=visible.filter(i=>i.id.startsWith('exhaust_system/'));
const overlaps=[];for(const i of tank)for(const j of exhaust){const b=box(i).intersect(box(j));if(!b.isEmpty()&&Math.min(...b.getSize(new T.Vector3()).toArray())>.002)overlaps.push([i.id,j.id]);}
const evap=visible.filter(i=>i.id.startsWith('evap_purge_system/')),bay=visible.filter(i=>i.id.startsWith('bay/'));const ev=[];for(const i of evap)for(const j of bay){const b=box(i).intersect(box(j));if(!b.isEmpty()&&Math.min(...b.getSize(new T.Vector3()).toArray())>.002)ev.push([i.id,j.id]);}
for(let n=0;n<lines.length;n++)for(let m=n+1;m<lines.length;m++){const i=lines[n],j=lines[m];if(box(i).intersectsBox(box(j)))routePairs.push([i.id,j.id]);}
const guards=visible.filter(i=>i.id.startsWith('fuel_long_lines/protector-')&&i.id.split('/').at(-1).split('-').length===2);for(const i of lines)for(const j of guards)if(box(i).intersectsBox(box(j)))guardPairs.push([i.id,j.id]);
if(process.argv.includes('--json'))console.log(JSON.stringify({lines:results,tankExhaust:overlaps,evapBay:ev,routePairs,guardPairs},null,2));else console.log(`VEHICLE_LAYOUT_PASS: ${GLOBAL_COUNTS.physical}/${GLOBAL_COUNTS.unique} systems, ${GLOBAL_COUNTS.overview} overview, ${GLOBAL_COUNTS.sections} sections, ${GLOBAL_COUNTS.aliases} canonical aliases, tank/exhaust and line placement candidates; illustrative flap coordinates`);
