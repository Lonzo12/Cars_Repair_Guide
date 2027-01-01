"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_trims')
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













datum=json.loads((P/'model/parts/body_slide_trim_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 D=datum[side];q=load('card-'+side,'contoured_polymer_card')
 d=D['handle']
 assert not hits(q,pt(d,-sg*40),(sg,0,0),.12),('round handle opening blocked',side)
 assert hits(q,pt(d,-sg*40,19,0),(sg,0,0),.12),('handle opening rim missing',side)
 d=D['switch']
 assert not hits(q,pt(d,-sg*40),(sg,0,0),.12),('future window switch opening blocked',side)
 assert hits(q,pt(d,-sg*40,17,0),(sg,0,0),.12),('switch opening rim missing',side)
 d=D['fabricCenter']
 hc=hits(q,pt(d,-sg*30),(sg,0,0),.080)
 assert hc,('molded recessed substrate missing',side)
 hf=hits(load('foam-'+side),pt(d,-sg*30),(sg,0,0),.080)
 ht=hits(load('cloth-'+side),pt(d,-sg*30),(sg,0,0),.080)
 assert hf and ht,('separate fabric and foam missing',side)
 start=C@Vector(pt(d,-sg*30))
 depth=[min((p-start).length for _,p in h) for h in (ht,hf,hc)]
 assert depth[0]<depth[1]<depth[2],('fabric / foam / card layering',side,depth)
 q=load('card-'+side,'mount_boss')
 for d in D['clips']:
  assert not hits(q,pt(d,sg*20),(-sg,0,0),.095),('clip boss central bore blocked',side,d)
  assert hits(q,pt(d,sg*20,4.0,0),(-sg,0,0),.095),('clip boss missing',side,d)
  panel=load('existing-inner-'+side)
  assert not hits(panel,pt(d,sg*20),(-sg,0,0),.040),('existing panel retainer aperture blocked',side,d)
  q=load('card-'+side,'mount_boss')
 q=load('card-'+side,'molded_upper_return_lip')
 for d in D['lip']:
  assert hits(q,pt(d,0,10,0),(0,-1,0),.023),('upper return lip missing',side,d)
print('SLIDE_TRIM_GEOMETRY_PASS: round handle and rectangular switch openings, layered upholstery, genuine boss bores and upper return lip, existing clip holes')
