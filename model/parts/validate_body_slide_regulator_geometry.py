"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_regulator')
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













datum=json.loads((P/'model/parts/body_slide_regulator_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 D=datum[side];q=load('guide-'+side)
 for d in D['rail']:
  # Narrow outward mouth and continuous inboard root.
  assert not hits(q,pt(d,sg*15),( -sg,0,0),.013),('closed guide slot',side,d)
  assert hits(q,pt(d,sg*15),(-sg,0,0),.025),('missing root',side,d)
  for z in (-8,8):
   assert hits(q,pt(d,sg*15,0,z),(-sg,0,0),.014),('missing returned guide lip',side,d,z)
 q=load('roller-'+side);d=D['roller']
 assert not hits(q,pt(d,sg*10),(-sg,0,0),.02),('roller bore obstructed',side)
 assert hits(q,pt(d,sg*10,5,0),(-sg,0,0),.02),('roller material absent',side)
 q=load('carrier-'+side,'mounting_eye');d=D['shoe']
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.03),('carrier attachment bore obstructed',side)
 assert hits(q,pt(d,sg*15,6,0),(-sg,0,0),.03),('carrier lug missing',side)
 q=load('existing-shoe-'+side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.03),('existing shoe mounting bore blocked',side)
 for j,d in enumerate(D['mounts'],1):
  q=load('mount-'+str(j)+'-'+side,'flange')
  assert not hits(q,pt(d,sg*12),(-sg,0,0),.025),('mount flange bore blocked',side,j)
  assert hits(q,pt(d,sg*12,6,0),(-sg,0,0),.025),('mount flange missing',side,j)
  q=load('existing-inner-'+side)
  assert not hits(q,pt(d,sg*12),(-sg,0,0),.025),('existing panel mount hole blocked',side,j)
 d=D['motor'];q=load('motor-output-bearing-'+side)
 assert not hits(q,pt(d,sg*20),(-sg,0,0),.03),('motor output bearing bore blocked',side)
 assert hits(q,pt(d,sg*20,8,0),(-sg,0,0),.03),('bearing material absent',side)
 q=load('motor-case-'+side)
 assert not hits(q,pt(d,sg*15),(-sg,0,0),.012),('case recess absent',side)
 assert hits(q,pt(d,sg*15),(-sg,0,0),.030),('case cavity has no base',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SLIDE_REGULATOR_GEOMETRY_PASS: actual C-guide opening, roller and carrier bores, existing panel holes, motor bearing and case cavity, both sides')
