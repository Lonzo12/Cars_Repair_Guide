"""Nominal dimensions and actual open geometry; not engineering verification."""
import bpy,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent/'public/parts/raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/('road-wheel-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hit(objs,p,d=(1,0,0),limit=1000):
 a=Vector(p)*.001;v=Vector(d).normalized()
 for o in objs:
  inv=o.matrix_world.inverted();ok,b,_,_=o.ray_cast(inv@a,(inv.to_3x3()@v).normalized())
  if ok and (o.matrix_world@b-a).length*1000<limit:return True
 return False
for n,OD,w in [('tyre-175-65r14',583.1,175),('spare-tyre-t115-70d14',516.6,115)]:
 obs=load(n)
 vs=[o.matrix_world@Vector(v) for o in obs for v in o.bound_box]
 dims=[(max(v[i] for v in vs)-min(v[i] for v in vs))*1000 for i in range(3)]
 assert abs(dims[1]-OD)<1 and abs(dims[2]-OD)<1 and abs(dims[0]-w)<4,(n,dims)
 assert not hit(obs,(-400,0,0)) and not hit(obs,(-400,150,0)),n
 assert hit(obs,(-400,OD/2-40,0)),n
 assert any('nominal_size_mark' in o.name for o in obs)
for n in ('steel-wheel-14x55','spare-steel-wheel-14x4','alloy-wheel-six-spoke','alloy-wheel-mesh'):
 obs=load(n);assert not hit(obs,(-200,0,0)),n
 for j in range(4):
  a=j*math.pi/2;assert not hit(obs,(-200,50*math.cos(a),50*math.sin(a))),('blocked lug',n,j)
 x=4*25.4/2-39-15 if 'spare' in n else 5.5*25.4/2-45-22
 hoop=[o for o in obs if 'integral_open_rim_hoop' in o.name]
 a=math.cos(math.pi/6);b=math.sin(math.pi/6);assert not hit(hoop,(x-25*a,167.5+25*b,0),(a,-b,0),50),('blocked angled valve bore',n)
q=load('lug-nut');assert not hit(q,(-30,0,0)), 'blocked nut'
q=load('valve-stem');assert not hit(q,(-40,0,0)), 'closed valve stem'
q=load('full-wheel-cap');assert not hit(q,(-60,128,0)), 'closed cap vent'
print('ROAD_WHEEL_GEOMETRY_PASS: nominal tyre diameters and width, open tyre cavity, four lug holes, valve bore, valve core cavity and real trim vent')
