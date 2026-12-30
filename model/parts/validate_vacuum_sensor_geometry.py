"""Real hollow features for educational vacuum components, not functional specs."""
import bpy,math
from pathlib import Path
from mathutils import Vector
P=Path(__file__).resolve().parent
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/'public'/'parts'/'raum-5efe'/('vacuum-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def ray(o,p,d):
 inv=o.matrix_world.inverted();hit,pt,_,_=o.ray_cast(inv@Vector(p),(inv.to_3x3()@Vector(d)).normalized());return hit,o.matrix_world@pt if hit else None
def clear(n,pts,d):
 objs=load(n)
 for pt in pts:
  for o in objs:assert not ray(o,pt,d)[0],(n,pt,o.name)
clear('canister-shell',[(0,0,-.08)],(0,0,1))
clear('canister-top',[(-.016,-.005,.1),(.016,.007,.1)],(0,0,-1))
clear('canister-screen',[(0,0,.01),(.008,.008,.01),(-.016,0,.01)],(0,0,-1))
clear('gas-filter-shell',[(0,0,-.03)],(0,0,1))
clear('gas-filter-end',[(0,0,-.03)],(0,0,1))
clear('pcv-body',[(0,0,-.03)],(0,0,1))
clear('pcv-grommet',[(0,0,-.03)],(0,0,1))
clear('oxygen-body',[(0,0,-.04)],(0,0,1))
clear('oxygen-gasket',[(0,0,-.04)],(0,0,1))
tip=load('oxygen-tip')[0]
for z in [-.020,-.026]:
 assert not ray(tip,(-.02,0,z),(1,0,0))[0],('oxygen radial opening',z)
 assert not ray(tip,(0,-.02,z),(0,1,0))[0],('oxygen radial opening',z)
objs=load('map-housing')
for o in objs:
 hit,pt=ray(o,(0,0,-.04),(0,0,1))
 assert not hit or pt.z>.001,('map port blocked',o.name,pt)
objs=load('vsv-body')
for x in [-.009,.009]:
 for o in objs:
  hit,pt=ray(o,(x,-.04,-.010),(0,1,0))
  assert not hit or pt.y>-.007,('vacuum nozzle blocked',o.name,pt)
print('VACUUM_SENSOR_GEOMETRY_PASS')
