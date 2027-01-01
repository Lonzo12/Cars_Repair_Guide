"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_protection')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_slide_protection_positions.json').read_text())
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
for side,s in [('rh',1),('lh',-1)]:
 def across(q,y,z):return hits(q,(-103.45+s*570,y,z),(s,0,0))
 q=load('cover-'+side);assert extent(q)[2]>740,'service barrier shortened'
 for y,z in [(407,-1827),(420,-2180),(385,-1760),(390,-2240)]:
  assert across(q,y,z),('main service opening not covered',side,y,z)
 for y,z in [(552,-1808),(531,-1900),(531,-1932),(290,-1775),(290,-2195),(423,-1640),(537,-2030),(548,-2280),(505,-2001.3),(327,-2018),(354,-2018),(339,-2051.5)]:
  assert not across(q,y,z),('designed clearance closed',side,y,z)
 for y,z in [(531,-1878),(531,-1950),(505,-1978),(327,-1996)]:
  assert across(q,y,z),('clearance removed too much of membrane',side,y,z)
 q=load('bead-'+side);assert extent(q)[2]>700 and extent(q)[1]>240,'perimeter bead incomplete'
 q=load('lower-seal-'+side);assert extent(q)[2]>680 and extent(q)[1]>20,'lower seal strip missing'
 for j,(x,y,z) in enumerate(data['datum'][side]['stripClips']):
  assert not across(q,y,z),('clip bore blocked',side,j)
  assert across(q,y,z+8),('clip bore absent surrounding strip',side,j)
  assert across(load('strip-clip-'+str(j)+'-'+side),y,z),('retainer absent',side,j)
  # re-import lower seal because Blender resets scene on import
  q=load('lower-seal-'+side)
 q=load('panel-protector-'+side);assert extent(q)[2]>740,'lower panel protector shortened'
 q=load('secondary-seal-'+side);assert extent(q)[1]>380,'secondary vertical edge seal shortened'
 for n in inst:
  if n.endswith('-'+side):load(n)
print('SLIDE_PROTECTION_GEOMETRY_PASS: finite original GLBs, barrier covers both actual service openings, separate real mounting/connector reliefs, long lower strip clip holes and retainer stems, bead and secondary strip')
