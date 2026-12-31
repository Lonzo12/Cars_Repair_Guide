"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_window_regulators')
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
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 # The three mounting bores are additions to the canonical door stamping.
 q=load('existing-inner-'+side)
 for z in (-1100,-1210,-900,-820):
  assert not hits(q,at(760,270,z),(sg,0,0),.095),('blocked panel mounting bore',side,z)
 # Crossed arms have actual aligned bores (not texture marks).
 for key,ends in [('drive-arm',[(310,-1180),(532,-860),(421,-1020)]),('cross-arm',[(310,-860),(532,-1180),(421,-1020)])]:
  q=load(key+'-'+side)
  for y,z in ends:
   assert not hits(q,at(780,y,z),(sg,0,0),.060),('closed arm bore',side,key,y,z)
 # True carrier channel opening and walls at locations clear of rollers.
 for key,y,z in [('upper-rail',532,-1085),('lower-rail',310,-900)]:
  q=load(key+'-'+side,'guide_C_section' if key=='lower-rail' else 'glass_carrier_C_section')
  assert not hits(q,at(807,y,z),(sg,0,0),.011),('C-channel mouth blocked',side,key)
  assert hits(q,at(807,y,z),(sg,0,0),.020),('missing guide web',side,key)
  for dy in (-6,6):
   assert hits(q,at(807,y+dy,z),(sg,0,0),.009),('missing channel retaining lip',side,key,dy)
 # The toothed sector has a full pivot hole and tooth tips/gaps; sample
 # radial stations just beneath the outer tip radius to verify real teeth.
 q=load('sector-'+side)
 assert not hits(q,at(790,310,-1180),(sg,0,0),.040),('sector bore closed',side)
 import math
 for k in range(22):
  for t,expected in [(0.05,False),(.5,True)]:
   angle=math.pi*.045+math.pi/44*(k+t)
   assert bool(hits(q,at(790,310+60*math.cos(angle),-1180+60*math.sin(angle)),(sg,0,0),.040))==expected,('sector tooth profile',side,k,t)
 # Shoes, separate from the carrier, share the two mounting axes.
 for z in (-790,-1240):
  q=load('upper-rail-'+side,'carrier.mount_tab')
  assert not hits(q,at(790,551,z),(sg,0,0),.035),('carrier mounting bore blocked',side,z)
 for tag,y,z in [('upper-drive',532,-860),('upper-cross',532,-1180),('lower-cross',310,-860)]:
  q=load(tag+'-roller-'+side)
  assert not hits(q,at(807,y,z),(sg,0,0),.025),('roller bore blocked',side,tag)
  assert hits(q,at(807,y+5,z),(sg,0,0),.025),('roller rim absent',side,tag)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_REGULATOR_GEOMETRY_PASS: 22 volumetric teeth per sector, real crossed arm/roller bores, carrier channels, and common mounting holes; static teaching geometry only')
