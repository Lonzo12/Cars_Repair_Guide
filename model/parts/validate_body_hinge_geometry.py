"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_hood_hinges_latch')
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





for side,sg in [('rh',1),('lh',-1)]:
 x=-.10345+sg*.630
 q=load('lower-'+side,'body_flange')
 for dx in (-.022,.022):assert not hits(q,(x+dx,.49,-.305),(0,-1,0),.07),('blocked lower hinge bolt',side)
 assert hits(q,(x,.49,-.305),(0,-1,0),.07),'missing lower hinge flange'
 q=load('lower-'+side,'fork_lug')
 assert not hits(q,(x-.045,.565,-.105),(1,0,0),.09),'blocked hinge pivot'
 q=load('upper-'+side,'upper_pivot_arm')
 assert not hits(q,(x-.045,.565,-.105),(1,0,0),.09),'blocked upper hinge bushing'
 q=load('upper-'+side,'upper_hood_mounting_flange')
 for dx in (-.014,.014):assert not hits(q,(x+dx,.64,-.080),(0,-1,0),.08),'blocked upper hinge bolt'
# Real mounting lands added to prior apron and hood; preserve their origins.
for side,sg in [('rh',1),('lh',-1)]:
 x=-.10345+sg*.630
 q=load('existing-body-front-apron-main-'+side,'integral_hinge_mount_land')
 for dx in (-.022,.022):assert not hits(q,(x+dx,.49,-.305),(0,-1,0),.07),('blocked body hinge land bore',side)
 assert hits(q,(x,.49,-.305),(0,-1,0),.07),('missing apron hinge mounting land',side)
 q=load('existing-body-hood-panel','integral_hinge_mount_land')
 for dx in (-.014,.014):assert not hits(q,(x+dx,.64,-.080),(0,-1,0),.08),('blocked hood hinge land bore',side)
 assert hits(q,(x,.64,-.080),(0,-1,0),.08),('missing hood hinge mounting land',side)
# Real through holes on new latch base and refitted canonical mounting plate.
for n in ('latch-base','existing-body-front-hood-lock-mount'):
 q=load(n)
 for x,z in [(-.040,.470),(.040,.470),(0,.500)]:assert not hits(q,(x,.45,z),(0,-1,0),.07),('blocked latch mounting bore',n,x,z)
 assert not hits(q,(0,.45,.47),(0,-1,0),.07),'blocked central striker opening'
q=load('latch-cage')
for y,z in [(.420,.454),(.428,.484),(.416,.488)]:
 assert not hits(q,(-.045,y,z),(1,0,0),.09),'blocked cage pivot'
q=load('latch-primary')
assert not hits(q,(-.03,.420,.454),(1,0,0),.06),'blocked primary pin'
assert not hits(q,(-.03,.423,.470),(1,0,0),.06),'blocked striker cavity'
q=load('striker')
assert hits(q,(0,.38,.470),(0,1,0),.07),'missing striker loop'
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_HINGE_GEOMETRY_PASS: separate leaves and real bores, latch mount bores, primary striker opening and all nonempty parts')
