"""Mesh openings of the educational support and underbody splash shields."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
sys.path.insert(0,str(P));from front_support_datum import *
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('front-support-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return out
q=load('steering-member')
beam=[o for o in q if 'hollow_formed_crossmember' in o.name];assert len(beam)==1
for x in (L+100,L+235,(L+R)/2,R-225,R-100):
 assert not hits(beam,(x,230,-101),(0,1,0),175),('closed access aperture',x)
assert hits(beam,((L+R)/2,230,-118),(0,1,0),175),'lower continuous web missing'
for j,p in enumerate(MEMBER_BOLTS,1):
 o=[o for o in q if 'integral_end_mount_foot_'+str(j) in o.name];assert len(o)==1
 x,y,z=bl(p);assert not hits(o,(x,y,z-20))
for j,p in enumerate(RACK_PADS,1):
 o=[o for o in q if 'rack_mount' in o.name and o.name.endswith('_'+str(j))];assert len(o)==2
 x,y,z=bl(p);assert not hits(o,(x,y,z-30))
 for off in (-36,36):assert not hits(o,(x,y+off,z-30))
for side in ('lh','rh'):
 for j,p in enumerate(BACK_BOLTS[side],1):
  o=[o for o in q if 'integral_lower_arm_seat_'+side+'_'+str(j) in o.name];assert len(o)==1
  x,y,z=bl(p);assert not hits(o,(x,y,z-20))
for side in ('lh','rh'):
 q2=load('undercover-'+side)
 for n,p in enumerate(COVER_HOLES[side]):
  x,y,z=bl(p);h=hits(q2,(x,y,z-25),(0,0,1),30)
  assert not h,(side,n,h)
q=load('brace')
for y in (-84,84):assert not hits(q,(0,y,-15))
for n in ('cover-nut','cover-clip'):assert not hits(load(n),(0,0,-25)),n
print('FRONT_SUPPORT_GEOMETRY_PASS: member feet/rack/seat and brace bores, all under-cover holes, clip and nut')
