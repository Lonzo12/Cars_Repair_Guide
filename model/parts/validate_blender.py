import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
for name,expected in [('oil-filter-w68-3.glb',(66,66,75)),('drain-plug-m49.glb',(19,19,30.2)),('drain-washer.glb',(21,21,1.4)),('oil-filler-cap.glb',None),('oil-filler-gasket.glb',None),('oil-level-gauge.glb',None),('oil-level-guide.glb',None),('oil-pan.glb',None),('air-filter-a1165.glb',(180,167,51)),('air-cleaner-case.glb',None),('air-cleaner-cap.glb',None),('air-cleaner-clip.glb',None)]:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/'public'/'parts'/'raum-5efe'/name))
 v=[o.matrix_world@Vector(c) for o in bpy.context.scene.objects if o.type=='MESH' for c in o.bound_box]
 dims=[1000*(max(x[i] for x in v)-min(x[i] for x in v)) for i in range(3)]
 print(name,'mm:',[round(d,3) for d in dims],flush=True)
 if expected is not None:
  assert all(abs(a-b)<.25 for a,b in zip(dims,expected)),(dims,expected)
 else:
  # Visual estimate only, not a measured OEM dimension. Check nonzero geometry
  # and plausible scale rather than pretending the mesh is factory calibrated.
  assert min(dims)>0 and max(dims)<600, dims
 # Ray tests use Blender's imported metre coordinates. Verify actual voids,
 # not opaque decals, without treating the visual model as a production drawing.
 def ray(name,start,direction):
  obj=next(o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(name))
  inv=obj.matrix_world.inverted();v=inv@Vector(start);d=(inv.to_3x3()@Vector(direction)).normalized()
  hit,point,normal,index=obj.ray_cast(v,d)
  return (hit,obj.matrix_world@point if hit else None)
 if name=='oil-pan.glb':
  assert not ray('oil_pan.pressed_shell',(-.120,.040,-.16),(0,0,1))[0], 'drain hole blocked'
  assert not ray('oil_pan.drain_boss',(-.120,.040,-.16),(0,0,1))[0], 'boss bore blocked'
  hit,pt=ray('oil_pan.pressed_shell',(.050,0,.050),(0,0,-1))
  assert hit and pt.z<-.04, 'sump cavity filled'
  assert not ray('oil_pan.pressed_shell',(-.0815,-.111,.020),(0,0,-1))[0], 'flange hole blocked'
 if name=='air-cleaner-case.glb':
  hit,pt=ray('air_cleaner.lower_hollow_case',(0,0,.025),(0,0,-1))
  assert hit and pt.z<-.07, 'lower case cavity filled'
  hit,pt=ray('air_cleaner.lower_hollow_case',(0,-.13,-.067),(0,1,0))
  assert hit and pt.y>.04, 'inlet blocked'
 if name=='air-cleaner-cap.glb':
  hit,pt=ray('air_cleaner.upper_hollow_cap',(0,0,-.025),(0,0,1))
  assert hit and pt.z>.035, 'cap cavity filled'
  hit,pt=ray('air_cleaner.upper_hollow_cap',(-.15,0,.031),(1,0,0))
  assert hit and pt.x>0, 'outlet blocked'
print('ALL_IMPORTED_AND_BOUNDS_CHECKED',flush=True)
