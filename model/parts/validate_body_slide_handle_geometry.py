"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_handles')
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













datum=json.loads((P/'model/parts/body_slide_handle_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 D=datum[side]
 q=load('bezel-'+side);d=D['bowl']
 assert not hits(q,pt(d,sg*20),(-sg,0,0),.040),('bezel finger opening blocked',side)
 d=D['rim'];assert hits(q,pt(d,sg*20),(-sg,0,0),.030),('missing bezel rim',side)
 q=load('finger-bowl-'+side);d=D['bowl']
 assert not hits(q,pt(d,sg*20),(-sg,0,0),.025),('finger recess too shallow',side)
 assert hits(q,pt(d,sg*20),(-sg,0,0),.037),('missing recess floor',side)
 q=load('paddle-'+side);d=D['paddle']
 assert hits(q,pt(d,sg*20),(-sg,0,0),.020),('missing paddle',side)
 q=load('existing-outer-'+side);d=D['bowl']
 assert not hits(q,pt(d,sg*20),(-sg,0,0),.050),('skin aperture blocked',side)
 for d in D['mounts']:
  for name in ('existing-outer-','gasket-','support-'):
   q=load(name+side)
   assert not hits(q,pt(d,sg*12),(-sg,0,0),.030),('mounting bore blocked',side,name,d)
  q=load('bezel-'+side)
  assert not hits(q,pt(d,-sg*10),(sg,0,0),.0130),('blind screw pocket obstructed',side,d)
  assert hits(q,pt(d,-sg*10),(sg,0,0),.020),('blind screw pocket perforates fascia',side,d)
 for d in D['hinges']:
  q=load('paddle-'+side,'hinge_eye')
  assert not hits(q,pt(d,0,0,-8),(0,0,1),.016),('paddle eye bore blocked',side)
  assert hits(q,pt(d,0,2.4,-8),(0,0,1),.016),('missing eye material',side)
print('SLIDE_HANDLE_GEOMETRY_PASS: open finger access, curved recess floor, separate paddle, real panel and fastener bores, blind bezel screw pockets and axial hinge openings')
