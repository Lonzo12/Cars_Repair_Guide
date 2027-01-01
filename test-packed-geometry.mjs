import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {MeshoptDecoder} from "meshoptimizer";
import {listedPartPaths, corePartPaths} from "./model-assets.js";
await MeshoptDecoder.ready;
const EXT="EXT_meshopt_compression";
function unpack(bytes){
 const size=bytes.readUInt32LE(12), start=20+size;
 assert.equal(bytes.readUInt32LE(0),0x46546c67);assert.equal(bytes.readUInt32LE(8),bytes.length);
 return [JSON.parse(bytes.subarray(20,start).toString()),bytes.subarray(start+8)];
}
function rawView(data,v){return data.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);}
let n=0,saved=0,verified=0,sourceTotal=0,distTotal=0,medium=0,mediumSaved=0;
for(const path of listedPartPaths){
 const input=readFileSync("public/"+path),packed=readFileSync("dist/"+path);
 sourceTotal+=input.length;distTotal+=packed.length;
 if(input.equals(packed))continue;
 assert(!corePartPaths.has(path),path);
 assert(packed.length<input.length,path);
 n++;saved+=input.length-packed.length;
 if(input.length>=32*1024&&input.length<128*1024){medium++;mediumSaved+=input.length-packed.length;}
 const [a,ab]=unpack(input),[b,bb]=unpack(packed);
 assert(b.extensionsRequired.includes(EXT),path);
 for(const key of Object.keys(a))if(!["buffers","bufferViews","extensionsUsed","extensionsRequired"].includes(key))assert.deepEqual(b[key],a[key],path+" "+key);
 assert.equal(a.bufferViews.length,b.bufferViews.length,path);
 for(let i=0;i<a.bufferViews.length;i++){
  const v=b.bufferViews[i],old=rawView(ab,a.bufferViews[i]),e=v.extensions?.[EXT];
  if(!e){assert(rawView(bb,v).equals(old),path+" raw "+i);continue;}
  const enc=bb.subarray(e.byteOffset,e.byteOffset+e.byteLength),out=new Uint8Array(e.count*e.byteStride);
  MeshoptDecoder.decodeGltfBuffer(out,e.count,e.byteStride,enc,e.mode,e.filter);assert(Buffer.from(out).equals(old),path+" decoded "+i);verified++;
 }
}
assert(n>0&&saved>20*1024*1024);
assert(medium>500&&mediumSaved>20*1024*1024,"medium GLB packing regression");
assert(readFileSync("public/5e-fe.glb").equals(readFileSync("dist/5e-fe.glb")),"original engine changed");
console.log("PACKED_GEOMETRY_PASS",{models:n,medium,mediumSaved,verifiedBufferViews:verified,saved,sourceTotal,distTotal,core:corePartPaths.size});
