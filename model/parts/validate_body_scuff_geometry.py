"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_scuff_plates')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_scuff_positions.json').read_text())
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
 for key in ('front-outer','front-inner','rear'):
  n=key+'-'+side;obs=load(n);e=extent(obs);assert e[2]>600 and e[0]>24 and e[1]>5,(n,e)
  # At an ordinary crown point, an upward ray from the open underside
  # must traverse the hollow air gap before reaching the thin outer skin.
  x0,x1,y,z=data['datum'][n]['profile'][1];x=-103.45+sg*(x0+x1)/2
  hits_under=hits(obs,(x,y-10,z),(0,1,0))
  assert hits_under and 7<min(h[1] for h in hits_under)<9,(n,hits_under)
  top=hits(obs,(x,y+10,z),(0,-1,0))
  assert top and 9<min(h[1] for h in top)<11,(n,top)
  # Clip passage on rear plate is a real open hole; hidden clips sit
  # in slots of molded pads rather than drilling through finished face.
  mount=data['datum'][n]['mounts'][0];x,y,z=mount['point']
  if key=='rear':
   assert not hits(obs,(x,y+12,z),(0,-1,0)),(n,'clip hole blocked')
   assert hits(obs,(x+sg*7,y+12,z),(0,-1,0)),(n,'rim missing')
  else:
   pad=[(o,m) for o,m in obs if 'mounting_pad' in o.name]
   assert len(pad)==2
   assert not hits(pad,(x,y-12,z),(0,1,0)),(n,'hidden retainer slot blocked')
   assert hits(pad,(x+sg*6,y-12,z),(0,1,0)),(n,'mounting pad absent')
 for id in inst:
  if id.startswith(('clip-','clamp-')) and ('-'+side in id):
   q=load(id);assert min(extent(q))>4,id
print('BODY_SCUFF_GEOMETRY_PASS: original molded shell, open underside, hidden clamp slots, genuine rear retainer bore, 6 plates and separate fasteners; visual geometry only')
