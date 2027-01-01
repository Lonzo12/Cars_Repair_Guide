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







candidates=json.loads(subprocess.check_output(['node','test-body-deck-mount-layout.mjs'],cwd=P,text=True));memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
refs={'body-deck-side/board-rh','body-deck-side/board-lh','body-quarter/panel-rh','body-quarter/panel-lh'}
seen=set();count=0;contacts=set();bad=[]
for id,others in candidates.items():
 for oid in others:
  for n,b,v,f in get(id):
   if id in refs and not n.startswith('deck_mount.'):continue
   for pn,c,w,g in get(oid):
    key=tuple(sorted(((id,n),(oid,pn))))
    if key in seen:continue
    seen.add(key)
    q=b.overlap(c)
    if q:
     pts=[v[k] for i,j in q for k in f[i]]
     # The only permitted contacts are the four elastic fins/lobes of
     # each individual clip with its own matching steel through-hole.
     # Do not mask overlaps with adjacent structural parts or another clip.
     pairs=[(id,n,oid,pn),(oid,pn,id,n)]
     allowed=False
     for bid,bn,cid,cn in pairs:
      if bid.startswith('body-quarter/panel-') and bn.endswith('.body_pierced_seat') and cid.startswith(('body-deck-side/white-','body-deck-side/black-')) and ('longitudinal_gripping_fin' in cn or 'tapered_retaining_lobe' in cn):
       _,side,k,_=bn.split('.')
       kind='white' if int(k)<=4 else 'black'
       if cid==f'body-deck-side/{kind}-{k}-{side}':
        allowed=True;contacts.add(cid)
     if allowed:count+=1
     else:bad.append((id,oid,n,pn,len(q),box(pts)));print('UNEXPECTED',bad[-1],flush=True)
assert not bad,bad
assert len(contacts)==12 and count==48,(contacts,count)
print('DECK_MOUNT_LAYOUT_PASS',len(contacts),'seats, 48 localized elastic contacts; all other geometry clear')
