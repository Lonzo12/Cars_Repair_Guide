"""Strict mesh, alternate context and visual clip fit checks; no factory fit claim."""
import bpy,bmesh,json,math,subprocess
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
by={a['id']:a for f in ['assemblies.json','vehicle_layouts.json'] for a in json.loads((P/'model/parts'/f).read_text())['assemblies']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(i,strict=False):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i.get('rotation',[0,0,0]);T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted();out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(i['id'],o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(o.name,'self intersections',len(clashes));bm.free()
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(q.vertices) for q in o.data.polygons]
  if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v,f))
 return out
def meshes(a):return {i['id']:i for g in by[a]['groups'] for i in g['instances']}
all=meshes('vehicle_systems');alt=meshes('body_standard_spare_deck_reference')
new_alt=[i for i in alt if not i.startswith('existing-')];cache={k:load(alt[k],True) for k in new_alt}
for k in alt:
 if k not in cache:cache[k]=load(alt[k])
def report(a,b,first,second):
 n=0
 for an,at,av,af in first:
  for bn,bt,bv,bf in second:
   if hits:=at.overlap(bt):
    xy=[av[k] for i,j in hits for k in af[i]]
    print('OVERLAP',a,b,an,bn,len(hits),[(round(min(v[d] for v in xy)*1000,2),round(max(v[d] for v in xy)*1000,2)) for d in range(3)],flush=True);n+=1
 return n
n=0
for j,a in enumerate(new_alt):
 for b in list(alt):
  if b==a or (b in new_alt and new_alt.index(b)<j):continue
  n+=report(a,b,cache[a],cache[b])
def rays(ts,x,z,y=330):
 p=C@Vector((x*.001,y*.001,z*.001));d=C.to_3x3()@Vector((0,-1,0))
 return [(C.inverted()@h).y*1000 for _,t,_,_ in ts if (h:=t.ray_cast(p,d,.2)[0]) is not None]
cover=cache['standard-cover']
assert not rays(cover,-103.45,-3075), 'open central finger hole'
assert rays(cover,-103.45+20,-3075),'solid around hole'
for k,sg in [('pad-rh',1),('pad-lh',-1)]:
 assert rays(cache[k],-103.45+sg*360,-3030)
 assert not rays(cache[k],-103.45,-3075)
assert max(rays(cache['pad-rh'],-103.45+320,-3060))>max(rays(cache['pad-rh'],-103.45+360,-3060))+3
# Clip canonical and carpet refit.
candidates=json.loads(subprocess.check_output(['node','test-rear-floor-silencer-layout.mjs'],cwd=P,text=True));assert len(candidates)==1
for cid,others in candidates.items():
 clip=load(all[cid],True)
 for oid in others:n+=report(cid,oid,clip,load(all[oid]))
 cx,cy,cz=[q*1000 for q in all[cid]['position']]
 carpet=load(all['body-front-floor-carpet/front-floor-carpet-pile'],True)
 assert not rays(carpet,cx,cz,220),'actual carpet hole'
 assert rays(carpet,cx+5,cz,220),'carpet around hole'
 assert rays(clip,cx+10,cz,220),'broad head'
 # Shaft geometry reaches the lower side of carpet but stays clear
 # of the unknown underlying receiver, so no assertion of fixation.
 assert min(v.z*1000 for _,_,vv,_ in clip for v in vv)<cy-11.9
 assert max(v.z*1000 for _,_,vv,_ in clip for v in vv)>cy+3
assert n==0,('unexpected intersections',n)
print('REAR_FLOOR_SILENCER_GEOMETRY_PASS 3 alternative models + clip, manifold, self-intersections, cover and carpet holes, raised pad section, no triangle intersections')
