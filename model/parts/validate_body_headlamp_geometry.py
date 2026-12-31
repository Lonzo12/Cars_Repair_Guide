"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_headlamps')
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





# Separate LH/RH asymmetric carriers have actual three rear bores, each of
# the three mounting holes, and material between them.
cx=-.10345
for side,sg in [('rh',1),('lh',-1)]:
 x=cx+sg*.600
 q=load(side+'-case','moulded_hollow_case')
 for dx,dy in [(0,0),(.138,.021),(.064,-.045)]:
  assert not hits(q,(x+sg*dx,.335+dy,.43),(0,0,1),.17),('blocked bulb aperture',side,dx,dy)
 assert hits(q,(x+sg*.055,.335,.43),(0,0,1),.15),('missing shell',side)
 q=load(side+'-case','integral_mount_ear')
 for dx,dy in [(-.132,-.082),(.170,-.078),(.165,.108)]:
  assert not hits(q,(x+sg*dx,.335+dy,.43),(0,0,1),.16),('mount blocked',side,dx,dy)
  assert hits(q,(x+sg*(dx+.008),.335+dy,.43),(0,0,1),.16),('mount missing material',side,dx,dy)
 q=load(side+'-reflectors','primary_open_bowl')
 assert not hits(q,(x,.335,.43),(0,0,1),.18),'blocked H4 reflector bore'
 # The small moulded tabs actually join the shell through their necks.
 from mathutils.bvhtree import BVHTree
 def bvh(o,M):return BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
 obs=load(side+'-case');sh=next(bvh(o,M) for o,M in obs if 'moulded_hollow_case' in o.name)
 ears=[bvh(o,M) for o,M in obs if 'integral_mount_ear' in o.name]
 necks=[bvh(o,M) for o,M in obs if 'integral_tab_neck' in o.name]
 assert len(ears)==len(necks)==3
 for neck in necks:
  assert neck.overlap(sh) and any(neck.overlap(ear) for ear in ears),('unattached headlamp tab',side)
 # A real transparent lens covers optical aperture; its center is not open.
 assert hits(load(side+'-lens'),(x,.335,.60),(0,0,-1),.04),'missing lens'
 # Rear socket holes, independent lamps and material around openings.
 for n,dx,dy,r in [('turn-socket',.138,.021,.011),('position-socket',.064,-.045,.006)]:
  q=load(side+'-'+n)
  # Open keyway and the T10 wedge front opening are inspected from mating side.
  assert hits(q,(x+sg*(dx+r),.335+dy,.60),(0,0,-1),.16),('missing socket',n)
  assert not hits(q,(x+sg*dx,.335+dy,.60),(0,0,-1),.04),('unexpected socket surface in front of cavity',n)
# Pierced rear bracket feet align with the two newly pierced existing
# radiator-side support surfaces. Confirm actual bores after refit.
for side,x,y in [('rh',.36455,.231),('lh',-.45145,.254)]:
 assert not hits(load(side+'-mount','integral_rear_foot'),(x,y,.43),(0,0,1),.15),('blocked rear bracket foot',side)
 assert not hits(load(side+'-mount','integral_folded_leg'),(x,y,.43),(0,0,1),.056 if side=='rh' else .043),('blocked rear bracket leg clearance',side)
 name='body-front/radiator-side-rh' if side=='rh' else 'body-front/radiator-side-extension-lh'
 inst['probe']=existing[name];q=load('probe')
 assert not hits(q,(x,y,.43),(0,0,1),.10),('blocked existing support mounting hole',side)
 assert hits(q,(x+.007,y,.43),(0,0,1),.10),('missing support sheet',side)
 del inst['probe']
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_HEADLAMP_GEOMETRY_PASS: handed hollow housings, three lamp apertures per side, pierced mounts, real reflector and lens, distinct auxiliary sockets and nonempty models')
