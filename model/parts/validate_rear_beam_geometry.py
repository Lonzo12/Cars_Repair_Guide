"""Ray checks of real openings within the illustrative EXZ10 rear beam."""
from pathlib import Path
import sys,bpy
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
sys.path.insert(0,str(P));from rear_beam_datum import *
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('rear-beam-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
q=load('axle')
for side,sg in [('lh',-1),('rh',1)]:
 x,y,z=bl(PIVOTS[side])
 assert not hits(q,(x-39,y,z),(1,0,0),78),(side,'pivot bore')
 x,y,z=bl(SHOCK_BASE[side])
 assert not hits(q,(x-28,y,z),(1,0,0),56),(side,'shock pin bore')
 flange=[o for o in q if side+'.integral_brake_backing_mount' in o.name]
 for z in (-36,36):
  for y in (-34,34):assert not hits(flange,(sg*HUB_ROOT-14,y,z),(1,0,0),28),(side,'backing plate bore')
 x=sg*(HUB_ROOT+4+75);assert not hits(q,(x,-20,0),(0,1,0),40),(side,'cotter hole')
for n in ('pivot-bushing','pivot-seat','panhard-bush-body','panhard-bush-beam','panhard-washer','panhard-spring-washer','panhard-nut'):
 assert not hits(load(n),(0,0,-50)),n
q=load('panhard-rod')
for x in (-PAN_HALF,PAN_HALF):assert not hits(q,(x,-25,0),(0,1,0),50),'rod eye blocked'
print('REAR_BEAM_GEOMETRY_PASS: pivot and shock eye bores, backing plate mounting holes, spindle cotter holes, lateral control rod eyes, bonded bushes and washer bores')
