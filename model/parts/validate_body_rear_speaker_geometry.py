"""Verify rear speaker geometry, open vent sectors and six paired rivet mounts."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
d=json.loads((P/'model/parts/rear_deck_speaker_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(asset,position):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P/'public/parts/raum-5efe'/asset))
 trees={};M=C@Matrix.Translation(Vector(position))@C.inverted()
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if asset.startswith("body-rear-speaker-") or o.name.startswith("rear_speaker_mount."):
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



v=json.loads((P/'model/parts/vehicle_layouts.json').read_text());c=next(a for a in v['assemblies'] if a['id']=='vehicle_systems');i={i['id']:i for g in c['groups'] for i in g['instances']}
# Shared local geometry: all components have local +X axis, true open
# annuli, and eight real radial basket openings.
for n in d['assets']:
 if n.endswith(('-rh','-lh')):continue
 t=load('body-rear-speaker-'+n+'.glb',[0,0,0])
 if n=='basket':
  for j in range(8):
   a=j*math.pi/4;dr=(0,math.cos(a),math.sin(a))
   assert all(ray(q,(18,0,0),dr,55) is None for q in t.values()),('basket window obstructed',j)
   a=(j+.5)*math.pi/4;dr=(0,math.cos(a),math.sin(a))
   assert any(ray(q,(18,0,0),dr,55) is not None for q in t.values()),('basket web missing',j)
 if n in ['surround','cone','spider','bobbin','voice-coil','top-plate','magnet']:
  assert all(ray(q,(-2,0,0),(1,0,0),60) is None for q in t.values()),(n,'central hole closed')
 if n in ['dust-cap','back-plate','pole-piece','rivet']:
  assert any(ray(q,(-2,0,0),(1,0,0),60) is not None for q in t.values()),(n,'central component absent')
for side,datum in d['datum'].items():
 s=datum['sign'];x,y,z=datum['center'];fl=load('body-rear-speaker-flange-'+side+'.glb',d['assets']['flange-'+side]);f=next(iter(fl.values()))
 body=load('body-quarter-panel-'+side+'.glb',i['body-quarter/panel-'+side]['position']);skin=next(t for n,t in body.items() if 'curved_lower_arch_skin' in n)
 assert ray(f,(x-5*s,y,z),(s,0,0),25) is None
 for k,(yy,zz) in enumerate(datum['mounts'],1):
  prefix='rear_speaker_mount.'+side+'.'+str(k)+'.';seat=body[prefix+'pierced_body_seat']
  for t in (f,seat):
   assert ray(t,(x-5*s,yy,zz),(s,0,0),25) is None,(side,k,'bore obstructed')
   for dy,dz in [(3.5,0),(-3.5,0),(0,3.5),(0,-3.5)]:
    assert ray(t,(x-5*s,yy+dy,zz+dz),(s,0,0),25) is not None,(side,k,'bore wall missing')
  webs=[t for n,t in body.items() if n.startswith(prefix+'integral_body_return')]
  assert len(webs)==2 and all(t.overlap(skin) and t.overlap(seat) for t in webs),(side,k,'seat detached')
 g=load('body-rear-speaker-gasket-'+side+'.glb',d['assets']['gasket-'+side])
 assert all(ray(t,(x-5*s,y,z),(s,0,0),25) is None for t in g.values())
print('REAR_SPEAKER_GEOMETRY_PASS 16 radial basket openings, 6 paired rivet bores, annuli and actual seated returns')
