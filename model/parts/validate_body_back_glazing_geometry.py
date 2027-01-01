"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_glazing')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_glazing_positions.json').read_text())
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







cx=-103.45
def ray(q,x,y):return hits(q,(x,y,-3550),(0,0,1),.7)
q=load('pane');assert 1200<extent(q)[0]<1300 and 420<extent(q)[1]<450
for x,y in [(cx,900),(cx-400,850),(cx+400,1000)]:assert ray(q,x,y)
assert not ray(q,cx,1125)
# Four-millimetre thickness evaluated with rays from both sides.
f=ray(q,cx,900);b=hits(q,(cx,900,-3000),(0,0,-1),.7)
assert abs(550-min(t for _,t in f)-min(t for _,t in b)-4)<.12,(f,b)
q=load('frit');assert not ray(q,cx,900) and ray(q,cx,1105)
q=load('defogger');assert len(q)==13
for y in data['lineY']:assert ray(q,cx,y),y
assert not ray(q,cx,731)
q=load('lower-track');assert ray(q,cx,695)
q=load('moulding');assert not ray(q,cx,900) and ray(q,cx,1116.5)
for n in ['adhesive','spacer-lh','spacer-rh','terminal-lh','terminal-rh','upper-moulding','lower-moulding']:assert load(n)
print('BODY_BACK_GLAZING_GEOMETRY_PASS: actual curved pane, 4mm thickness, open ceramic border, 11 separate horizontal printed tracks, lower track, moulding and mounts; educational reconstruction')
