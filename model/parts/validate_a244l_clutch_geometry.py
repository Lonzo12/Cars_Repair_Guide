"""Mesh-level openings, coil, friction segments, tooth and band checks."""
from pathlib import Path
import bpy, math
from mathutils import Vector
from math import sin,cos,pi
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-clutch-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0)):
 o=Vector([x*.001 for x in p]);u=Vector(d).normalized();out=[]
 for obj in objs:
  inv=obj.matrix_world.inverted();hit,loc,_,_=obj.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:out.append(tuple(1000*v for v in obj.matrix_world@loc))
 return sorted(out,key=lambda q:sum((q[k]-p[k])**2 for k in range(3)))
def bounds(objs):
 v=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box];return [(1000*min(x[i] for x in v),1000*max(x[i] for x in v)) for i in range(3)]
shaft=load('input-shaft');b=bounds(shaft);assert b[0][0]<-238 and b[0][1]>-63
# The forward cup is genuinely open at its mouth and has a rear web.
hit=hits(shaft,(-225,70,0));assert hit and -185<hit[0][0]<-175,hit
drum=load('direct-drum')
assert not hits(drum,(-55,0,0))
hit=hits(drum,(-55,60,0));assert hit and -9<hit[0][0]<0,hit
for group,r,p,rp,N in [('forward',19,49,67,12),('direct',23,56,73,14),('second',38,68,83,16)]:
 o=load(group+'-piston');assert not hits(o,(-25,0,0)) and not hits(o,(-25,r,0)) and hits(o,(-25,p,0))
 fr=load(group+'-friction');assert len([s for s in fr if '.bonded_friction_pad_' in s.name])==32
 assert not hits(fr,(-10,0,0)) and hits(fr,(-10,rp,0))
 st=load(group+'-steel');assert not hits(st,(-10,0,0)) and hits(st,(-10,rp,0))
 ret=load(group+'-return-retainer')
 for j in range(N):
  a=2*pi*j/N;assert not hits(ret,(-10,p*cos(a),p*sin(a))),(group,j)
 sp=load(group+'-return-spring')
 assert not hits(sp,(-20,0,0)) and hits(sp,(-20,3 if group!='second' else 2.7,0))
snap=load('forward-flange-snap');assert not hits(snap,(-10,85,0)) and hits(snap,(-10,0,85))
band=load('band');assert not hits(band,(-30,99.5,0)) and hits(band,(-30,-99.5,0))
sun=load('sun-gear');assert not hits(sun,(-100,0,0)) and not hits(sun,(-100,13,0)) and hits(sun,(-100,24,0))
cushion=load('direct-cushion');assert bounds(cushion)[0][1]-bounds(cushion)[0][0]>1.9
print('A244L_CLUTCH_GEOMETRY_PASS: open drums and pistons, friction pads, spring retainer bores, split snap, band gap, sun gear and waved plate')
