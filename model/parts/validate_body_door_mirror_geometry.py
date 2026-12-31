"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_mirrors')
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




data=json.loads((P/'model/parts/front_door_mirror_positions.json').read_text())['datum'];mx,my,mz=data['glassCenter'];px,py,pz=data['pivot']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def across(q,y,z,x=780,limit=.08):return hits(q,at(x,y,z),(sg,0,0),limit)
 def forward(q,x,y,z=mz-65,limit=.16):return hits(q,at(x,y,z),(0,0,1),limit)
 def up(q,x,z,y=600,limit=.10):return hits(q,at(x,y,z),(0,1,0),limit)
 # Canonical glass was actually cut/reprofiled, not merely hidden behind sail.
 q=load('existing-pane-'+side)
 assert not across(q,645,-615),('glass still occupies sail',side)
 assert across(q,645,-700),('main movable pane absent',side)
 q=load('existing-run-'+side)
 assert across(q,645,-668),('vertical rubber run missing',side)
 for name in ('sail','gasket','base-triangle'):
  q=load(name+'-'+side)
  for y,z in data['mounts']:assert not across(q,y,z),('mounting hole obstructed',side,name,y,z)
  y,z=data['wire'];assert not across(q,y,z),('wire hole obstructed',side,name)
  assert across(q,640,-590),('triangular material absent',side,name)
 q=load('inner-garnish-'+side);assert across(q,645,-610),('interior trim missing',side)
 for j,(y,z) in enumerate(data['mounts']):
  assert across(load('stud'+str(j)+'-'+side),y,z),('stud absent',side,j)
  for n in ('washer','nut'):
   assert not across(load(n+str(j)+'-'+side),y,z),('fastener bore closed',side,n,j)
 q=load('stalk-'+side)
 assert not up(q,px,pz,600,.041),('stalk pivot bore blocked',side)
 assert not hits(q,at(818,649,-616),(sg*14,-4,-7),.015),('cable lumen entry blocked',side)
 for n in ('pivot-seat','pivot-sleeve','pivot-washer'):
  assert not up(load(n+'-'+side),px,pz),('pivot central passage blocked',side,n)
 q=load('shell-'+side)
 assert not forward(q,mx,my,limit=.11),('hollow shell rear opening blocked',side)
 assert forward(q,mx,my,limit=.155),('shell front dome missing',side)
 assert not up(q,px,pz,y=604,limit=.060),('shell pivot passage blocked',side)
 q=load('bezel-'+side);assert not forward(q,mx,my),('bezel has no central opening',side)
 assert forward(q,mx+81,my),('bezel rim missing',side)
 q=load('glass-'+side)
 # two rays from opposite directions identify both surfaces, real thickness
 a=forward(q,mx+2,my+2);b=hits(q,at(mx+2,my+2,mz+15),(0,0,-1),.03)
 assert a and b,('mirror glass surface missing',side)
 assert .0022<abs(a[0][1].y-b[0][1].y)<.0028,('wrong mirror thickness',side)
 assert forward(load('backplate-'+side),mx,my),('glass carrier missing',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_MIRROR_GEOMETRY_PASS: two reprofiled canonical panes and front runs, six true mounting paths, wire openings and hollow pivot/stalk/shell, thick curved mirror surfaces')
