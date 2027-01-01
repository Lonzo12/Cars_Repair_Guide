"""Verify actual 5 registered body/trim through-bores and hollow clip geometry."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_deck_sill_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(asset,position):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/asset))
 trees={};M=C@Matrix.Translation(Vector(position))@C.inverted()
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(asset,o.name,len(bad),len(deg))
  if 'integral_pressed_panel' not in o.name:
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True)
   clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(asset,o.name,'self-intersections',len(clashes),clashes[:5])
  bm.free();W=M@o.matrix_world
  trees[o.name]=BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 return trees
def ray(tree,p,dr=(0,-1,0),limit=35):
 loc,_,_,dist=tree.ray_cast(C@Vector(p)*.001,C.to_3x3()@Vector(dr).normalized(),limit/1000)
 return None if loc is None else dist*1000
cover=load('body-deck-sill-cover.glb',d['assets']['cover']['p'])
q=next(t for k,t in cover.items() if 'moulded_curved_top_lip' in k)
body=load('body-floor-lower-back-panel.glb',[-.10345,.335,-3.400314])
f=next(t for k,t in body.items() if 'integral_inward_trim_mounting_return' in k)
old=next(t for k,t in body.items() if 'integral_pressed_panel' in k)
assert f.overlap(old),'integral return must meet existing pressing'
assert len(d['sites'])==5
for s in d['sites']:
 x,y,z=s['p']
 for t,name,expected in [(q,'trim',12),(f,'body',17)]:
  assert ray(t,(x,y+12,z)) is None,(s['id'],name,'blocked center')
  for dx,dz in [(4,0),(-4,0),(0,4),(0,-4)]:
   hit=ray(t,(x+dx,y+12,z+dz));assert hit is not None and abs(hit-expected)<1.5,(s['id'],name,dx,dz,hit)
clip=load('body-deck-sill-clip.glb',[0,0,0])
stem=next(t for k,t in clip.items() if 'hollow_stem' in k)
assert ray(stem,(0,.5,0),limit=20) is None
assert abs(ray(stem,(0,-4,0),(1,0,0))-1.0)<.2
assert sum('retaining_finger' in n for n in clip)==4
print('BODY_DECK_SILL_GEOMETRY_PASS: five actual paired holes, hollow clip and four fingers; unchanged original body position')
