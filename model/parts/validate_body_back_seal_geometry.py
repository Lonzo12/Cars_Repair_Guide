"""Validate sealed manifold rubber meshes and genuine hollow grip/gutter profiles."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_back_seal_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
pts=[Vector(p) for p in d['path']]
assert len(pts)>450 and (pts[0]-pts[-1]).length<12
def axis(j):
 t=(pts[(j+1)%len(pts)]-pts[j-1]).normalized()
 e=Vector((t.y,-t.x,0)).normalized();q=e.cross(t).normalized()
 return e, q if q.z>0 else -q
def cast(tree,p,dr):
 loc,_,_,dist=tree.ray_cast(C@p*.001,C.to_3x3()@dr.normalized(),.1)
 return dist*1000 if loc is not None else None
for n in d['assets']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/('body-back-seal-'+n+'.glb')))
 position=Vector(d['assets'][n]['p']);M=C@Matrix.Translation(position)@C.inverted();trees={}
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
  bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
  assert not bad and not deg,(n,o.name,len(bad),len(deg))
  # Self-intersection check on welded triangulated topology; adjacent
  # triangles share indices and are expected to touch.
  bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
  vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
  local=BVHTree.FromPolygons(vv,ff,all_triangles=True)
  clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
  assert not clashes,(n,o.name,'self intersections',len(clashes),clashes[:8])
  bm.free()
  W=M@o.matrix_world;trees[o.name]=BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 if n=='weatherstrip':
  b=next(t for k,t in trees.items() if 'bulb' in k);g=next(t for k,t in trees.items() if 'grip' in k)
  for j in range(0,len(pts),len(pts)//12):
   e,q=axis(j);p=pts[j]
   h=cast(b,p-1.2*e-7*q,e);assert h is not None and 4.2<h<5.0,(j,h)
   h=cast(g,p+10*q,-q);assert h is not None and 8.5<h<10.5,(j,h)
 else:
  t=next(iter(trees.values()));s=1 if n.endswith('rh') else -1
  j=min((i for i,p in enumerate(pts) if s*(p.x+103.45)>580),key=lambda i:abs(pts[i].y-700))
  p=pts[j];e,q=axis(j);h=cast(t,p+20*e-10*q,q);assert h is not None and 14<h<19,(n,h)
  h=cast(t,p+20*e+15*q,q);assert h is None,(n,'open channel',h)
print('BODY_BACK_SEAL_GEOMETRY_PASS',len(d['assets']),'hollow cross-section and actual open gutter probes')
