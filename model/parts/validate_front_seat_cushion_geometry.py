"""Strict original seat cushion geometry, hollow cover and real frame bores."""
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



datum=json.loads((P/'model/parts/front_seat_cushions_positions.json').read_text());prefix='body-seat-cushions/'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==9
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
for side,sg in [('rh',1),('lh',-1)]:
 cx=sg*385-103.45;cz=-1285
 cover=load(prefix+'cover-'+side);pad=load(prefix+'pad-'+side);frame=load(prefix+'frame-'+side)
 # Actual undulations, a different foam and cover model; the hollow
 # fabric cover has an open underside exposing the pad, not a solid cube.
 for dx,dz in [(0,0),(90,40),(-90,40),(0,110),(0,-110),(165,0),(-165,0)]:
  p=(cx+dx,450,cz+dz)
  p1=ray(pad,p,(0,-1,0),180);p2=ray(cover,p,(0,-1,0),180)
  assert p1 and p2 and 1.2<min(p1)-min(p2)<4.5,(side,dx,dz,p1,p2)
 assert min(ray(cover,(cx,270,cz),(0,1,0),150))>65,(side,'central cover underside blocked')
 assert 20<min(ray(pad,(cx,270,cz),(0,1,0),150))<25,(side,'pad missing underside')
 top_mid=450-min(ray(pad,(cx,450,cz),(0,-1,0),180))
 top_side=450-min(ray(pad,(cx+sg*165,450,cz),(0,-1,0),180))
 assert top_side>top_mid+10,(side,'bolster not molded',top_mid,top_side)
 assert not ray(frame,(cx,305,cz),(0,-1,0),30),(side,'frame central opening blocked')
 for m in [m for m in datum['mounts'] if m['side']==side]:
  x=m['x']-103.45;z=m['z'];y=m['y']
  assert not ray(frame,(x,y+5,z),(0,-1,0),5.2),(side,x,z,'pad bore blocked')
  assert ray(frame,(x+7,y+5,z),(0,-1,0),5.2),(side,x,z,'pad annulus absent')
 # Actual side cheek opening in a transverse ray through local side.
 for sn in (-1,1):
  assert not ray(frame,(cx+sn*194,266,cz),(-sn,0,0),10),(side,sn,'side lightening slot blocked')
print('FRONT_SEAT_CUSHION_GEOMETRY_PASS 9 original closed meshes, two hollow fabric shells, contoured foam/bolsters, eight real frame mount bores and actual lightening slots')
