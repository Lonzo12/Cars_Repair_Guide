"""Verify genuine volume and apertures, original closed meshes, and an
illustrative open chock pose, not a mechanical or fit certification."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
d=json.loads((P/'model/parts/standard_tools_positions.json').read_text());BG=Vector(d['datum']['bagOrigin']);CG=Vector(d['datum']['chockOrigin'])
ad=json.loads((P/'model/parts/assemblies.json').read_text())['assemblies']
a=next(v for v in ad if v['id']=='body_standard_tools');b=next(v for v in ad if v['id']=='body_standard_chock_open')
by={i['id']:i for g in a['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(i,strict=True,bag=False):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];G=BG if bag else CG;T=Matrix.Translation(Vector(i['position'])-G*.001)@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 if bag:T=Matrix.Rotation(-math.pi/2,4,'Y')@T
 M=C@T@C.inverted();out={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(i['id'],o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(a,b) for a,b in local.overlap(local) if a<b and not set(ff[a])&set(ff[b])]
   assert not clashes,(i['id'],o.name,'self intersections',len(clashes),clashes[:5]);bm.free()
  W=M@o.matrix_world;out[o.name]=BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 return out
def ray(t,p,dr,limit):
 loc,n,idx,dist=t.ray_cast(C@Vector(p)*.001,C.to_3x3()@Vector(dr).normalized(),limit*.001)
 return None if loc is None else dist*1000
def allhit(ts,p,dr,limit):return [d for t in ts.values() if (d:=ray(t,p,dr,limit)) is not None]
checked=set()
for j in d['instances']:
 n=j['id'];i=by[n];asset=j['asset']
 if asset in checked:continue
 checked.add(asset);t=load(i,True,j['kind']=='bag')
 if n=='bag':
  q=next(v for k,v in t.items() if 'hollow_envelope' in k)
  assert 35<ray(q,(30,40,0),(0,-1,0),45)<38,('bag interior bottom',ray(q,(30,40,0),(0,-1,0),45))
  assert ray(q,(180,40,0),(0,-1,0),45)>30
 if n=='wheel-wrench':
  q=next(v for k,v in t.items() if 'hex_socket' in k)
  for dx,dy in [(0,0),(8,0),(-8,0),(0,8),(0,-8)]:assert 19.5<ray(q,(-150+dx,18.5+dy,-5),(0,0,-1),30)<20.5
  assert 4.7<ray(q,(-150+12.9,18.5,-5),(0,0,-1),30)<6
 if n.startswith('spanner-'):
  cx,L,sz1,sz2=(-80,92,8,10) if n.endswith('8-10') else (69,118,12,14)
  for xx,sz in [(cx-L/2,sz1),(cx+L/2,sz2)]:
   assert not allhit(t,(xx,20,52),(0,-1,0),25),(n,'jaw obstructed')
   assert allhit(t,(xx,20,52+sz*.7),(0,-1,0),25),(n,'jaw wall absent')
 if n in ('pliers-lower','pliers-upper'):
  assert not allhit(t,(-56,21,10),(0,-1,0),17),(n,'pliers pivot bore blocked')
 if n=='screwdriver-handle':
  q=next(iter(t.values()));assert 19.5<ray(q,(81,14,12),(-1,0,0),30)<20.5
 if n in ('chock-face','chock-brace'):
  x,y=(-45,5.4) if n.endswith('face') else (45,10.8);assert not allhit(t,(x,y,-36),(0,0,1),72),(n,'hinge bore blocked')
# Alternate open pose: each part still independently inspectable, all
# physical chock pieces reused. Test actual triangle interference.
opens=[(i['id'],load(i,False,False)) for g in b['groups'] for i in g['instances']]
bad=[]
for j,(n,t) in enumerate(opens):
 for m,w in opens[j+1:]:
  for k,q in t.items():
   for l,r in w.items():
    if q.overlap(r):bad.append((n,m,k,l))
assert not bad,('open chock interference',bad)
print('STANDARD_TOOLS_GEOMETRY_PASS',len(checked),'closed models, real pouch cavity, socket, both open jaws, pliers pivot, bit receiver and chock folded/open')
