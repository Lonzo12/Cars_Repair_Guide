"""Strict headrest geometry, true U stay channel and guide bores, open cloth shell."""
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







d=json.loads((P/'model/parts/rear_seat_controls_positions.json').read_text());prefix='body-rear-seat-controls/rear-seat-control-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==8 and len(allids)==14
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 n=a['name'];out=a['out'];x=a['x']-103.45;y=a['y'];z=a['z']
 shell=load(prefix+n+'-cover')
 for hy,hz in a['holes']:
  assert not ray(shell,(x+out*38,y+hy,z+hz),(-out,0,0),19),(n,'screw bore closed')
  assert ray(shell,(x+out*38,y+hy+3,z+hz),(-out,0,0),8),(n,'screw wall missing')
 assert ray(shell,(x+out*38,y+10,z),(-out,0,0),15),(n,'cover face absent')
 # The opening at the back is genuine, not a solid block.
 assert not ray(shell,(x-out*1,y+10,z),(out,0,0),15),(n,'open back blocked')
 if not a['capped']:
  assert not ray(shell,(x+out*38,y,z),(-out,0,0),18),(n,'shaft bore blocked')
  lever=load(prefix+n+'-lever');nut=load(prefix+n+'-nut');shaft=load(prefix+n+'-shaft')
  assert not ray(lever,(x+out*45,y,z),(-out,0,0),10),(n,'handle bore blocked')
  assert not ray(nut,(x+out*50,y,z),(-out,0,0),10),(n,'nut bore blocked')
  assert ray(shaft,(x+out*50,y,z),(-out,0,0),10),(n,'shaft missing')
 else:assert ray(shell,(x+out*38,y,z),(-out,0,0),18),(n,'cap absent')
a,b,y,z=d['pipe'];tube=load(prefix+'pipe-rh')
assert not ray(tube,(a-103.45-2,y,z),(1,0,0),b-a+4),'pipe closed'
assert ray(tube,(a-103.45-2,y+5,z),(1,0,0),b-a+4),'tube wall missing'
print('REAR_SEAT_CONTROL_GEOMETRY_PASS 8 originals; open backed molded covers, real screw and handle bores, actual hollow RH pipe')
