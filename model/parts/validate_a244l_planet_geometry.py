"""Check actual planetary openings, individual gears and reverse brake."""
from pathlib import Path
import math,bpy
from mathutils import Vector
from math import sin,cos,pi
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-planet-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0)):
 o=Vector([v*.001 for v in p]);u=Vector(d).normalized();q=[]
 for k in objs:
  inv=k.matrix_world.inverted();hit,loc,_,_=k.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:q.append(tuple((k.matrix_world@loc)*1000))
 return q
def bore(o,r):
 assert not hits(o,(-100,0,0)) and not hits(o,(-100,r,0))
def bounds(o):
 vs=[k.matrix_world@Vector(p) for k in o for p in k.bound_box];return [1000*(max(v[i] for v in vs)-min(v[i] for v in vs)) for i in range(3)]
for key in ('front','rear'):
 for side in ('front','rear'):
  o=load(key+'-carrier-'+side);bore(o,23)
  for j in range(3):
   a=2*pi*j/3;assert not hits(o,(-100,37.5*cos(a),37.5*sin(a))),(key,side,j)
  assert hits(o,(-100,46,0))
 gear=load(key+'-gear');bore(gear,6);assert hits(gear,(-100,9,0))
 ring=load(key+'-ring-gear');bore(ring,49.5);assert hits(ring,(-100,59,0))
 flange=load(key+'-ring-flange');bore(flange,23);assert hits(flange,(-100,45,0))
 cage=load(key+'-needle-cage');bore(cage,5.1);assert len(cage)==14
 rod=load(key+'-needle-roller');d=bounds(rod);assert d[0]>17 and abs(d[1]-.76)<.05
rev=load('reverse-piston');bore(rev,39);assert hits(rev,(-100,68,0))
ret=load('reverse-return-retainer')
for j in range(18):
 a=2*pi*j/18;assert not hits(ret,(-20,68*cos(a),68*sin(a))),j
fr=load('reverse-friction');bore(fr,64);assert len([o for o in fr if '.bonded_friction_pad_' in o.name])==32
st=load('reverse-steel');bore(st,67)
snap=load('oneway-two-snap');assert not hits(snap,(-10,60,0)) and hits(snap,(-10,0,60))
ball=load('counter-ball');d=bounds(ball);assert all(abs(v-5.4)<.03 for v in d)
assert len(ball[0].data.polygons)>500
counter=load('counter-driven-gear');bore(counter,14.5);assert hits(counter,(-100,26,0))
print('A244L_PLANET_GEOMETRY_PASS: true pin bores, open planetary rings, needles, reverse spring holes, spherical bearing ball')
