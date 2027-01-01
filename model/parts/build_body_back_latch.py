"""Static exterior service reconstruction of EXZ10 back door lock and stops.
Photo-based cast/formed external covers only; no locking mechanism,
engagement or actuation simulation. All dimensions illustrative."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
exec('def inner_z(x,y):'+(P/'build_body_back_door.py').read_text().split('def inner_z(x,y):')[1].split('def i_face')[0])
st=material('Passivated latch mounting steel',(.55,.60,.60,1),.75,.36)
dk=material('Black moulded latch cover',(.065,.073,.078,1),.07,.57)
br=material('Machined zinc-coated mounting hardware',(.68,.71,.73,1),.8,.35)
rb=material('Moulded rubber bump stop',(.03,.04,.045,1),.01,.85)
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.10)):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-latch-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex)
def reuse(n,asset,p,g,ex=(0,.06,-.07),rot=(0,0,0)):
 inst(n,asset,[v*.001 for v in p],g,ex);instances[-1]['r']=list(rot)
def roundrect(x,y,w,h,r=5):
 return poly_round([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,12)
def flat(n,x,y,w,h,z0,z1,mat,r=5):return prism(n,roundrect(x,y,w,h,r),mat,z0,z1)
def flange(n,x,y,w,h,off,th,mat):
 q=sheet(n,lambda u,v:(x+(u-.5)*w,y+(v-.5)*h,inner_z(x+(u-.5)*w,y+(v-.5)*h)+off),30,44,(0,0,th),mat)
 triang(q);return q
def ring(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64,'Z');cut(q,cyl('_bore',ri,h+8,p,mat,48,'Z'));return q
def screw(n,r,L,R,mat):
 # Seating surface at local z=0 with generic recessed drive.
 h=cyl(n+'.head',R,3.2,(0,0,1.6),mat,48,'Z')
 cut(h,cyl('_generic_drive',R*.39,2.1,(0,0,2.9),mat,6,'Z'))
 return [cyl(n+'.shank',r,L,(0,0,-L/2),mat,48,'Z'),h]
ref='69110-46010'
x=CX-664;y=551
mounts=[(x+8,y-18),(x-7,y),(x+8,y+18)]
# Photo shows a formed silver face with three bores and a dark protective
# cover; the opaque housing deliberately omits security-sensitive internals.
face=flange('back_latch.formed_mounting_face',x,y,28,57,5.0,2.0,st)
seal=flange('back_latch.thin_mounting_gasket',x,y,28,57,3.5,1.0,rb)
bosses=[];seats=[]
for xx,yy in mounts:
 for q in (face,seal):cut(q,zhole('_three_mount_holes',xx,yy,3.7))
 top=max(inner_z(xx+5.8*cos(i*pi/24),yy+5.8*sin(i*pi/24)) for i in range(48))+9.2
 lo=max(inner_z(xx+5.5*cos(i*pi/24),yy+5.5*sin(i*pi/24)) for i in range(48))+7.15
 bosses.append(ring('back_latch.raised_fastener_seat',3.7,5.5,top-lo,(xx,yy,(top+lo)/2),st))
 seats.append(top+.25)
finish('mounting-face',[face,*bosses],ref+' (в составе)','Штампованная лицевая пластина замка задней двери','Rear door latch three-bolt mounting face','latch',ex=(-.04,.03,-.04))
finish('gasket',[seal],ref+' (условная прокладка)','Прокладка корпуса замка','Rear latch backing gasket','latch',ex=(-.02,-.04,-.07))
# Curving stamped external carrier with visible holes and an opaque case
# on its inboard end. Does not expose the moving latch or internal drive.
z=-3347
profile=poly_round([(x+17,y-29),(x+42,y-32),(x+57,y-25),(x+86,y-14),(x+94,y+6),(x+85,y+24),(x+45,y+30),(x+19,y+23)],9,14)
carrier=prism('back_latch.stamped_curved_external_carrier',profile,st,z,z+3)
for xx,yy,r in [(x+28,y-18,4),(x+34,y+19,4),(x+46,y-20,3.2),(x+73,y+19,3.2)]:
 cut(carrier,zhole('_visible_carrier_bore',xx,yy,r,z,24))
def bent_bridge():
 poly=[(x+14.6,-3355.7),(x+20,-3355.7),(x+28,-3347.4),(x+31,-3347.4),(x+31,-3344.6),(x+27,-3344.6),(x+18,-3352.8),(x+14.6,-3352.8)]
 vs=[(xx,yy,zz) for yy in (y-7,y+7) for xx,zz in poly];N=len(poly)
 return mesh('back_latch.formed_external_carrier_bend',vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],st)
finish('carrier',[carrier,bent_bridge()],ref+' (в составе)','Изогнутый стальной кронштейн корпуса замка','Curved exterior latch carrier','latch',ex=(.08,.015,0))
# Broad kidney-shaped protective shell and rounded raised cover.
casepoly=poly_round([(x+40,y-16),(x+65,y-23),(x+91,y-16),(x+104,y-7),(x+103,y+16),(x+80,y+24),(x+54,y+20),(x+42,y+8)],10,14)
case=prism('back_latch.opaque_black_case',casepoly,dk,z+3.5,z+14)
lidpoly=poly_round([(x+45,y-11),(x+65,y-18),(x+86,y-12),(x+94,y-4),(x+93,y+10),(x+78,y+18),(x+58,y+15),(x+47,y+6)],7,14)
lid=prism('back_latch.raised_opaque_cover',lidpoly,dk,z+14.3,z+17)
finish('case',[case],ref+' (в составе)','Непрозрачный чёрный корпус замка','Opaque black rear latch case','latch',ex=(.06,.075,.03))
finish('cover',[lid],ref+' (в составе)','Наружная крышка корпуса замка','Rear latch protective cover','latch',ex=(.095,.10,.08))
# Recessed connector shell; no wiring or pinout asserted. Generic cavity,
# mating geometry not dimensioned, no individual contacts modeled here.
conn=flat('back_latch.connector_recessed_shell',x+116,y+2,21,22,z+5,z+23,dk,6)
cut(conn,flat('_open_connector_socket',x+116,y+2,15,16,z+10,z+27,dk,4))
finish('connector',[conn],ref+' (в составе)','Корпус разъёма замка','Recessed latch connector housing','latch',ex=(.14,0,.03))
finish('latch-screw',screw('back_latch.m6_mount',2.85,12,5.4,br),'90148-60022 / A0005','Винт крепления замка задней двери','Rear latch mounting screw',origin=(0,0,0))
for j,(xx,yy) in enumerate(mounts):reuse('latch-screw-'+str(j+1),'latch-screw',(xx,yy,seats[j]),'latch',(-.06,(j-1)*.05,.05))
# Existing 69410-20070 plate and U-bar are reused in a new physical copy.
# Rotate the original LH datum half-turn about the vertical axis.
old=json.loads((P/'front_door_latch_positions.json').read_text())
striker_c=Vector((x,y,-3326))
original=next(i for i in old['instances'] if i['id']=='striker-plate-lh')
base=Vector(original['p'])*1000
def tx(p):
 d=Vector(p)*1000-base
 return striker_c+Vector((-d.x,d.y,-d.z))
for n,oldid in [('striker-plate','striker-plate-lh'),('striker-bar','striker-bar-lh'),('striker-shim','striker-shim-lh')]:
 i=next(i for i in old['instances'] if i['id']==oldid)
 reuse(n,'reuse:'+i['name'],tx(i['p']),'striker',(-.055,.01,-.065),rot=(0,pi,0))
# Rear striker fasteners separately modeled because EPC 90148-80035 differs
# from generic front screw. Two mounting bores on the estimated jamb land.
finish('striker-screw',screw('back_striker.m8_mount',3.65,12,6.0,br),'90148-80035 / 80040','Винт ответной планки задней двери','Rear back-door striker screw',origin=(0,0,0))
# Formed mount plane follows reused LH striker, with clearance holes.
def support_z(xx,yy):return striker_c.z+2.95+.25*(xx-striker_c.x)+.071*(yy-y)
land=sheet('back_striker.pierced_jamb_land',lambda u,v:(x+(u-.5)*22,y+(v-.5)*65,support_z(x+(u-.5)*22,y+(v-.5)*65)),20,36,(0,0,3.0),steel)
triang(land)
for yy in (y-20,y+20):cut(land,zhole('_striker_jamb_bore',x,yy,4.4,support_z(x,yy),30))
finish('striker-land',[land],'в составе кузова; условная опора','Кузовная опорная площадка ответной планки','Back door striker body mounting land','striker',ex=(-.08,.035,.04))
for j,yy in enumerate((y-20,y+20)):
 # Seat in front of the rotated sloped plate; axis points toward body.
 h=striker_c.z-1.35+.071*(yy-y)-1.7
 reuse('striker-screw-'+str(j+1),'striker-screw',(x,yy,h),'striker',(-.07,(j-.5)*.075,-.075),rot=(0,pi,0))
# Lower rubber bumper: visible tapered stem and flange, one piece.
bx=CX-568;by=488;bz=max(inner_z(bx+11*cos(i*pi/32),by+11*sin(i*pi/32)) for i in range(64))+3.5
def lathe(n,profile):
 N=64;v=[(bx+r*cos(i*2*pi/N),by+r*sin(i*2*pi/N),bz+dz) for r,dz in profile for i in range(N)]
 f=[tuple(reversed(range(N))),tuple(range((len(profile)-1)*N,len(profile)*N))]
 for j in range(len(profile)-1):
  for i in range(N):f.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
 return mesh(n,v,f,rb,True)
bumper=[lathe('back_door.lower_stop.moulded_rounded_cap_and_stem',[(3.8,-9),(4.7,-7.8),(4.9,-4),(4.9,-1.3),(10.8,-1.2),(11,0),(11,2.5),(10.5,2.7),(10.5,3.3),(10.0,6.6),(9.4,9.8),(8.6,11),(7.2,11.7),(1.0,11.9)])]
finish('lower-stop',bumper,'67282-46010','Нижний резиновый упор задней двери','Rear door lower rubber stopper','stops',ex=(0,-.075,.07))
# Separate left locating stops, a mating pair with an open pocket.
# Educational positions/contours, not claimed to be OEM mating dimensions.
sx0=CX-636;sy=494;sz=inner_z(sx0,sy)+4.5
f=flange('back_door.locator.female_mount',sx0,sy,36,23,3,2,st)
for xx in (sx0-13,sx0+13):cut(f,zhole('_female_locator_mount_bore',xx,sy,3.6))
pocket=flat('back_door.locator.open_female_recess',sx0,sy,15,19,sz+4,sz+15,dk,5)
cut(pocket,flat('_open_mating_pocket',sx0,sy,11,11,sz+7,sz+20,dk,3))
finish('female-stop',[f,pocket],'69403-46010 / 46011','Левая ответная направляющая задней двери','LH back door female side locator','stops',ex=(-.035,-.06,-.05))
male=flat('back_door.locator.male_wedge_base',sx0,sy,32,18,sz+21,sz+24,st,5)
for xx in (sx0-11.5,sx0+11.5):cut(male,zhole('_male_locator_mount_bore',xx,sy,3.6,sz+22,30))
nose=prism('back_door.locator.buffer_nose',roundrect(sx0,sy,10,9,3),rb,sz+9,sz+20)
finish('male-stop',[male,nose],'69461-46010','Левый направляющий упор задней двери','LH back door male side locator','stops',ex=(.065,-.06,.07))
finish('locator-screw',screw('back_locator.m6_mount',2.8,10,4.7,br),'90109-06261 / 06305','Винт крепления направляющей','Rear side locator mounting screw',origin=(0,0,0))
for j,xx in enumerate((sx0-13,sx0+13)):
 h=max(inner_z(xx+4.7*cos(i*pi/24),sy+4.7*sin(i*pi/24)) for i in range(48))+5.5
 reuse('female-screw-'+str(j+1),'locator-screw',(xx,sy,h),'stops',(-.035,-.035,.07))
# The two male-side fasteners face the backing land perpendicular to Z.
for j,xx in enumerate((sx0-11.5,sx0+11.5)):reuse('male-screw-'+str(j+1),'locator-screw',(xx,sy,sz+20.7),'stops',(.035,-.035,-.07),rot=(0,pi,0))
ml=flat('back_door.locator.pierced_body_land',sx0,sy,34,25,sz+24.5,sz+28,steel,5)
for xx in (sx0-11.5,sx0+11.5):cut(ml,zhole('_locator_jamb_bore',xx,sy,3.6,sz+27,30))
finish('locator-land',[ml],'в составе кузова; условная опора','Кузовная опора направляющего упора','Rear side locator body mounting support','stops',ex=(.075,-.06,.07))
(P/'body_back_latch_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(mounts=mounts,striker=list(striker_c),locator=[sx0,sy,sz],lower=[bx,by,bz])),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_LATCH_ASSETS',len(assets),'PHYSICAL',len(instances))
