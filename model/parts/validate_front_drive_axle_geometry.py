"""Check actual voids in the original educational geometry, not fitment."""
from pathlib import Path
import bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent
AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(AS/('front-axle-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d,limit=9999):
 start=Vector(p)*.001;u=Vector(d).normalized();q=[]
 for o in objs:
  inv=o.matrix_world.inverted()
  hit,loc,_,_=o.ray_cast(inv@start,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@loc
   if (w-start).length*1000<limit:q.append(tuple(w*1000))
 return sorted(q,key=lambda w:sum((x-y)**2 for x,y in zip(p,w)))
# Open cup mouth and deep tracks: a ray into the lobed groove reaches the
# back, while an angle between the lobes hits the lip near the entry.
o=load('inner-tulip')
for a in [0,2*math.pi/3,4*math.pi/3]:
 h=hits(o,(76,-28*math.sin(a),28*math.cos(a)),(-1,0,0))
 assert h and h[0][0]<20,(a,h)
 h=hits(o,(76,-28*math.sin(a+math.pi/3),28*math.cos(a+math.pi/3)),(-1,0,0))
 assert h and h[0][0]>55,(a,h)
h=hits(load('outer-housing'),(-50,0,0),(1,0,0));assert h and h[0][0]>15,h
for n,axis,wall in [('inner-boot',(1,0,0),(0,0,34)),('outer-boot',(1,0,0),(0,0,37)),('outer-star',(1,0,0),(0,0,15)),('tripod-star',(1,0,0),(0,0,15)),('dynamic-damper',(1,0,0),(0,0,19)),('tripod-roller',(0,0,1),(12,0,0)),('tripod-needle-cage',(0,0,1),(9,0,0))]:
 q=load(n);p=tuple(-150*x for x in axis)
 assert not hits(q,p,axis),(n,'central opening blocked')
 assert hits(q,tuple(x+y for x,y in zip(p,wall)),axis),(n,'wall missing')
q=load('outer-cage')
assert not hits(q,(-40,0,0),(1,0,0))
for j in range(6):
 a=math.tau*j/6;direction=(0,-math.sin(a),math.cos(a))
 assert not hits(q,(0,0,0),direction,35),(j,'cage window closed')
 b=a+math.pi/6
 assert hits(q,(0,0,0),(0,-math.sin(b),math.cos(b)),35),(j,'cage bridge missing')
print('FRONT_AXLE_GEOMETRY_PASS: three actual inner tracks, open joint bowls, six cage windows, hollow boots/bores and damper')
