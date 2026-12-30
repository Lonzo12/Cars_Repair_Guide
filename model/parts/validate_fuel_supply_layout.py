import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from fuel_supply_datum import FILTER,HOSE_PATH,smooth
a=next(a for a in json.load(open(P/'assemblies.json'))['assemblies'] if a['id']=='engine_bay')
parts={p['id']:p for p in json.load(open(P/'parts.json'))['parts']}
ids=['engine_core/shortblock/cylinder-block','intake_manifold/casting','intake_manifold/intake_stud_1','intake_manifold/intake_nut_1','throttle_body/TPS','throttle_body/TPS_screw_1','throttle_body/TPS_screw_2','throttle_body/isc-housing','throttle_body/isc-pintle','throttle_body/isc-coil','throttle_body/isc-cover','throttle_body/isc_screw_1','throttle_body/isc_screw_2','throttle_body/isc_screw_3','throttle_body/isc_screw_4','air_cleaner/case','fuel_delivery/damper']
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
for i in [i for g in a['groups'] for i in g['instances'] if i['id'] in ids]:
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str((P.parent.parent/parts[i['partId']]['asset']).resolve()))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 bvhs=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  if len(f):bvhs.append((o.name,BVHTree.FromPolygons(v,f)))
 bad=[]
 for j,q in enumerate(smooth(HOSE_PATH,16)):
  xyz=C@Vector(tuple((q[k]+FILTER[k])/1000 for k in range(3)))
  for name,bvh in bvhs:
   loc,norm,index,dist=bvh.find_nearest(xyz,.007)
   if loc is not None and dist<.0062:bad.append((j,round(dist*1000,2),name,tuple(round(q[k]+FILTER[k],1) for k in range(3))))
 assert not bad,(i['id'],'visual sampled hose clearance',bad[:8])
print('FUEL_HOSE_VISUAL_CLEARANCE_PASS')
