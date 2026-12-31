"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_rear_slide_doors')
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







data=json.loads((P/'model/parts/rear_slide_door_positions.json').read_text())['datum']
def interp(y,st):
 for (a,x),(b,z) in zip(st,st[1:]):
  if y<=b:return x+(z-x)*min(1,max(0,(y-a)/(b-a)))
 return st[-1][1]
for side,sg in [('rh',1),('lh',-1)]:
 def at(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 def across(q,y,z,x=700,limit=.18):return hits(q,at(x,y,z),(sg,0,0),limit)
 q=load('outer-'+side)
 assert not across(q,522,-1684),('outer handle opening blocked',side)
 for y,z,r in data['doorHandleMounts']:assert not across(q,y,z),('outer handle mounting hole blocked',side,y,z)
 assert across(q,480,-2050),('outer skin missing',side)
 for z in (-1630,-1820,-2020,-2220,-2390):
  assert not across(q,387,z),('outer side moulding mount passage blocked',side,z)
 q=load('inner-'+side)
 for y,z in [(407,-1827),(420,-2180),(407,-1740),(420,-2100)]:
  assert not across(q,y,z),('inner service aperture obstructed',side,y,z)
 assert across(q,532,-2000),('inner pressing crown missing',side)
 for y,z in [(274,-1615),(293,-1620),(271,-2402),(290,-2402),(505,-2402),(531,-2402),(476,-2405),(524,-2405)]:
  assert not across(q,y,z),('future mounting provision blocked',side,y,z)
 q=load('bracket-'+side)
 assert not across(q,502,-2405),('bracket relief missing',side)
 for y in (476,524):assert not across(q,y,-2405),('actual bracket hole blocked',side,y)
 assert across(q,490,-2419),('bracket folded surface missing',side)
 q=load('window-frame-'+side)
 assert not across(q,850,-2000),('window frame not genuinely open',side)
 assert across(q,1089,-2000),('upper window perimeter missing',side)
 assert across(q,850,-1611),('front window perimeter missing',side)
 for sample in data['sides'][side]['slotSamples']:
  a=Vector([x*.001 for x in sample['start']]);b=Vector([x*.001 for x in sample['end']]);d=(b-a).normalized()
  assert not hits(q,a-d*.001,d,(b-a).length),('window rail slot blocked',side,sample)
  assert hits(q,a-d*.001+Vector((sg*.0043,0,0)),d,(b-a).length),('separate rail lip missing',side,sample)
 q=load('division-'+side)
 y=850;z=interp(y,[(620,-2297),(745,-2310),(1090,-2348)])
 f=775.;zf=interp(y,[(594,-1587),(650,-1590),(745,-1595),(930,-1600),(1096,-1604)])
 zr=interp(y,[(632,-2463),(745,-2480),(900,-2507),(1096,-2538)])
 oldy=(y+359.85)/1000
 w=1000*(.798-.226*(oldy-.95)+.013*math.sin((oldy-.95)*5.7))+14
 u=(zf-z)/(zf-zr);x=f+(w-f)*u
 assert not hits(q,at(x-9,y,z+12),(0,0,-1),.007),('division channel mouth blocked',side)
 assert hits(q,at(x-9,y,z+12),(0,0,-1),.022),('division channel root absent',side)
 q=load('intrusion-beam-'+side)
 pts=[Vector([x*.001 for x in t]) for t in data['sides'][side]['beamPoints']]
 d=(pts[1]-pts[0]).normalized();a=pts[0]-d*.001
 assert not hits(q,a,d,.018),('intrusion beam lumen not open',side)
 perp=d.cross(Vector((0,1,0))).normalized()
 assert hits(q,a+perp*.0065,d,.018),('intrusion beam wall missing',side)
 for key in ('belt-reinf','front-guide','rear-guide'):
  q=load(key+'-'+side);assert sum(len(o.data.polygons) for o,M in q)>24
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_REAR_SLIDE_DOOR_GEOMETRY_PASS: actual outer handle/moulding apertures, inner service and bracket holes, open window frames and channels, hollow reinforcement beams')
