"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_side_outer')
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



# Check pierced holes through the outward-facing formed panels and surviving material.
for side,sg in [('rh',1),('lh',-1)]:
 x=-.10345+sg*.91;d=(-sg,0,0)
 q=load('rocker-'+side)
 for y,z in [(.115,-.900),(.121,-1.450),(.135,-2.020),(.157,-2.320)]:
  assert not hits(q,(x,y,z),d,.22),('blocked rocker drain',side,y,z)
 assert hits(q,(x,.151,-1.20),d,.22),('missing rocker skin',side)
 q=load('a-pillar-'+side)
 assert not hits(q,(x,.32,-.630),d,.22),('blocked hinge post bore',side)
 assert hits(q,(x,.32,-.648),d,.22),('missing hinge post',side)
 q=load('b-pillar-'+side)
 assert not hits(q,(x,.415,-1.510),d,.22),('blocked middle post bore',side)
 assert hits(q,(x,.415,-1.531),d,.22),('missing middle post',side)
 q=load('roof-rail-'+side)
 assert not hits(q,(x,1.144,-1.830),d,.32),('blocked roof rail aperture',side)
 assert hits(q,(x,1.144,-1.85),d,.32),('missing roof rail skin',side)
# Verify each asset contains genuine imported triangles and finite vertices.
for name in inst:
 q=load(name)
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SIDE_GEOMETRY_PASS: pierced rocker, hinge and center posts, roof rail and all model imports')
