"""Strict headrest geometry, true U stay channel and guide bores, open cloth shell."""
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





datum=json.loads((P/'model/parts/rear_headrests_positions.json').read_text());prefix='body-rear-headrests/rear-headrest-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] in seen:continue
 load(uid,True);seen.add(i['partId'])
assert len(seen)==6
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;d=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,d,lim*.001))[0] is not None for dist in [res[3]]]
CS=math.cos(math.radians(12));SN=math.sin(math.radians(12))
def T(cx,x,s,d):return (cx+x,350+s*CS+d*SN,-2377-s*SN+d*CS)
for side,sg in [('rh',1),('lh',-1)]:
 cx=datum['datum']['seatCentersX'][side]-103.45
 cover=load(prefix+'cover-'+side);pad=load(prefix+'pad-'+side);stay=load(prefix+'stay-'+side)
 for x,s in [(0,607),(65,600),(-65,600),(0,645),(0,570)]:
  p=T(cx,x,s,90);a=ray(pad,p,(0,-SN,-CS),150);b=ray(cover,p,(0,-SN,-CS),150)
  assert a and b and 1.05<min(a)-min(b)<4.5,(side,x,s,a,b)
 for name,x in [('guide-lock',-70),('guide-plain',70)]:
  g=load(prefix+name+'-'+side)
  assert not ray(g,T(cx,x,550,-31.5),(0,-CS,SN),95),(side,name,'guide bore blocked')
  assert ray(g,T(cx,x+5.15,550,-31.5),(0,-CS,SN),95),(side,name,'guide wall missing')
  # Separate foam U tunnel and actual two apertures in cloth, not a
  # solid overlapping metal rod in a foam block.
  assert not ray(pad,T(cx,x,530,-31.5),(0,CS,-SN),105),(side,x,'foam post channel blocked')
  assert not ray(cover,T(cx,x,530,-31.5),(0,CS,-SN),75),(side,x,'cloth post hole blocked')
  assert ray(stay,T(cx,x,470,-31.5),(0,CS,-SN),20),(side,x,'rod absent')
 g=load(prefix+'guide-lock-'+side)
 assert not ray(g,T(cx,-93,541.45,-31.5),(1,0,0),9),(side,'button pocket blocked')
 assert ray(g,T(cx,-93,541.45,-31.5),(1,0,0),17),(side,'pocket rear wall absent')
print('REAR_HEADREST_GEOMETRY_PASS 3 original closed models and 3 reused original guide/button models, actual two-post foam channel, open cloth apertures, guide bores and release button pocket')
