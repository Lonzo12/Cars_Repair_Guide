import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from ignition_datum import ROUTES,smooth
from math import dist
for i,r in enumerate(ROUTES):
 for j,t in enumerate(ROUTES[:i]):
  assert min(dist(a,b) for a in smooth(r,30) for b in smooth(t,30))>7.1,(i,j,'wire centerline interference')
assert len(ROUTES)==4
a=next(a for a in json.load(open(P/'assemblies.json'))['assemblies'] if a['id']=='engine_bay')
parts={p['id']:p for p in json.load(open(P/'parts.json'))['parts']}
items=[i for g in a['groups'] for i in g['instances'] if any(s in i['id'] for s in ['engine_core/cylinderhead/engine.oil.head_cover','engine_core/cylinderhead/engine.oil.filler_cap','engine_core/cylinderhead/cover_nut','throttle_body/housing','intake_manifold/casting','air_cleaner/hose','ignition_system/coil-14','ignition_system/coil-23']) and not 'bolt' in i['id'] and not 'gasket' in i['id']]
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
for i in items:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str((P.parent.parent/parts[i['partId']]['asset']).resolve()))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 M=C@T@C.inverted()
 bvhs=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  if len(f):bvhs.append((o.name,BVHTree.FromPolygons(v,f)))
 for n,r in enumerate(ROUTES,1):
  bad=[]
  for j,q in enumerate(smooth(r)):
   # wire center only, exclude exact terminal coupling close to body.
   xyz=C@Vector(tuple(v/1000 for v in q))
   for name,bvh in bvhs:
    loc,norm,index,dist=bvh.find_nearest(xyz,.004)
    if loc is not None and dist<.0034:bad.append((j,round(dist*1000,2),name,tuple(round(v,1) for v in q)))
  assert not bad,(i['id'],n,'wire/selected hard mesh visual collision',bad[:3])
print('IGNITION_WIRE_VISUAL_CLEARANCE_PASS')
