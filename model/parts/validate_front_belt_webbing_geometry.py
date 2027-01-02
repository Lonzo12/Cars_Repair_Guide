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











d=json.loads((P/'model/parts/front_belt_webbing_positions.json').read_text())
prefix='body-front-belt-webbing/front-belt-webbing-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==8 and len(allids)==14
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 guide=get('guide');sur=get('guide-surround');tong=get('tongue');ts=get('tongue-surround');anchor=get('lower-anchor');ribbon=get('ribbon')
 xx,y,z=a['guide']
 assert not ray(guide,(x(xx-45),y,z),dr,65),(side,'upper anchor bore')
 assert ray(guide,(x(xx-45),y,z+8),dr,65),(side,'upper eye wall')
 for zz in (-20,0,20):
  assert not ray(guide,(x(xx-45),y-40,z+zz),dr,65),(side,'upper metal opening')
  assert not ray(sur,(x(xx-45),y-40,z+zz),dr,65),(side,'upper surround opening')
 assert ray(guide,(x(xx-45),y-40,z+26),dr,65),(side,'upper eye rim')
 assert ray(sur,(x(xx-45),y-40,z+26),dr,65),(side,'upper surround rim')
 # The parked ribbon traverses the visual shoulder loop and tongue.
 assert ray(ribbon,(x(652),y-40-8,z),(0,1,0),16),(side,'ribbon in guide')
 xx,y,z=a['tongue']
 for q in (tong,ts):
  assert not ray(q,(x(xx),y-15,z),(0,1,0),30),(side,'tongue webbing slot')
  assert ray(q,(x(xx+5),y-15,z),(0,1,0),30),(side,'tongue solid edge')
 assert not ray(tong,(x(xx-31),y-15,z),(0,1,0),30),(side,'tongue rectangular aperture')
 assert ray(ribbon,(x(xx-12),y,z),dr,25),(side,'ribbon inside tongue')
 xx,y,z=a['lower'];floor=load('body-floor/inner-side-member-'+side)
 assert not ray(floor,(x(xx),y+25,z),(0,-1,0),50),(side,'rocker visual bore')
 assert ray(floor,(x(xx),y+25,z+9),(0,-1,0),50),(side,'rocker wall')
 assert not ray(anchor,(x(xx),y-5,z),(0,1,0),50),(side,'lower bolt eye')
 assert ray(anchor,(x(xx),y-5,z+8),(0,1,0),50),(side,'lower anchor rim')
 assert not ray(anchor,(x(xx-30),y+12,z),(0,1,0),50),(side,'lower webbing opening')
 assert ray(anchor,(x(xx-30+5),y+12,z),(0,1,0),50),(side,'lower webbing rim')
 assert ray(ribbon,(x(xx-30-10),202,z),dr,25),(side,'ribbon through lower eye')
print('FRONT_BELT_WEBBING_GEOMETRY_PASS: 8 original models, real guide and tongue slots, continuous closed ribbon, lower eye and visual rocker bore')
