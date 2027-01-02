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
candidates=json.loads(subprocess.check_output(['node','test-ash-lighter-layout.mjs'],cwd=P,text=True))
assert len(candidates)==12
cache={cid:load(all[cid],True) for cid in candidates}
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
det=meshes('body_ash_lighter_detached');dc={k:load(i) for k,i in det.items()}
done2=set()
for cid in ['tray','door','door-screw-1','door-screw-2','element']:
 for oid in det:
  key=tuple(sorted((cid,oid)))
  if oid==cid or key in done2:continue
  done2.add(key);n+=report('detached '+cid,oid,dc[cid],dc[oid])
assert n==0,('unexpected intersections',n)
print('ASH_LIGHTER_GEOMETRY_PASS',len(done),len(done2),'canonical and detached pairs')
# Probe the actual sheet and hollow volumes, not merely their silhouettes.
D=json.loads((P/'model/parts/ash_lighter_positions.json').read_text())
ax,ay,az=D['ashCenter'];L=Vector(D['lighterCenter']);axis=Vector(D['lighterAxis']);u=Vector(D['lighterU']);v=Vector(D['lighterV'])
def ray(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d)
 hits=[(t.ray_cast(p,d,length/1000)[0],name) for name,t,*_ in ts]
 return [(C.inverted()@h,name) for h,name in hits if h is not None]
def cmp(name,meshname):
 return [m for m in cache['body-ash-lighter/'+name] if m[0].startswith(meshname)]
drawer=cmp('tray','ashtray.open_tapered_drawer_with_rolled_rim');assert len(drawer)==1
h=ray(drawer,(ax,ay+40,az+65),(0,-1,0),90)
assert h and ay-11<max(q.y*1000 for q,_ in h)<ay-9,('open bin with floor',h)
for x in (ax-36,ax+36):
 assert not ray(drawer,(x,ay-7,az+9),(0,0,1),25),'tray face screw access blocked'
 assert not ray(cmp('door','ashtray.face_rear_mount_ear'),(x,ay-7,az+25),(0,0,-1),21),'door ear bore blocked'
receiver=cmp('receiver','ashtray.receiver_open_folded_steel_shell');assert len(receiver)==1
assert not ray(receiver,(ax,ay+16,az+10),(0,0,1),110),'receiver mouth closed'
for x,z in D['mounts']:
 assert not ray(receiver,(x,ay+45,z),(0,-1,0),20),'blocked mount hole'
 assert ray(receiver,(x+5,ay+45,z),(0,-1,0),20),'missing mount web'
socket=cmp('socket','lighter.steel_socket_hollow_open_front');assert len(socket)==1
def lp(x,y,z):return L+x*u+y*v+z*axis
h=ray(socket,lp(0,0,-14),-axis,60)
assert h
for q,_ in h:
 q=Vector((q.x*1000+103.45,q.y*1000,q.z*1000))
 assert -61<(q-L).dot(axis)<-59,'socket cavity closed prematurely'
assert not ray(socket,lp(20,0,-49),-u,40),'side windows blocked'
assert ray(socket,lp(20,0,-57),-u,40),'socket wall absent'
lens=cmp('lens','lighter_indicator.open_annular_light_guide');assert len(lens)==1
assert not ray(lens,lp(0,0,-25),-axis,25),'indicator ring closed'
assert ray(lens,lp(12,0,-25),-axis,25),'indicator ring missing'
cover=cmp('cover','lighter_cover.open_C_shaped_protector');assert len(cover)==1
assert not ray(cover,lp(0,16,-38),-axis,20),'C cover opening blocked'
assert ray(cover,lp(0,-16,-38),-axis,20),'cover wall absent'
print('ASH_LIGHTER_OPENINGS_PASS open drawer floor, receiver mouth and 3 bores, socket cavity and 2 windows, lens annulus and open cover')
