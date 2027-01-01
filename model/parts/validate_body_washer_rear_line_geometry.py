"""Verify actual GLB surfaces and openings, not a hydraulic flow or vehicle fit test."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_washer_rear_line')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_washer_rear_line_positions.json').read_text())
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



d=data['datum'];gx,gy,gz=d['firewall']
# The one actual dash sheet and its insulation each expose a true passage.
for n,needle,r in [('body-context-0','dash.stamped_panel',9),('body-context-1','dash.moulded_sound_absorber',12)]:
 q=[(o,M) for o,M in load(n) if needle in o.name];assert q
 assert not hits(q,(gx,gy,gz+25),(0,0,-1),.055),(n,'firewall passage blocked')
 assert hits(q,(gx+r,gy,gz+25),(0,0,-1),.055),(n,'surrounding dash material missing')
q=load('firewall-grommet')
assert not hits(q,(gx,gy,gz+15),(0,0,-1),.045),'grommet lumen blocked'
assert hits(q,(gx+7.1,gy,gz+15),(0,0,-1),.045),'grommet lip absent'
# Actual six separately inspectable hoses, no solid/capped ends and no
# self-crossing tight bends. Length is a modeled approximation only.
route=['firewall-feed','front-sill','rear-sill','left-quarter','rear-cross','hinge-loop']
for n in route:
 pts=[Vector(p) for p in d['segments'][n]];q=load(n)
 assert len(pts)>3
 for a,b in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  axis=(b-a).normalized();p=a-axis
  assert not hits(q,p,axis,.0025),(n,'hose end closed')
  v=axis.cross(Vector((0,1,0)))
  if v.length<.1:v=axis.cross(Vector((1,0,0)))
  v.normalize();assert hits(q,p+v*2.95,axis,.0045),(n,'hose annulus missing')
 for a,b,c in zip(pts,pts[1:],pts[2:]):
  u,v=b-a,c-b;area=u.cross(v).length
  if area>1e-6:assert u.length*v.length*(c-a).length/(2*area)>3.4,(n,'tight bend crosses hose')
# Verify the front/rear canonical endpoints and every intermediate joint
# are the actual connected route, rather than just coincident loose models.
p=Vector(d['frontStart']);assert (Vector(d['segments'][route[0]][0])-p).length<.02
q=Vector(d['doorStart']);assert (Vector(d['segments'][route[-1]][-1])-q).length<.02
for j,(c,axis) in enumerate(d['bodyJoints']):
 c,axis=Vector(c),Vector(axis).normalized()
 a,b=Vector(d['segments'][route[j]][-1]),Vector(d['segments'][route[j+1]][0])
 for endpoint in (a,b):assert 9.5<(endpoint-c).length<10.2,(j,'disconnected joint')
 q=load('joint-'+str(j+1))
 assert not hits(q,c-axis*15,axis,.03),(j,'closed union bore')
q=load('door-joint');p=Vector(d['doorJoint']);axis=Vector(d['doorAxis']).normalized()
assert not hits(q,p-axis*15,axis,.03),'door union passage obstructed'
# Every new reusable mesh is watertight/manifold after welding GLTF seams.
for n in route+['firewall-grommet','joint-1','clip-1']:
 q=load(n)
 for o,M in q:
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
  assert all(e.is_manifold for e in bm.edges),(n,o.name,'nonmanifold')
  assert all(f.calc_area()>1e-14 for f in bm.faces),(n,o.name,'degenerate face')
  bm.free()
q=load('clip-1');trees={}
for o,M in q:
 key='ring' if 'open_C_ring' in o.name else 'support' if 'integral_support' in o.name else 'pad'
 trees[key]=BVHTree.FromPolygons([M@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
assert trees['ring'].overlap(trees['support']) and trees['support'].overlap(trees['pad']),'floating clip parts'
assert d['totalApproxMm']>3000
print('BODY_WASHER_REAR_LINE_GEOMETRY_PASS: real dash and grommet bores, six open hollow hose segments, canonical endpoints, six open connectors and manifold reusable clip; teaching approximation only')
