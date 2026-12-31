"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_latches')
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
data=json.loads((P/'model/parts/front_door_latch_positions.json').read_text())['datum']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 for item,y,z in [('existing-pillar-',440,-1462.18),('existing-pillar-',480,-1465.02)]:
  q=load(item+side)
  # Actual oblique hole ray along the modeled mounting screw axis.
  d=Vector((sg*math.sin(.245),math.sin(.071)*math.cos(.245),math.cos(.071)*math.cos(.245)))
  center=Vector(at(790,y,z))
  assert not hits(q,center+d*.011,-d,.022),('pillar striker bore closed',side,y)
  off=Vector(at(790,y+8,z));assert hits(q,off+d*.011,-d,.022),('pillar missing around bore',side,y)
 for item in ('striker-plate-','striker-shim-'):
  q=load(item+side)
  for y in data['strikerMountY']:
   assert not hits(q,at(790,y,-1450),(0,0,-1),.025),('striker mount bore closed',side,item,y)
  assert hits(q,at(794,460,-1450),(0,0,-1),.025),('striker plate missing',side,item)
 q=load('striker-plate-'+side)
 for y in (451,469):
  assert not hits(q,at(790,y,-1450),(0,0,-1),.025),('striker bar seat closed',side,y)
 for item in ('edge-flange-','case-gasket-','latch-face-'):
  q=load(item+side)
  assert not hits(q,at(810,460,-1420),(0,0,-1),.035),('central service opening closed',side,item)
  for x,y in data['latchMounts']:
   assert not hits(q,at(x,y,-1420),(0,0,-1),.035),('latch mounting bore closed',side,item,x,y)
  assert hits(q,at(821,460,-1420),(0,0,-1),.035),('mounting material missing',side,item)
 q=load('housing-'+side)
 assert hits(q,at(810,460,-1420),(0,0,-1),.035),('opaque case absent',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_LATCH_GEOMETRY_PASS: canonical pillar bores, striker mounts and bar seats, latch mount and service openings, opaque case; visual reconstruction only')
