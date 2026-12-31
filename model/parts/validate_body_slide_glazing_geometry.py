"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_slide_glazing')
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
data=json.loads((P/'model/parts/body_slide_glazing_positions.json').read_text())['datum']
prev=json.loads((P/'model/parts/rear_slide_door_positions.json').read_text())['datum']
def cl(t):return max(0,min(1,t))
def interp(y,st):
 for (a,x),(b,z) in zip(st,st[1:]):
  if y<=b:return x+(z-x)*cl((y-a)/(b-a))
 return st[-1][1]
def winx(s,y,z):
 f=interp(y,[(594,819),(650,811),(745,795),(850,775),(950,751),(1096,705)])
 zf=interp(y,[(594,-1587),(650,-1590),(745,-1595),(930,-1600),(1096,-1604)])
 zr=interp(y,[(632,-2463),(745,-2480),(900,-2507),(1096,-2538)])
 oldy=(y+359.85)/1000;w=1000*(.798-.226*(oldy-.95)+.013*math.sin((oldy-.95)*5.7))+14
 u=cl((zf-z)/(zf-zr));return f+(w-f)*u
for side,sg in [('rh',1),('lh',-1)]:
 for key,samples in [('moving',data[side]['mainSamples']),('fixed',data[side]['fixedSamples'])]:
  q=load(key+'-'+side)
  for x,y,z in samples:
   a=hits(q,((x+sg*30)*.001,y*.001,z*.001),(-sg,0,0),.06)
   b=hits(q,((x-sg*30)*.001,y*.001,z*.001),(sg,0,0),.06)
   assert a and b,('two pane surfaces absent',side,key,x,y,z)
   assert abs(abs(a[0][1].x-b[0][1].x)-.0035)<.00018,('incorrect pane thickness',side,key,a,b)
 q=load('existing-window-frame-'+side)
 for sample in prev['sides'][side]['slotSamples']:
  a=Vector([v*.001 for v in sample['start']]);b=Vector([v*.001 for v in sample['end']]);d=(b-a).normalized()
  assert not hits(q,a-d*.001,d,(b-a).length),('pane slot blocked',side)
 # Probe the real open U-shaped run in upper horizontal section and divider
 # insert, not just a painted black border.
 q=load('main-run-'+side);z=-2000
 def pt(x,y,z):return (cx+sg*x*.001,y*.001,z*.001)
 a=pt(winx(sg,1060,z)-9.4,1060,z);b=pt(winx(sg,1073,z)-9.4,1073,z);d=(Vector(b)-Vector(a)).normalized()
 assert not hits(q,a,d,.004),('run mouth blocked',side)
 assert hits(q,a,d,.017),('run root missing',side)
 for dx in (-5.4,-13.4):
  aa=pt(winx(sg,1060,z)+dx,1060,z)
  assert hits(q,aa,d,.017),('missing run lip',side,dx)
 q=load('fixed-gasket-'+side);z=-2405
 a=pt(winx(sg,1060,z)-9.4,1060,z);b=pt(winx(sg,1073,z)-9.4,1073,z);d=(Vector(b)-Vector(a)).normalized()
 assert not hits(q,a,d,.004),('fixed gasket mouth blocked',side)
 assert hits(q,a,d,.017),('fixed gasket root missing',side)
 q=load('moving-'+side)
 for z in (-1800,-2000,-2200):
  t=cl((-z-1605)/855);y=594+38*t*t*(3-2*t)+12
  assert hits(q,pt(870,y,z),(-sg,0,0),.20),('main pane does not reach into slot',side,z)
 q=load('division-run-'+side);y=850;z=interp(y,[(620,-2297),(745,-2310),(1090,-2348)])
 a=pt(winx(sg,y,z+11)-9.5,y,z+11)
 assert not hits(q,a,(0,0,-1),.005),('divider run mouth blocked',side)
 assert hits(q,a,(0,0,-1),.015),('divider run root missing',side)
 for j,(x,y,z) in enumerate(data[side]['mainBottom'],1):
  q=load('shoe-'+side+'-'+str(j));p=(x*.001,(y+8)*.001,z*.001)
  assert not hits(q,p,(0,-1,0),.01),('shoe slot obstructed',side,j)
  assert hits(q,p,(0,-1,0),.02),('shoe root absent',side,j)
  assert not hits(q,((x-sg*15)*.001,(y-14.5)*.001,z*.001),(sg,0,0),.03),('regulator mounting bore obstructed',side,j)
  q=load('shoe-pad-'+side+'-'+str(j))
  assert not hits(q,p,(0,-1,0),.01),('rubber shoe slot blocked',side,j)
  assert hits(q,p,(0,-1,0),.019),('rubber shoe base absent',side,j)
 q=load('door-seal-'+side);point=data[side]['sealPoints'][12];p=tuple(v*.001 for v in point);h=hits(q,p,(sg,0,0),.009)
 assert h and .0018<abs(h[0][1].x-p[0])<.0031,('perimeter seal cavity absent',side)
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_SLIDE_GLAZING_GEOMETRY_PASS: actual pane thickness for both glasses, through-slot, open glass runs, shoe bores and hollow door seal')
