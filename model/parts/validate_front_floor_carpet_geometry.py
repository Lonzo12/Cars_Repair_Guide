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















d=json.loads((P/'model/parts/front_floor_carpet_positions.json').read_text())
prefix='body-front-floor-carpet/front-floor-carpet-'
pads={n:load(prefix+'felt-'+n,True) for n in ('rh','lh','center')};felt=[x for ts in pads.values() for x in ts];pile=load(prefix+'pile',True)
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
x=lambda raw:raw-103.45
for h in d['datum']['holes']:
 xx,z=h['center'];w,l=h['size']
 assert not ray(felt,(x(xx),310,z),(0,-1,0),250),(h,'open backing center')
 assert not ray(pile,(x(xx),310,z),(0,-1,0),250),(h,'open carpet center')
 assert ray(pile,(x(xx),310,z-l/2-4),(0,-1,0),250) or ray(pile,(x(xx)-w/2-4,310,z),(0,-1,0),250),(h,'surround')
# Both carpet layers are present over heel/footwell, raised tunnel,
# rear footwell and outer shoulder. Heights are derived from virtual floor.
for xx,z in [(-400,-900),(0,-1000),(425,-950),(0,-1700),(-420,-1750),(420,-1750)]:
 a=top(felt,x(xx),z);b=top(pile,x(xx),z)
 assert 3.0<b-a<3.9,(xx,z,a,b)
assert top(pile,x(0),-1000)-top(pile,x(-300),-1000)>20
assert not any(a.overlap(b) for a in felt for b in pile)
for s,t in [('rh','lh'),('rh','center'),('lh','center')]:assert not any(a.overlap(b) for a in pads[s] for b in pads[t])
print('FRONT_FLOOR_CARPET_GEOMETRY_PASS 4 closed textile pieces (pile, three backing pads), genuine clearance openings, raised contours and no self intersections')
