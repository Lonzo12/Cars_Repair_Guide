"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_rails')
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
from math import exp
def width(y,z,s):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
 if s<0:w+=21*exp(-((y-485)/120)**4-((z+2580)/120)**4)
 return w
data=json.loads((P/'model/parts/body_slide_rail_positions.json').read_text())['datum']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def across(q,x,y,z,lim):return hits(q,at(x,y,z),(sg,0,0),lim)
 q=load('existing-quarter-'+side)
 for z in (-2500,-2700,-2900,-3100,-3230):
  assert not across(q,700,580,z,.21),('quarter channel passage blocked',side,z)
  assert across(q,700,612,z,.21),('quarter boundary missing',side,z)
 for p in data[side]['holeSamples']:
  assert not hits(q,((p[0]-sg*35)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.07),('quarter screw passage blocked',side,p)
 q=load('channel-'+side)
 for z in (-2510,-2800,-3200):
  w=width(580,z,sg)
  assert not hits(q,at(w+10,580,z),(-sg,0,0),.024),('rail open mouth obstructed',side,z)
  assert hits(q,at(w+10,580,z),(-sg,0,0),.036),('rail back wall absent',side,z)
  assert hits(q,at(w+10,592,z),(-sg,0,0),.018),('rail lip absent',side,z)
 q=load('protector-'+side)
 for p in data[side]['holeSamples']:
  assert not hits(q,((p[0]-sg*10)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.02),('protector screw passage blocked',side,p)
 q=load('mount-'+side)
 for p in data[side]['boltSamples']:
  assert not hits(q,((p[0]-sg*12)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.026),('mount bore blocked',side,p)
 for key,r in [('load-wheel',8),('load-hub',4.2)]:
  q=load(key+'-'+side);x,y,z=data[side]['wheel'];p=((x-sg*16)*.001,y*.001,z*.001)
  assert not hits(q,p,(sg,0,0),.032),('load axle bore blocked',side,key)
  assert hits(q,(p[0],p[1]+r*.001,p[2]),(sg,0,0),.032),('load wheel wall absent',side,key)
 q=load('guide-wheel-'+side);x,y,z=data[side]['guide'];p=(x*.001,(y-16)*.001,z*.001)
 assert not hits(q,p,(0,1,0),.032),('guide bore blocked',side)
 assert hits(q,(p[0]+.005,p[1],p[2]),(0,1,0),.032),('guide wall absent',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SLIDE_RAIL_GEOMETRY_PASS: actual quarter recess and mount apertures, open C rails, hollow wheels and hub, pierced mount and protector')
