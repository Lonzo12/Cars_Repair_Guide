"""Strict external retractor geometry and visual packaging only. Not functional restraint validation."""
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











d=json.loads((P/'model/parts/rear_belt_retractor_positions.json').read_text())
prefix='body-rear-belt-retractors/rear-belt-retractor-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==8 and len(allids)==12
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;y=a['y'];z=a['z'];dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 frame=get('frame');reel=get('reel');support=get('support');bolt=get('bolt')
 xx,yy,zz=a['fix'];orig=(x(xx-25),yy,zz)
 assert not ray(frame,orig,dr,34),(side,'frame eye bore')
 assert ray(frame,(orig[0],yy,zz+8),dr,34),(side,'frame eye rim')
 assert not ray(support,orig,dr,36),(side,'backing plate bore')
 assert ray(support,(orig[0],yy,zz+8),dr,36),(side,'backing plate rim')
 assert ray(bolt,orig,dr,36),(side,'visual bolt')
 assert not ray(frame,(x(a['x']-35),y,z),dr,70),(side,'open drum window')
 assert ray(reel,(x(a['x']-35),y,z),dr,70),(side,'visible wound fabric')
 assert not ray(frame,(x(a['x']),y+28,z),(0,1,0),6),(side,'clear webbing slot')
 assert ray(frame,(x(a['x']+5),y+28,z),(0,1,0),6),(side,'upper bridge')
 for k,n in [(-1,'guard-dark'),(1,'guard-light')]:
  assert ray(get(n),(x(a['x']),y,z+sg*k*26),(0,0,sg*k),14),(side,'opaque cap')
print('REAR_BELT_RETRACTOR_GEOMETRY_PASS: 8 originals; actual open mounting bores and webbing slot, wound fabric and opaque exterior caps')
