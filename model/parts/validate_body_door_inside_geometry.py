"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_inside_handles')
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
data=json.loads((P/'model/parts/front_inside_handle_positions.json').read_text())['datum']
Y,Z=data['y'],data['z'];PX,PY,PZ=data['pivot']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 # Trim aperture and actual solid rim.
 for name in ('bezel-','gasket-'):
  q=load(name+side)
  assert not hits(q,at(744,Y,Z),(sg,0,0),.060),('trim opening blocked',name,side)
  assert hits(q,at(744,Y+30,Z),(sg,0,0),.060),('rim absent',name,side)
 # No surface on the front of the recessed finger pocket, but an actual
 # closed floor after its depth. No missing face behind the decorative rim.
 q=load('bowl-'+side)
 assert not hits(q,at(750,Y,Z),(sg,0,0),.023),('pocket is not recessed',side)
 assert hits(q,at(750,Y,Z),(sg,0,0),.040),('bowl floor missing',side)
 for yy,zz,_ in data['mounts']:
  assert not hits(q,at(750,yy,zz),(sg,0,0),.050),('bowl screw passage blocked',side,yy,zz)
 for n in ('existing-inner-','support-'):
  q=load(n+side)
  for yy,zz,_ in data['mounts']:
   assert not hits(q,at(740,yy,zz),(sg,0,0),.075),('mount bore blocked',n,side,yy,zz)
  assert hits(q,at(740,535,Z),(sg,0,0),.075),('support or inner panel lost',n,side)
 # Through bore along Y from both ends of coaxial fork and lever eye.
 for n,pre in [('pivot-bracket-','fixed_pivot_eye'),('lever-','lever_hinge_eye')]:
  q=load(n+side,pre)
  assert not hits(q,at(PX,480,PZ),(0,1,0),.060),('pivot bore blocked',side,n)
  assert hits(q,at(PX+4,480,PZ),(0,1,0),.060),('pivot lug missing',side,n)
 # Washer, spacer and captive nut clear passages; actual shaft head exists.
 for n in ('mount-washer0-','speed-nut0-','standoff0-'):
  q=load(n+side)
  y,z,_=data['mounts'][0]
  assert not hits(q,at(744,y,z),(sg,0,0),.080),('mount hardware bore blocked',side,n)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_INSIDE_GEOMETRY_PASS: real recessed cabin bowl, bezel/gasket apertures, canonical mount bores, coaxial pivot, hardware clear passages')
