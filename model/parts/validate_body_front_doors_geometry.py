"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_doors')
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






cx=-.10345
for side,sg in [('rh',1),('lh',-1)]:
 q=load('inner-'+side)
 for yy,zz in [(.378,-.930),(.383,-1.265),(.510,-.810),(.505,-1.100),(.510,-1.350)]:assert not hits(q,(cx+sg*.70,yy,zz),(sg,0,0),.15),('blocked inner service hole',side,yy,zz)
 for yy,zz in [(.378,-1.085),(.55,-1.05),(.25,-1.2)]:assert hits(q,(cx+sg*.70,yy,zz),(sg,0,0),.15),('missing material around service aperture',side,yy,zz)
 q=load('outer-'+side)
 for yy,zz in [(.378,-.930),(.383,-1.265),(.51,-1.1)]:assert hits(q,(cx+sg*.70,yy,zz),(sg,0,0),.20),('missing outer skin',side,yy,zz)
 q=load('intrusion-beam-'+side)
 assert hits(q,(cx+sg*.70,.374,-1.0),(sg,0,0),.16),('missing intrusion tube wall',side)
 q=load('window-frame-'+side)
 for yy,zz in [(.72,-1.05),(.90,-1.15),(1.04,-1.25)]:assert not hits(q,(cx+sg*.60,yy,zz),(sg,0,0),.30),('blocked window aperture',side,yy,zz)
 assert hits(q,(cx+sg*.60,1.087,-1.27),(sg,0,0),.20),('missing roof window rail',side)
 assert hits(q,(cx+sg*.60,.606,-1.1),(sg,0,0),.30),('missing bottom window rail',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_FRONT_DOORS_GEOMETRY_PASS: independent actual open service apertures, real open window frame, continuous outer skins, nonempty handed meshes')
