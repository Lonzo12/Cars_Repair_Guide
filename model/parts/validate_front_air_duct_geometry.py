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
candidates=json.loads(subprocess.check_output(['node','test-front-air-duct-layout.mjs'],cwd=P,text=True))
assert len(candidates)==12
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
print('FRONT_AIR_DUCT_GEOMETRY_PASS',len(done),'canonical pairs and aggregate components')
# Ray probes inspect actual open mouths and tab holes, not only mesh
# bounding boxes. All four ducts have open ends; center one-piece Y has
# three independent open mouths, not two disconnected cosmetic hoses.
D=json.loads((P/'model/parts/front_air_duct_positions.json').read_text())
src=(P/'model/parts/build_instrument_panel.py').read_text()
exec(src[src.index('def smooth('):src.index('def ccw(')])
exec(src[src.index('profile='):src.index('def solid(')])
ports={p['id']:p for p in json.loads((P/'model/parts/dash_vent_positions.json').read_text())['ports']}
def probe(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d).normalized()
 return [(name,t.ray_cast(p,d,length/1000)[0]) for name,t,*_ in ts if t.ray_cast(p,d,length/1000)[0] is not None]
def relevant(asset,name):
 return [q for q in cache['body-front-air-ducts/'+asset] if q[0].startswith(name)]
mks={'center':'duct.center.one_piece_Y_open_manifold','rh-adaptor':'duct.rh-adaptor.open_stepped_elbow','rh-branch':'duct.rh-long.open_formed_branch','lh-branch':'duct.lh-long.open_bent_branch'}
for x in D['interfaces']:
 k=x['id'];asset='center' if k.startswith('center') else 'rh-adaptor' if k in ['rh-register','rh-adaptor-joint'] else 'rh-branch' if k.startswith('rh-') else 'lh-branch'
 ts=relevant(asset,mks[asset]);assert len(ts)==1
 p=Vector(x['center']);di=Vector(x['direction']).normalized()
 # At register ports direction points inward, at inlet/joint outward.
 if x['kind']=='register':
  before=p-di*6;direction=di
  key=k if k.startswith('center') else 'rh' if k.startswith('rh') else 'lh'
  B=ports[key];ref=Vector(point(B['x'],B['s'],-B['depth']))
  assert (p-ref).length<4.5,(k,'misaligned previous collar',p,ref)
 else:before=p+di*6;direction=-di
 assert not probe(ts,before,direction,12),('blocked duct opening',k)
 # Lateral wall continuity: center mouth to nearest geometry must not
 # touch solid surface. For the narrow LH port actual mapped height is
 # approx 17 mm; at every mouth there is positive clear radius, including the oblique RH joint.
 bp=C@Vector(((p.x-103.45)/1000,p.y/1000,p.z/1000))
 near=ts[0][1].find_nearest(bp)
 assert near[3] is not None and near[3]>(.003 if k=='rh-adaptor-joint' else .0045),('collapsed air passage',k,near[3])
 print('OPEN_DUCT_INTERFACE',k,round((near[3] or 0)*1000,2))
# Verify opposite side of the two-piece driver's duct joint separately.
j=next(q for q in D['interfaces'] if q['id']=='rh-adaptor-joint')
p=Vector(j['center'])+Vector((0,0,1.2));ts=relevant('rh-branch',mks['rh-branch'])
di=Vector((-11,2,6.8)).normalized();assert not probe(ts,p-di*5,di,11),'blocked RH branch joint'
for m in D['mounts']:
 name=m['name'];asset='center' if name.startswith('center') else 'rh-adaptor' if name.startswith('rh_adaptor') else 'rh-branch' if name.startswith('rh_joint') else 'lh-branch'
 ts=[q for q in relevant(asset,name) if not q[0].endswith('_extension')];assert len(ts)==1,(name,len(ts))
 x,y,z=m['p'];assert not probe(ts,(x,y+5,z),(0,-1,0),10),('blocked fastener bore',name)
 assert probe(ts,(x+4.8,y+5,z),(0,-1,0),10),('missing mount flange',name)
clip=cache['body-front-air-ducts/clip-body'];i=all['body-front-air-ducts/clip-body'];x,y,z=[v*1000 for v in i['position']]
assert not probe(clip,(x+103.45,y+6,z),(0,-1,0),22),'blocked push clip throat'
assert probe(clip,(x+103.45+4,y+6,z),(0,-1,0),20),'missing clip flange'
print('FRONT_AIR_DUCT_OPENINGS_PASS open register sockets, three center mouths, right joint, left and right inlets and seven attachment bores')
