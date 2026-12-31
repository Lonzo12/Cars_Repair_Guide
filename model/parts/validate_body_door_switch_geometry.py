"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_switches')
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



data=json.loads((P/'model/parts/front_door_switch_positions.json').read_text())['datum']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def down(q,x,z,y=455,limit=.08):return hits(q,at(x,y,z),(0,-1,0),limit)
 def across(q,y,z,x=680,limit=.08):return hits(q,at(x,y,z),(sg,0,0),limit)
 d=data[side];bx,bz=d['center'];conx,conz,cw,cl=d['connector']
 q=load('case-'+side)
 assert not down(q,bx,bz),('case central passage shut',side)
 assert down(q,bx+(20 if side=='rh' else 15.5),bz),('case side absent',side)
 q=load('bottom-cover-'+side)
 assert not down(q,conx,conz),('bottom connector opening closed',side)
 for xx,zz in d['mounts']:assert not down(q,xx,zz),('cover screw bore closed',side,xx,zz)
 q=load('connector-'+side)
 assert not down(q,conx,conz),('connector cavity obstructed',side)
 assert down(q,conx+cw/2-.5,conz),('connector shell missing',side)
 q=load('pcb-'+side)
 assert down(q,bx,bz),('PCB substrate missing',side)
 for xx,zz in d['mounts']:assert not down(q,xx,zz),('board mount bore obstructed',side,xx,zz)
 q=load('carrier-'+side)
 for slot in d['slots']:
  xx,zz=slot['x'],slot['z']
  assert not down(q,xx,zz),('carrier plunger hole blocked',side,xx,zz)
  if not slot['small']:
   assert not across(q,440,zz),('carrier transverse pivot bore blocked',side,xx,zz)
 for j,slot in enumerate(d['slots']):
  xx,zz=slot['x'],slot['z'];q=load('key'+str(j)+'-'+side)
  assert down(q,xx,zz),('key missing',side,j)
  if not slot['small']:
   assert not across(q,440,zz),('key pivot aperture obstructed',side,j)
   assert across(load('pivot'+str(j)+'-'+side),440,zz),('actual pivot missing',side,j)
  for n in ('contact-block','contact-ring','spring'):
   q=load(n+str(j)+'-'+side)
   assert not down(q,xx,zz),('central mechanism aperture blocked',side,j,n)
  q=load('plunger'+str(j)+'-'+side);assert down(q,xx,zz),('plunger missing',side,j)
 q=load('existing-bezel-'+side)
 for slot in d['slots']:assert not down(q,slot['x'],slot['z']),('old switch panel socket obstructed',side,slot)
 assert len(d['slots'])==(6 if side=='rh' else 1)
 assert len(d['pins'])==(14 if side=='rh' else 5)
 for j,(xx,zz) in enumerate(d['pins']):
  q=load('terminal'+str(j)+'-'+side);assert down(q,xx,zz),('connector terminal missing',side,j)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_SWITCH_GEOMETRY_PASS: seven real switch sockets/plunger holes, five transverse pivots, hollow cases and connector shells, illustrative contacts and open mounting bores')
