"""Verify actual GLB surfaces and openings, not factory fit or mechanical or locking operation."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_latch')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_latch_positions.json').read_text())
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







def ray(q,x,y):return hits(q,(x,y,-3500),(0,0,1),.25)
d=data['datum'];mounts=d['mounts']
for n in ('mounting-face','gasket','existing-1','existing-2'):
 q=load(n)
 for x,y in mounts:assert not ray(q,x,y),('blocked three-bolt aperture',n,x,y)
 if n in ('mounting-face','gasket'):assert ray(q,mounts[1][0]+7,mounts[1][1]+10),('missing flange',n)
x,y,z=d['striker']
q=load('striker-plate')
for yy in (y-20,y+20):assert not ray(q,x,yy),('striker mounting bore',yy)
q=load('striker-land')
for yy in (y-20,y+20):assert not ray(q,x,yy),('striker body mounting bore',yy)
sx,sy,sz=d['locator']
q=load('female-stop')
assert not hits(q,(sx,sy,sz+20),(0,0,-1),.011),'female socket blocked at mouth'
for xx in (sx-13,sx+13):assert not ray(q,xx,sy),('female locating flange hole',xx)
q=load('male-stop')
for xx in (sx-11.5,sx+11.5):assert not ray(q,xx,sy),('male flange hole',xx)
q=load('existing-1')
for xx in (sx-13,sx+13):assert not ray(q,xx,sy),('door locating flange hole',xx)
bx,by,bz=d['lower'];assert not ray(q,bx,by),'bumper stem opening blocked'
q=load('lower-stop');assert ray(q,bx,by) and extent(q)[2]>19
q=load('connector');x=mounts[1][0]+7+116;y=mounts[1][1]+2
assert not hits(q,(x,y,-3315),(0,0,-1),.015),'connector socket mouth blocked'
assert hits(q,(x+8,y,-3315),(0,0,-1),.04),'connector wall missing'
for n in inst:assert load(n)
print('BODY_BACK_LATCH_GEOMETRY_PASS: real three-hole face, door and reinforcement, reused striker, mounting bores, open locator and connector, rounded stopper and stem; static educational models only')
