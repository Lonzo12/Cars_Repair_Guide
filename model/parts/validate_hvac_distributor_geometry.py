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
   # Every shell is one connected mesh with one genus per extra open mouth.
   remaining=set(bm.verts);components=0
   while remaining:
    components+=1;q=[remaining.pop()]
    while q:
     v=q.pop()
     for e in v.link_edges:
      w=e.other_vert(v)
      if w in remaining:remaining.remove(w);q.append(w)
   assert components==1,(o.name,'disconnected chamber',components)
   chi=len(bm.verts)-len(bm.edges)+len(bm.faces)
   assert chi==(-8 if i['id'].endswith('/distributor') else -2),(o.name,'unexpected junction topology',chi)
   print('CONNECTED_SHELL',o.name,components,chi,flush=True)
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
candidates=json.loads(subprocess.check_output(['node','test-hvac-distributor-layout.mjs'],cwd=P,text=True))
assert len(candidates)==2
cache={cid:load(all[cid],True) for cid in candidates};n=0;done=set()
for cid,others in candidates.items():
 for oid in others:
  key=tuple(sorted((cid,oid)))
  if key in done:continue
  done.add(key)
  if oid not in cache:cache[oid]=load(all[oid])
  n+=report(cid,oid,cache[cid],cache[oid])
for cid in candidates:
 for j,a in enumerate(cache[cid]):
  for b in cache[cid][j+1:]:n+=report(cid+' aggregate',cid+' aggregate',[a],[b])
print('CANONICAL_COLLISIONS',n,len(done),flush=True)
assert n==0,('unexpected intersections',n)
print('HVAC_DISTRIBUTOR_GEOMETRY_PASS',len(done),'canonical pairs and aggregate components')
# Probe nine true openings and the three butt connections to the prior
# front ducts, as well as the separate rear fork's matching inlet.
D=json.loads((P/'model/parts/hvac_distributor_positions.json').read_text())
F=json.loads((P/'model/parts/front_air_duct_positions.json').read_text())
def probe(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d).normalized()
 return [(name,t.ray_cast(p,d,length/1000)[0]) for name,t,*_ in ts if t.ray_cast(p,d,length/1000)[0] is not None]
for x in D['interfaces']:
 k=x['id'];asset='rear-fork' if k.startswith('rear-') and k!='rear-floor-joint' else 'distributor';ts=cache['body-hvac-distributor/'+asset]
 p=Vector(x['center']);d=Vector(x['direction']).normalized()
 assert not probe(ts,p+d*4,-d,8),('blocked real opening',k)
 bp=C@Vector(((p.x-103.45)/1000,p.y/1000,p.z/1000));near=ts[0][1].find_nearest(bp)
 assert near[3] is not None and near[3]>.0035,('closed/collapsed passage',k,near[3])
 print('OPEN_HVAC_INTERFACE',k,round(near[3]*1000,2))
 assert len(ts)==1
 if x['kind']=='duct':
  source={'center-register-connection':'center-inlet','lh-register-connection':'lh-long-inlet','rh-register-connection':'rh-long-inlet'}[k]
  f=next(j for j in F['interfaces'] if j['id']==source)
  assert abs((p-Vector(f['center'])).length-1.2)<.1,('prior duct joint mismatch',k)
# Rear joint ring matching: exact same 2D geometry with 1.2 mm separation.
a=next(q for q in D['interfaces'] if q['id']=='rear-floor-joint');b=next(q for q in D['interfaces'] if q['id']=='rear-fork-top')
for key in ('outer','inner'):
 assert len(a[key])==len(b[key]);assert __import__("builtins").all(abs(p[0]-q[0])<1e-7 and abs(p[2]-q[2])<1e-7 and abs(p[1]-q[1]-1.2)<1e-4 for p,q in zip(a[key],b[key]))
print('HVAC_DISTRIBUTOR_OPENINGS_PASS six distributor ports and three rear-fork mouths, connected manifold topology, all four real paired interfaces')
