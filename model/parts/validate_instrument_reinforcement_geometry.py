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
candidates=json.loads(subprocess.check_output(['node','test-instrument-reinforcement-layout.mjs'],cwd=P,text=True))
assert len(candidates)==19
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

for cid in ['beam','brace-one','brace-two','finish-bracket','nut','clip-nut']:
 key='body-instrument-reinforcement/'+cid
 if key not in cache and cid=='nut':key='body-instrument-reinforcement/end-nut-lh-upper'
 for j,a in enumerate(cache[key]):
  for b in cache[key][j+1:]:n+=report(cid+' aggregate',cid+' aggregate',[a],[b])
assert n==0,('unexpected intersections',n)
# Goal-specific actual mesh ray tests, excluding other fitted parts.
def ray(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d)
 hits=[(t.ray_cast(p,d,length/1000)[0],name) for name,t,*_ in ts]
 return [(C.inverted()@h,name) for h,name in hits if h is not None]
beam=cache['body-instrument-reinforcement/beam']
# Continuous open bore through both end plates and the stepped tube.
assert not ray(beam,(-655,700,-751),(1,0,0),1310),'blocked beam cavity'
for x,z in [(-450,-748),(250,-754)]:
 assert ray(beam,(x,750,z),(0,-1,0),85),'tube outer wall'
for x,y,z,dr in [(-624.1,667,-748,1),(-624.1,727,-748,1),(624.1,670,-754,-1),(624.1,738,-754,-1)]:
 assert not ray(beam,(x-dr*6,y,z),(dr,0,0),12),'end flange bore'
 assert ray(beam,(x-dr*6,y,z+7),(dr,0,0),12),'flange material'
for name,tx,z in [('brace-two',-75,-713.5),('brace-one',155,-686.5)]:
 ts=cache['body-instrument-reinforcement/'+name]
 assert not ray(ts,(35,207,z),(0,1,0),10),'foot bore'
 assert ray(ts,(35+8,207,z),(0,1,0),10),'foot metal'
 assert not ray(ts,(tx,650,-784),(0,0,1),14),'brace top aperture'
 assert ray(ts,(tx+8,650,-784),(0,0,1),14),'brace tab material'
 channel=[t for t in ts if 'open_stamped_section' in t[0]];assert len(channel)==1
 # Station centre at 516: two different open U profiles.
 x=tx+(-13 if name=='brace-two' else 13);z=-774+22
 assert not ray(channel,(x,516,z),(0,0,-1),25),'closed channel'
 assert ray(channel,(x,516,z),(0,0,1),25),'missing channel web'
clip=cache['body-instrument-reinforcement/clip-nut']
assert not ray(clip,(-70,724,-754),(0,1,0),20),'clip bore'
assert ray(clip,(-70+5,724,-754),(0,1,0),20),'clip jaw'
print('INSTRUMENT_REINFORCEMENT_OPENINGS_PASS continuous tube bore, four flange holes, two open channels, four brace mounting holes and clip hole')
print('INSTRUMENT_REINFORCEMENT_GEOMETRY_PASS',len(done),'canonical pairs and current aggregate submeshes')
