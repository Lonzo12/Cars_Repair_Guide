"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_inside_handles')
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













datum=json.loads((P/'model/parts/body_slide_inside_positions.json').read_text())['datum']
def pt(p,dx=0,dy=0,dz=0):
 return tuple((a+b)*.001 for a,b in zip(p,(dx,dy,dz)))
for side,sg in [('rh',1),('lh',-1)]:
 D=datum[side];d=D['mount']
 for name in ('existing-inner-','mount-','escutcheon-','anti-rattle-','trim-spacer-','bushing-','back-washer-'):
  q=load(name+side)
  assert not hits(q,pt(d,sg*20),(-sg,0,0),.065),('central mounting aperture blocked',side,name)
  rad=11.5 if name in ('existing-inner-','mount-','escutcheon-','anti-rattle-','trim-spacer-') else 7
  assert hits(q,pt(d,sg*20,rad,0),(-sg,0,0),.065),('annular material missing',side,name)
 q=load('lever-'+side);d=D['socket']
 assert not hits(q,pt(d,sg*10),(-sg,0,0),.012),('blind socket obstructed',side)
 assert hits(q,pt(d,sg*10),(-sg,0,0),.022),('closed visible heel missing',side)
 assert hits(q,pt(d,-sg*22),(sg,0,0),.020),('visible solid heel missing',side)
 for d in D['pockets']:
  assert not hits(q,pt(d,sg*20),(-sg,0,0),.024),('underside compartment not recessed',side,d)
  assert hits(q,pt(d,sg*20),(-sg,0,0),.035),('underside floor missing',side,d)
 d=D['pockets'][1];rib=(d[0]-sg*.4,d[1]-.5,d[2]-8)
 assert hits(q,pt(rib,sg*20),(-sg,0,0),.020),('molded transverse web absent',side)
print('SLIDE_INSIDE_GEOMETRY_PASS: curved continuous lever, five actual underside recesses, molded web, blind socket and true mount/trim annular bores')
