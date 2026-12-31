"""Original visual aperture checks for EXZ10 column; not service dimensions."""
import bpy
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(AS/('steering-column-'+n+'.glb')))
 out=[]
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   vs=[o.matrix_world@x.co for x in o.data.vertices];fs=[tuple(p.vertices) for p in o.data.polygons];out.append((o.name,BVHTree.FromPolygons(vs,fs),vs))
 return out
def ray(obs,p,d,l,desc,clear=True):
 hits=[]
 for n,b,v in obs:
  hit=b.ray_cast(Vector(p)*.001,Vector(d).normalized(),l*.001)
  if hit[0] is not None:hits.append(n)
 assert (not hits if clear else bool(hits)),(desc,p,hits)
def named(obs,name):
 out=[x for x in obs if name in x[0]];assert out,name;return out
for n in ('column-tube','lower-bush','upper-bush','shaft-ring-upper','shaft-ring-lower','column-upper-clamp','floor-cover-one','floor-cover-two','intermediate-sleeve','wheel-frame','wheel-nut','wheel-contact-ring'):
 q=load(n);ray(q,(0,0,-100),(0,0,1),600,'true shaft passage '+n)
for n in ('pinion-yoke','intermediate-yoke','sliding-yoke'):
 q=load(n);ray(named(q,'open_clamp_sleeve'),(0,0,-60),(0,0,1),42,'splined sleeve opening')
 for x in (-17,17):ray(named(q,'integral_fork_ear'),(x-9,0,0),(1,0,0),18,'cross bearing hole')
for n,sign in [('upper-cover',1),('lower-cover',-1)]:
 q=load(n);ray(q,(0,0,-10),(0,0,1),130,'open trim shell')
 ray(q,(0,0,45),(0,sign,0),80,'trim shell surface',False)
q=load('wheel-frame')
for x in (-47,47):ray(q,(x,0,-20),(0,0,1),45,'pad fixing aperture')
ray(q,(174,0,-30),(0,0,1),60,'wheel rim',False)
ray(q,(90,85,-30),(0,0,1),60,'open space between spokes')
q=load('wheel-pad');ray(q,(0,0,-4),(0,0,1),28,'inert horn pad hub clearance')
for x in (-47,47):ray(q,(x,0,-4),(0,0,1),12,'pad screw recess')
q=load('tilt-support')
for x in (-39,39):ray(named(q,'side_wall'),(x-8,-30,0),(1,0,0),16,'tilt slot')
print('STEERING_COLUMN_GEOMETRY_PASS: real column and hub passages, bearing and tilt apertures, open trim shells, spoke clear spaces, pad recesses')
