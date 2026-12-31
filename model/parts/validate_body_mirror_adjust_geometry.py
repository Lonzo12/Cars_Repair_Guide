"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_mirror_adjusters')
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





data=json.loads((P/'model/parts/front_mirror_adjuster_positions.json').read_text())['datum'];mx,my,mz=data['center']
def local_ray(name,p,d,limit=.1):
 q=load(name);T=matrix(inst[name]);p=T@Vector([x*.001 for x in p]);d=T.to_3x3()@Vector(d)
 result=hits(q,p,d,limit)
 return [(n,(v-C@p).length) for n,v in result]
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,d):return (cx+sg*(mx+x)*.001,(my+y)*.001,(mz+d)*.001)
 def forward(q,x,y,d=0,limit=.1):return hits(q,at(x,y,d),(0,0,1),limit)
 q=load('case-'+side)
 assert not forward(q,0,0,0,.030),('case cavity blocked',side)
 assert forward(q,0,0,0,.042),('case base missing',side)
 for x,y in data['gears']:assert not forward(q,x,y),('front link aperture blocked',side,x,y)
 q=load('cover-'+side);assert not forward(q,0,0),('central pivot hole obstructed',side)
 for x,y in data['gears']:assert not forward(q,x,y),('rear link aperture obstructed',side,x,y)
 for x,y,*_ in data['supports']:assert not forward(q,x,y),('cover screw hole obstructed',side,x,y)
 q=load('cradle-'+side);foot=[]
 for x,y,*_ in data['supports']:
  assert not forward(q,x,y),('cradle through bore closed',side,x,y)
  h=hits(q,at(x+2.15,y,80),(0,0,-1),.055);assert h,('support far end missing',side,x,y)
  foot.append(max((-p.y*1000)-mz for n,p in h))
 q=load('existing-shell-'+side)
 for j,(x,y,*_) in enumerate(data['supports']):
  h=forward(q,x+2.15,y,38,.05);assert h,('inner shell surface missing',side,x,y)
  d=(-h[0][1].y*1000)-mz
  assert -.15<d-foot[j]<3.1,('support not near shell',side,j,foot[j],d)
 for j in range(2):
  # A real shaft passage across can, caps, bearings, armature and worm.
  for kind in ('motor-can','front-plate','rear-cap','front-bearing','rear-bearing','core','commutator','worm'):
   assert not local_ray(kind+str(j)+'-'+side,(0,-20,0),(0,1,0),.065),('motor axial passage obstructed',side,kind,j)
  assert local_ray('motor-can'+str(j)+'-'+side,(5.5,-20,0),(0,1,0),.05),('motor can wall absent',side,j)
  assert local_ray('shaft'+str(j)+'-'+side,(0,-20,0),(0,1,0),.065),('solid shaft absent',side,j)
  assert local_ray('worm'+str(j)+'-'+side,(0,0,6),(0,0,-1),.01),('worm body absent',side,j)
  # Check actual radial variation of the 32 volumetric wheel teeth.
  name='wheel'+str(j)+'-'+side
  a=local_ray(name,(12,0,0),(-1,0,0),.009)
  angle=2*math.pi/128
  b=local_ray(name,(12*math.cos(angle),12*math.sin(angle),0),(-math.cos(angle),-math.sin(angle),0),.009)
  assert a and b and .00055<abs(a[0][1]-b[0][1])<.00085,('gear teeth are not volumetric',side,j,a,b)
  assert not local_ray(name,(0,0,-5),(0,0,1),.015),('wheel bore closed',side,j)
  for kind in ('receiver','bellows','thrust'):
   assert not local_ray(kind+str(j)+'-'+side,(0,0,-6),(0,0,1),.02),('link annular passage obstructed',side,kind,j)
  assert local_ray('link'+str(j)+'-'+side,(0,0,-15),(0,0,1),.05),('solid articulated lead missing',side,j)
 assert not local_ray('central-socket-'+side,(0,0,-7),(0,0,1),.023),('ball socket central opening missing',side)
 assert local_ray('central-ball-'+side,(0,0,-8),(0,0,1),.023),('central spherical ball absent',side)
 q=load('connector-'+side)
 for x in (14.5,17,19.5):assert not forward(q,x,-18,34,.015),('connector blade aperture closed',side,x)
 for j,x in enumerate((14.5,17,19.5)):assert forward(load('connector-blade'+str(j)+'-'+side),x,-18,34,.015)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_MIRROR_ADJUST_GEOMETRY_PASS: four motor passages, real wheel teeth, shafts, link bores, connector apertures, three support posts and shell cradle proximity')
