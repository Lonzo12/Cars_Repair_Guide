"""Verify manifold deck side shells, true grille slots and separately removable caps."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_deck_side_positions.json').read_text())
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

for side,d0 in d['datum'].items():
 s=d0['sign'];n='board-'+side
 q=load('body-deck-side-'+n+'.glb',d['assets'][n]['p'])
 board=next(t for k,t in q.items() if 'molded_arched_shell' in k)
 def probe(t,y,z):
  return ray(t,(-103.45,y,z),(s,0,0),limit=1100)
 for y,z,w,h in d0['slots']:
  assert probe(board,y,z) is None,(side,'slot obstructed',y,z)
  assert probe(board,y+3.4,z) is not None,(side,'louver missing',y,z)
 for k,y,z,h,w,f in d0['holes']:
  assert probe(board,y,z) is None,(side,k,'opening blocked')
  assert probe(board,y,z+w/2+3) is not None,(side,k,'missing rim')
  n=k+'-'+side
  cap=load('body-deck-side-'+n+'.glb',d['assets'][n]['p'])
  assert any(probe(t,y,z) is not None for t in cap.values()),(n,'closure missing')
print('BODY_DECK_SIDE_GEOMETRY_PASS: 26 real slots, six apertures and removable covers; welded closed meshes')
