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
candidates=[json.loads(subprocess.check_output(['node','test-road-wheel-layout.mjs',mode],cwd=P,text=True)) for mode in ('--json','--internal')];memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
for cand in candidates:
 for id,others in cand.items():
  for oid in others:
   for n,b,v in get(id):
    for pn,c,w in get(oid):
     q=b.overlap(c)
     assert not q,('Unintended wheel mesh intersection',id,oid,n,pn,len(q))
# Check each local assembled option too, including hidden core and fasteners.
for a in (by[x] for x in ('road_wheel_steel','road_wheel_six','road_wheel_mesh','road_wheel_spare')):
 ii=[i for g in a['groups'] for i in g['instances']]
 meshes={i['id']:mesh(i) for i in ii}
 for j,i in enumerate(ii):
  for k in ii[j+1:]:
   for n,b,v in meshes[i['id']]:
    for pn,c,w in meshes[k['id']]:
     q=b.overlap(c)
     assert not q,('Unintended local wheel mesh intersection',a['id'],i['id'],k['id'],n,pn,len(q))
print('ROAD_WHEEL_LAYOUT_PASS: no triangle intersections between wheel assets or with previously visible reconstructed systems; local options also checked; not mechanical validation')
