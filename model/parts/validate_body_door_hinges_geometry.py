"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_door_hinges')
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
A=Vector((0,1,.5)).normalized()
for side,sg in [('rh',1),('lh',-1)]:
 for lev,y,z,bz,dz,bx,dx in [('lower',.320,-.673,-.620,-.732,.816,.7815),('upper',.430,-.618,-.575,-.677,.8168,.7858)]:
  group=lev+'-'+side;axis=Vector((cx+sg*.75,y,z))
  for key in ['pillar-leaf-'+group,'door-leaf-'+group]:
   q=load(key)
   assert not hits(q,axis-.035*A,A,.07),('blocked pivot through bore',key)
   assert hits(q,axis-.035*A+Vector((sg*.009,0,0)),A,.07),('missing lug wall',key)
  for kind,zz,xx,canonical in [('pillar',bz,bx,'existing-body-side-a-pillar-'+side),('door',dz,dx,'existing-body-front-doors-inner-'+side)]:
   q=load(kind+'-leaf-'+group)
   for dy in (-.012,.012):
    assert not hits(q,(cx+sg*(xx-.032),y+dy,zz+dy*.5),(sg,0,0),.04),('blocked flange bolt bore',kind,group,dy)
   q=load(canonical)
   for dy in (-.012,.012):
    assert not hits(q,(cx+sg*(xx-.032),y+dy,zz+dy*.5),(sg,0,0),.07),('blocked canonical stamp mounting bore',kind,group,dy)
  for name,tc in [('fork-bush-a-'+group,-.015),('fork-bush-b-'+group,.015),('centre-bush-'+group,0)]:
   q=load(name);assert not hits(q,axis+A*(tc-.022),A,.045),('closed bushing',name)
   assert hits(q,axis+A*(tc-.022)+Vector((sg*.0058,0,0)),A,.045),('missing sleeve wall',name)
 q=load('check-housing-'+side)
 assert not hits(q,(cx+sg*.748,.375,-.675),(0,0,-1),.07),('blocked longitudinal check strap passage',side)
 for y in (.3662,.3838):
  assert not hits(q,(cx+sg*.720,y,-.712),(sg,0,0),.05),('closed roller pin support',side,y)
 q=load('check-cover-'+side)
 for y in (.3662,.3838):assert not hits(q,(cx+sg*.72,y,-.712),(sg,0,0),.03),('closed check cover pin bore',side,y)
 q=load('check-link-'+side)
 assert not hits(q,(cx+sg*.748,.355,-.650),(0,1,0),.04),('blocked check pivot link',side)
 q=load('check-bracket-'+side)
 assert not hits(q,(cx+sg*.748,.355,-.650),(0,1,0),.04),('blocked check bracket pivot',side)
 for name,pts in [('existing-body-side-a-pillar-'+side,[(.362,-.607),(.388,-.594)]),('existing-body-front-doors-inner-'+side,[(.362,-.713),(.388,-.700)])]:
  q=load(name)
  for y,z in pts:assert not hits(q,(cx+sg*.76,y,z),(sg,0,0),.10),('blocked existing check mount',name,y,z)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_DOOR_HINGES_GEOMETRY_PASS: coaxial lug and sleeve bores, existing pillar/door mounting holes, check strap/pivot and roller pin passages, nonempty separate meshes')
