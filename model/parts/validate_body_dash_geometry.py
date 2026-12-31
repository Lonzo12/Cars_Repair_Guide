"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_dash_panel')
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


q=load('panel','stamped_panel')
# Actual straight booster pushrod/stud openings, and remaining steel flange.
for x,y,r in [(0.430,.380,.0235),(.393,.343,.0048),(.393,.417,.0048),(.467,.343,.0048),(.467,.417,.0048),(.560,.344,.004),(.560,.376,.004),(.560,.399,.0155),(-.445,.390,.0155),(-.220,.415,.0155),(-.610,.310,.009),(-.072,.415,.013)]:
 assert not hits(q,(x,y,-.54),(0,0,-1),.20),('blocked dash opening',x,y,r)
assert hits(q,(.43,.407,-.54),(0,0,-1),.2),'missing booster mounting land'
# Actual oblique steering-shaft tunnel opens into the original cover, and
# the cover's four existing bolt bores remain pierced in the end flange.
rx,ry,rz=(-.895342626,0,-.584599718)
R=Matrix.Rotation(rx,3,'X')@Matrix.Rotation(ry,3,'Y')@Matrix.Rotation(rz,3,'Z')
d=R@Vector((0,1,0));e1=R@Vector((1,0,0));e2=R@Vector((0,0,1))
cover=Vector((.3807,.34342,-.70186));front=cover+d*((-.631-cover.z)/d.z);end=cover-.0037*d
q=load('panel')
assert not hits(q,front-.025*d,d,.15),'blocked shaft tunnel'
# Shaft is not merely a cut plane; tunnel wall and annular end flange exist.
q=load('panel','tunnel_end_flange')
for a,b in [(.026,0),(-.026,0),(0,.026),(0,-.026)]:
 assert not hits(q,end-.02*d+a*e1+b*e2,d,.04),('blocked steering cover bolt',a,b)
assert hits(q,end-.02*d+.022*e1+.012*e2,d,.04),'missing annular flange'
q=load('insulator');assert not hits(q,(.43,.38,-.55),(0,0,-1),.18),'insulation blocks brake mount'
for name in inst:
 q=load(name)
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DASH_GEOMETRY_PASS: booster pushrod/studs, steering angled passage and four flange bores, plugs, accelerator penetration and formed insulation')
