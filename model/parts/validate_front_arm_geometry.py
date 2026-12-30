"""Ray checks of genuinely open arm, joint and stabilizer geometry, not factory dimensions."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
sys.path.insert(0,str(P));from front_arm_datum import EYES,bl
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('front-arm-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return sorted(out,key=lambda r:sum((x-y)**2 for x,y in zip(p,r[1])))
for side,sg in [('lh',-1),('rh',1)]:
 q=load('arm-'+side)
 assert not hits(q,(-235,-sg*65-27,-84),(0,1,0),54),(side,'front pivot obstructed')
 assert not hits(q,(-284,sg*100,-84),(1,0,0),42),(side,'rear pivot obstructed',hits(q,(-284,sg*100,-84),(1,0,0),42))
 plate=[o for o in q if 'stamped_main_shell' in o.name]
 for x,y in [(-18.5,0),(-30,-17),(-30,17),(-50,0),(-100,32)]:
  assert not hits(plate,(x,sg*y,-110)),(side,x,y)
 q=load('ball-housing-'+side);h=hits(q,(0,0,40),(0,0,-1));assert h and h[0][1][2]<-6,(side,h)
q=load('ball-stud');assert not hits(q,(0,-20,34),(0,1,0))
for n in ('bushing-front','bushing-rear','ball-boot','ball-boot-large-ring','ball-boot-small-ring','ball-mount-nut','ball-castle-nut','stabilizer-link-cushion','stabilizer-link-retainer','stabilizer-link-nut'):
 assert not hits(load(n),(0,0,-100)),n
q=load('stabilizer-bar')
for side,p in EYES.items():
 x,y,z=bl(p)
 for dx,dy in [(0,0),(4,0),(-4,0),(0,4),(0,-4)]:
  assert not hits(q,(x+dx,y+dy,z+30),(0,0,-1)),(side,dx,dy)
assert not hits(load('stabilizer-bush'),(-40,0,0),(1,0,0))
q=load('stabilizer-bracket')
for y in (-26,26):assert not hits(q,(0,y,40),(0,0,-1))
print('FRONT_ARM_GEOMETRY_PASS: open pivot axes, actual plate holes, ball socket cavity, cotter bore, bonded bushes, stabilizer eye holes and bracket bores')
