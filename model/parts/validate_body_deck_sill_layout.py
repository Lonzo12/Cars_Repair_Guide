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






prefix='body-deck-sill/'
candidates=[json.loads(subprocess.check_output(['node','test-body-deck-sill-layout.mjs',mode],cwd=P,text=True)) for mode in ('--json','--internal')];memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
seen=set()
for cand in candidates:
 for id,others in cand.items():
  for oid in others:
   for n,b,v,f in get(id):
    for pn,c,w,g in get(oid):
     q=b.overlap(c)
     if q:
      pts=[v[k] for i,j in q for k in f[i]]
      assert id.startswith('body-deck-sill/clip-') and oid=='body-floor/lower-back-panel' and 'elastic_retaining_finger' in n and 'integral_inward_trim_mounting_return' in pn,('unexpected',id,oid,n,pn,len(q),box(pts))
      print('ELASTIC_SEAT',id,oid,n,pn,len(q));seen.add(frozenset((id,oid)))



# Refitted canonical panel: only its new mounting return is tested against
# every other candidate. The old pressing has unchanged geometry.
refit=json.loads(subprocess.check_output(['node','test-body-deck-sill-layout.mjs','--refit'],cwd=P,text=True))
for id,others in refit.items():
 for n,b,v,f in get(id):
  if 'integral_inward_trim_mounting_return' not in n:continue
  for oid in others:
   for pn,c,w,g in get(oid):
    q=b.overlap(c)
    if q:
     pts=[v[k] for i,j in q for k in f[i]]
     assert oid.startswith('body-deck-sill/clip-') and 'elastic_retaining_finger' in pn,('unexpected refit',id,oid,n,pn,len(q),box(pts))
     seen.add(frozenset((id,oid)))
expected={frozenset(('body-floor/lower-back-panel','body-deck-sill/clip-'+str(i))) for i in range(1,6)}
assert seen==expected,(seen,expected)
print('BODY_DECK_SILL_LAYOUT_PASS',len(seen),'elastic retaining seats only; all other geometry clear')
