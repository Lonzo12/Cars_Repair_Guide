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






datum=json.loads((P/'model/parts/rear_seat_adjusters_positions.json').read_text())['datum']
prefix='body-rear-seat-adjusters/rear-seat-adjuster-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==11 and len(allids)==28
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
CS=math.cos(math.radians(12));SN=math.sin(math.radians(12))
def T(x,s,d):return (x,350+s*CS+d*SN,-2377-s*SN+d*CS)
floor=load('body-floor/center-pan',True)
for a in datum:
 n=a['name'];sg=a['sg'];x=a['x']-103.45;px=a['px']-103.45;y=a['pivotY'];z=a['pivotZ']
 upper=load(prefix+n+'-upper');lower=load(prefix+n+'-lower')
 pin=load(prefix+n+'-pivot');frame=load('body-rear-seat-back/rear-seat-back-frame-'+n[:2])
 for component,center in [(upper,12.2),(lower,18)]:
  p=(x+sg*(center-3),y,z);assert not ray(component,p,(sg,0,0),6),(n,'pivot bore blocked')
  assert ray(component,(p[0],y+8,z),(sg,0,0),6),(n,'missing pivot wall')
 assert ray(pin,(x+sg*5,y,z),(sg,0,0),20),(n,'pivot not present')
 for s in (30,80):
  _,y,z=T(x,s,-15)
  assert not ray(upper,(x+sg*10,y,z),(sg,0,0),4.0),(n,'upper bolt bore blocked')
  assert not ray(frame,(x+sg*7.4,y,z),(sg,0,0),3.3),(n,'integral frame ear blocked')
  assert ray(frame,(x+sg*7.4,y+7,z),(sg,0,0),3.3),(n,'frame ear absent')
 for z in (-2490,-2456):
  assert not ray(lower,(px,172,z),(0,-1,0),8),(n,'flange bolt bore blocked')
  assert ray(lower,(px+8,172,z),(0,-1,0),8),(n,'flange absent')
  assert not ray(floor,(px,180,z),(0,-1,0),32),(n,'floor bore blocked')
  assert ray(floor,(px+8,180,z),(0,-1,0),32),(n,'floor around bore absent')
print('REAR_SEAT_ADJUSTER_GEOMETRY_PASS 11 original watertight meshes; real coaxial pin, upper/frame ears, flange and floor bores')
