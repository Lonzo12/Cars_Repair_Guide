"""Check geometric openings/access, not brake performance or repair tolerances."""
from pathlib import Path
import sys,bpy,math
from mathutils import Vector
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n,raw=False):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/((n if raw else 'brake-hydraulic-'+n)+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(1,0,0),limit=9999):
 a=Vector(p)*.001;u=Vector(d).normalized();out=[]
 for o in objs:
  inv=o.matrix_world.inverted();hit,c,_,_=o.ray_cast(inv@a,(inv.to_3x3()@u).normalized())
  if hit:
   w=o.matrix_world@c
   if (w-a).length*1000<limit:out.append((o.name,tuple(w*1000)))
 return sorted(out,key=lambda r:sum((x-y)**2 for x,y in zip(p,r[1])))
q=load('master-body');h=hits(q,(-15,0,0));assert h and 161<h[0][1][0]<168,h
for y in (-29,29):assert not hits(q,(-10,y,0),(1,0,0),25),y
for x in (59,113):assert not hits(q,(x,0,45),(0,0,-1),44),x
for x in (31,84):assert not hits(q,(x,-40,0),(0,1,0),40),x
assert not hits(q,(150,0,45),(0,0,-1),45)
for y in (-29,29):assert not hits(load('master-gasket'),(-10,y,0),(1,0,0),20)
q=load('reservoir')
assert not hits(q,(89,0,80),(0,0,-1),70),'filler opening blocked'
for x in (29,83):assert not hits(q,(x,0,-18),(0,0,1),27),'fluid nipple blocked'
for n in ('reservoir-grommet','reservoir-cap-seal','reservoir-strainer'):assert not hits(load(n),(0,0,20),(0,0,-1),20),n
for n in ['master-mount-nut','booster-firewall-nut','booster-clevis-nut']:assert not hits(load(n),(0,0,-10),(0,0,1)),n
for n in ['piston-cup','piston-secondary-seal','snap-ring','booster-crimp-ring','booster-diaphragm','booster-power-plate','booster-control-hub','booster-rear-bellows','booster-valve-grommet','booster-control-poppet']:assert not hits(load(n),(-125,0,0)),n
q=load('booster-firewall-gasket')
for y,z in [(0,0),(-37,-37),(-37,37),(37,-37),(37,37)]:assert not hits(q,(-20,y,z)),(y,z)
q=load('booster-front-shell');assert not hits(q,(-10,0,0),(1,0,0),20)
assert not hits(q,(-36,-54,55),(1,0,0),36)
q=load('booster-rear-shell');assert not hits(q,(-130,0,0),(1,0,0),45)
q=load('booster-clevis');assert not hits(q,(-9,-20,0),(0,1,0)), 'clevis cross bore blocked'
q=load('manifold-intake-casting',True)
assert not hits(q,(115,105,230),(0,0,-1),60),'booster vacuum takeoff not open into plenum'
print('BRAKE_HYDRAULICS_GEOMETRY_PASS: master blind bore, three outlets, reservoir feed and filler openings, booster central/valve holes, clevis, and open intake connection')
