"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_regulator_motors')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
car=next(q for q in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if q['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def matrix(i):
 x,y,z=i['rotation'];return Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
def load(name,prefix=None):
 i=inst[name];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']));T=C@matrix(i)@C.inverted()
 q=[(o,T@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (prefix is None or prefix in o.name)]
 assert q,name
 return q
def hits(obs,p,d,limit=1):
 p=C@Vector(p);d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,M@b))
 return out







cx=-.10345
data=json.loads((P/'model/parts/front_regulator_motor_positions.json').read_text())
py,pz=data['datum']['y'],data['datum']['z']
theta=math.pi*.045+math.pi/44*16.5
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,(py+y)*.001,(pz+z)*.001)
 # The canonical stamped panel and modified mounting plate share four
 # real output/fastener holes with the original motor housing.
 for key in ('existing-inner','existing-plate','reducer-case'):
  q=load(key+'-'+side)
  assert not hits(q,at(745,0,0),(sg,0,0),.084),('blocked output shaft passage',key,side)
  for y,z in data['datum']['mounts']:
   assert not hits(q,at(778.4 if key=='reducer-case' else 745,y,z),(sg,0,0),.027 if key=='reducer-case' else .084),('blocked shared motor bolt passage',key,side,y,z)
 # Actual teeth and central shaft hole in the output pinion, at the same
 # pitch-plane as the previous sector.
 q=load('pinion-'+side)
 assert not hits(q,at(795,0,0),(sg,0,0),.030),('pinion bore',side)
 for k in range(11):
  for u,expected in ((.06,False),(.5,True)):
   a=theta+math.pi+2*math.pi*(k+u)/11
   assert bool(hits(q,at(795,8*math.cos(a),8*math.sin(a)),(sg,0,0),.030))==expected,('pinion physical tooth',side,k,u)
 q=load('wheel-'+side)
 assert not hits(q,at(760,0,0),(sg,0,0),.022),('wheel through bore',side)
 for k in range(36):
  for u,expected in ((.06,False),(.5,True)):
   a=2*math.pi*(k+u)/36
   assert bool(hits(q,at(760,17.4*math.cos(a),17.4*math.sin(a)),(sg,0,0),.022))==expected,('wheel physical tooth',side,k,u)
 q=load('worm-'+side)
 assert not hits(q,at(771,22.45,-17),(0,0,1),.035),('worm shaft bore',side)
 assert sum(len(o.data.polygons) for o,M in q if 'helical' in o.name)>1000,('missing helical geometry',side)
 # Open steel motor can, with separate stator and armature.
 q=load('motor-cup-'+side)
 assert not hits(q,at(771,22.45,21),(0,0,1),.057),('motor centre blocked',side)
 assert hits(q,at(771,22.45,50),(sg,0,0),.016),('missing motor can wall',side)
 q=load('armature-core-'+side)
 assert not hits(q,at(771,22.45,34),(0,0,1),.038),('armature shaft bore',side)
 q=load('commutator-hub-'+side)
 assert not hits(q,at(771,22.45,25),(0,0,1),.011),('commutator hub bore',side)
 q=load('brush-plate-'+side)
 assert not hits(q,at(771,22.45,22),(0,0,1),.005),('brush plate central opening',side)
 q=load('brush-guide-a-'+side)
 assert not hits(q,at(758,22.45,30),(sg,0,0),.017),('brush guide lumen',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_MOTOR_GEOMETRY_PASS: common output and mounting holes, 11 pinion and 36 reduction wheel teeth, real worm helix, shaft bores, open motor cup and brush guide')
