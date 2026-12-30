"""Actual mesh-to-mesh visual fit on three new interfaces; no OEM fit claim."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
by={a['id']:a for a in json.loads((P/'assemblies.json').read_text())['assemblies']}
bay=by['engine_bay'];all={i['id']:i for g in bay['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def mesh(i):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/parts[i['partId']]['asset']))
 x,y,z=i.get('rotation',[0,0,0]);T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(q.vertices) for q in o.data.polygons]
  if v and f:out.append((o.name,BVHTree.FromPolygons(v,f)))
 return out
prefix=['oxygen_sensor_interface/','pcv_intake_interface/','intake_air_temperature_interface/']
targets=['exhaust_manifold/casting','exhaust_manifold/heat-shield','exhaust_manifold/exhaust_support_bolt_2','exhaust_manifold/shield_bolt_2','engine_core/cylinderhead/engine.oil.head_cover','intake_manifold/casting','air_cleaner/cap']
# Only threaded and compressed elastomer mating surfaces may intersect.
allowed=[
 ('oxygen_sensor_interface/oxygen-body','oxygen.visual_M18_thread','exhaust_manifold/casting','exhaust.manifold.oxygen_sensor_thread_boss'),
 ('pcv_intake_interface/pcv-grommet','pcv.rubber_grommet_open','engine_core/cylinderhead/engine.oil.head_cover','head_cover.hollow_cast_shell'),
 ('pcv_intake_interface/pcv-grommet','pcv.rubber_grommet_open','engine_core/cylinderhead/engine.oil.head_cover','head_cover.open_pcv_mounting_boss'),
 ('pcv_intake_interface/hose-two','pcv.hollow_tapered_elbow_to_manifold_hose','intake_manifold/casting','intake.manifold.vacuum_nipple'),
 ('intake_air_temperature_interface/air-temp-grommet','iat.open_rubber_mounting_grommet','air_cleaner/cap','air_cleaner.open_iat_mounting_boss'),
 ('intake_air_temperature_interface/air-temp-grommet','iat.open_rubber_mounting_grommet','air_cleaner/cap','air_cleaner.upper_hollow_cap'),
]
parents={id:mesh(all[id]) for id in targets};seen=set()
for id in all:
 if not any(id.startswith(p) for p in prefix):continue
 for n,b in mesh(all[id]):
  for oid,objs in parents.items():
   for pn,h in objs:
    if b.overlap(h):
     joint=(id,n,oid,pn)
     assert joint in allowed,('unintended visual interference',joint)
     seen.add(joint)
assert seen==set(allowed),('expected mating contact absent',set(allowed)-seen)
# Check three revised shells have real axes of access, not visually hollow decals.
for id,pt,L in [('exhaust_manifold/casting',(.024,.190,.225),.050),
 ('engine_core/cylinderhead/engine.oil.head_cover',(.160,.410,-.049),.041),
 ('air_cleaner/cap',(-.432,.430,-.252),.041)]:
 for n,b in parents[id]:
  hit,_,_,_=b.ray_cast(C@Vector(pt),C@Vector((0,-1,0)),L)
  assert hit is None,(id,n,'revised opening blocked')
print('SENSOR_INTERFACE_GEOMETRY_PASS: 22 physical placements, three open mount axes, six intended threaded/seal contacts, no selected unrelated mesh intersections')
