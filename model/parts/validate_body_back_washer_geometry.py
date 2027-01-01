"""Verify actual GLB surfaces and openings, not a hydraulic flow or vehicle fit test."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_washer')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_washer_positions.json').read_text())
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

d=data['datum'];x,y,z=d['nozzle']
def ray(q,p,axis,limit=.025):return hits(q,p,axis,limit)
q=load('nozzle')
assert not ray(q,(x,y,z+15),(0,0,-1),.012),'nozzle feed bore obstructed'
assert ray(q,(x+4,y,z-18),(0,0,1),.022),'nozzle head missing'
p=Vector(d['jetPoint']);axis=Vector(d['jetAxis'])
q=load('jet-insert');assert not ray(q,p+axis*5,-axis,.009),'jet bore closed'
q=load('nozzle-seal');assert not ray(q,(x,y,z-5),(0,0,1),.012),'seal centre blocked'
assert ray(q,(x+5.7,y,z-5),(0,0,1),.012),'seal absent'
q=load('existing-0');assert not ray(q,(x,y,z-13),(0,0,1),.025),'outer sheet nozzle bore closed'
assert ray(q,(x+8,y,z-13),(0,0,1),.025),'outer sheet absent'
q=load('existing-2');assert not ray(q,(x,y,z-13),(0,0,1),.055),'upper door reinforcement bore closed'
assert ray(q,(x+20,y,z-13),(0,0,1),.055),'upper reinforcement absent'
for n,k in [('nozzle-hose','terminal'),('upper-door-hose','upper'),('lower-door-hose','lower'),('hinge-hose','hinge')]:
 pts=[Vector(p) for p in d[k]];q=load(n)
 for a,b in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  axis=(b-a).normalized();p=a-axis*1.0
  assert not ray(q,p,axis,.0025),(n,'hose end not open')
  v=axis.cross(Vector((0,1,0)))
  if v.length<.1:v=axis.cross(Vector((1,0,0)))
  v.normalize()
  assert ray(q,p+v*2.95,axis,.0045),(n,'annular hose wall missing')
for n,k,route in [('upper-joint','upperJoint','terminal'),('left-joint','leftJoint','upper'),('check-valve','valve','lower')]:
 pts=d[route];axis=(Vector(pts[-1])-Vector(pts[-2])).normalized();p=Vector(d[k]);q=load(n)
 assert not ray(q,p-axis*20,axis,.04),(n,'connector passage closed')
for n in inst:
 q=load(n);assert extent(q)[0]>0
 if not n.startswith('existing-'):
  for o,M in q:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
   assert all(e.is_manifold for e in bm.edges),(n,o.name,'nonmanifold after glTF weld')
   assert all(f.calc_area()>1e-14 for f in bm.faces),(n,o.name,'degenerate face')
   bm.free()
print('BODY_BACK_WASHER_GEOMETRY_PASS: outer and header actual openings, nozzle stem, jet, gasket, four tube end bores and three connector passages; educational static parts only')
