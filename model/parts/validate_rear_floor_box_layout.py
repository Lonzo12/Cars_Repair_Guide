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









candidates=json.loads(subprocess.check_output(['node','test-rear-floor-box-layout.mjs'],cwd=P,text=True));memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
seen=set();count=0
for id,others in candidates.items():
 for oid in others:
  for n,b,v,f in get(id):
   for pn,c,w,g in get(oid):
    key=tuple(sorted(((id,n),(oid,pn))))
    if key in seen:continue
    seen.add(key)
    q=b.overlap(c)
    if q:
     pts=[v[k] for i,j in q for k in f[i]]
     print('OVERLAP',id,oid,n,pn,len(q),box(pts),flush=True);count+=1
assert count==0,('unexpected intersections',count)
# Triangle overlap alone could miss a completely engulfed smaller part.
# Probe every vertex of the nearby existing tool meshes against the closed
# molded tray solids using odd/even ray parity in a non-axis direction.
dir=Vector((1,.217,.319)).normalized()
def interior(tree,p):
 cur=p.copy();n=0
 for _ in range(80):
  loc,_,_,_=tree.ray_cast(cur,dir,3)
  if loc is None:break
  n+=1;cur=loc+dir*0.000002
 return n%2==1
for id in [k for k in all if k.startswith(('body-standard-tools/','body-standard-jack/','body-spare-deck/'))]:
 for fn,_,v,_ in get(id):
  for tid in candidates:
   for n,b,vs,f in get(tid):
    mn=[min(q[k] for q in vs) for k in range(3)];mx=[max(q[k] for q in vs) for k in range(3)]
    for q in v:
     if sum(mn[k]<q[k]<mx[k] for k in range(3))==3:assert not interior(b,q),(id,tid,'engulfed vertex',tuple(q))
print('REAR_FLOOR_BOX_LAYOUT_PASS zero triangle intersections among new and existing parts')
