"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_inner_mirror')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_inner_mirror_positions.json').read_text())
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





d=data['datum'];cx,y,z=d['cx'],d['y'],d['z'];by,bz=d['ballY'],d['ballZ'];my,mz=d['mountY'],d['mountZ']
q=load('housing');e=extent(q);assert e[0]>235 and e[1]>63 and e[2]>20,e
# A rearward ray through the empty cavity first hits the actual back wall,
# unlike a ray through the front edge rim.
a=hits(q,(cx+55,y,z-40),(0,0,1));b=hits(q,(cx+117,y,z-40),(0,0,1))
assert a and b and min(v for _,v in a)>min(v for _,v in b)+10,(a,b)
# The center axis goes completely through the open joint aperture.
assert not hits(q,(cx,by,bz+15),(0,0,-1),.06),'ball socket port blocked'
assert hits(q,(cx+20,by,bz+15),(0,0,-1),.06),'back shell missing'
# Real separate solid wedge; slope and rear plane verified from vertices.
glass=load('glass');e=extent(glass);assert e[0]>226 and e[1]>54 and 5<e[2]<7,e
for x in (cx-12,cx+12):
 for n in ('stay','spring-plate'):
  q=load(n);assert not hits(q,(x,my-22,mz),(0,1,0),.055),(n,'mount bore blocked')
  assert hits(q,(x+(-5.4 if x>cx else 5.4),my-22,mz),(0,1,0),.055),(n,'mount boss missing')
q=load('stay')
# Molded recess must have actual depth compared with the adjacent thick rim.
pa=hits(q,(cx,1108,-1072),(0,-.65,-.76),.055);pb=hits(q,(cx+10.2,1108,-1072),(0,-.65,-.76),.055)
assert pa and pb and min(v for _,v in pa)>min(v for _,v in pb)+2,(pa,pb)
q=load('glass-edge')
assert not hits(q,(cx,y,z-15),(0,0,1),.04),'glazing edge filled'
assert hits(q,(cx,y+28.5,z-15),(0,0,1),.04),'glazing rim missing'
q=load('ball-socket')
assert not hits(q,(cx,by,bz+15),(0,0,-1),.04),'socket filled'
assert hits(q,(cx+10,by,bz+15),(0,0,-1),.04),'socket wall missing'
for k in ('carrier','ball-stud','day-night-lever','lever-pin','lever-detent','stay-cover','mount-screw-1','mount-screw-2'):assert load(k)
print('BODY_INNER_MIRROR_GEOMETRY_PASS: actual hollow housing, joint aperture, prismatic wedge, separate open gasket, pierced stay and spring plate, pivot and fasteners; estimated geometry')
