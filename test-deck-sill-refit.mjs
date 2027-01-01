// The original lower-back pressing's geometry must remain byte-exact
// when adding the five-hole mounting return. These hashes were captured
// from the verified previous asset before changing it.
import fs from 'node:fs';import crypto from 'node:crypto';import assert from 'node:assert/strict';
import {getAssembly,assemblyInstances,DEFAULT_VEHICLE_ID as vid} from './vehicle-registry.js';
const b=fs.readFileSync('public/parts/raum-5efe/body-floor-lower-back-panel.glb'),len=b.readUInt32LE(12),j=JSON.parse(b.subarray(20,20+len)),bin=b.subarray(28+len);
const old=j.meshes.find(x=>x.name==='lower_back.integral_pressed_panel'),lip=j.meshes.find(x=>x.name==='lower_back.integral_inward_trim_mounting_return');assert(old&&lip);assert.equal(old.primitives.length,1);
function hash(a){const x=j.accessors[a],v=j.bufferViews[x.bufferView],offset=(v.byteOffset||0)+(x.byteOffset||0),stride=v.byteStride||({SCALAR:1,VEC2:2,VEC3:3,VEC4:4}[x.type]*{5126:4,5125:4,5123:2}[x.componentType]);return crypto.createHash('sha256').update(bin.subarray(offset,offset+stride*x.count)).digest('hex')}
const p=old.primitives[0];assert.equal(hash(p.attributes.POSITION),'404c72134759b9989d247d6f7489b1d3692b62a1f323ff83badfc5beed4e6332');assert.equal(hash(p.attributes.NORMAL),'1cbc634711111c7984125c1dcc9ca314401a80e841a4ed6be5b2d9f27ffa5500');assert.equal(hash(p.attributes.TEXCOORD_0),'f67fdd20dde5a6f0e1dbb70259a678dfcb2070a53863ccc67649a2abbcefefa2');assert.equal(hash(p.indices),'33fea8f71135325966b3d9f31dc6c8522fb2e84d5bfb4a622a653b70621357b1');
const n=j.nodes.find(n=>n.name===old.name);assert.deepEqual(n.translation,[0,-0.33500000834465027,3.4003140926361084]);
const car=assemblyInstances(getAssembly(vid,'vehicle_systems')),i=car.find(i=>i.id==='body-floor/lower-back-panel');assert.deepEqual(i.position,[-.10345,.335,-3.400314]);assert.equal(car.filter(i=>i.partId==='body.structure.floor_lower_back_panel').length,1);
console.log('DECK_SILL_REFIT_PASS: previous lower back mesh and transform byte-exact; one new integral pierced return, one existing canonical panel');
