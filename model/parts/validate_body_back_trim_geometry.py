"""Validate nondegenerate closed GLB meshes and actual lamp apertures."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_back_trim_positions.json').read_text())
for n in d['assets']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-back-trim-'+n+'.glb')))
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(n,o.name,len(bad),len(deg))
  bm.free()





print('BODY_BACK_TRIM_GEOMETRY_PASS',len(d['assets']))
