"""Closed rail geometry, genuine latch windows, nested lips and all eight illustrative seat mounting bores."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(id,strict=False):
 i=instances[id]
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(id,o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(id,o.name,'self intersections',len(clashes))
   bm.free()
  W=M@o.matrix_world;out.append(BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
 return out
def hits(trees,x,z,y,dy,limit=280):
 r=[]
 for t in trees:
  loc,n,idx,d=t.ray_cast(C@Vector((x*.001,y*.001,z*.001)),C.to_3x3()@Vector((0,dy,0)),limit*.001)
  if loc is not None:r.append((C.inverted()@loc).y*1000)
 return r
def top(t,x,z):return max(hits(t,x,z,350,-1))
def low(t,x,z):return min(hits(t,x,z,68,1))


datum=json.loads((P/'model/parts/front_seat_tracks_positions.json').read_text())
prefix='body-seat-tracks/'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==11
for uid in ('body-floor/front-cross-one','body-floor/front-cross-two'):load(uid,True)
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
floors={}
def floor(k):
 if k not in floors:floors[k]=load(k)
 return floors[k]
for side,sg in [('rh',1),('lh',-1)]:
 for typ,rx in [('outer',sg*535),('inner',sg*235)]:
  k=side+'-'+typ;cx=rx-103.45;sign=sg if typ=='outer' else -sg
  lower=load(prefix+'lower-'+k);upper=load(prefix+'upper-'+k)
  for j in range(15):
   z=-1398+j*15.5
   assert not ray(lower,(cx+sign*26,216,z),(-sign,0,0),8),(k,j,'lock window blocked')
   if j<14:assert ray(lower,(cx+sign*26,216,z+7.75),(-sign,0,0),8),(k,j,'wall missing')
  # Genuine open channels, separate upper flange and two pierced frame points.
  assert 24<min(ray(lower,(cx,235,-1300),(0,-1,0),40))<28
  for z in (-1410,-1160):
   assert not ray(upper,(cx,240,z),(0,-1,0),25),(k,z,'upper frame bore')
  for m in [m for m in datum['mounts'] if m['side']==side and m['kind']==typ]:
   x=m['x']-103.45;y=m['y'];z=m['z'];end=m['end']
   f='body-floor/front-cross-one' if end=='front' else 'body-floor/front-cross-two' if typ=='inner' else 'body-floor/front-seat-outside-bracket-'+side
   t=floor(f)
   assert not ray(t,(x,y+8,z),(0,-1,0),12),(f,k,'floor mounting bore closed')
   assert ray(t,(x+8,y+8,z),(0,-1,0),14),(f,k,'mounting seat missing')
   assert not ray(lower,(x,y+5,z),(0,-1,0),5),(k,end,'foot bore blocked')
   assert ray(lower,(x+9,y+5,z),(0,-1,0),6),(k,end,'foot annulus missing')
   nut=load(prefix+'nut-'+k+'-'+end)
   assert not ray(nut,(x,y,z),(0,-1,0),16),(k,end,'nut bore blocked')
print('FRONT_SEAT_TRACK_GEOMETRY_PASS',len(seen),'original closed models plus two closed refitted floor crossmembers; 60 physical latch windows, eight seat frame bores, eight floor/foot/nut mounting bores')
