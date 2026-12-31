"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_glazing')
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
 # The pane's entire solid thickness is real, not a plane with painted alpha.
 q=load('pane-'+side);y=.90;z=-1.10
 a=hits(q,(cx+sg*.95,y,z),(-sg,0,0),.30);b=hits(q,(cx+sg*.60,y,z),(sg,0,0),.30);assert a and b
 assert abs(abs(a[0][1].x-b[0][1].x)-.004)<.0002,('wrong pane thickness',side,a,b)
 q=load('existing-window-frame-'+side)
 # Real 5.8 mm slot along the lower cross-rail: follow its lateral curvature.
 for z in (-.65,-.90,-1.15,-1.37):
  assert not hits(q,(cx+sg*.8065,.590,z),(-sg*(8/60),1,0),.034),('blocked glass passage through belt frame',side,z)
  assert hits(q,(cx+sg*.700,.606,z),(sg,0,0),.15),('missing separate frame lips',side,z)
 q=load('run-'+side)
 # Roof section: slot open up to the root of the U, with both real lips.
 start=(cx+sg*(.718-.0095),1.060,-1.27);direction=(-sg*.30,1,0)
 assert not hits(q,start,direction,.005),('glass run mouth blocked',side)
 assert hits(q,start,direction,.019),('missing channel root',side)
 for dx in (-.0058,-.0132):
  q0=(cx+sg*(.718+dx),1.060,-1.27)
  assert hits(q,q0,direction,.017),('missing U-channel lip',side,dx)
 # Separate shoe lip, real upper slot, regulator mounting eye and rubber pad.
 for j,z in [(1,-.79),(2,-1.24)]:
  q=load('shoe-'+side+'-'+str(j))
  assert not hits(q,(cx+sg*.8065,.576,z),(0,-1,0),.010),('glass shoe slot blocked',side,j)
  assert hits(q,(cx+sg*.8065,.576,z),(0,-1,0),.022),('missing shoe bottom',side,j)
  assert not hits(q,(cx+sg*.78,.551,z),(sg,0,0),.06),('closed regulator mounting eye',side,j)
  q=load('shoe-pad-'+side+'-'+str(j))
  assert not hits(q,(cx+sg*.8065,.576,z),(0,-1,0),.010),('pad blocks glass',side,j)
  assert hits(q,(cx+sg*.8065,.576,z),(0,-1,0),.018),('missing real pad base',side,j)
 q=load('door-seal-'+side)
 yy=234;zz=-1100;front=-723+(yy-222)*19/78;rear=-1421+(yy-222)*(-6)/78
 x=815+(yy-222)*15/78+3*math.sin(math.pi*(zz-front)/(rear-front))-24
 p=(cx+sg*x*.001,.234,-1.1);a=hits(q,p,(sg,0,0),.01)
 assert a,('missing hollow seal',side)
 distance=abs(a[0][1].x-p[0]);assert .002<distance<.0031,('seal is solid or incorrectly placed',side,distance)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_GLAZING_GEOMETRY_PASS: solid transparent pane thickness, open belt slot, U-channel mouth and lips, hollow seal and regulator shoe bores')
