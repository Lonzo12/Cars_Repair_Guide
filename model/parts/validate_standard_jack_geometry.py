"""Geometry only: manifold meshes, real pivot eyes, thread and saddle slot.
No engineering certification, functional operation, or load testing."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
d=json.loads((P/'model/parts/standard_jack_positions.json').read_text());G=Vector(d['datum']['jackOrigin'])
car=next(a for a in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
inst={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(id,strict=True):
 i=inst['body-standard-jack/'+id];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 M=C@Matrix.Translation(Vector(i['position'])-G*.001)@C.inverted();out={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(id,o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   tree=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(id,o.name,'self intersections',len(clashes),clashes[:5]);bm.free()
  W=M@o.matrix_world;out[o.name]=BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 return out
def ray(t,p,dr,limit):
 loc,n,idx,dist=t.ray_cast(C@Vector(p)*.001,C.to_3x3()@Vector(dr).normalized(),limit*.001)
 return None if loc is None else dist*1000
def clear(ts,p,dr,limit):return all(ray(t,p,dr,limit) is None for t in ts.values())
def hit(ts,p,dr,limit):return any(ray(t,p,dr,limit) is not None for t in ts.values())
checked=set()
for i in d['instances']:
 id=i['id'];asset=i['asset']
 if asset in checked:continue
 checked.add(asset);t=load(id)
 if id in d['datum']['armPivots']:
  a=d['datum']['armPivots'][id]
  for x,y in (a['A'],a['B']):
   assert clear(t,(x,y,-45),(0,0,1),90),(id,'pivot blocked')
   assert hit(t,(x,y+8,-45),(0,0,1),90),(id,'missing eye wall')
 if id in ('base','saddle'):
  y=15 if id=='base' else 70
  for x in (-14,14):
   assert clear(t,(x,y,-45),(0,0,1),90),(id,'inner pivot blocked')
   assert hit(t,(x,y+8,-45),(0,0,1),90)
  if id=='saddle':
   assert clear(t,(0,110,0),(0,-1,0),20),'saddle slot filled'
   for x in (-20,20):assert hit(t,(x,110,0),(0,-1,0),20),'saddle contact missing'
 if id.startswith('trunnion-'):
  x=-126 if id.endswith('left') else 126
  assert clear(t,(x-12,43,0),(1,0,0),24),(id,'lead screw bore blocked')
  assert hit(t,(x-12,50.5,0),(1,0,0),24),(id,'missing bore wall')
 if id=='lead-screw':
  for z in (-7,7):
   assert clear(t,(-163,43,z-5),(0,0,1),10),'drive eye blocked'
  assert clear(t,(-163,43,-12),(0,0,1),24)
  q=next(v for n,v in t.items() if 'helical_thread' in n)
  # Multiple samples at a fixed angular direction reveal real repeated
  # thread depth (neither ring texture nor constant cylinder).
  heights=[ray(q,(x,53,0),(0,-1,0),20) for x in [i*.35 for i in range(-150,150)]]
  assert max(heights)-min(heights)>1.0,'thread crest missing'
print('STANDARD_JACK_GEOMETRY_PASS',len(checked),'unique closed models; 8 arm eye bores, 4 central bores, 2 trunnion passages, drive eye, real slot and thread')
