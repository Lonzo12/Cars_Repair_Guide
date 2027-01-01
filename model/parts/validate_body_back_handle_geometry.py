"""Verify actual GLB surfaces and openings, not factory fit or handle movement or factory fit."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_handle')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_handle_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(n):
 i=inst[n];x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');W=C@T@C.inverted()
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 q=[(o,W@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH'];assert q,n
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),n
 return q
def hits(obs,p,d,limit=1.2):
 p=C@Vector(p)*.001;d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,(M@b-p).length*1000))
 return out
def extent(q):
 vs=[C.inverted()@M@v.co for o,M in q for v in o.data.vertices]
 return [1000*(max(v[k] for v in vs)-min(v[k] for v in vs)) for k in range(3)]








def ray(q,x,y):return hits(q,(x,y,-3500),(0,0,1),.3)
d=data['datum'];x,y=d['center'];gx,gy=d['paddle'];cx,cy,cz=d['cylinder'];ay,az=d['axis']
for n in ('gasket','bezel','carrier','existing-0'):
 q=load(n);assert not ray(q,gx,gy),('blocked paddle passage',n)
 assert not ray(q,cx,cy),('blocked circular cylinder passage',n)
 if n!='bezel':
  for xx in d['boltMounts']:assert not ray(q,xx,y),('blocked bolt hole',n,xx)
 else:
  for xx in d['boltMounts']:assert ray(q,xx,y),('blind mounting seat exposed',n,xx)
for n in ('paddle','carrier'):
 q=load(n);assert not hits(q,(x-100,ay,az),(1,0,0),.2),('pivot axis blocked',n)
 assert hits(q,(x-100,ay+3.5,az),(1,0,0),.2),('pivot eye missing wall',n)
q=load('paddle');assert ray(q,gx,gy);assert extent(q)[0]>100
q=load('pivot-pin');assert hits(q,(x-100,ay,az),(1,0,0),.2);assert extent(q)[0]>75
q=load('cylinder-support');assert not ray(q,cx,cy);assert ray(q,cx,cy+10),'cylinder support wall missing'
q=load('cylinder');assert ray(q,cx,cy),'opaque exterior cap missing'
q=load('cylinder-seal');assert not ray(q,cx,cy);assert ray(q,cx+9.2,cy),'seal wall missing'
q=load('return-spring');assert extent(q)[0]>11 and extent(q)[2]>7
q=load('support-plate');sx,sy,sz=d['support'];assert not ray(q,x+51,y-23),'clip mounting bore blocked'
for n in inst:assert load(n)
print('BODY_BACK_HANDLE_GEOMETRY_PASS: actual paddle/cylinder apertures, blind handle seats, outer panel bores, coaxial pivot eyes and shaft, spring, open support and reused clip; static educational reconstruction')
