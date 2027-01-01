"""Verify actual GLB surfaces and openings, not factory fit or motor operation or factory fit."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_wiper_motor')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_wiper_motor_positions.json').read_text())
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
d=data['datum'];x,y,z=d['spindle'];my,mz=d['motorAxis'];gx,gy=d['gearAxis']
q=load('existing-0');assert not ray(q,x,y),'outer spindle passage blocked'
q=load('existing-1')
for xx,yy in d['mounts']:assert not ray(q,xx,yy),'inner mount bore blocked'
q=load('mounting-plate');assert not ray(q,x,y),'carrier service opening blocked'
for xx,yy in d['mounts']:assert not ray(q,xx,yy),'mount carrier bore blocked'
for j,(xx,yy) in enumerate(d['mounts']):
 q=load('rubber-'+str(j+1));assert not ray(q,xx,yy) and ray(q,xx+5.3,yy),'rubber hollow mount'
 q=load('mount-sleeve-'+str(j+1));assert not ray(q,xx,yy) and ray(q,xx+3.5,yy),'hollow sleeve'
for n in ('spindle-bushing','spindle-boot','pivot-washer','reducer-case'):
 q=load(n);assert not ray(q,x,y),'output axis blocked '+n
 assert ray(q,x+5.7,y) if n in ('spindle-bushing','pivot-washer') else ray(q,x+8,y),'missing annular wall '+n
q=load('output-spindle');assert ray(q,x,y) and extent(q)[2]>65
q=load('gear-cover')
for xx,yy in d['coverScrews']:assert not ray(q,xx,yy),'gear cover bolt hole blocked'
assert ray(q,gx,gy),'gear cover missing'
q=load('gear-seal');assert not ray(q,gx,gy),'gear seal cavity blocked'
q=load('motor-cup');assert not hits(q,(x+65,my,mz),(1,0,0),.12),'motor cup coaxial bore blocked'
assert not hits(q,(x+76,my+8,mz),(1,0,0),.035),'motor cavity blocked'
assert hits(q,(x+76,my+8,mz),(1,0,0),.09),'motor rear wall missing'
for n in ('motor-end-plate','motor-bearing-1','motor-bearing-2','rotor-core','commutator-hub','worm','brush-holder'):
 q=load(n);assert not hits(q,(x+40,my,mz),(1,0,0),.15),'motor shaft bore blocked '+n
q=load('motor-shaft');assert hits(q,(x+40,my,mz),(1,0,0),.15)
q=load('reduction-wheel')
assert not ray(q,gx,gy) and not ray(q,x+30,y+8),'reducer wheel bores blocked'
assert ray(q,gx+10,gy)
q=load('output-crank');assert not ray(q,x,y) and not ray(q,x+14,y+8),'crank bore blocked'
q=load('connecting-link')
for xx in (x+14,x+30):assert not ray(q,xx,y+8),'link pin bore blocked'
assert sum(n.startswith('commutator-segment-') for n in inst)==10
assert sum(n.startswith('brush-spring-') for n in inst)==2
q=load('relay-case');rx=x-46;ry=y+4;assert not hits(q,(rx,ry,-3384),(0,0,-1),.012),'relay mouth closed'
assert hits(q,(rx,ry+12.4,-3384),(0,0,-1),.03),'relay wall missing'
for n in inst:assert load(n)
print('BODY_BACK_WIPER_MOTOR_GEOMETRY_PASS: three mounts and sleeves, real door spindle hole and output sleeve/boot, hollow motor and reducer, cover holes, illustrative gear/link and commutator, separate brushes and coils; not engineering validation')
