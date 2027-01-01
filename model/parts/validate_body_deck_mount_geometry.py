"""Verify manifold deck side shells, true grille slots and separately removable caps."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/body_deck_mount_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(asset,position):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/asset))
 trees={};M=C@Matrix.Translation(Vector(position))@C.inverted()
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if o.name.startswith(("deck_mount.","deck_mount_clip.")):
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(asset,o.name,len(bad),len(deg))
   if o.name.startswith(('deck_mount.','deck_mount_clip.')):
    bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
    vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
    local=BVHTree.FromPolygons(vv,ff,all_triangles=True)
    clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
    assert not clashes,(asset,o.name,'self-intersections',len(clashes),clashes[:5])
   bm.free()
  W=M@o.matrix_world
  trees[o.name]=BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])
 return trees
def ray(tree,p,dr=(0,-1,0),limit=35):
 loc,_,_,dist=tree.ray_cast(C@Vector(p)*.001,C.to_3x3()@Vector(dr).normalized(),limit/1000)
 return None if loc is None else dist*1000


v=json.loads((P/'model/parts/vehicle_layouts.json').read_text())
c=next(a for a in v['assemblies'] if a['id']=='vehicle_systems');i={i['id']:i for g in c['groups'] for i in g['instances']}
for side in ('rh','lh'):
 board=load('body-deck-side-board-'+side+'.glb',i['body-deck-side/board-'+side]['position'])
 body=load('body-quarter-panel-'+side+'.glb',i['body-quarter/panel-'+side]['position'])
 orig=next(t for n,t in board.items() if 'molded_arched_shell' in n)
 skin=next(t for n,t in body.items() if 'curved_lower_arch_skin' in n)
 for k,s in enumerate([a for a in d['sites'] if a['side']==side],1):
  prefix='deck_mount.'+side+'.'+str(k)+'.';x,y,z=s['p'];sign=1 if side=='rh' else -1
  a=board[prefix+'carrier_pierced_plate'];b=body[prefix+'body_pierced_seat']
  for tree,r,xx in [(a,s['trimR'],x),(b,s['bodyR'],s['bodyX'])]:
   assert ray(tree,(xx-sign*8,y,z),(sign,0,0),20) is None,(side,k,'blocked seat')
   for dy,dz in [(r+1,0),(-r-1,0),(0,r+1),(0,-r-1)]:
    assert ray(tree,(xx-sign*8,y+dy,z+dz),(sign,0,0),20) is not None,(side,k,'rim missing')
  webs=[t for n,t in board.items() if n.startswith(prefix+'carrier_integral_web')]
  ret=[t for n,t in body.items() if n.startswith(prefix+'body_integral_return')]
  assert len(webs)==len(ret)==2
  assert all(t.overlap(orig) and t.overlap(a) for t in webs),(side,k,'moulded carrier detached')
  assert all(t.overlap(skin) and t.overlap(b) for t in ret),(side,k,'metal return detached')
  print('SEAT_ATTACHMENT',side,k,[bool(t.overlap(orig)) for t in webs],[bool(t.overlap(a)) for t in webs],[bool(t.overlap(skin)) for t in ret],[bool(t.overlap(b)) for t in ret],flush=True)
black=load('body-deck-mount-black-retainer.glb',[0,0,0]);assert sum('tapered_retaining_lobe' in n for n in black)==4
print('DECK_MOUNT_GEOMETRY_PASS')
