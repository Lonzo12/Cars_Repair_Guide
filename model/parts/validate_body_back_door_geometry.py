"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_back_door_shell')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_back_door_positions.json').read_text())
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






cx=data['datum']['cx']
def ray(q,x,y):return hits(q,(x,y,-3550),(0,0,1),.7)
# Clear real window aperture, solid edge and lower panel.
for n in ('outer-panel','inner-panel'):
 q=load(n);ex=extent(q);assert ex[0]>1280 and ex[1]>680 and ex[2]>230,(n,ex)
 for x,y in [(cx,900),(cx-400,850),(cx+400,1000)]:assert not ray(q,x,y),('blocked window',x,y)
 assert ray(q,cx+78,1140), 'upper window frame missing'
 assert ray(q,cx+620,650), 'lower outer frame missing'
# Actual formed licence recess: compare central and outside depths at
# same Y; centre crown otherwise is outward, so inward pocket is strong.
outer=load('outer-panel');a=ray(outer,cx,506);b=ray(outer,cx+345,506)
assert a and b and min(v for _,v in a)>min(v for _,v in b)+20,(a,b)
for x,y in [(cx-523,602),(cx+83,615),(cx-103,567),(cx+103,567),(cx-103,531),(cx+103,531),(cx,1140)]:
 assert not ray(outer,x,y),('blocked outer opening',x,y)
inner=load('inner-panel')
for p in data['probes']:
 x,y=p['p'];assert not ray(inner,x,y),('blocked inner opening',p)
# The bridge between central slots is not a missing panel.
assert ray(inner,cx,568),'central bridge missing'
for x,y in data['datum']['hinges']:
 for dy in (-17,17):assert not ray(inner,x,y+dy),('RH bolt hole blocked',x,y+dy)
for dx,dy in [(8,-18),(-7,0),(8,18)]:assert not ray(inner,cx-664+dx,551+dy),'blocked latch mounting bore'
for dx,dy in [(-57,-48),(49,42),(145,-48)]:assert not ray(inner,cx+83+dx,615+dy),'blocked rear wiper carrier mounting hole'
assert not ray(inner,cx+646,610),'blocked check strap passage'
for dy in (-19,19):assert not ray(inner,cx+646,610+dy),'blocked check mount'
for n in ('hinge-reinforcement-upper','hinge-reinforcement-lower','latch-reinforcement','upper-reinforcement','lower-reinforcement','window-seat'):assert load(n)
seat=load('window-seat');assert not ray(seat,cx,900) and ray(seat,cx,1119),'window flange not open'
print('BODY_BACK_DOOR_GEOMETRY_PASS: curved skins, open window, real licence pocket, handle/wiper/lamp and service apertures, right hinge bores and window support; educational reconstruction')
