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
candidates=json.loads(subprocess.check_output(['node','test-lower-instrument-trim-layout.mjs'],cwd=P,text=True))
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

for cid in ['panel','driver-pocket','cup-holder']:
 key='body-lower-instrument-trim/'+cid
 for j,a in enumerate(cache[key]):
  for b in cache[key][j+1:]:n+=report(cid+' aggregate',cid+' aggregate',[a],[b])
det=meshes('body_lower_instrument_trim_detached');dc={k:load(i) for k,i in det.items()}
done2=set()
for cid in ['driver-pocket','cup-holder']:
 for oid in det:
  key=tuple(sorted((cid,oid)))
  if oid==cid or key in done2:continue
  done2.add(key);n+=report('detached '+cid,oid,dc[cid],dc[oid])
assert n==0,('unexpected intersections',n)
# Goal-specific ray tests: actual cut-outs, recess, tray and clip.
src=(P/'model/parts/build_instrument_panel.py').read_text()
exec(src[src.index('def smooth('):src.index('def ccw(')])
exec(src[src.index('profile='):src.index('def solid(')])
nsource=(P/'model/parts/build_lower_instrument_trim.py').read_text()
exec(nsource[nsource.index('base_surface=surface'):nsource.index('assets={}')])
def face_ray(ts,x,s,l=.05):
 p=surface(x,s)+Vector((-103.45,0,0));nr=normal(x,s);start=C@((p+15*nr)*.001);direction=C.to_3x3()@(-nr)
 return [(name,t.ray_cast(start,direction,l)[0]) for name,t,*_ in ts if t.ray_cast(start,direction,l)[0] is not None]
panel=cache['body-lower-instrument-trim/panel'];skin=[t for t in panel if t[0].startswith('lower_finish.single_curved_skin')]
assert len(skin)==1
for x,s in [(-89,-42),(45,-42),(-25,-91),(626,4),(237,-69),(560,-101),(614,-94)]+[(202+k*4,1) for k in range(5)]:
 assert not face_ray(skin,x,s),('blocked opening',x,s)
for x,s in [(-42,-42),(140,-45),(310,-90),(595,66)]:
 assert face_ray(skin,x,s),('missing skin',x,s)
assert not face_ray(panel,-89,-42,.06),'blocked lighter through aperture'
bezel=cache['body-lower-instrument-trim/lighter-bezel']
assert not face_ray(bezel,-89,-42,.06),'bezel hole'
assert face_ray(bezel,-76.5,-42,.06),'bezel annulus'
def ray(ts,p,d,length):
 p=C@Vector(((p[0]-103.45)/1000,p[1]/1000,p[2]/1000));d=C.to_3x3()@Vector(d)
 hits=[(t.ray_cast(p,d,length/1000)[0],name) for name,t,*_ in ts]
 return [(C.inverted()@h,name) for h,name in hits if h is not None]
D=json.loads((P/'model/parts/lower_instrument_trim_positions.json').read_text())
board=[t for t in cache['body-lower-instrument-trim/cup-holder'] if t[0].startswith('cupholder.double_through_ring_drawer')]
assert len(board)==1
yc,zc=D['cupY'],D['cupZ']+17+121/2
for x in [-67,17]:
 assert not ray(board,(x,yc+20,zc),(0,-1,0),40),('blocked cup ring',x)
assert ray(board,(-25,yc+20,zc),(0,-1,0),40),'missing cup divider'
pocket=[t for t in cache['body-lower-instrument-trim/driver-pocket'] if t[0].startswith('driver_pocket.hollow_moulded_storage_bin')]
assert len(pocket)==1
yp,zp=D['pocketY'],D['pocketZ']
hits=ray(pocket,(625.5,yp+60,zp+46),(0,-1,0),100)
assert hits and yp-20<max(h.y*1000 for h,_ in hits)<yp-18,('open pocket with bottom',hits)
# Yellow U clip slot. Its tab is separate from the clip and canonical
# pair analysis already checked the three modeled placements.
clip=cache['body-lower-instrument-trim/clip-1'];i=all['body-lower-instrument-trim/clip-1'];x,y,z=[v*1000 for v in i['position']]
assert not ray(clip,(x+103.45,y-6,z-1),(0,1,0),12),'filled U clip throat'
assert ray(clip,(x+103.45+2.4,y-6,z-1),(0,1,0),12),'missing clip arm'
print('LOWER_INSTRUMENT_TRIM_OPENINGS_PASS 12 skin cutouts, lighter bezel, 2 cup holes, open storage cavity, clip slot')
print('LOWER_INSTRUMENT_TRIM_GEOMETRY_PASS',len(done),'canonical pairs, aggregate components and detached pose')
