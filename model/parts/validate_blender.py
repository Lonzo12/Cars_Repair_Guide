import bpy, math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
for name,expected in [('oil-filter-w68-3.glb',(66,66,75)),('drain-plug-m49.glb',(19,19,30.2)),('drain-washer.glb',(21,21,1.4)),('oil-filler-cap.glb',None),('oil-filler-gasket.glb',None),('oil-level-gauge.glb',None),('oil-level-guide.glb',None)]:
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
print('ALL_IMPORTED_AND_BOUNDS_CHECKED',flush=True)
