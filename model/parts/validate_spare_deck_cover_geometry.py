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
cover=load('body-spare-deck/cover',True);pan=load('body-floor/rear-pan');tyre=load('body-floor/spare-wheel/tyre');cross=load('body-floor/rear-cross-two')
for dx,dz in [(0,0),(8,0),(-8,0),(0,8),(0,-8)]:
 assert not hits(cover,cx+dx,cz+dz,350,-1),(dx,dz,'finger hole obstructed')
for k in range(16):
 a=k*math.pi/8;assert 280<top(cover,cx+22*math.cos(a),cz+22*math.sin(a))<282
for dx in (-314,314):
 for z in (-2970,-3050,-3140,-3180):
  gap=low(cover,cx+dx,z)-top(pan,cx+dx,z);assert 0<gap<2,(dx,z,'bearing rib seating',gap)
for x,z in [(cx+100,-3338),(cx-100,-3338)]:
 gap=low(cover,x,z)-top(cross,x,z);assert 0<gap<3,('cross seating',gap)
for k in range(1,5):
 id='body-spare-deck/protector-'+str(k);t=load(id,True);p=instances[id]['position'];x,z=p[0]*1000,p[2]*1000
 ground=top(pan,x,z);bottom=low(t,x,z);wheel=low(tyre,x,z);upper=top(t,x,z)
 assert 0<bottom-ground<3,(k,'pad floor gap',bottom-ground)
 assert 0<wheel-upper<7,(k,'pad to tyre gap',wheel-upper)
print('SPARE_DECK_GEOMETRY_PASS closed cover/pads, real 32 mm educational finger hole, four lower pads, bearing ribs and crossmember seating')
