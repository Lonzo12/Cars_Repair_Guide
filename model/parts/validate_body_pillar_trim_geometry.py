"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_pillar_trim')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_pillar_trim_positions.json').read_text())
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
 for key,minimum in [('a',440),('b-upper',440),('b-lower',330),('cowl',150)]:
  n=key+'-'+side;obs=load(n);ex=extent(obs);assert ex[1]>minimum and ex[2]>40,(n,ex)
  p=Vector(data['datum'][n]['sample']);shell=[(o,M) for o,M in obs if 'open_moulded_shell' in o.name]
  # Genuine thin curved crown and open reverse face: ray from cabin hits
  # face near nominal panel datum; reverse ray reaches its rear skin, not a
  # solid extrusion filling the entire return depth.
  a=hits(shell,p-Vector((sg*25,0,0)),(sg,0,0));b=hits(shell,p+Vector((sg*25,0,0)),(-sg,0,0))
  assert a and b and 23<a[0][1]<28 and 21<b[0][1]<25,(n,a,b)
  for hp in data['datum'][n]['holes']:
   q=Vector(hp);origin=q-Vector((sg*35,0,0))
   assert not hits(shell,origin,(sg,0,0)),(n,'opening blocked')
   assert hits(shell,origin+Vector((0,0,13 if key=='b-upper' else 8)),(sg,0,0)),(n,'opening rim missing')
  if key=='a':
   carriers=[(o,M) for o,M in obs if 'moulded_clip_carrier' in o.name];assert len(carriers)==2,n
   for i in data['instances']:
    if i['side']!=side:continue
    p=Vector(i['p'])*1000-Vector((sg*6.2,0,0))
    assert not hits(carriers,p+Vector((sg*15,0,0)),(-sg,0,0)),(n,'carrier aperture blocked')
    assert hits(carriers,p+Vector((sg*15,0,7)),(-sg,0,0)),(n,'carrier rim missing')
 for j in (1,2):
  n='clip-'+str(j)+'-'+side;obs=load(n);ex=extent(obs);assert min(ex)>10,(n,ex)
  core=[(o,M) for o,M in obs if 'double_flange' in o.name];assert len(core)==1
  p=Vector(next(i['p'] for i in data['instances'] if i['id']==n))*1000
  # Recessed base should be deeper on axis than off-axis, proving actual
  # open recess rather than a painted circle.
  a=hits(core,p-Vector((sg*10,0,0)),(sg,0,0));b=hits(core,p-Vector((sg*10,0,3)),(sg,0,0))
  assert a and b and a[0][1]>b[0][1]+.6,(n,a,b)
print('BODY_PILLAR_TRIM_GEOMETRY_PASS: eight curved open-back shells, true adjuster and cowl holes, real clip carrier openings and double-flange recessed-base clip; visual geometry only')
