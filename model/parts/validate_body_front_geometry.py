"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_structure')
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
for side in ('lh','rh'):
 i=existing['frontstruts/'+side+'/top-mount-shell'];T=matrix(i);q=load('apron-main-'+side,'integral_open_strut_tower')
 d=T.to_3x3()@Vector((0,-1,0))
 assert not hits(q,T@Vector((0,.16,0)),d,.24),('blocked strut tower centre',side)
 for j in range(3):
  t=2*math.pi*j/3;v=(.05*math.cos(t),.16,-.05*math.sin(t))
  assert not hits(q,T@Vector(v),d,.06+.16),('blocked strut stud aperture',side,j)
 assert hits(q,T@Vector((.058,.16,.017)),d,.23),('strut tower seat absent',side)
 q=load('radiator-side-'+side)
 x=-.378 if side=='lh' else .373
 assert not hits(q,(x,.110,.57),(0,0,-1),.20),('blocked radiator-side window',side)
 assert hits(q,(x-.025,.110,.57),(0,0,-1),.20),('radiator-side flange absent',side)
# Primary front rail is hollow when viewed towards its open side; both side holes real.
for side,x,y,z,sg in [('lh',-.615,.168,-.520,-1),('rh',.422,.130,-.475,1)]:
 q=load('rail-'+side)
 assert not hits(q,(x+sg*.10,y,z),(-sg,0,0),.17),('blocked inner rail service hole',side)
 assert hits(q,(x+sg*.10,y+.018,z),(-sg,0,0),.17),'missing inner rail web'
 o=load('rail-outer-'+side)
 assert not hits(o,(x+sg*.10,y,z),(-sg,0,0),.17),('blocked outer rail service hole',side)
q=load('hood-lock-support');assert not hits(q,(0,.09,.58),(0,0,-1),.20),'blocked hood pillar aperture';assert hits(q,(.026,.09,.58),(0,0,-1),.20),'missing hood pillar'
print('BODY_FRONT_GEOMETRY_PASS: open strut tower/stud openings, radiator-side windows, genuine front rail service bores, hood support apertures')
