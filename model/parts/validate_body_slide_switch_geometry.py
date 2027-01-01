"""Ray queries on actual GLBs; no electrical/function or factory-fit claims."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_switches')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_slide_switch_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load_file(path,T=None):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/path))
 q=[(o,(T if T is not None else Matrix.Identity(4))@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH']
 assert q,path
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),path
 return q
def load(n):return load_file(parts['body.structure.slide_switch_'+n.replace('-','_')]['asset'])
def load_inst(n):
 i=inst[n];x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 return load_file(parts[i['partId']]['asset'],C@T@C.inverted())
def hits(obs,p,d,limit=100):
 p=C@Vector(p)*.001;d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit*.001:out.append((o.name,(M@b-p).length*1000))
 return out
def into(q,y,z,d=-10,limit=35):return hits(q,(d,y,z),(1,0,0),limit)
q=load('bezel');assert not into(q,0,0),'bezel throat obstructed';assert into(q,14,0),'bezel rim absent';assert into(q,0,23.5),'bezel lip absent'
# Two load-bearing visual towers are integral; ray through named tower bore.
t=[o for o in q if 'pivot_tower' in o[0].name];assert len(t)==2
assert not hits(t,(0,-14,0),(0,1,0),28),'bezel pivot bore obstructed'
assert hits(t,(0,-14,2.1),(0,1,0),28),'bezel pivot tower absent'
q=load('rocker');assert into(q,0,0),'missing rocker raised tactile bar';assert not hits(q,(0,-13,0),(0,1,0),26),'rocker pivot bore blocked'
assert hits(load('pivot'),(0,-13,0),(0,1,0),26),'real separate axis absent'
q=load('case');assert not into(q,0,0),'case cavity solid';assert into(q,10.6,0),'case side wall absent';assert not hits(q,(8,0,20),(0,0,-1),5),'lateral socket window blocked'
q=load('spring-clip');assert not hits(q,(7,0,-2),(0,0,1),4),'spring clip central hole blocked';assert not hits(q,(6.2,6.2,-2),(0,0,1),4),'spring clip slot blocked';assert hits(q,(8.6,3.7,-2),(0,0,1),4),'spring clip web absent'
q=load('carrier');assert not into(q,0,-8) and not into(q,0,8),'two actuator guide holes blocked';assert into(q,0,0),'actuator guide absent'
q=load('base');a0=min(x[1] for x in into(q,0,0));a1=min(x[1] for x in into(q,3.3,8));assert a1-a0>.2,'fixed contact recess not modeled'
q=load('connector');assert not hits(q,(8,0,16),(0,0,1),12),'lateral connector not open';assert hits(q,(8,7.0,16),(0,0,1),12),'connector side wall absent'
q=load('plug')
for yy in (-4.4,-2.2,0,2.2,4.4):assert not hits(q,(8,yy,24),(0,0,1),12),('plug slot closed',yy)
assert hits(q,(8,6.5,24),(0,0,1),12),'plug wall absent'
q=load('return-spring');assert not into(q,0,0),'spring centre closed';assert len(q[0][0].data.polygons)>1000,'spring not continuous mesh'
q=load('plunger');assert into(q,0,0),'detached plunger missing'
for name in data['assets']:load(name)
for side,s in [('rh',1),('lh',-1)]:
 x,y,z=data['datum'][side]['switch']
 def ray(q,dy,dz):return hits(q,(x-s*20,y+dy,z+dz),(s,0,0),32)
 q=load_inst('existing-card-'+side);assert not ray(q,0,0),'old trim aperture blocked'
 assert ray(q,16,0),'trim hole upper edge missing'
 assert ray(q,0,24),'trim hole side edge missing'
 q=load_inst('bezel-'+side);assert ray(q,14.9,0),'installed bezel not on trim rim';assert not ray(q,0,0),'installed bezel throat closed'
 q=load_inst('rocker-'+side);assert ray(q,0,0),'installed rocker missing'
print('SLIDE_SWITCH_GEOMETRY_PASS: true recessed bezel throat, rocker and tower pivot bores, case window, stamped clip openings, guide bores, spring centre, connector sockets and canonical trim hole')
