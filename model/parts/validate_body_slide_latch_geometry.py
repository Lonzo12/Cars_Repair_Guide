"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_latches')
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













datum=json.loads((P/'model/parts/body_slide_latch_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 for end,f in [('front',1),('rear',-1)]:
  D=datum[side][end];key=end+'-'+side
  d=D['face'];q=load('housing-'+key,'opaque_service_housing')
  assert hits(q,pt(d,0,0,35*f),(0,0,-f),.065),('opaque body missing',key)
  q=load('face-'+key)
  assert hits(q,pt(d,0,0,12*f),(0,0,-f),.017),('face plate missing',key)
  for d in D['mounts']:
   for name in ('face-','gasket-','return-'):
    q=load(name+key)
    assert not hits(q,pt(d,0,0,12*f),(0,0,-f),.025),('mounting bore blocked',key,name)
    assert hits(q,pt(d,0,4,12*f),(0,0,-f),.025),('material near bore missing',key,name)
  for d in D['strikerMounts']:
   for name in ('striker-plate-','striker-shim-','striker-support-'):
    q=load(name+key)
    assert not hits(q,pt(d,0,0,-12*f),(0,0,f),.025),('striker mounting bore blocked',key,name)
    assert hits(q,pt(d,0,5,-12*f),(0,0,f),.025),('striker material missing',key,name)
print('SLIDE_LATCH_GEOMETRY_PASS: opaque housings, real mounting bores, distinct plates, shims and support geometry')
