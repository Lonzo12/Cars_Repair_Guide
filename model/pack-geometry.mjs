// Build-only, lossless GLB buffer-view compression. Original CAD-style
// assets remain unchanged and continue to be used by geometry validators.
import { MeshoptEncoder, MeshoptDecoder } from "meshoptimizer";

const EXT = "EXT_meshopt_compression";
const COMPONENT_BYTES = {5120:1,5121:1,5122:2,5123:2,5125:4,5126:4};
const ELEMENT_COUNT = {SCALAR:1,VEC2:2,VEC3:3,VEC4:4};
const align = n => (n+3)&~3;

export async function readyGeometryPacker() {
  await Promise.all([MeshoptEncoder.ready,MeshoptDecoder.ready]);
}

export function packGeometry(raw) {
  if (raw.length<28 || raw.readUInt32LE(0)!==0x46546c67 || raw.readUInt32LE(4)!==2 || raw.readUInt32LE(8)!==raw.length) return raw;
  const jlen=raw.readUInt32LE(12), bstart=20+jlen;
  if(raw.readUInt32LE(16)!==0x4e4f534a || bstart+8>raw.length || raw.readUInt32LE(bstart+4)!==0x004e4942 || bstart+8+raw.readUInt32LE(bstart)!==raw.length)return raw;
  const json=JSON.parse(raw.subarray(20,bstart).toString("utf8")), bin=raw.subarray(bstart+8);
  if(json.buffers?.length!==1||json.buffers[0].uri||json.extensionsUsed?.includes(EXT)||!json.bufferViews?.length)return raw;
  const byView=new Map();
  for(const a of json.accessors||[])if(a.bufferView!==undefined){const arr=byView.get(a.bufferView)||[];arr.push(a);byView.set(a.bufferView,arr);}
  // Views used by non-accessor data (e.g. images, sparse accessors) are
  // copied verbatim. Do not risk altering unknown extension layouts.
  if(json.extensionsUsed?.some(x=>x!=="KHR_materials_unlit"&&x!=="KHR_materials_specular"&&x!=="KHR_materials_ior"&&x!=="KHR_materials_transmission"))return raw;
  const reserved=new Set((json.images||[]).filter(x=>x.bufferView!==undefined).map(x=>x.bufferView));
  for(const a of json.accessors||[])if(a.sparse){reserved.add(a.sparse.indices.bufferView);reserved.add(a.sparse.values.bufferView);}
  const chunks=[];let offset=0, fallback=0, savings=0, encodedViews=0;
  function append(bytes){const start=offset;chunks.push(bytes);offset+=bytes.length;const pad=align(offset)-offset;if(pad){chunks.push(Buffer.alloc(pad));offset+=pad;}return start;}
  for(const [i,v] of json.bufferViews.entries()){
    if(v.buffer!==0 || v.extensions || (v.byteOffset||0)+v.byteLength>bin.length) return raw;
    const data=bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);
    const accessors=byView.get(i)||[];
    let size=0,count=0,mode=null;
    if(!reserved.has(i)&&accessors.length===1&&!accessors[0].sparse){
      const a=accessors[0];
      size=v.byteStride||((COMPONENT_BYTES[a.componentType]||0)*(ELEMENT_COUNT[a.type]||0));
      count=a.count;
      if(!(a.byteOffset||0)&&size*count===v.byteLength){
        if(v.target===34963&&[2,4].includes(size)&&a.type==="SCALAR")mode="INDICES";
        else if(v.target===34962&&size%4===0&&size>=4&&size<=256)mode="ATTRIBUTES";
      }
    }
    if(mode&&data.length>=128){
      const encoded=Buffer.from(MeshoptEncoder.encodeGltfBuffer(data,count,size,mode));
      if(encoded.length+160<data.length){
        // Round-trip each replacement and compare every original byte,
        // including index sequence (not just triangle count or bounds).
        const decoded=new Uint8Array(data.length);
        MeshoptDecoder.decodeGltfBuffer(decoded,count,size,encoded,mode,"NONE");
        if(!Buffer.from(decoded).equals(data))throw new Error("Lossless GLB verification failed for bufferView "+i);
        const at=append(encoded);v.buffer=1;v.byteOffset=fallback;fallback=align(fallback+v.byteLength);
        v.extensions={[EXT]:{buffer:0,byteOffset:at,byteLength:encoded.length,byteStride:size,count,mode,filter:"NONE"}};
        savings+=data.length-encoded.length;encodedViews++;continue;
      }
    }
    v.byteOffset=append(data);
  }
  if(!encodedViews||savings<256)return raw;
  json.buffers[0].byteLength=offset;
  json.buffers.push({byteLength:fallback,extensions:{[EXT]:{fallback:true}}});
  json.extensionsUsed=[...(json.extensionsUsed||[]),EXT];
  json.extensionsRequired=[...(json.extensionsRequired||[]),EXT];
  const encodedJson=Buffer.from(JSON.stringify(json));
  const jsonPadded=Buffer.alloc(align(encodedJson.length),0x20);encodedJson.copy(jsonPadded);
  const header=Buffer.alloc(20),binHeader=Buffer.alloc(8);
  header.writeUInt32LE(0x46546c67,0);header.writeUInt32LE(2,4);header.writeUInt32LE(20+jsonPadded.length+8+offset,8);header.writeUInt32LE(jsonPadded.length,12);header.writeUInt32LE(0x4e4f534a,16);
  binHeader.writeUInt32LE(offset,0);binHeader.writeUInt32LE(0x004e4942,4);
  const output=Buffer.concat([header,jsonPadded,binHeader,...chunks]);
  return output.length<raw.length?output:raw;
}
