"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_armrests')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
car=next(q for q in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if q['id']=='vehicle_systems')
existing={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def matrix(i):
 x,y,z=i['rotation'];return Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
def load(name,prefix=None):
 i=inst[name];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']));T=C@matrix(i)@C.inverted()
 q=[(o,T@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH' and (prefix is None or prefix in o.name)]
 assert q,name
 return q
def hits(obs,p,d,limit=1):
 p=C@Vector(p);d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,M@b))
 return out










cx=-.10345


data=json.loads((P/'model/parts/front_door_armrest_positions.json').read_text())['datum']
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def down(q,x,z,limit=.12):return hits(q,at(x,480,z),(0,-1,0),limit)
 def through(q,y,z,x=725,limit=.05):return hits(q,at(x,y,z),(sg,0,0),limit)
 d=data['sides'][side];bx,bz,bw,bl=d['switch'];cupx,cupz,_,_=d['cup']
 # Lower body is open from above, yet genuinely closed at bottom.
 q=load('base-'+side)
 assert not down(q,711,-1150,.050),('body cavity closed',side)
 assert down(q,711,-1150,.105),('body floor missing',side)
 for y,z,card,end in data['mounts']:
  assert not through(q,y,z),('armrest body mounting hole closed',side,y,z)
  assert through(q,y+7,z),('body side wall missing',side,y,z)
 q=load('upper-'+side)
 assert not down(q,bx,bz),('switch carrier aperture closed',side)
 assert not down(q,cupx,cupz),('pull cup aperture closed',side)
 assert down(q,711,-1165),('upper cap wall missing',side)
 q=load('switch-bezel-'+side)
 assert len(d['slots'])==(6 if side=='rh' else 1)
 for xx,zz,w,l,r in d['slots']:
  assert not down(q,xx,zz),('switch socket not actually open',side,xx,zz)
 assert down(q,bx,bz+bl/2-4),('switch panel bridge absent',side)
 q=load('pull-cup-'+side)
 assert not down(q,cupx,cupz,.055),('pull cup cavity obstructed',side)
 assert down(q,cupx,cupz,.085),('pull cup bottom missing',side)
 q=load('cup-liner-'+side);assert down(q,cupx,cupz,.085)
 # Canonical upholstery, foam, and plastic card holes align with fasteners.
 for name in ('existing-card','existing-fabric','existing-fabric-foam'):
  q=load(name+'-'+side)
  for y,z,card,end in data['mounts']:
   assert not through(q,y,z,x=735,limit=.035),('canonical mounting path blocked',side,name,y,z)
 for j,(y,z,card,end) in enumerate(data['mounts']):
  for name in ('spacer','backplate','nut'):
   q=load(name+str(j)+'-'+side);assert not through(q,y,z,x=730,limit=.05),('mount hardware bore obstructed',side,name,j)
  q=load('screw'+str(j)+'-'+side);assert through(q,y,z),('screw missing',side,j)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_ARMREST_GEOMETRY_PASS: open hollow shells, 7 switch sockets, 2 recessed handholds, 4 aligned mounting paths through canonical trim, true backing and retainer bores')
