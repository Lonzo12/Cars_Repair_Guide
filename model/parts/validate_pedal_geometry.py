"""Through-opening and visual assembly checks; no pedal performance claimed."""
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('pedal-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(q,p,d,limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in q:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
q=load('brake-arm')
assert not hits(q,(-25,0,0),(1,0,0))
assert not hits(q,(-15,0,-90),(1,0,0))
q=load('brake-support')
for x in (-37,37):
 for z in (-127,-53):assert not hits(q,(x,-65,z),(0,1,0),24),(x,z)
assert not hits(q,(0,-65,-90),(0,1,0),25)
assert not hits(q,(-27,0,0),(1,0,0))
q=load('clevis-pin')
assert not hits(q,(-13,0,-8),(0,0,1)), 'retainer pin cross hole'
for n in ('brake-pivot-bush','brake-pivot-collar','parking-pivot-bush'):assert not hits(load(n),(-30,0,0),(1,0,0)),n
q=load('parking-arm');assert not hits(q,(-22,0,0),(1,0,0))
q=load('parking-bracket');assert not hits(q,(-27,0,0),(1,0,0))
for x,z in [(-26,-38),(26,-38),(0,35)]:assert not hits(q,(x,-50,z),(0,1,0),12),(x,z)
q=load('accelerator-support');assert not hits(q,(-25,0,0),(1,0,0))
q=load('accelerator-clip');assert not hits(q,(-4,0,0),(1,0,0))
print('PEDAL_GEOMETRY_PASS: real clevis/pivot apertures, bracket openings, bushes and pedal holes; no functional validation')
