"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_rear_quarter')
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
 x=-.10345+sg*.98;direction=(-sg,0,0)
 q=load('panel-'+side)
 assert not hits(q,(x,.850,-2.940),direction,.35),('blocked quarter window',side)
 assert hits(q,(x,.850,-2.585),direction,.35),('missing rear door C frame',side)
 assert not hits(q,(x,.14,-2.7196),direction,.35),('blocked rear wheel opening',side)
 assert hits(q,(x,.365,-2.7196),direction,.35),('missing wheel arch crown',side)
 q=load('glass-'+side);assert hits(q,(x,.850,-2.940),direction,.35),('missing curved glass',side)
 import struct
 f=(P/parts[inst['glass-'+side]['partId']]['asset']).read_bytes();n=struct.unpack_from('<I',f,12)[0];j=json.loads(f[20:20+n]);assert any(m.get('alphaMode')=='BLEND' for m in j['materials'])
 q=load('wheelhouse-outer-'+side)
 # Real radial crown and open wheel cavity.
 assert hits(q,(-.10345+sg*.755,.45,-2.7196),(0,-1,0),.26),('missing wheelhouse curved crown',side)
 assert not hits(q,(-.10345+sg*.755,.10,-2.7196),(0,-1,0),.25),('wheelhouse obstructs cavity',side)
q=load('panel-lh');assert not hits(q,(-1.10,.485,-2.58),(1,0,0),.28),'blocked fuel opening'
q=load('fuel-lid');assert hits(q,(-1.10,.485,-2.58),(1,0,0),.28),'missing fuel lid'
for name in inst:
 q=load(name)
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_QUARTER_GEOMETRY_PASS: real window and wheel openings, wheelhouse crown, transparent glass and actual fuel door aperture')
