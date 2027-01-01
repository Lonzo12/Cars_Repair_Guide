"""Strict shared seatback geometry, hollow cover, foam cavity, real support bores."""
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




datum=json.loads((P/'model/parts/front_seat_backs_positions.json').read_text());prefix='body-seat-backs/back-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if not i['partId'].startswith('body.structure.front_seat_back_') or i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==7
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
CS=math.cos(math.radians(12));SN=math.sin(math.radians(12))
def T(cx,x,s,d):return (cx+x,346+s*CS+d*SN,-1505-s*SN+d*CS)
for side,sg in [('rh',1),('lh',-1)]:
 cx=sg*385-103.45
 cover=load(prefix+'cover-'+side);pad=load(prefix+'pad-'+side);frame=load(prefix+'frame-'+side)
 # Distinct foam and fabric surface thickness and realistic bolsters.
 for x,s in [(0,250),(80,200),(-80,200),(0,100),(0,440),(155,250),(-155,250)]:
  p=T(cx,x,s,100);a=ray(pad,p,(0,-SN,-CS),110);b=ray(cover,p,(0,-SN,-CS),110)
  assert a and b and 1.1<min(a)-min(b)<4.8,(side,x,s,a,b)
 # Rear pocket of the foam is recessed; cover truly open at lower rear.
 p=T(cx,0,270,-100);b=ray(pad,p,(0,SN,CS),160)
 assert b and min(b)>100,(side,'foam rear cavity lost',b)
 p=T(cx,0,24,-100);b=ray(cover,p,(0,SN,CS),180)
 assert b and min(b)>95,(side,'cover lower opening blocked',b)
 for x in (-70,70):
  rec=load(prefix+'receiver-'+side+'-'+str(-1 if x<0 else 1))
  p=T(cx,x,550,-31.5)
  assert not ray(cover,p,(0,-CS,SN),33),(side,x,'cover headrest hole blocked')
  assert not ray(pad,p,(0,-CS,SN),33),(side,x,'foam receiver passage blocked')
  assert not ray(rec,p,(0,-CS,SN),100),(side,x,'receiver bore blocked')
  assert ray(rec,T(cx,x+6.8,550,-31.5),(0,-CS,SN),100),(side,x,'tube wall missing')
 for i in (-1,1):
  bracket=load(prefix+'hinge-bracket-'+side+'-'+str(i))
  assert not ray(bracket,(cx+i*205,278,-1502),(-i,0,0),18),(side,i,'mount pivot bore blocked')
  assert not ray(frame,(cx+i*205,278,-1502),(-i,0,0),18),(side,i,'frame pivot bore blocked')
  assert not ray(bracket,(cx+i*205,268,-1412),(-i,0,0),18),(side,i,'bracket fixing bore blocked')
print('FRONT_SEAT_BACK_GEOMETRY_PASS 7 closed original models, hollow rear seam, foam cavity, four hollow receiver tubes and true pivot/attachment bores')
