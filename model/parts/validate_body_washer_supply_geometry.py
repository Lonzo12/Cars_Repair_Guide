"""Verify actual GLB surfaces and openings, not a hydraulic flow or vehicle fit test."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_washer_supply')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_washer_supply_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(n):
 i=inst[n];x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');W=C@T@C.inverted()
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 q=[(o,W@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH'];assert q,n
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),n
 return q
def hits(obs,p,d,limit=1.2):
 p=C@Vector(p)*.001;d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,(M@b-p).length*1000))
 return out
def extent(q):
 vs=[C.inverted()@M@v.co for o,M in q for v in o.data.vertices]
 return [1000*(max(v[k] for v in vs)-min(v[k] for v in vs)) for k in range(3)]










def ray(q,x,y,z=-3550,limit=.35):return hits(q,(x,y,z),(0,0,1),limit)


d=data['datum']
def local(n):
 i=inst[n]
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 return [(o,o.matrix_world.copy()) for o in bpy.context.scene.objects if o.type=='MESH']
def hit_local(obs,p,axis,limit):
 p=Vector(p)*.001;axis=Vector(axis).normalized();res=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@axis).normalized())
  if ok and (M@b-p).length<limit:res.append((o.name,(M@b-p).length*1000))
 return res
q=local('pump')
# Two open delivery barbs (opposed), a single suction chamber, and three
# distinct unlabelled visible contacts. No verified pressure or pinout.
assert not hit_local(q,(-30,-24,4),(1,0,0),.060),'delivery cross passage obstructed'
assert not hit_local(q,(0,15,0),(0,-1,0),.040),'suction passage blocked before pump chamber'
assert hit_local(q,(0,15,0),(0,-1,0),.060),'rear pump chamber wall absent'
assert len([o for o,M in q if 'visible_terminal_' in o.name])==3
assert not hit_local(q,(3,-24,70),(0,0,-1),.011),'open socket top blocked'
assert hit_local(q,(6,-24,70),(0,0,-1),.018),'socket terminal missing'
q=local('reservoir')
assert not hit_local(q,(65,7,260),(0,0,-1),.020),'filler opening blocked from above'
assert not hit_local(q,(0,-70,27),(0,1,0),.047),'single suction port blocked before reservoir'
for x,y,z in [(-110,39,7),(110,34,12),(-55,67,103)]:
 assert not hit_local(q,(x,y,z+20),(0,0,-1),.04),('tank mounting ear hole blocked',x,y)
 assert hit_local(q,(x+6,y,z+20),(0,0,-1),.04),('tank mounting ear wall missing',x,y)
# Genuine hood snap apertures, with preserved surrounding painted skin.
q=[(o,M) for o,M in load('existing-0') if 'painted_crowned_outer_skin' in o.name]
assert q
for tag,x,y,z,origin,dr in d['nozzles']:
 assert not hits(q,(x,y+20,z),(0,-1,0),.04),('hood washer aperture blocked',tag)
 assert hits(q,(x+9,y+20,z),(0,-1,0),.04),('hood surface missing',tag)
# Endpoints of all four routed hoses are open and annular. Also check
# the estimated curvature exceeds the hose radius everywhere.
for n,k,ro in [('front-feed','frontFeed',3.5),('front-branch-lh','left',3.35),('front-branch-rh','right',3.35),('rear-feed','rearFeed',3.5)]:
 pts=[Vector(p) for p in d[k]];q=load(n)
 for a,b in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  axis=(b-a).normalized();p=a-axis
  assert not hits(q,p,axis,.0025),(n,'hose end not open')
  v=axis.cross(Vector((0,1,0)))
  if v.length<.1:v=axis.cross(Vector((1,0,0)))
  v.normalize();assert hits(q,p+v*2.95,axis,.0045),(n,'hose annulus missing')
 for a,b,c in zip(pts,pts[1:],pts[2:]):
  u,v=b-a,c-b;area=u.cross(v).length
  if area>1e-6:assert u.length*v.length*(c-a).length/(2*area)>ro,(n,'tight bend crosses centerline')
# Check each new individual model for genuine finite triangles and manifold
# surface after welding GLTF export seams. Existing older assets are checked
# for their specific open passages, not reclassified as new geometry.
for n in inst:
 q=load(n);assert extent(q)[0]>0
 if n=='pump' or n.startswith('tank-bolt-') or n.startswith('clip-') or n in ['front-feed','rear-feed','front-branch-lh','front-branch-rh']:
  for o,M in q:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
   assert all(e.is_manifold for e in bm.edges),(n,o.name,'nonmanifold after export weld')
   assert all(f.calc_area()>1e-14 for f in bm.faces),(n,o.name,'degenerate face')
   bm.free()
# Each molded C-ring, stand-off and pad genuinely connect. This catches
# visually floating clip feet even if whole-assembly BVH has no collision.
for n in ['clip-'+str(j) for j in range(1,6)]:
 q=load(n);trees={}
 for o,M in q:
  name=o.name
  k='ring' if 'open_C_ring' in name else 'support' if 'integral_support' in name else 'pad'
  trees[k]=BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
 assert set(trees)=={'ring','support','pad'},n
 assert trees['ring'].overlap(trees['support']),(n,'floating clip support')
 assert trees['support'].overlap(trees['pad']),(n,'floating clip pad')
print('BODY_WASHER_SUPPLY_GEOMETRY_PASS: single reservoir port, dual pump openings, three contacts, actual hood and tank bores, four hollow routes and manifold new GLBs; educational only')
