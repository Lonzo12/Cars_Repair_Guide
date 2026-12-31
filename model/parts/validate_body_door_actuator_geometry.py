"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_lock_actuators')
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
data=json.loads((P/'model/parts/front_lock_actuator_positions.json').read_text())['datum']
Y,Z=data['y'],data['z'];CXN,CYN,CZN=data['connector']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 # Real bores in each canonical inner door and the separate bracket.
 for name in ('existing-inner-','support-'):
  q=load(name+side)
  for yy,zz,_ in data['mounts']:
   assert not hits(q,at(740,yy,zz),(sg,0,0),.09),('actuator mount blocked',side,name,yy,zz)
  assert hits(q,at(740,480,-1395),(sg,0,0),.09),('bracket/stamp missing around hole',side,name)
 q=load('support-'+side)
 assert not hits(q,at(740,455,-1373),(sg,0,0),.09),('support lightening slot blocked',side)
 # Opaque cover and core are discrete and have genuine screw openings.
 for name in ('cover-','housing-'):
  q=load(name+side)
  for yy,zz in data['coverMounts']:
   assert not hits(q,at(740,yy,zz),(sg,0,0),.09),('cover screw bore blocked',side,name,yy,zz)
  assert hits(q,at(740,Y,Z),(sg,0,0),.09),('opaque material missing',side,name)
 q=load('gasket-'+side)
 assert not hits(q,at(740,Y,Z),(sg,0,0),.09),('gasket lumen closed',side)
 assert hits(q,at(740,443,-1387),(sg,0,0),.09) or hits(q,at(740,455,-1405),(sg,0,0),.09),('gasket rim missing',side)
 # Rubber pigtail boot and actual clip through-passages.
 q=load('outlet-boot-'+side)
 assert not hits(q,at(774,452,-1330),(0,0,1),.030),('boot bore closed',side)
 assert hits(q,at(778,452,-1330),(0,0,1),.030),('boot outer wall missing',side)
 q=load('cable-clip-'+side)
 assert not hits(q,at(769,480,-1290),(0,1,0),.025),('clip bore closed',side)
 # The generic connector really has an open shroud and rear passages.
 q=load('connector-shell-'+side)
 assert not hits(q,at(CXN,CYN,-1385),(0,0,1),.018),('connector shroud blocked',side)
 assert hits(q,at(CXN,CYN,-1385),(0,0,1),.040),('connector rear wall missing',side)
 assert hits(q,at(CXN+6,CYN,-1385),(0,0,1),.026),('connector rim missing',side)
 for name in ('connector-shell-','connector-retainer-'):
  q=load(name+side)
  for dx,dy in [(-2.6,-3.0),(-2.6,3.0),(2.6,-3.0),(2.6,3.0)]:
   assert not hits(q,at(CXN+dx,CYN+dy,-1385),(0,0,1),.045),('generic contact passage blocked',side,name,dx,dy)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_ACTUATOR_GEOMETRY_PASS: pierced canonical mount bores, open bracket slot, opaque core/cover, cable boot/clip and open connector shroud with generic passages')
