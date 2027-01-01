"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_headlining')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_headlining_positions.json').read_text())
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


obs=load('shell');ex=extent(obs);assert ex[0]>1150 and ex[2]>1900 and ex[1]>15,(ex)
def probe(x,z,q=obs,y=1000):return hits(q,(x,y,z),(0,1,0))
for h in data['holes']:
 x,z=h['x'],h['z'];assert not probe(x,z),(h,'opening blocked')
 d=h.get('dx',2*h.get('r',0))/2+3
 assert probe(x+d,z) and probe(x-d,z),(h,'missing opening rim')
assert probe(-103.45,-1800), 'continuous headliner missing'
for i in data['instances']:
 if i['group']!='spacers':continue
 n=i['id'];q=load(n);assert len(q)>10,(n,'lattice missing')
 screws=[s for s in data['instances'] if s['asset']=='screw' and s['id'].startswith(n.replace('spacer','screw')+'-')]
 assert len(screws)==(3 if 'front' in n else 2)
 for s in screws:
  x,y,z=[k*1000 for k in s['p']]
  assert not probe(x,z,q,y-20),(n,'fastener bore blocked')
  assert probe(x+5,z,q,y-20),(n,'boss missing')
 # A ray through an open lattice cell and another through the rail.
 x,y,z=[k*1000 for k in i['p']]
 assert not probe(x+4,z+23,q,y-25),(n,'lattice cell blocked')
 assert probe(x+12,z+23,q,y-25),(n,'longitudinal rail missing')
for n in ['silencer-one','silencer-two-1','front-pad','clip-1','screw-front-rh-1']:
 assert load(n)
print('BODY_HEADLINING_GEOMETRY_PASS: curved solid roof trim, real lamp and mount openings, pierced lattice spacers, separate pads and hardware; illustrative geometry only')
