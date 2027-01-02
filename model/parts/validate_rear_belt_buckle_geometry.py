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













d=json.loads((P/'model/parts/rear_belt_buckle_positions.json').read_text())
prefix='body-rear-belt-buckles/rear-belt-buckle-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==7 and len(allids)==14
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
floor=load('body-floor/center-pan',True)
pad=load('body-rear-seat-cushion/rear-seat-cushion-pad',True)
cover=load('body-rear-seat-cushion/rear-seat-cushion-cover',True)
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 eye=get('eye');housing=get('housing');bezel=get('bezel');button=get('button');strap=get('strap');collar=get('collar');bolt=get('bolt')
 xx,y,z=a['eye']
 assert not ray(floor,(x(xx),y+25,z),(0,-1,0),60),(side,'floor visual bore')
 assert ray(floor,(x(xx),y+25,z+8),(0,-1,0),60),(side,'floor rim')
 assert not ray(eye,(x(xx),y-5,z),(0,1,0),50),(side,'eye bore')
 assert ray(eye,(x(xx),y-5,z+8),(0,1,0),50),(side,'eye rim')
 assert ray(bolt,(x(xx),y+25,z),(0,-1,0),50),(side,'visual bolt')
 assert not ray(eye,(x(xx),y+15,z-30),(0,1,0),35),(side,'strap eye slot')
 assert ray(eye,(x(xx),y+15,z-35),(0,1,0),35),(side,'strap eye rim')
 assert ray(strap,(x(xx-18),y+29,z-30),dr,36),(side,'strap passes anchor')
 # Actual pass-throughs in both foam and cloth, with surrounding material.
 xx,z=a['passage']
 for obj in (pad,cover):
  assert not ray(obj,(x(xx),395,z),(0,-1,0),160),(side,'rear cushion through passage')
  assert ray(obj,(x(xx+22),395,z),(0,-1,0),160),(side,'rear cushion passage rim')
 assert ray(strap,(x(xx-18),300,z),dr,36),(side,'strap passes cushion')
 xx,y,z=a['housing']
 assert not ray(bezel,(x(xx),y+45,z+7.25),(0,-1,0),30),(side,'open tongue mouth')
 assert ray(bezel,(x(xx),y+45,z+11.8),(0,-1,0),30),(side,'mouth rim')
 assert not ray(bezel,(x(xx),y+45,z-6.1),(0,-1,0),30),(side,'button opening')
 assert ray(button,(x(xx),y+45,z-6.1),(0,-1,0),30),(side,'red button')
 assert not ray(housing,(x(xx),y+45,z),(0,-1,0),40),(side,'housing top recess')
 assert ray(housing,(x(xx),y+45,z+12.8),(0,-1,0),40),(side,'housing outer wall')
 assert not ray(collar,(x(xx),y-35,z),(0,1,0),12),(side,'open collar')
 assert ray(collar,(x(xx+16),y-35,z),(0,1,0),12),(side,'collar rim')
 assert ray(strap,(x(xx-18),y-23,z),dr,36),(side,'strap in shell')
print('REAR_BELT_BUCKLE_GEOMETRY_PASS 6 originals plus reused bolt, true visual bores and cushion passages, opaque shell and textile strap')
