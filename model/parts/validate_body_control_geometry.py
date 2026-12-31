"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_hood_control')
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





# Rod pivot and actual bushing opening, material around the channel.
for n,offset in [('prop-pivot',.006),('prop-bush',.0043)]:
 q=load(n,'pivot_open_bore' if n=='prop-pivot' else None)
 assert not hits(q,(-.705,.565,-.059),(1,0,0),.045),('blocked rod pivot',n)
 assert hits(q,(-.705,.565+offset,-.059),(1,0,0),.045),('missing ring wall',n)
# Reconstructed bracket and clip seat surfaces follow the canonical hood's
# underside within visual clearance, rather than floating or piercing it.
for name,tag,x,z in [('prop-pivot','integral_hood_attachment',-.686,-.059),('prop-clip','integral_attachment',-.576,.413)]:
 q=load('existing-body-hood-panel')
 target=min(v.z for _,v in hits(q,(x,.35,z),(0,1,0),.35))
 q=load(name,tag)
 top=max(v.z for _,v in hits(q,(x,.70,z),(0,-1,0),.35))
 assert 0<target-top<.001,('floating or penetrating hood attachment',name,target-top)
# Lumen opens at the ends of both jacket and the individual grommet.
q=load('firewall-grommet')
assert not hits(q,(.600,.470,-.60),(0,0,-1),.09),'grommet bore blocked'
assert hits(q,(.606,.470,-.60),(0,0,-1),.09),'missing grommet wall'
q=load('cable-jacket')
# Two clearance rays enter the open front of jacket: centre and an offset
# toward the annular wall. Curved sheath further along is not a straight bore.
assert not hits(q,(-.008,.423,.514),(0,0,1),.006),'front jacket bore blocked'
assert hits(q,(-.008,.4255,.514),(0,0,1),.012),'no jacket wall'
# The actual dedicated hole in dash panel and insulating panel must not be
# confused with the already-present accelerator and steering interfaces.
for n in ('existing-body-dash-panel','existing-body-dash-insulator'):
 q=load(n)
 assert not hits(q,(.600,.470,-.6),(0,0,-1),.07),('blocked hood cable passage',n)
 for x in (.580,.614):assert not hits(q,(x,.440,-.60),(0,0,-1),.07),('blocked release handle mounting bore',n,x)
 if n.endswith('panel'):assert hits(q,(.590,.480,-.6),(0,0,-1),.07),'missing surrounding dash sheet'
q=load('handle-bracket','housing_pivot_ear')
assert not hits(q,(.58,.439,-.709),(1,0,0),.04),'blocked handle pivot bore'
assert hits(q,(.58,.446,-.709),(1,0,0),.04),'missing handle yoke'
q=load('handle-lever','integral_lever_arm')
assert not hits(q,(.58,.439,-.709),(1,0,0),.04),'blocked handle pivot'
q=load('handle-lever','integral_cable_end_ear')
assert not hits(q,(.604,.455,-.710),(0,0,-1),.016),'blocked cable entry'
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_CONTROL_GEOMETRY_PASS: actual pivot and sheath bores, grommet and pierced dash, handle bores and nonempty models')
