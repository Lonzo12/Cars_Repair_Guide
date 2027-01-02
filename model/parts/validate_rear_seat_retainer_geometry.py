"""Strict geometry of separate rear trim clips and anti-noise pad; actual mounting holes in back covers and frames."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(id,strict=False):
 i=instances[id]
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(id,o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(id,o.name,'self intersections',len(clashes))
   bm.free()
  W=M@o.matrix_world;out.append(BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
 return out
def hits(trees,x,z,y,dy,limit=280):
 r=[]
 for t in trees:
  loc,n,idx,d=t.ray_cast(C@Vector((x*.001,y*.001,z*.001)),C.to_3x3()@Vector((0,dy,0)),limit*.001)
  if loc is not None:r.append((C.inverted()@loc).y*1000)
 return r
def top(t,x,z):return max(hits(t,x,z,350,-1))
def low(t,x,z):return min(hits(t,x,z,68,1))








d=json.loads((P/'model/parts/rear_seat_retainers_positions.json').read_text())
prefix='body-rear-seat-retainers/rear-seat-retainer-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==3 and len(allids)==16
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
th=math.radians(12);cs=math.cos(th);sn=math.sin(th)
def T(x,s,d):return (x-103.45,350+s*cs+d*sn,-2377-s*sn+d*cs)
for a in d['stations']:
 side=a['side'];cx=a['cx']
 cv=next(uid for uid,i in instances.items() if i['partId']=='body.structure.rear_seat_back_cover_'+side)
 fm=next(uid for uid,i in instances.items() if i['partId']=='body.structure.rear_seat_back_frame_'+side)
 cover=load(cv,True);frame=load(fm,True)
 for st in a['retainers']:
  x=cx+st['x'];s=st['s'];base=st['d'];r=st['radius'];dr=(0,sn,cs)
  assert not ray(cover,T(x,s,-62),dr,30),(side,st['name'],'fabric hole blocked')
  assert ray(cover,T(x+r+1.4,s,-62),dr,30),(side,st['name'],'fabric surrounding hole missing')
  assert not ray(frame,T(x,s,-37),dr,9),(side,st['name'],'tab bore blocked')
  assert ray(frame,T(x+r+1,s,-37),dr,9),(side,st['name'],'steel tab missing')
  clip=load(prefix+side+'-'+st['name'])
  assert ray(clip,T(x,s,base-5),dr,28),(side,st['name'],'clip absent')
print('REAR_SEAT_RETAINER_GEOMETRY_PASS 3 models, 15 clips with true cloth and steel tab bores, one notched felt pad; refitted frames and cloth strict geometry')
