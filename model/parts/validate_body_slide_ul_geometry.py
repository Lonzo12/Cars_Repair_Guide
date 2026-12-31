"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_ul')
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
data=json.loads((P/'model/parts/body_slide_ul_positions.json').read_text())['datum']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 q=load('existing-window-frame-'+side)
 for p in data[side]['upperHoles']:
  assert not hits(q,((p[0]-sg*35)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.07),('upper frame mount passage blocked',side,p)
  assert hits(q,((p[0]-sg*35)*.001,p[1]*.001,(p[2]-6)*.001),(sg,0,0),.07),('upper frame around mounting hole missing',side,p)
 q=load('upper-mount-'+side)
 for p in data[side]['upperHoles']:
  assert not hits(q,((p[0]-sg*16)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.032),('upper mount bore blocked',side,p)
 q=load('lower-base-'+side)
 for p in data[side]['lowerHoles']:
  assert not hits(q,((p[0]-sg*16)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.032),('lower mount bore blocked',side,p)
 q=load('existing-inner-door-'+side)
 for p in data[side]['lowerHoles']:
  assert not hits(q,((p[0]-sg*16)*.001,p[1]*.001,p[2]*.001),(sg,0,0),.032),('lower door hole blocked',side,p)
 q=load('upper-rail-'+side)
 for z in (-1750,-2030,-2400):
  assert not hits(q,at(654,1085,z),(0,1,0),.028),('upper stem passage blocked',side,z)
  assert hits(q,at(654,1085,z),(0,1,0),.04),('upper rail top wall absent',side,z)
  assert hits(q,at(663,1085,z),(0,1,0),.017),('upper rail lip absent',side,z)
 q=load('lower-rail-'+side)
 for z in (-1720,-2000,-2320):
  y=235+25*(-z-1597)/815
  assert not hits(q,at(777,y,z),(-sg,0,0),.03),('lower stem opening blocked',side,z)
  assert hits(q,at(777,y,z),(-sg,0,0),.045),('lower rail back absent',side,z)
  assert hits(q,at(777,y+9,z),(-sg,0,0),.02),('lower lip absent',side,z)
 for key,datum,r,axis in [('upper-wheel','upperWheel',7,'Y'),('upper-hub','upperWheel',4.2,'Y'),('lower-wheel','lowerWheel',8,'X'),('lower-hub','lowerWheel',4.4,'X'),('lower-guide-wheel','lowerGuideWheel',5,'Y')]:
  q=load(key+'-'+side);x,y,z=data[side][datum]
  if axis=='Y':
   p=(x*.001,(y-16)*.001,z*.001);d=(0,1,0);wall=(p[0]+r*.001,p[1],p[2])
  else:
   p=((x-sg*16)*.001,y*.001,z*.001);d=(sg,0,0);wall=(p[0],p[1]+r*.001,p[2])
  assert not hits(q,p,d,.032),('wheel/hub bore blocked',side,key)
  assert hits(q,wall,d,.032),('wheel/hub wall missing',side,key)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SLIDE_UL_GEOMETRY_PASS: real upper frame and lower mount holes, two open channel profiles, separate bored rollers and hubs')
