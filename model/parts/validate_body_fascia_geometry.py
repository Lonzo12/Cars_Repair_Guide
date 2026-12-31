"""Actual openings in original teaching geometry, not engineering verification."""
import bpy,json,math
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_front_fascia')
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
q=load('lower-cover','lower_painted_skin')
for yy in (.090,-.037):
 for dx in (-.20,0,.20):assert not hits(q,(cx+dx,yy,.48),(0,0,1),.19),('blocked lower air intake',dx,yy)
assert hits(q,(cx,.028,.48),(0,0,1),.19),'missing solid bridge between lower openings'
assert hits(q,(cx+.40,.090,.48),(0,0,1),.19),'missing surrounding lower fascia'
q=load('valance','painted_front_valance')
for yy in (.32,.354,.39):
 for dx in (-.15,0,.15):assert not hits(q,(cx+dx,yy,.48),(0,0,1),.19),('blocked upper grille aperture',dx,yy)
assert hits(q,(cx,.24,.48),(0,0,1),.19),'missing painted lower valance'
q=load('grille','integral_open_horizontal_louver')
for yy in (.318,.342,.366,.39):assert hits(q,(cx+.10,yy,.48),(0,0,1),.19),('missing louver',yy)
for yy in (.330,.354,.378):assert not hits(q,(cx+.10,yy,.48),(0,0,1),.19),('closed louver gap',yy)
q=load('reinforcement','reinforcement_open_pressed_C_section')
assert hits(q,(cx,-.008,.52),(0,0,1),.12),'missing reinforcement front web'
assert not hits(q,(cx,-.008,.54),(0,0,1),.043),'reinforcement rear mouth is not open'
for side,x,sg in [('lh',-.49,-1),('rh',.443,1)]:
 q=load('arm-'+side,'arm_rear_mount_plate')
 for dx in (-.027,.027):
  for yy in (-.040,.013):assert not hits(q,(x+dx,yy,.48),(0,0,1),.12),('blocked arm bolt passage',side,dx,yy)
 assert hits(q,(x,-.013,.48),(0,0,1),.10),('missing arm flange',side)
 q=load('existing-body-front-bumper-mount-'+side)
 for dx in (-.027,.027):
  for yy in (-.040,.013):assert not hits(q,(x+dx,yy,.48),(0,0,1),.12),('existing frame mount blocked',side,dx,yy)
 bx=-.470 if side=='lh' else .430
 q=load('existing-body-front-front-cross-reinf-'+side)
 assert not hits(q,(bx,-.20,.493),(0,1,0),.10),('rear stay mount blocked',side)
 assert hits(q,(bx+.015,-.20,.493),(0,1,0),.10),('missing short reinforcement material',side)
 q=load('side-support-'+side,'moulded_side_retainer')
 for zz in (.370,.401,.432):assert not hits(q,(cx+sg*.74,.193,zz),(sg,0,0),.13),('blocked side-retainer slot',side,zz)
 assert hits(q,(cx+sg*.74,.199,.401),(sg,0,0),.13),('missing side retainer',side)
q=load('licence-bracket','licence_mount_frame')
assert not hits(q,(cx,.054,.58),(0,0,1),.10),'solid licence placeholder'
assert hits(q,(cx,.115,.58),(0,0,1),.10),'missing open bracket rim'
for name in inst:
 q=load(name);assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),name
print('BODY_FASCIA_GEOMETRY_PASS: separate real upper/lower intakes, open grille louvers, frame bolt bores, reinforcement open profile, side retainer slots, licence bracket and nonempty meshes')
