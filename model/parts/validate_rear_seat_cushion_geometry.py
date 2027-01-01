"""Strict rear continuous cushion geometry, genuine recessed hook and floor bores."""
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






prefix='body-rear-seat-cushion/rear-seat-cushion-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==6
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
beam=load('body-floor/rear-seat-mount-reinforcement')
for side,sg in [('rh',1),('lh',-1)]:
 x=sg*320-103.45;z=-1935
 hook=load(prefix+'lock-hook-'+side)
 assert not ray(beam,(x,220,z),(0,-1,0),65),(side,'floor bore blocked')
 assert ray(beam,(x+8,220,z),(0,-1,0),65),(side,'floor bore wall absent')
 assert min(ray(hook,(x,220,z),(0,-1,0),50))>25,(side,'receiver recess blocked')
 assert min(ray(hook,(x,220,z+6),(0,-1,0),50))<15,(side,'receiver sidewall absent')
 loop=load(prefix+'frame-loop-'+side)
 assert not ray(loop,(x,222,z+9),(0,0,-1),18),(side,'U loop blocked')
 assert ray(loop,(x+6,222,z+9),(0,0,-1),18),(side,'U loop leg absent')
pad=load(prefix+'pad');cover=load(prefix+'cover');cx=-103.45;cz=-2128
# Separate foam, open underside cloth, two closed offset shells no collision.
assert ray(pad,(cx,219,cz),(0,1,0),45)
assert not ray(cover,(cx,219,cz),(0,1,0),90)
for sx in (-420,-300,0,300,420):
 a=ray(pad,(cx+sx,420,cz),(0,-1,0),130)
 b=ray(cover,(cx+sx,420,cz),(0,-1,0),130)
 assert a and b and 1<min(a)-min(b)<3.5,(sx,a,b)
print('REAR_SEAT_CUSHION_GEOMETRY_PASS six watertight original meshes; genuine floor bores, blind receiver recesses, U loops and open fabric underside')
