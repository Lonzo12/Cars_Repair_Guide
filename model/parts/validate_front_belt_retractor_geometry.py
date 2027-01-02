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










d=json.loads((P/'model/parts/front_belt_retractor_positions.json').read_text())
prefix='body-front-belt-retractors/front-belt-retractor-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==8 and len(allids)==16
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;y=a['y'];z=a['z'];dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 frame=get('frame');reel=get('reel');nut=get('nut');stud=get('stud');mod=get('sealed-module')
 bp=load('body-side/b-pillar-'+side)
 for xx,yy,zz in (a['top'],a['bottom']):
  orig=(x(xx-25),yy,zz)
  assert not ray(frame,orig,dr,40),(side,yy,'frame lug bore')
  assert ray(frame,(orig[0],yy,zz+7),dr,40),(side,yy,'frame lug rim')
  assert not ray(bp,orig,dr,40),(side,yy,'pillar bore')
  assert ray(bp,(orig[0],yy,zz+9.5),dr,40),(side,yy,'pillar rim')
 assert not ray(frame,(x(a['x']-35),y,z),dr,80),(side,'open spool window')
 assert ray(reel,(x(a['x']-35),y,z),dr,80),(side,'wound reel surface')
 for j,k in enumerate((-1,1)):
  g=get('guard-'+str(j+1));zz=z+sg*k*28.55;direc=(0,0,sg*k)
  assert not ray(g,(x(a['x']+4),y,zz-sg*k*1),direc,5),(side,'guard open cavity')
  assert ray(g,(x(a['x']+4),y,zz-sg*k*1),direc,12),(side,'guard front face')
 xx,yy,zz=a['top']
 assert not ray(nut,(x(xx-20),yy,zz),dr,24),(side,'nut hole')
 assert ray(nut,(x(xx-20),yy,zz+4.4),dr,24),(side,'nut wall')
 assert ray(stud,(x(xx-20),yy,zz),dr,24),(side,'stud')
 # Only opaque exterior of the sealed module, with closed exterior ends;
 # no surfaces for internal safety mechanisms.
 assert ray(mod,(x(a['x']+2.5),y-44,z-40),(0,0,1),82),(side,'sealed outer envelope end')
print('FRONT_BELT_RETRACTOR_GEOMETRY_PASS: 8 original models, actual open frame and mounting holes, opaque external module, multiple orientations and visible reel')
