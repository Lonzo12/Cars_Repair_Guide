"""Strict mesh and dashboard collision checks in the common educational datum."""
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
def report(a,b,first,second):
 n=0
 for an,at,av,af in first:
  for bn,bt,bv,bf in second:
   if hits:=at.overlap(bt):
    xy=[av[k] for i,j in hits for k in af[i]]
    print('OVERLAP',a,b,an,bn,len(hits),[(round(min(v[d] for v in xy)*1000,2),round(max(v[d] for v in xy)*1000,2)) for d in range(3)],flush=True);n+=1
 return n

all=meshes('vehicle_systems')
candidates=json.loads(subprocess.check_output(['node','test-glove-compartment-layout.mjs'],cwd=P,text=True))
assert len(candidates)==7
cache={cid:load(all[cid],True) for cid in candidates}
n=0;done=set()
for cid,others in candidates.items():
 for oid in others:
  key=tuple(sorted((cid,oid)))
  if key in done:continue
  done.add(key)
  if oid not in cache:cache[oid]=load(all[oid])
  n+=report(cid,oid,cache[cid],cache[oid])
assert n==0,('canonical intersections',n)

# Individual submeshes of the door aggregate should not self-cross.
door=cache['body-glove-compartment/door']
for j,x in enumerate(door):
 for y in door[j+1:]:
  n+=report('door aggregate','door aggregate',[x],[y])
# Separate illustrative detached pose, same identity assets. No extra physical
# copies in the canonical vehicle. Validate moving parts against dashboard
# and any other displayed local assets.
opened=meshes('body_glove_compartment_detached');oc={k:load(i) for k,i in opened.items()}
done2=set()
for cid in ['door','link-pin','hinge-1','hinge-2']:
 for oid in opened:
  key=tuple(sorted((cid,oid)))
  if oid==cid or key in done2:continue
  done2.add(key);n+=report('detached '+cid,oid,oc[cid],oc[oid])
assert n==0,('unexpected intersections',n)
def ray(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d)
 hits=[(t.ray_cast(p,d,length/1000)[0],name) for name,t,*_ in ts]
 return [(C.inverted()@h,name) for h,name in hits if h is not None]
tray=[t for t in door if t[0].startswith('glovebox.hollow_moulded_bin')]
assert len(tray)==1
for x in [-530,-257]:
 assert not ray(tray,(x-20,475,-859),(1,0,0),40),('blocked hinge',x)
 assert ray(tray,(x-20,481,-859),(1,0,0),40),('missing hinge ear',x)
for x in [-500,-395,-290]:
 hits=ray(tray,(x,700,-760),(0,-1,0),260)
 assert hits and 498<max(h.y*1000 for h,_ in hits)<503,('open bin cavity and floor',x,hits)
 assert ray(tray,(x,580,-650),(0,0,-1),150),'forward ribbed bin wall'
ring=[t for t in door if t[0].startswith('glovebox.outer_contoured_skin')]
src=(P/'model/parts/build_instrument_panel.py').read_text()
exec(src[src.index('def smooth('):src.index('def ccw(')])
exec(src[src.index('profile='):src.index('def solid(')])
def face_ray(ts,x,s):
 p=surface(x,s);nr=normal(x,s);start=C@((p+Vector((-103.45,0,0))+15*nr)*.001);d=C.to_3x3()@(-nr)
 return [t.ray_cast(start,d,.04)[0] for _,t,*_ in ts if t.ray_cast(start,d,.04)[0] is not None]
assert not face_ray(ring,-380,85),'skin handle opening'
assert face_ray(ring,-420,85),'skin around handle'
print('GLOVE_OPENINGS_PASS two pairs of hinge bores, deep open bin with actual bottom, handle aperture')

print('GLOVE_COMPARTMENT_GEOMETRY_PASS',len(done),'canonical pair candidates, detached pose, door submeshes')
