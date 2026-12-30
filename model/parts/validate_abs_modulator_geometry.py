"""Checks the geometric openings in the educational ABS actuator."""
from pathlib import Path
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('abs-modulator-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return sorted(out,key=lambda r:sum((x-y)**2 for x,y in zip(p,r[1])))
q=load('block')
for x in (-22,0,22):
 for y in (-21,21):assert not hits(q,(x,y,50),(0,0,-1),18),(x,y)
for y in (-20,20):
 for z in (-24,0,24):assert not hits(q,(-50,y,z),(1,0,0),25),(y,z)
for x,y in [(-25,-23),(25,-23),(0,25)]:assert not hits(q,(x,y,-48),(0,0,1),14),(x,y)
for n in ('valve-sleeve','valve-coil','valve-seal','motor-core','motor-commutator','motor-bearing','motor-brush-holder','pump-eccentric'):assert not hits(load(n),(-30,0,0)),n
q=load('motor-shell');h=hits(q,(-20,0,0));assert h and 52<h[0][1][0]<58,h
q=load('mount-bracket')
for x,y in [(-25,-23),(25,-23),(0,25)]:assert not hits(q,(x,y,8),(0,0,-1),12),(x,y)
def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
plate=next(o for o in q if 'central_stamped_plate' in o.name);pt=bvh(plate)
legs=[o for o in q if 'bent_leg' in o.name];toes=[o for o in q if 'mounting_toe' in o.name]
assert len(legs)==len(toes)==3
for o in legs:
 b=bvh(o);assert b.overlap(pt),(o.name,'plate connection');assert any(b.overlap(bvh(t)) for t in toes),(o.name,'toe connection')
for n in ['mount-cushion','mount-spacer','body-nut']:assert not hits(load(n),(0,0,-15),(0,0,1)),n
assert not hits(load('bleeder'),(0,-20,0),(0,1,0))
print('ABS_MODULATOR_GEOMETRY_PASS: six top sockets, six valve bores, open solenoids, motor can and mount holes; not hydraulic verification')
