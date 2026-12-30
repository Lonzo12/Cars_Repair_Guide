"""Ray and dimension checks of actual illustrative mesh voids; not fitment."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n,prefix='front-hub-'):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/(prefix+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append(tuple(w*1000))
 return out
def dims(objs):
 p=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
 return [round((max(v[i] for v in p)-min(v[i] for v in p))*1000,3) for i in range(3)]
h=load('flange');assert not hits(h,(-70,0,0))
for j in range(4):
 a=j*math.pi/2;assert not hits(h,(-70,-50*math.sin(a),50*math.cos(a)))
assert hits(h,(-70,-30,0))
r=load('bearing-outer-race');assert dims(r)==[33.0,71.0,71.0],dims(r);assert not hits(r,(-30,0,0)) and hits(r,(-30,34,0))
r=load('bearing-inner-race');assert not hits(r,(-30,18.9,0)) and hits(r,(-30,20.1,0))
r=load('bearing-cage')
for j in range(14):
 a=j*math.tau/14;assert not hits(r,(0,0,0),(0,-math.sin(a),math.cos(a)),32),(j,'window')
 b=(j+.5)*math.tau/14;assert hits(r,(0,0,0),(0,-math.sin(b),math.cos(b)),32),(j,'bridge')
d=load('vented-disc');assert dims(d)==[43.0,254.0,254.0],dims(d);assert not hits(d,(-60,0,0))
for j in range(4):
 a=j*math.pi/2;assert not hits(d,(-60,-50*math.sin(a),50*math.cos(a)))
# Through an actual vent cavity at the centre of the 6 mm air gap.
open_count=0;blocked_count=0
for j in range(128):
 a=j*math.tau/128;u=(0,-math.sin(a),math.cos(a));p=(-34,130*u[1],130*u[2])
 if hits(d,p,(0,-u[1],-u[2]),54):blocked_count+=1
 else:open_count+=1
assert open_count>16 and blocked_count>16,(open_count,blocked_count)
for side in ('lh','rh'):
 k=load('knuckle-'+side);assert not hits(k,(-60,0,0))
 for z in (63,84):assert not hits(k,(-60,0,z)),(side,z)
 sg=1 if side=='rh' else -1
 for y,z in [(-47,28),(-48,-22)]:assert not hits(k,(-60,sg*y,z)),(side,y,z)
 assert hits(k,(-60,0,43))
p=load('outer-housing','front-axle-');assert not hits(p,(79,-25,0),(0,1,0)), 'cotter cross-bore blocked'
print('FRONT_HUB_GEOMETRY_PASS: 38/71 mm bearing, four stud bores, real cage windows, 254x18x43 rotor and open vents, handed knuckle bores, cotter cross-hole')
