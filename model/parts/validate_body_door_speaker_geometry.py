"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_speakers')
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

data=json.loads((P/'model/parts/front_door_speaker_positions.json').read_text())['datum']
BASE,Y,Z=data['center']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def beam(q,y,z,x=735,lim=.12):return hits(q,at(x,y,z),(sg,0,0),lim)
 panel=load('existing-inner-'+side)
 for dy,dz in [(0,0),(20,0),(-20,0),(0,20),(0,-20)]:
  assert not beam(panel,Y+dy,Z+dz),('speaker opening obstruction',side,dy,dz)
 for y,z,x in data['mounts']:
  assert not beam(panel,y,z),('panel mounting bore obstructed',side,y,z)
 for name in ('flange','gasket','adapter'):
  q=load(name+'-'+side)
  for y,z,x in data['mounts']:
   assert not beam(q,y,z),('speaker mounting bore obstructed',side,name,y,z)
  assert not beam(q,Y,Z),('adapter central opening obstructed',side,name)
  assert beam(q,Y+60,Z),('adapter annular wall missing',side,name)
 q=load('basket-'+side)
 # Eight through windows in the stamped basket; radial probes at its waist.
 for j in range(8):
  a=j*math.pi/4
  assert not hits(q,at(BASE+18,Y,Z),(0,math.cos(a),math.sin(a)),.055),('basket ventilation closed',side,j)
  a=(j+.5)*math.pi/4
  assert hits(q,at(BASE+18,Y,Z),(0,math.cos(a),math.sin(a)),.055),('basket web missing',side,j)
 for name in ('magnet','top-plate','bobbin','voice-coil','spider','surround','cone'):
  q=load(name+'-'+side)
  assert not beam(q,Y,Z),('central annular aperture obstructed',side,name)
 for name in ('dust-cap','back-plate','pole-piece'):
  assert beam(load(name+'-'+side),Y+.2,Z+.1),('central geometry missing',side,name)
 for j in range(3):
  y,z,_=data['mounts'][j]
  assert beam(load('screw'+str(j)+'-'+side),y,z),('screw absent',side,j)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_SPEAKER_GEOMETRY_PASS: two pierced canonical panels, six mounting bore sets, sixteen through-ventilation windows, open annular coil/magnet components')
