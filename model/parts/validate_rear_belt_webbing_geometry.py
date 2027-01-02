"""Strict visual belt ribbon, open guides and static mounts; no functional restraint validation."""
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












d=json.loads((P/'model/parts/rear_belt_webbing_positions.json').read_text())
prefix='body-rear-belt-webbing/rear-belt-webbing-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==11 and len(allids)==18
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 guide=get('guide');sur=get('guide-surround');support=get('guide-support');tong=get('tongue');ts=get('tongue-surround');anchor=get('lower-anchor');ribbon=get('ribbon')
 xx,y,z=a['guide'];garnish=load('body-roof-side-trim/garnish-'+side,True)
 for obj in (guide,support,garnish):
  assert not ray(obj,(x(xx-15),y,z),dr,51),(side,'upper visual mounting bore')
  assert ray(obj,(x(xx-15),y,z+8),dr,51),(side,'upper eye rim')
 for zz in (-20,0,20):
  for obj in (guide,sur,garnish):assert not ray(obj,(x(xx-15),y-33,z+zz),dr,47),(side,'upper passage')
 assert ray(guide,(x(xx-15),y-33,z+26),dr,47),(side,'guide rim')
 assert ray(sur,(x(xx-15),y-33,z+26),dr,47),(side,'surround rim')
 assert ray(garnish,(x(xx-15),y-33,z+31),dr,47),(side,'garnish new slot rim')
 assert ray(ribbon,(x(700),y-38,z),(0,1,0),10),(side,'ribbon through guide')
 retractor=load('body-rear-belt-retractors/rear-belt-retractor-'+side+'-frame')
 assert not ray(retractor,(x(748),413,-2708),(0,1,0),4),(side,'retractor slot clear')
 assert ray(ribbon,(x(744),415,-2708),dr,9),(side,'ribbon through retractor')
 xx,y,z=a['tongue']
 for obj in (tong,ts):
  assert not ray(obj,(x(xx),y-15,z),(0,1,0),30),(side,'tongue slot')
  assert ray(obj,(x(xx+5),y-15,z),(0,1,0),30),(side,'tongue solid edge')
 assert not ray(tong,(x(xx-31),y-15,z),(0,1,0),30),(side,'tongue visible aperture')
 assert ray(ribbon,(x(xx-12),y,z),dr,25),(side,'ribbon through tongue')
 xx,y,z=a['lower'];floor=load('body-floor/center-side-'+side,True)
 assert not ray(floor,(x(xx),y+25,z),(0,-1,0),50),(side,'floor visual bore')
 assert ray(floor,(x(xx),y+25,z+9),(0,-1,0),50),(side,'floor rim')
 assert not ray(anchor,(x(xx),y-5,z),(0,1,0),50),(side,'lower eye bore')
 assert ray(anchor,(x(xx),y-5,z+8),(0,1,0),50),(side,'lower anchor rim')
 assert not ray(anchor,(x(xx+30),y+12,z),(0,1,0),50),(side,'lower webbing slot')
 assert ray(anchor,(x(xx+35),y+12,z),(0,1,0),50),(side,'lower slot rim')
 assert ray(ribbon,(x(xx+20),y+29,z),dr,23),(side,'ribbon inside lower eye')
print('REAR_BELT_WEBBING_GEOMETRY_PASS 11 original parts, real apertures, continuous closed ribbon, both canonical floor/garnish refits')
