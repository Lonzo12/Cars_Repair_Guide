"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_handles')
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
data=json.loads((P/'model/parts/front_door_handle_positions.json').read_text())['datum']
Y,Z,GRIP,LOCK,BY=data['y'],data['z'],data['grip'],data['cylinder'],data['mountY']
def interp(y,st):
 for (a,x),(b,z) in zip(st,st[1:]):
  if y<=b:return x+(z-x)*max(0,min(1,(y-a)/(b-a)))
 return st[-1][1]
def dep(y,z):
 lower=[(222,-723,-1421),(300,-704,-1427),(415,-650,-1441),(530,-550,-1450),(590,-468,-1454)]
 f=interp(y,[(a,b) for a,b,c in lower]);r=interp(y,[(a,c) for a,b,c in lower])
 return interp(y,[(222,815),(300,830),(415,836),(530,831),(590,820)])+3*math.sin(math.pi*max(0,min(1,(z-f)/(r-f))))
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 # Actual aperture and two real bolt holes through canonical outer stamping.
 q=load('existing-outer-'+side,'painted_outer_stamp')
 for z in (Z,GRIP,LOCK):
  assert not hits(q,at(795,Y,z),(sg,0,0),.070),('outer panel handle aperture blocked',side,z)
 for z in data['mounts']:
  assert not hits(q,at(795,BY,z),(sg,0,0),.070),('outer panel mounting bore blocked',side,z)
 assert hits(q,at(795,Y-30,Z),(sg,0,0),.070),('outer panel missing around handle',side)
 # Distinct molded fascia with actual apertures and blind fastener seats.
 q=load('bezel-'+side)
 for z in (GRIP,LOCK):
  assert not hits(q,at(795,Y,z),(sg,0,0),.075),('bezel opening blocked',side,z)
 for y,z in [(Y,-1357),(BY,-1400),(BY,-1232),(Y+15,GRIP),(Y-15,LOCK)]:
  assert hits(q,at(900,y,z),(-sg,0,0),.085),('missing closed bezel face or bridge',side,y,z)
 q=load('gasket-'+side)
 assert not hits(q,at(795,Y,Z),(sg,0,0),.075),('gasket lumen blocked',side)
 q=load('base-'+side,'stamped_base_support')
 assert not hits(q,at(795,Y,Z),(sg,0,0),.075),('base opening blocked',side)
 for z in data['mounts']:
  assert not hits(q,at(795,BY,z),(sg,0,0),.075),('base mounting bore blocked',side,z)
 # Real aligned hinge-eye bores along Z, independently inspectable parts.
 for z in (-1341,-1253):
  x=dep(Y+8,z)-4.0
  for id,prefix in [('paddle-','hinge_eye'),('base-','fixed_hinge_eye')]:
   q=load(id+side,prefix)
   assert not hits(q,at(x,Y+8,z-12),(0,0,1),.025),('hinge bore blocked',id,side,z)
 # Separate generic cylinder retaining clip is a true open C-section.
 q=load('retainer-'+side)
 x=dep(Y,LOCK)-11.3
 assert not hits(q,at(x-5,Y,LOCK),(sg,0,0),.010),('clip centre is not open',side)
 q=load('cylinder-bracket-'+side)
 assert not hits(q,at(795,Y,LOCK),(sg,0,0),.070),('cylinder support bore blocked',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_HANDLE_GEOMETRY_PASS: pierced canonical panels, bezel/gasket openings, bolt bores, coaxial hinge eyes and external cylinder retainer opening')
