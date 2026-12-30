"""Mesh opening checks for provisional brake fittings, not repair specs."""
from pathlib import Path
import bpy
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(name):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/(name+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(q,p,d,limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in q:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
q=load('brake-lines-pressure-valve')
for y in (-12,12):assert not hits(q,(0,y,35),(0,0,-1),19),y
for s in (-1,1):assert not hits(q,(s*35,0,-4),(-s,0,0),22),s
for y in (-28,28):assert not hits(q,(0,y,12),(0,0,-1),30),y
q=load('brake-lines-flare-nut');assert not hits(q,(-20,0,0),(1,0,0))
q=load('brake-lines-banjo-washer');assert not hits(q,(0,0,-10),(0,0,1))
for s,sg in [('lh',-1),('rh',1)]:
 q=load('front-brake-body-'+s);assert not hits(q,(-100,sg*10,-10),(1,0,0),30),s
q=load('brake-lines-clip-double');assert not hits(q,(0,0,-10),(0,0,1))
for n in ('front-union-1','front-union-2'):
 q=load('brake-lines-'+n);assert not hits(q,(-18,0,0),(1,0,0))
print('BRAKE_LINE_FITTINGS_GEOMETRY_PASS: open four valve sockets, bolt holes, banjo washer and new caliper inlet, hollow unions; no hydraulic verification')
