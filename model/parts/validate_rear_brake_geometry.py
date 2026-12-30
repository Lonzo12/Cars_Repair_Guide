"""Physical openings in the illustrative geometry, not measured repair tolerances."""
from pathlib import Path
import sys,bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('rear-brake-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
for side,sg in [('lh',-1),('rh',1)]:
 q=load('backing-'+side)
 for y,z in [(0,0),(-34,-36),(-34,36),(34,-36),(34,36),(-79,0),(79,0),(-18,76),(18,76)]:
  assert not hits(q,(-15,y,z)),(side,y,z)
 q=load('cylinder-'+side)
 assert not hits(q,(0,-40,0),(0,1,0)),side
 for y,z in [(sg*6,-5),(-sg*6,7)]:
  assert not hits(q,(-25,y,z),limit=22),(side,y,z)
 q=load('auto-lever-'+side)
 assert not hits(q,(-8,-sg*55,51)),side
 q=load('abs-sensor-'+side)
 assert not hits(q,(-12,0,3),(0,0,1),20),side
for n in ('piston-cup','dust-boot','cylinder-spring'):
 assert not hits(load(n),(0,-40,0),(0,1,0)),n
assert not hits(load('bleeder'),(-20,0,0))
assert not hits(load('hold-cup'),(0,0,-10),(0,0,1))
assert not hits(load('adjuster-receiver'),(0,45,0),(0,-1,0),39)
for n in ('shoe-front','shoe-rear'):
 q=load(n);lining=next(o for o in q if 'bonded_friction' in o.name)
 coords=[lining.matrix_world@v.co for v in lining.data.vertices]
 assert 99<max(math.hypot(v.y,v.z)*1000 for v in coords)<100
 assert 5.5<min(v.x*1000 for v in coords)<5.7 and 38.5<max(v.x*1000 for v in coords)<38.7
print('REAR_BRAKE_GEOMETRY_PASS: backing and cylinder bores, open hydraulic/bleeder channels, pin/adjuster seats, sensor mount and friction radius')
