"""Strict external front buckle meshes and openings; no functional restraint validation."""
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














d=json.loads((P/'model/parts/rear_center_lap_positions.json').read_text())
prefix='body-rear-center-lap/rear-center-lap-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==11 and len(allids)==12
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
floor=load('body-floor/center-pan',True)
pad=load('body-rear-seat-cushion/rear-seat-cushion-pad',True)
cover=load('body-rear-seat-cushion/rear-seat-cushion-cover',True)
a=d['datum'];x=lambda raw:raw-103.45
get=lambda n:load(prefix+n)
for n,xx,part in [('buckle',a['buckleX'],'buckle-strap'),('lap',a['lapX'],'ribbon')]:
 y=a['anchorY'];z=a['anchorZ'];eye=get(n+'-eye');bolt=get(n+'-bolt');strap=get(part)
 assert not ray(floor,(x(xx),y+25,z),(0,-1,0),60),(n,'floor bore')
 assert ray(floor,(x(xx),y+25,z+8),(0,-1,0),60),(n,'floor rim')
 assert not ray(eye,(x(xx),y-5,z),(0,1,0),50),(n,'eye bore')
 assert ray(eye,(x(xx),y-5,z+8),(0,1,0),50),(n,'eye rim')
 assert ray(bolt,(x(xx),y+25,z),(0,-1,0),50),(n,'bolt')
 assert not ray(eye,(x(xx),y+15,z-30),(0,1,0),35),(n,'eye slot')
 assert ray(eye,(x(xx),y+15,z-35),(0,1,0),35),(n,'slot rim')
 assert ray(strap,(x(xx)-30,y+29,z-30),(1,0,0),60),(n,'strap at eye')
 z=a['passageZ']
 for obj in (pad,cover):
  assert not ray(obj,(x(xx),395,z),(0,-1,0),160),(n,'cushion real passage')
  assert ray(obj,(x(xx),395,z+12),(0,-1,0),160),(n,'passage rim')
 assert ray(strap,(x(xx)-30,300,z),(1,0,0),60),(n,'strap in passage')
xx,y,z=a['housing']
assert not ray(get('bezel'),(x(xx),y+45,z+7.25),(0,-1,0),30)
assert ray(get('button'),(x(xx),y+45,z-6.1),(0,-1,0),30)
xx,y,z=a['tongue'];tongue=get('tongue');trim=get('tongue-trim');ribbon=get('ribbon')
for dz in (-6,7):
 assert not ray(tongue,(x(xx),y+20,z+dz),(0,-1,0),35)
 assert not ray(trim,(x(xx),y+20,z+dz),(0,-1,0),35)
assert ray(tongue,(x(xx),y+20,z),(0,-1,0),35)
assert ray(ribbon,(x(xx)-30,y+1,z-6),(1,0,0),60)
print('REAR_CENTER_LAP_GEOMETRY_PASS',len(seen),len(allids),'true visual bores, slots, textile paths, strict manifold and no self-intersections')
