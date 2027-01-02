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
candidates=json.loads(subprocess.check_output(['node','test-dash-vent-layout.mjs'],cwd=P,text=True))
assert len(candidates)==51
cache={};seen=set()
for cid in candidates:
 pid=all[cid]['partId'];cache[cid]=load(all[cid],pid not in seen);seen.add(pid)
n=0;done=set()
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
print('DASH_VENT_GEOMETRY_PASS',len(done),'canonical pairs and aggregate components')
# Rays through actual tubular channels and the paired switch apertures.
src=(P/'model/parts/build_instrument_panel.py').read_text()
exec(src[src.index('def smooth('):src.index('def ccw(')])
exec(src[src.index('profile='):src.index('def solid(')])
D=json.loads((P/'model/parts/dash_vent_positions.json').read_text())
def ray(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d)
 return [(name,t.ray_cast(p,d,length/1000)[0]) for name,t,*_ in ts if t.ray_cast(p,d,length/1000)[0] is not None]
def probe(ts,x,s,length=65):return ray(ts,point(x,s,10),-normal(x,s),length)
for p in D['ports']:
 k=p['id'];typ='center' if k.startswith('center') else k
 x=p['x'];s=p['s']
 sh=cache['body-dash-vents/'+typ+'-shell'];tube=[q for q in sh if q[0].startswith('register.'+k+'.open_tapered_rear_socket')]
 assert len(tube)==1,k
 assert not probe(sh,x,s,65),('blocked socket center',k)
 assert probe(tube,x+p['w']/2+1.25,s,65),('missing socket wall',k)
 ss=sh+sum([m for cid,m in cache.items() if cid.startswith('body-dash-vents/'+k+'-h-') or cid.startswith('body-dash-vents/'+k+'-v-')],[])
 rays=[]
 for i in range(-6,7):
  for j in range(-6,7):
   a=x+i*p['backw']/16;b=s+j*p['backh']/16
   if not probe(ss,a,b,65):rays.append((a,b))
 assert len(rays)>10,('no through air gaps',k,len(rays))
 print('AIR_GAPS',k,len(rays),flush=True)
center=cache['body-dash-vents/center-shell']
for s in [147-8.3,147+8.3]:
 assert not probe(center,0,s,25),('blocked central switch aperture',s)
assert probe(center,0,147,25),'missing central separator'
for m in D['mounts']:
 k=m['id'];typ='center' if k.startswith('center') else k.split('-')[0]
 ts=[q for q in cache['body-dash-vents/'+typ+'-shell'] if q[0].startswith('register.'+k+'.pierced_mount_tab')]
 assert len(ts)==1
 x=m['x'];s=m['s'];assert not probe(ts,x,s,30),('blocked mount bore',k)
 assert probe(ts,x+4.5,s,30),('missing mount tab',k)
print('DASH_VENT_OPENINGS_PASS four open rear outlets, free louver gaps, paired switch apertures, eight real mounting bores')
