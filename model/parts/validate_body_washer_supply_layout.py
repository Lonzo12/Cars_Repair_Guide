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
   if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v,f))
 return out
def box(v):return ([round(min(x[k] for x in v)*1000,1) for k in range(3)],[round(max(x[k] for x in v)*1000,1) for k in range(3)])


# Use bounding volumes only to identify candidates; then test triangle meshes.
# This checks interference with existing *visible* reconstructed systems, not
# real suspension travel, CAD fit, chassis strength or repair suitability.
import subprocess
all={i['id']:i for g in by['vehicle_systems']['groups'] for i in g['instances']}

# Only verified local seating interfaces are allowed to overlap: snap
# flange at pierced hood, elastic pump/cap grommet and hose barb seats.
prefix='body-washer-supply/'
allowed={frozenset((prefix+a,prefix+b)) for a,b in [
 ('reservoir','cap'),('reservoir','grommet'),('grommet','pump'),('pump','front-feed'),('pump','rear-feed'),
 ('tee','front-feed'),('tee','front-branch-lh'),('tee','front-branch-rh'),
 ('front-branch-lh','front-nozzle-lh'),('front-branch-rh','front-nozzle-rh'),('rear-feed','rear-front-joint')]}
for tag in ('lh','rh'):allowed.add(frozenset((prefix+'front-nozzle-'+tag,'body-hood/panel')))
allowed.add(frozenset((prefix+'rear-front-joint','body-washer-rear-line/firewall-feed')))
seen=set()
candidates=[json.loads(subprocess.check_output(['node','test-body-washer-supply-layout.mjs',mode],cwd=P,text=True)) for mode in ('--json','--internal')];memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
for cand in candidates:
 for id,others in cand.items():
  for oid in others:
   for n,b,v,f in get(id):
    for pn,c,w,g in get(oid):
     q=b.overlap(c)
     if q:
      key=frozenset((id,oid));assert key in allowed,('Unintended washer supply mesh intersection',id,oid,n,pn,len(q))
      if 'body-hood/panel' in key:assert 'mounting_flange' in n and 'painted_crowned_outer_skin' in pn,(id,oid,n,pn)
      if prefix+'cap' in key:assert 'inlet_snap_lip' in n,(id,oid,n,pn)
      seen.add(key)
assert seen==allowed,('missing expected fitted connection',allowed-seen)
print('BODY_WASHER_SUPPLY_LAYOUT_PASS: actual intersections limited to specified mounting and elastic hose seats; no other triangle intersections in reconstructed systems')
