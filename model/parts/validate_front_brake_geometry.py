"""Validate actual openings/part geometry of educational brake meshes."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('front-brake-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d,limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append(tuple(w*1000))
 return sorted(out,key=lambda w:sum((x-y)**2 for x,y in zip(p,w)))
def dim(q):
 p=[o.matrix_world@Vector(v) for o in q for v in o.bound_box]
 return [round((max(v[i] for v in p)-min(v[i] for v in p))*1000,3) for i in range(3)]
for side in ('lh','rh'):
 q=load('body-'+side)
 # actual open cylinder recess, back wall only.
 h=hits(q,(15,0,0),(-1,0,0));assert h and h[0][0]<-70,(side,h)
 # actual guide bores through the integral ears
 for j,y in enumerate((-62,62),1):
  ear=[o for o in q if 'integral_slide_ear_'+str(j) in o.name]
  assert ear and not hits(ear,(0,y,3),(-1,0,0)),(side,j)
 q=load('dust-shield-'+side)
 # central opening, open caliper sector, actual three mounting bores
 assert not hits(q,(-20,0,0),(1,0,0))
 assert not hits(q,(-20,0,90),(1,0,0))
 assert hits(q,(-20,0,-90),(1,0,0))
 for a in (1.4,math.pi,4.88):
  assert not hits(q,(-20,49*math.sin(a),49*math.cos(a)),(1,0,0)),(side,a)
q=load('piston');assert abs(dim(q)[1]-51)<.01 and abs(dim(q)[2]-51)<.01
h=hits(q,(40,0,0),(-1,0,0));assert h and h[0][0]<-10,h
q=load('pad');h=hits(q,(20,0,0),(-1,0,0));s=hits(q,(20,10,0),(-1,0,0))
assert h and s and h[0][0]+3<s[0][0],(h,s)
for n in ('piston-pressure-seal','piston-dust-boot','piston-boot-ring','slide-bush-one','slide-bush-two','slide-dust-boot'):
 q=load(n);assert not hits(q,(-70,0,0),(1,0,0)),n
q=load('carrier');b=[o for o in q if 'integral_mounting_base' in o.name]
for y in (-25,25):assert not hits(b,(-65,y,-52),(1,0,0)),y
q=load('bleeder');assert not hits(q,(0,0,-25),(0,0,1)),'bleeder axial lumen blocked'
print('FRONT_BRAKE_GEOMETRY_PASS: open piston cup/cylinders, actual guide and carrier bores, hollow boots, pad relief groove, open shield sectors/holes and bleeder')
