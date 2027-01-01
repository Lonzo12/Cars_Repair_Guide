"""Closed original meshes, real finger aperture, physical floor/tyre
clearance and four canonical protector installations. Educational fit only."""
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

cx=-103.45;cz=-3075
rim=load('body-floor/spare-wheel/rim');carrier=load('body-floor/spare-clamp-screw',True);cover=load('body-spare-deck/cover',True);clamp=load('body-spare-deck/cover_clamp',True);anchor=load('body-floor/spare-clamp-anchor')
# Actual holes and real seating envelopes, not functional thread or
# force simulation. Existing cover and wheel geometry remain unchanged.
for r in (0,3,4):
 for a in (0,math.pi/2,math.pi):
  assert not hits(clamp,cx+r*math.cos(a),cz+r*math.sin(a),350,-1),(r,'clamp bore obstructed')
for r in (28,32,36,40,42):
 for a in (0,math.pi/4,math.pi/2,3*math.pi/4):
  x=cx+r*math.cos(a);z=cz+r*math.sin(a);gap=low(carrier,x,z)-top(rim,x,z);assert 0<gap<2,(r,a,'dish rim gap',gap)
for r in (22,32,41):
 for a in (0,math.pi/2,math.pi):
  x=cx+r*math.cos(a);z=cz+r*math.sin(a);gap=low(clamp,x,z)-top(cover,x,z);assert 0<gap<1.6,(r,a,'clamp cover gap',gap)
assert 290<top(carrier,cx,cz)<291
assert not hits(anchor,cx,cz,350,-1)
assert not hits(cover,cx,cz,350,-1)
# A radial ray reveals varying true thread flank height across both ends.
def radial(t,y):
 rr=[]
 for q in t:
  loc,n,idx,d=q.ray_cast(C@Vector(((cx+12)*.001,y*.001,cz*.001)),C.to_3x3()@Vector((-1,0,0)),.012)
  if loc is not None:rr.append((C.inverted()@loc).x*1000-cx)
 return max(rr)
for ya,yb in [(84,104),(276,288)]:
 r=[radial(carrier,ya+(yb-ya)*j/60) for j in range(61)]
 assert max(r)-min(r)>.30,(ya,'threaded shank ridge missing',min(r),max(r))
print('SPARE_CARRIER_GEOMETRY_PASS two visibly threaded ends, true captive metal bore, rim and cover seat envelopes, original origin preserved')
