from pathlib import Path
import struct,json,math
P=Path(__file__).resolve().parent
data=json.loads((P/'parts.json').read_text())
ids=set()
for part in data['parts']:
 assert part['id'] not in ids
 ids.add(part['id'])
 p=P.parent.parent/part['asset']
 b=p.read_bytes()
 magic,ver,n=struct.unpack_from('<4sII',b); assert magic==b'glTF' and ver==2 and n==len(b)
 size,kind=struct.unpack_from('<I4s',b,12);assert kind==b'JSON'
 g=json.loads(b[20:20+size])
 assert all('uri' not in x for x in g.get('buffers',[]))
 assert all('uri' not in x for x in g.get('images',[]))
 assert g['scenes'] and g['meshes']
 count=0
 for mesh in g['meshes']:
  for prim in mesh['primitives']:
   assert prim.get('mode',4)==4
   n=g['accessors'][prim['indices']]['count']; assert n%3==0;count+=n//3
 names=[n.get('name') for n in g['nodes']]
 print(p.name,len(b),'bytes',count,'triangles',len(names),'named nodes')
 assert count>=part.get("minimumTriangles",200) and len(names)>=2
print('VALID_GLTF_ASSETS_AND_REGISTRY')
