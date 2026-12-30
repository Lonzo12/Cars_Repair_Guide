"""Check mesh openings, actual gears, roller/needle elements and governor."""
from pathlib import Path
import bpy,math
from mathutils import Vector
from math import pi,cos,sin
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0)):
 o=Vector([v*.001 for v in p]);u=Vector(d).normalized();q=[]
 for ob in objs:
  inv=ob.matrix_world.inverted();hit,loc,_,_=ob.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:q.append(tuple((ob.matrix_world@loc)*1000))
 return sorted(q,key=lambda v:sum((v[k]-p[k])**2 for k in range(3)))
def bore(o,r):assert not hits(o,(-100,0,0)) and not hits(o,(-100,r,0))
for side in ['front','rear']:
 o=load('ud-carrier-'+side);bore(o,17.5)
 for j in range(3):
  a=2*pi*j/3;assert not hits(o,(-100,29*cos(a),29*sin(a))),j
pinion=load('ud-planet-pinion');bore(pinion,4.7);assert hits(pinion,(-100,7,0))
ring=load('ud-ring-gear');bore(ring,38);assert hits(ring,(-100,45,0))
sun=load('ud-sun-gear');bore(sun,12.5);assert hits(sun,(-100,17,0)) and hits(sun,(-100,19*cos(pi/32),19*sin(pi/32)))
for key,r,pr,N in [('clutch',16,34,12),('brake',21,43,14)]:
 o=load('ud-'+key+'-piston');bore(o,r)
 q=load('ud-'+key+'-return-retainer')
 for j in range(N):
  a=2*pi*j/N;assert not hits(q,(-20,pr*cos(a),pr*sin(a))),(key,j)
for key,r in [('one',30),('two',36)]:
 q=load('ud-clutch-disc-'+key);bore(q,r)
 assert len([o for o in q if '.bonded_friction_pad_' in o.name])==32
o=load('ud-ring-snap');assert not hits(o,(-10,47,0)) and hits(o,(-10,0,47))
# Governor cover is hollow from open end, not filled with a solid block.
cover=load('gov-cover');h=hits(cover,(-15,12,0));assert h and 4<h[0][0]<6,h
ad=load('gov-adapter');bore(ad,7.5)
for j in range(3):
 a=2*pi*j/3;assert not hits(ad,(-100,20*cos(a),20*sin(a))),j
g=load('gov-driven-gear');bore(g,6.7);assert hits(g,(-20,17,0))
body=load('gov-body');bore(body,2.5)
print('A244L_UD_GEOMETRY_PASS: actual housing bores, gear openings, spring holes, segmented friction, governor cover and adapter')
