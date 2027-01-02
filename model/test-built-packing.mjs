// Verify every changed binary bufferView in the production build against
// the original source. The catalogue grows while core/offline guide assets
// stay byte-exact. No geometry or textures are quantized.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {MeshoptDecoder} from 'meshoptimizer';
import {listedPartPaths,corePartPaths} from '../model-assets.js';
await MeshoptDecoder.ready;
const EXT='EXT_meshopt_compression';
function glb(b){
 assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
 const jlen=b.readUInt32LE(12),off=20+jlen;assert.equal(b.readUInt32LE(16),0x4e4f534a);assert.equal(b.readUInt32LE(off+4),0x004e4942);
 return [JSON.parse(b.subarray(20,off).toString('utf8')),b.subarray(off+8)];
}
function semantic(j){const v=structuredClone(j);delete v.buffers;delete v.bufferViews;for(const k of ['extensionsUsed','extensionsRequired'])if(v[k]){v[k]=v[k].filter(x=>x!==EXT);if(v[k].length===0)delete v[k];}return v}
let packed=0,small=0,saved=0,smallSaved=0,views=0,total=0;
for(const p of listedPartPaths){
 const src=fs.readFileSync('public/'+p),dst=fs.readFileSync('dist/'+p);total++;
 if(corePartPaths.has(p)){assert(src.equals(dst),p+' core changed');continue;}
 if(src.equals(dst))continue;
 assert(dst.length<src.length,p+' packed size');const [a,ab]=glb(src),[b,bb]=glb(dst);assert.deepEqual(semantic(a),semantic(b),p+' semantic metadata');assert.equal(a.bufferViews.length,b.bufferViews.length);
 for(let i=0;i<a.bufferViews.length;i++){
  const av=a.bufferViews[i],bv=b.bufferViews[i],before=ab.subarray(av.byteOffset||0,(av.byteOffset||0)+av.byteLength);
  const ext=bv.extensions?.[EXT];let after;
  const strip=v=>{const r=structuredClone(v);delete r.buffer;delete r.byteOffset;delete r.extensions;return r;};
  assert.deepEqual(strip(av),strip(bv),p+' view '+i);
  if(ext){const dec=new Uint8Array(av.byteLength);MeshoptDecoder.decodeGltfBuffer(dec,ext.count,ext.byteStride,bb.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength),ext.mode,ext.filter);after=Buffer.from(dec);views++;}
  else after=bb.subarray(bv.byteOffset||0,(bv.byteOffset||0)+bv.byteLength);
  assert(before.equals(after),p+' view '+i+' altered');
 }
 packed++;saved+=src.length-dst.length;
 if(src.length<32*1024){small++;smallSaved+=src.length-dst.length;}
}
assert(small>0);assert.equal(corePartPaths.size,219);
console.log('BUILT_PACKING_PASS',total,'listed',packed,'packed',views,'decoded views equal original',saved,'bytes saved;',small,'new small assets',smallSaved,'bytes saved; core byte exact',corePartPaths.size);
