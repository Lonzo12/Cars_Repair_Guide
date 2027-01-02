"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_roof_side_trim')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_roof_side_trim_positions.json').read_text())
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

for side,sg in [('rh',1),('lh',-1)]:
 obs=load('garnish-'+side);ex=extent(obs);assert ex[1]>450 and ex[2]>750,(side,ex)
 shell=[(o,M) for o,M in obs if 'curved_window_surround' in o.name];assert len(shell)==1
 def probe(y,z,q=shell):return hits(q,(-103.45+sg*550,y,z),(sg,0,0))
 for key in ['window','frontSlot','cover','beltGuideMount']:
  y,z=data['datum'][side][key];assert not probe(y,z),(side,key,'opening blocked')
 assert probe(850,-2650), (side,'forward rim missing')
 assert probe(650,-2900), (side,'lower rim missing')
 y,z=data["datum"][side]["cover"];assert probe(y,z+17) and probe(y,z-17), (side,'cover opening rim missing')
 cover=load('cover-'+side);assert probe(y,z,cover),(side,'separate cap missing')
 assert extent(cover)[1]>90 and extent(cover)[2]>20
print('BODY_ROOF_SIDE_TRIM_GEOMETRY_PASS: both real window apertures, forward webbing slots and visual guide bores, cover openings and separate cap surfaces; visual only')
