"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_hinges')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_hinges_positions.json').read_text())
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







A=Vector(data['axes'][0]['axis']);Q=Vector((0,-A.z,A.y));X=Vector((1,0,0))
a,b=(Vector(k['p']) for k in data['axes'])
assert (a-b).normalized().dot(A)>0.99999
for d in data['axes']:
 lev=d['level'];p=Vector(d['p']);x,y=d['door']
 for key in ['door-leaf-'+lev,'body-leaf-'+lev]:
  q=load(key)
  assert not hits(q,p-35*A,A,.07),('blocked coaxial barrel',key)
  assert hits(q,p-35*A+9*X,A,.07),('missing barrel wall',key)
 for key in ['body-leaf-'+lev,'shim-'+lev,'jamb-'+lev]:
  q=load(key)
  for pos in d['bodyHoles']:
   pos=Vector(pos);assert not hits(q,pos-10*Q,Q,.045),('closed three-lobe mount',key,pos)
 for key in ['door-leaf-'+lev,'existing-1','existing-2' if lev=='upper' else 'existing-3']:
  q=load(key)
  for dy in (-17,17):assert not hits(q,(x,y+dy,-3500),(0,0,1),.35),('blocked door mount',key,dy)
 for name,t in [('fork-bush-'+lev+'-1',-16),('fork-bush-'+lev+'-2',16),('centre-bush-'+lev,0)]:
  q=load(name);assert not hits(q,p+(t-15)*A,A,.04),('closed sleeve',name)
  assert hits(q,p+(t-15)*A+5.8*X,A,.04),('missing sleeve wall',name)
 q=load('pin-'+lev);assert hits(q,p-40*A,A,.08)
x,y=data['check']['door'];pivot=Vector(data['check']['pivot'])
q=load('check-housing');assert not hits(q,(x,y,-3500),(0,0,1),.35)
for dy in (-19,19):assert not hits(q,(x,y+dy,-3500),(0,0,1),.35)
for key in ['check-link','check-bracket']:
 q=load(key);assert not hits(q,pivot-20*Vector((0,1,0)),(0,1,0),.04),('closed check pivot',key)
for n in inst:assert load(n)
print('BODY_BACK_HINGES_GEOMETRY_PASS: coaxial upper/lower barrels, hollow sleeves, three body and two door bores, check passage/pivot and separate hardware; educational reconstruction')
