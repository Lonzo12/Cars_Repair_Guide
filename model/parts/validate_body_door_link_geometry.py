"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_links')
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






data=json.loads((P/'model/parts/front_door_link_positions.json').read_text())['datum'];kx,kz=data['knob']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def across(q,y,z,x=748,limit=.08):return hits(q,at(x,y,z),(sg,0,0),limit)
 def up(q,x,z,y=535,limit=.10):return hits(q,at(x,y,z),(0,1,0),limit)
 def along(q,x,y,z,limit=.06):return hits(q,at(x,y,z),(0,0,-1),limit)
 q=load('existing-inner-'+side)
 for y,z,panel in data['mounts']:
  assert not across(q,y,z),('canonical guide mounting bore blocked',side,y,z)
  assert across(q,y+5,z),('inner flange absent near guide bore',side,y,z)
 q=load('existing-upper-'+side)
 assert not up(q,kx,kz),('canonical knob passage blocked',side)
 assert up(q,kx+5.2,kz),('top lip material missing',side)
 for j,(yy,zz,panel) in enumerate(data['mounts']):
  q=load('support'+str(j)+'-'+side)
  assert not across(q,yy,zz,x=778,limit=.03),('mounting foot bore blocked',side,j)
  if j<2:
   assert not along(q,770,515,zz+20),('longitudinal guide bore blocked',side,j)
   assert along(q,770,518.2,zz+20),('guide wall absent',side,j)
  else:
   assert not up(q,kx,kz),('vertical guide bore blocked',side,j)
   assert up(q,kx+2.7,kz),('vertical guide wall absent',side,j)
  for name in ('washer','nut'):
   assert not across(load(name+str(j)+'-'+side),yy,zz),('mount fitting bore closed',side,j,name)
  assert across(load('screw'+str(j)+'-'+side),yy,zz),('mount screw missing',side,j)
 q=load('remote-link-'+side)
 for zz in (-1080,-1180):assert across(q,515,zz),('solid rod missing near guide',side,zz)
 for j,zz in enumerate((-1048,-1150)):
  q=load('silencer'+str(j)+'-'+side)
  assert not along(q,770,515,zz+20),('silencer bore obstructed',side,j)
  assert along(q,770,517.5,zz+20),('silencer wall missing',side,j)
 for j,zz in enumerate((-980,-1215)):
  q=load('snap'+str(j)+'-'+side)
  assert not along(q,770,515,zz+20),('snap bore closed',side,j)
 q=load('belt-guide-'+side)
 assert not up(q,kx,kz),('belt guide bore obstructed',side)
 assert up(q,kx+2.7,kz),('belt guide wall absent',side)
 q=load('knob-stem-'+side);assert up(q,kx,kz),('vertical stem absent',side)
 q=load('control-knob-'+side)
 assert not up(q,kx,kz,y=588,limit=.010),('knob blind recess blocked',side)
 assert up(q,kx,kz,y=588,limit=.026),('knob solid cap missing',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_LINK_GEOMETRY_PASS: six pierced canonical support mounts plus two upper trim openings, open guide/sleeve/snap bores and blind knob recess, actual static rod paths')
