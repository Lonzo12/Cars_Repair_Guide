"""Check actual mesh openings and approximate coaxial assembly datums."""
from pathlib import Path
import bpy, math, json
from mathutils import Vector
from math import cos,sin,pi
P=Path(__file__).resolve().parent
AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(name):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-'+name+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def ray(objs,origin,direction=(1,0,0)):
 o=Vector([v*.001 for v in origin]);d=Vector(direction)
 for obj in objs:
  inv=obj.matrix_world.inverted()
  if obj.ray_cast(inv@o,(inv.to_3x3()@d).normalized())[0]: return True
 return False
def bounds(objs):
 v=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
 return [(1000*min(x[i] for x in v),1000*max(x[i] for x in v)) for i in range(3)]
def radial(x,r,a):return (x,r*cos(a),r*sin(a))
def pattern(objs,r,N,phase=0):
 for i in range(N):
  a=phase+2*pi*i/N
  assert not ray(objs,radial(-500,r,a)),(r,i,'blocked mounting bore')
# through bores must be actual empty geometry, not decals.
plate=load('drive-plate')
assert not ray(plate,(-500,0,0))
pattern(plate,31,6);pattern(plate,76,6,pi/6);pattern(plate,106,6,pi/6)
assert ray(plate,(-500,50,0)) and ray(plate,(-500,120,0))
for nm in ('drive-front-spacer','drive-rear-spacer'):
 o=load(nm);assert not ray(o,(-500,0,0));pattern(o,31,6)
 assert ray(o,(-500,20,0))
ring=load('starter-ring-gear');assert not ray(ring,(-500,0,0)); assert ray(ring,(-500,130,0))
# tooth ring radial outer bound includes real teeth.
b=bounds(ring)
assert abs(b[1][1]-136.2)<.3 and abs(b[1][0]+136.2)<.3
for nm,r in [('converter-front-cover',12),('converter-rear-cover',19),('converter-pump-hub',15),('converter-turbine-hub',10),('front-pump-body',18),('front-pump-drive-gear',18),('front-pump-driven-gear',32),('front-pump-stator-shaft',10)]:
 o=load(nm);assert not ray(o,(-500,0,0)),nm
 assert not ray(o,(-500,r,0)),nm
 if nm=='front-pump-body':pattern(o,100,7)
 if nm=='front-pump-stator-shaft':pattern(o,89,8)
pad=load('converter-pad');assert not ray(pad,(-500,0,0));assert ray(pad,(-500,8,0))
# Modelled pump hub physically reaches the gear region; stator shaft reaches
# one-way clutch region. This verifies illustrative interfaces, not OEM fit.
hub=bounds(load('converter-pump-hub'))
gear=bounds(load('front-pump-drive-gear'))
shaft=bounds(load('front-pump-stator-shaft'))
assert hub[0][0]<gear[0][0] and hub[0][1]>gear[0][1],(hub,gear)
assert shaft[0][1]>-70 and shaft[0][0]<-165,shaft
seal=load('front-pump-seal-ring');assert not ray(seal,(-30,14.5,0));assert ray(seal,(-30,0,14.5))
for nm in ['impeller-vane','turbine-vane','stator-vane']:
 o=load(nm);b=bounds(o);assert all(a[1]>a[0] for a in b)
 assert sum(len(x.data.polygons) for x in o)>200
print('A244L_CONVERTER_GEOMETRY_PASS: through-bores, six patterns, open tooth ring, hub overlap, split seal, curved blade meshes')
