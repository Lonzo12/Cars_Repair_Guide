"""Verify actual GLB surfaces and openings, not factory fit or motor operation or factory fit."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_wiper_arm')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_wiper_arm_positions.json').read_text())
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










def ray(q,x,y,z=-3550,limit=.35):return hits(q,(x,y,z),(0,0,1),limit)
d=data['datum'];x,y,z=d['pivot'];bx,by,bz=d['bladeCenter'];ax,ay,az=d['adapter'];h=d['hinge'];axis=Vector(d['hingeAxis'])
q=load('rubber');assert 399.8<extent(q)[0]<400.2,'blade length';assert ray(q,bx,by),'wiping lip missing'
for n in ('backing-rail-1','backing-rail-2'):
 q=load(n);assert extent(q)[0]>392
q=load('main-yoke')
assert not hits(q,(ax,ay-20,az),(0,1,0),.04),'adapter pivot bore blocked'
for s0 in d['rockerPivots']:
 # Use matching common glass surface computed from generator datum.
 pinid='rocker-pin-'+str(d['rockerPivots'].index(s0)+1)
 p=inst[pinid]['position'];xx,yy,zz=[v*1000 for v in p]
 assert not hits(q,(xx,yy-20,zz),(0,1,0),.04),'main rocker bore blocked'
for tag,j in [('lh',1),('rh',2)]:
 q=load('secondary-'+tag);xx,yy,zz=[v*1000 for v in inst['rocker-pin-'+str(j)]['position']]
 assert not hits(q,(xx,yy-20,zz),(0,1,0),.04),'rocker pivot bore blocked'
q=load('arm-base');assert not ray(q,x,y),'hub spindle bore blocked'
p=Vector(h)-axis*30;assert not hits(q,p,axis,.06),'fixed hinge bore blocked'
q=load('arm-shank');assert not hits(q,p,axis,.06),'moving hinge bore blocked'
q=load('arm-hinge-pin');assert hits(q,p,axis,.06),'hinge shaft missing'
q=load('arm-nut');assert not ray(q,x,y) and ray(q,x+4.5,y),'nut real bore'
q=load('arm-cover');assert ray(q,x,y),'cap roof missing'
assert not hits(q,(x,y,z-10),(0,0,-1),.02),'cap inner cavity blocked'
q=load('adapter');assert not hits(q,(ax,ay-15,az),(0,1,0),.03),'adapter pivot hole blocked'
q=load('hook');assert not hits(q,(ax,ay-15,az),(0,1,0),.03),'open hook centre obstructed'
assert hits(q,(ax,ay-15,az-7.5),(0,1,0),.03),'hook wall missing'
q=load('existing-2');assert not ray(q,x+3.4,y,z-36,.010),'stepped tip too large'
assert ray(q,x,y,z-36,.010),'threaded tip missing'
for n in inst:assert load(n)
print('BODY_BACK_BLADE_GEOMETRY_PASS: 400 mm wiping rubber, separate rails, genuine blade and arm pivot holes, nut, hollow cap, adapter and open hook; static educational reconstruction')
