"""Real drum friction bore and rear hub openings; not workshop measurements."""
from pathlib import Path
import sys,bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
sys.path.insert(0,str(P));from rear_hub_datum import *
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('rear-hub-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return sorted(out,key=lambda r:sum((x-y)**2 for x,y in zip(p,r[1])))
q=load('drum');assert not hits(q,(-15,0,0)),'integral hub bore blocked'
for j in range(4):
 a=j*math.tau/4+math.pi/4
 assert not hits(q,(36,50*math.cos(a),50*math.sin(a)),(1,0,0),29),j
h=hits(q,(20,55,0),(0,1,0));assert h and abs(h[0][1][1]-100)<.15,h
for n in ('oil-seal','inner-cone','inner-cup','inner-cage','outer-cone','outer-cup','outer-cage','abs-rotor','claw-washer','locknut','lock-cap'):
 assert not hits(load(n),(-70,0,0)),n
q=load('grease-cap');h=hits(q,(-20,0,0));assert h and 24<h[0][1][0]<28,h
print('REAR_HUB_GEOMETRY_PASS: integrated drum through hub, 200mm nominal friction bore, four stud holes, two tapered race/cage openings, seal, lock hardware and hollow grease cap')
