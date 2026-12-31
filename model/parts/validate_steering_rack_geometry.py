"""Actual apertures and original model topology; not mechanical validation."""
import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n,prefix='steering-rack-'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(AS/(prefix+n+'.glb')))
 out=[]
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   vs=[o.matrix_world@x.co for x in o.data.vertices];fs=[tuple(p.vertices) for p in o.data.polygons]
   out.append((o.name,BVHTree.FromPolygons(vs,fs),vs))
 return out
def open_ray(obs,p,d,l,description):
 for n,b,v in obs:
  hit=b.ray_cast(Vector(p)*.001,Vector(d).normalized(),l*.001)
  assert hit[0] is None,(description,n,hit)
def named(obs,n):return [x for x in obs if n in x[0]]
h=load('housing')
open_ray(h,(-500,0,0),(1,0,0),820,'axial rack passage')
for x in (114,166):
 for y in (-1,37):
  open_ray(named(h,'valve_mount_flange'),(x,y,19),(0,0,1),19,'main valve flange bolts')
v=load('valve-housing')
open_ray(named(v,'stepped_column'),(0,0,-30),(0,0,1),80,'control valve passage')
for x in (-26,26):
 for y in (-19,19):open_ray(named(v,'mounting_flange'),(x,y,-30),(0,0,1),20,'valve flange bolts')
for name in ('piston-seal','rack-bush','cylinder-stopper','claw-washer','boot-large-clamp','boot-small-clamp'):
 a=load(name);open_ray(a,(-40,0,0),(1,0,0),80,'annular part '+name)
for name in ('valve-spool','valve-center-bearing','valve-lower-bearing','valve-upper-bearing','valve-spacer','valve-gasket','tube-union-nut','outer-joint-castle-nut'):
 a=load(name);open_ray(a,(0,0,-40),(0,0,1),80,'annular part '+name)
boot=load('bellows');th=math.radians(32.7)
open_ray(boot,(-30,0,0),(1,0,0),28,'straight bellows flange')
open_ray(boot,(20*math.cos(th),20*math.sin(th),0),(math.cos(th),math.sin(th),0),120,'bent boot hollow lumen')
stud=load('outer-joint-stud')
open_ray(stud,(-14,0,51),(1,0,0),28,'transverse split pin aperture')
for n in ('pressure-tube-one','pressure-tube-two'):
 a=load(n);assert any('open_steel_line' in x[0] for x in a)
 if n.endswith('one'):open_ray(a,(140,48,51),(0,1,0),5,'first transfer tube open terminal')
 else:open_ray(a,(140,-12,63),(0,-1,0),5,'second transfer tube open terminal')
for side,sg in [('lh',-1),('rh',1)]:
 a=load('knuckle-'+side,'front-hub-');arm=named(a,'integral_steering_arm');assert len(arm)==1
 open_ray(arm,(-62,sg*65,-15),(0,0,1),30,'inboard steering arm tie-rod bore')
print('STEERING_RACK_GEOMETRY_PASS: rack passage, valve flange and spool, rings and actual bearing bores, bent boot lumen, cotter and knuckle apertures')
