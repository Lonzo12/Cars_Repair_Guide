"""Approximate front speed sensor mounting and openings; not measured fit."""
from pathlib import Path
from math import pi,sin,cos
import bpy
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(name):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/(name+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d,limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
q=load('abs-modulator-front-reluctor')
assert not hits(q,(-20,0,0),(1,0,0))
assert sum('integral_reluctor_tooth' in o.name for o in q)==48
for side,sg in [('lh',-1),('rh',1)]:
 R=Matrix.Rotation(-sg*pi*55/180,3,'X');d=R@Vector((0,0,-1))
 q=load('front-hub-knuckle-'+side);mount=[o for o in q if 'integral_abs_sensor_mount' in o.name and 'web' not in o.name];assert len(mount)==1
 web=next(o for o in q if 'integral_abs_sensor_mount_web' in o.name)
 def bvh(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 w=bvh(web);assert w.overlap(bvh(mount[0])),(side,'mount to web')
 assert any(w.overlap(bvh(o)) for o in q if 'integral_abs_sensor_mount' not in o.name),(side,'web to knuckle')
 for x in (-48,-35):assert not hits(mount,R@Vector((x,0,80)),d,30),(side,x)
 q=load('abs-modulator-front-sensor-'+side);tab=[o for o in q if 'integral_mounting_tab' in o.name];assert len(tab)==1
 assert not hits(tab,R@Vector((13,0,80)),d,30),side
 assert any('integral_cable' in o.name for o in q)
print('FRONT_ABS_GEOMETRY_PASS: open 48-tooth representative reluctor, handed sensor and cast mount through holes; no actual air-gap specification')
