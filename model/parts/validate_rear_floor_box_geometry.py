"""Strict asymmetric rear floor box geometry, static layout only."""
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
















d=json.loads((P/'model/parts/rear_floor_box_positions.json').read_text())['datum']
pre='body-rear-floor-box/rear-floor-box-'
box={k:load(pre+'tray-'+k,True) for k in ('rh','lh')}
for side,t in box.items():
 for h in d[side]['contours']:
  L=h['opening'];x=sum(a for a,z in L)/len(L)-103.45;z=sum(z for a,z in L)/len(L)
  # Vertical ray meets recessed floor, not a filled fake dark panel.
  ys=hits(t,x,z,400,-1,145);assert ys and abs(max(ys)-h['bottom'])<.03,(side,h['name'],ys)
 # High surface between cells/next to central gap and non-intersecting sides.
 x=(-52 if side=='lh' else 52)-103.45;z=-3100
 assert max(hits(t,x,z,400,-1,145))>345
assert not any(a.overlap(b) for a in box['rh'] for b in box['lh'])
# Transverse through-passage keeps the pre-existing virtual rear washer
# hose independent. Ray across both complete trays has no hit.
p=C@Vector((-.80,.330,-3.190));dr=C.to_3x3()@Vector((1,0,0))
assert not any(t.ray_cast(p,dr,1.6)[0] is not None for ts in box.values() for t in ts)
print('REAR_FLOOR_BOX_GEOMETRY_PASS 2 closed molded volumes, 5 genuine recessed wells')
