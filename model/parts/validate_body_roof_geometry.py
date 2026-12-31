"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_roof_frame')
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




CX=-.10345
q=load('panel')
for x,z in [(CX,-1.3),(CX,-2.1),(CX,-2.9),(CX+.62,-1.8),(CX-.62,-1.8)]:
 assert hits(q,(x,1.30,z),(0,-1,0),.25),('missing normal-roof skin',x,z)
# Measured virtual crown: center is higher than both edges.
def hit_y(x,z):
 p=hits(q,(x,1.30,z),(0,-1,0),.25)[0][1];return p.z
assert hit_y(CX,-2.1)>hit_y(CX+.6,-2.1)+.02
def z_front(t):return -.1011*10-.065*t*t
def z_rear(t):return -3.129+.023*t*t
for n,zz,holes in [('windshield-header',None,(-.59,.59)),('brace-one',-1.51,(-.61,.61)),('brace-two',-1.94,(-.61,.61)),('back-opening-header',None,(-.602,.602))]:
 q=load(n)
 for dx in holes:
  x=CX+dx;z=zz if zz is not None else z_front(dx/.668)-.05 if n=='windshield-header' else z_rear(dx/.668)+.052
  assert not hits(q,(x,1.28,z),(0,-1,0),.25),('blocked roof attachment bore',n,dx)
  assert hits(q,(x-.012,1.28,z),(0,-1,0),.25),('missing bow material',n,dx)
# Each brace has an actual central pierced service opening; the web remains.
for n,z in [('brace-one',-1.51),('brace-two',-1.94),('brace-three',-2.37),('brace-four',-2.78)]:
 q=load(n);assert not hits(q,(CX,1.28,z),(0,-1,0),.25),('blocked brace opening',n)
 assert hits(q,(CX+.035,1.28,z),(0,-1,0),.25),('missing brace web',n)
for name in inst:
 q=load(name)
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_ROOF_GEOMETRY_PASS: crowned solid roof, true brace apertures and fastener bores, nonempty imports')
