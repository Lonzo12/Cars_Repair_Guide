import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
by={a['id']:a for f in ['assemblies.json','vehicle_layouts.json'] for a in json.loads((P/'model/parts'/f).read_text())['assemblies']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def mesh(i):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i.get('rotation',[0,0,0]);T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(q.vertices) for q in o.data.polygons]
   if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v))
 return out
def box(v):return ([round(min(x[k] for x in v)*1000,1) for k in range(3)],[round(max(x[k] for x in v)*1000,1) for k in range(3)])


# Use bounding volumes only to identify candidates; then test triangle meshes.
# This checks interference with existing *visible* reconstructed systems, not
# real suspension travel, CAD fit, chassis strength or repair suitability.
import subprocess
all={i['id']:i for g in by['vehicle_systems']['groups'] for i in g['instances']}
cand=json.loads(subprocess.check_output(['node','test-steering-rack-layout.mjs','--refits'],cwd=P,text=True));memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
for id,others in cand.items():
 for n,b,v in get(id):
  if id.endswith('/knuckle') and 'integral_steering_arm' not in n:continue
  if id=='front_steering_support/member' and not any(x in n for x in ['rack_mounting_pad','rack_mount_riser','rack_extension']):continue
  for oid in others:
   for pn,c,w in get(oid):
    q=b.overlap(c)
    if q:
     assert id=='fuel_long_lines/return-tube' and oid in {'fuel_long_lines/return-front-hose','fuel_long_lines/return-front-clamp-1','fuel_long_lines/support-1','fuel_long_lines/support-5'},('Unrelated changed prior geometry intersection',id,oid,n,pn,len(q))
     print('DOCUMENTED_FUEL_INTERFACE_CONTACT',oid,flush=True)
print('STEERING_REFIT_PASS: changed arms, supports and return pipe checked; four existing hose/clamp/support interfaces permitted')
