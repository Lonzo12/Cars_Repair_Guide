"""Open stamped floor and actual service holes, not structural validation."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_floor_structure')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(name):
 i=inst[name];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']));x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 return [(o,C@T@C.inverted()@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH']
def ray(obs,x,z):
 p=C@Vector((-0.10345+x/1000,1,z/1000));d=C.to_3x3()@Vector((0,-1,0));hits=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok:hits.append((C.inverted()@M@b).y*1000)
 return max(hits) if hits else None
q=load('front-pan')
for x,z in [(408,-845),(-400,-1210),(400,-1210),(-400,-1370),(400,-1370)]:assert ray(q,x,z) is None,('front opening blocked',x,z)
assert ray(q,0,-1250)>ray(q,205,-1250)+20,'tunnel not raised'
q=load('center-pan')
assert ray(q,3.45,-2320) is None,'pump access opening blocked'
assert 65<ray(q,96,-2320)<77,'hatch seal seat not recessed'
assert ray(q,230,-2320)>130,'center panel not stepped'
q=load('rear-pan')
assert ray(q,0,-3075) is None,'spare clamp mounting hole blocked'
a=ray(q,100,-3075);b=ray(q,365,-3075);assert a<100 and b>220 and b-a>120,('spare depression not present',a,b)
for side,s in [('lh',-1),('rh',1)]:
 q=load('rear-side-'+side);assert ray(q,s*515,-2875) is None,('rear shock opening blocked',side)
print('BODY_FLOOR_GEOMETRY_PASS: actual open cable and drain holes, raised tunnel, recessed fuel access, recessed spare well and rear strut apertures')
