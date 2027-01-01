"""Rear wiper motor EXZ10, original teaching reconstruction from EPC and
actual Denso assembly photos. Exterior shape and 3 mount points photo-based.
Internal motor/gear arrangement representative, not factory CAD, pinout,
motor specification, gear ratio, motion study or repair/installation data."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
exec('def inner_z(x,y):'+(P/'build_body_back_door.py').read_text().split('def inner_z(x,y):')[1].split('def i_face')[0])
st=material('Silver zinc coated stamped motor support',(.57,.60,.62,1),.74,.41)
al=material('Cast alloy rear wiper reducer',(.49,.53,.55,1),.69,.42)
br=material('Machined plated steel',(.71,.73,.74,1),.81,.32)
dark=material('Black moulded electrical connector',(.038,.045,.05,1),.05,.59)
rub=material('Black rubber mount isolator',(.025,.032,.037,1),.02,.8)
bronze=material('Sintered bronze sleeve bearing',(.56,.38,.17,1),.65,.47)
ivory=material('Ivory engineering polymer wheel',(.78,.74,.57,1),.04,.6)
copper=material('Enamelled copper winding',(.67,.27,.09,1),.68,.35)
ferrite=material('Dark ferrite magnet',(.15,.16,.18,1),.17,.7)
lam=material('Electrical steel lamination',(.35,.39,.41,1),.7,.42)
blue=material('Dark blue relay moulded shell',(.05,.12,.17,1),.07,.52)
red=material('Illustrative red insulated lead',(.54,.08,.06,1),.03,.56)
yellow=material('Illustrative yellow insulated lead',(.76,.57,.09,1),.03,.56)
ref='85130-46010 / Denso 159200-2841'
x=CX+83;y=615;oz0=outer_z(x,y);mz=-3398.0;my=y-18;gx=x+38;gy=y+5
mounts=[(x+dx,y+dy) for dx,dy in [(-57,-48),(49,42),(145,-48)]]
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.10)):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-wiper-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex)
def reuse(n,asset,p,g,ex=(0,.06,-.07),rot=(0,0,0)):
 inst(n,asset,[v*.001 for v in p],g,ex);instances[-1]['r']=list(rot)
def az(n,r,h,p,mat,N=64):return cyl(n,r,h,p,mat,N,'Z')
def ax(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
def ringz(n,ri,ro,h,p,mat):
 q=az(n,ro,h,p,mat);cut(q,az('_real_bore',ri,h+6,p,mat));return q
def ringx(n,ri,ro,h,p,mat):
 q=ax(n,ro,h,p,mat);cut(q,ax('_real_bore',ri,h+6,p,mat));return q
def rr(cx,cy,w,h,r=5):
 return poly_round([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],r,12)
def flat(n,cx,cy,w,h,z0,z1,mat,r=5):return prism(n,rr(cx,cy,w,h,r),mat,z0,z1)
def xprism(n,poly,x0,x1,mat):
 v=[(xx,a,b) for xx in (x0,x1) for a,b in poly];N=len(poly)
 return mesh(n,v,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)],mat)
def lathe(n,profile,c,mat,axis='Z',N=64,warp=None):
 vs=[];fs=[]
 for r,h in profile:
  for j in range(N):
   a=2*pi*j/N;u=r*cos(a);v=r*sin(a)
   p=(c[0]+u,c[1]+v,c[2]+h) if axis=='Z' else (c[0]+h,c[1]+u,c[2]+v)
   if warp:p=(p[0],p[1],p[2]+warp(p[0],p[1]))
   vs.append(p)
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(N):a=(i+1)%N;fs.append((j*N+i,j*N+a,k*N+a,k*N+i))
 return mesh(n,vs,fs,mat,True)
def radial_sheet(n,poly,lo,hi,mat):
 # Smooth triangulated plate matching the panel at every sample point.
 c=Vector((sum(a for a,b in poly)/len(poly),sum(b for a,b in poly)/len(poly)));N=len(poly);R=22;v=[];f=[]
 for off in (lo,hi):
  v.append((c.x,c.y,inner_z(c.x,c.y)+off))
  for j in range(1,R+1):
   t=j/R
   for a,b in poly:
    xx=c.x+(a-c.x)*t;yy=c.y+(b-c.y)*t;v.append((xx,yy,inner_z(xx,yy)+off))
 L=1+R*N
 for d in (0,L):
  for i in range(N):f.append((d,d+1+i,d+1+(i+1)%N))
  for j in range(R-1):
   for i in range(N):k=(i+1)%N;a=d+1+j*N;f.append((a+i,a+k,a+N+k,a+N+i))
 for i in range(N):k=(i+1)%N;a=1+(R-1)*N;f.append((a+i,a+k,L+a+k,L+a+i))
 q=mesh(n,v,f,mat,True);triang(q);return q
# Photo-based triangular stamped carrier with three rounded mounting ears.
outline=poly_round([(x-70,y-56),(x-43,y-59),(x+132,y-59),(x+157,y-56),(x+163,y-43),(x+148,y-26),(x+80,y+41),(x+56,y+49),(x+42,y+49),(x+27,y+26),(x-24,y+13),(x-70,y-30)],9,14)
mount=radial_sheet('rear_wiper.three_lobed_stamped_support',outline,-6.8,-4.5,st)
gear_outline=poly_round([(x-23,y-21),(x-9,y-26),(x+28,y-27),(x+50,y-27),(x+65,y-16),(x+70,y+2),(x+63,y+23),(x+44,y+29),(x+14,y+25),(x-13,y+19),(x-25,y+6)],10,16)
def gearpoly_inset(f):
 return [(gx+(a-gx)*f,gy+(b-gy)*f) for a,b in gear_outline]
# Actual large clearance through support around cast gear reduction case.
cut(mount,prism('_real_reducer_service_opening',gearpoly_inset(1.10),st,-3500,-3300))
# Stamped relief under the motor can and the side relay pocket.
cut(mount,box('_motor_cup_clearance_relief',(x+110,my,-3401),(89,31,39),st,4))
for xx,yy in mounts:cut(mount,zhole('_carrier_grommet_bore',xx,yy,6.8))
finish('mounting-plate',[mount],ref+' (в составе)','Трёхточечный штампованный кронштейн моторчика','Rear wiper three-point stamped carrier','mount',ex=(0,.04,.09))
# Each rubber grommet has a separate metal sleeve with real bore. Model
# curvature at the stamped mounting ears so the annular lips remain clear.
for j,(xx,yy) in enumerate(mounts):
 zz=inner_z(xx,yy)-5.65
 warp=lambda a,b:inner_z(a,b)-inner_z(xx,yy)
 q=lathe('rear_wiper.rubber_isolator_'+str(j+1),[(4.15,-3.7),(8.75,-3.7),(8.75,-2.1),(6.0,-2.1),(6.0,2.1),(8.75,2.1),(8.75,3.2),(4.15,3.2)],(xx,yy,zz),rub,warp=warp)
 finish('rubber-'+str(j+1),[q],ref+' (в составе; изгиб под опору)','Резинометаллическая опора моторчика '+str(j+1),'Rear wiper rubber isolator '+str(j+1),'mount',ex=((j-1)*.07,-.05,.045))
finish('mount-sleeve',[ringz('rear_wiper.mount_inner_metal_sleeve',3.05,3.9,7.6,(0,0,0),st)],ref+' (в составе)','Распорная втулка резиновой опоры','Rear wiper isolator metal sleeve',origin=(0,0,0))
for j,(xx,yy) in enumerate(mounts):reuse('mount-sleeve-'+str(j+1),'mount-sleeve',(xx,yy,inner_z(xx,yy)-5.65),'mount',((j-1)*.09,-.08,.075))
def screw(n,r,L,R,head=3.0):
 return [az(n+'.shank',r,L,(0,0,-L/2),br),az(n+'.flange',R+1,1.0,(0,0,.5),br),az(n+'.hex_head',R,head,(0,0,1+head/2),br,6)]
finish('mount-bolt',screw('rear_wiper.mount_m6_bolt',2.85,13.5,5.3),'в составе 85130-46010; условный крепёж','Болт крепления моторчика','Rear wiper carrier mounting bolt',origin=(0,0,0))
for j,(xx,yy) in enumerate(mounts):
 zz=max(inner_z(xx+6.3*cos(i*pi/32),yy+6.3*sin(i*pi/32)) for i in range(64))+1.55
 reuse('mount-bolt-'+str(j+1),'mount-bolt',(xx,yy,zz),'mount',((j-1)*.095,.015,.09))
# Hollow cast reduction housing, separate thin oval cover and seal.
# External dimensions/inner layout intentionally approximate.
case=prism('rear_wiper.cast_two_lobed_reduction_housing',gear_outline,al,-3410,-3386)
cut(case,prism('_hollow_reducer_chamber',gearpoly_inset(.86),al,-3407,-3381))
cut(case,az('_spindle_floor_passage',6.35,30,(x,y,-3409),al))
# Side motor mouth along X, actual open passage for the armature shaft.
cut(case,ax('_motor_axis_tunnel',5.8,84,(x+55,my,mz),al))
# Visible perimeter screw lands and genuine bores.
screwxy=[(x-12,y-15),(x+18,y-23),(x+55,y-14),(x+47,y+21)]
for xx,yy in screwxy:cut(case,az('_cover_screw_bore',2.0,12,(xx,yy,-3387),al))
neck=ringz('rear_wiper.cast_output_neck',6.35,9.2,12.4,(x,y,-3416.3),al)
# Raised circular casting seen beside the output boot in the photograph.
# Integral exterior boss, with rounded rim and radial reinforcing ribs.
bulge=lathe('rear_wiper.cast_reducer_round_boss',[(.2,0),(20.1,0),(21.0,-.8),(20.0,-2.9),(18.0,-3.5),(.2,-3.5)],(gx,gy,-3410.1),al)
boss=az('rear_wiper.cast_central_boss',6.8,2.4,(gx,gy,-3414.9),al)
ribs=[]
for a in (0,pi*.666,pi*1.333):
 pts=[(gx+r*cos(a),gy+r*sin(a),-3414.25) for r in (8,17.0)]
 ribs.append(tube('rear_wiper.cast_radial_reinforcement',pts,.85,al,N=16))
finish('reducer-case',[case,neck,bulge,boss,*ribs],ref+' (в составе)','Полый литой корпус двухлопастного редуктора','Rear wiper hollow cast two-lobed reducer case','reducer',ex=(0,.045,-.08))
# Seal follows casing perimeter, with a genuine hollow opening.
seal=prism('rear_wiper.reducer_perimeter_gasket',gearpoly_inset(.997),rub,-3385.9,-3385.1)
cut(seal,prism('_open_centre_of_gasket',gearpoly_inset(.87),rub,-3400,-3370))
for xx,yy in screwxy:cut(seal,az('_gasket_screw_bore',2.1,16,(xx,yy,-3385),al))
finish('gear-seal',[seal],ref+' (в составе; условная прокладка)','Контурная прокладка редуктора','Rear wiper reduction case seal','reducer',ex=(.02,.045,.045))
cover=prism('rear_wiper.stamped_oval_cover',gearpoly_inset(1.003),st,-3384.9,-3382.3)
for xx,yy in screwxy:cut(cover,az('_real_cover_screw_bore',2.15,16,(xx,yy,-3383),al))
# Crowned visible central die-stamped rib on the lid.
rib=flat('rear_wiper.cover_raised_stamped_panel',x+19,y+1,63,35,-3382.2,-3380.5,st,13)
for xx,yy in screwxy:cut(rib,az('_screw_clearance',4.6,18,(xx,yy,-3381),st))
finish('gear-cover',[cover,rib],ref+' (в составе)','Овальная штампованная крышка редуктора','Rear wiper stamped oval reducer cover','reducer',ex=(0,.09,.11))
finish('cover-screw',screw('rear_wiper.reducer_cover_screw',1.8,7.0,3.1,2.2),ref+' (в составе; условный крепёж)','Винт крышки редуктора','Rear wiper reducer cover screw',origin=(0,0,0))
for j,(xx,yy) in enumerate(screwxy):reuse('cover-screw-'+str(j+1),'cover-screw',(xx,yy,-3382.05),'reducer',((j-1.5)*.04,.06,.10))
# Output spindle, separate sleeve and molded outer weather boot visible on
# the actual assembly. Shaft model uses illustrative surface serrations.
# The rear arm nut now has a narrower visible tip; retain the previous
# canonical spindle centre/origin and main through-axis. Dimensions illustrative.
shaft=[az('rear_wiper.output_spindle',4.45,59.2,(x,y,oz0+5.8),br),az('rear_wiper.smaller_external_threaded_tip',2.9,11.2,(x,y,oz0-29.4),br)]
N=32;poly=[(x+(4.48 if k%2 else 4.95)*cos(2*pi*k/(N*2)),y+(4.48 if k%2 else 4.95)*sin(2*pi*k/(N*2))) for k in range(N*2)]
serr=prism('rear_wiper.external_serrated_end_estimate',poly,br,oz0-24.1,oz0-16.1)
shaft.append(serr)
# Existing output-spindle origin came from the old bbox; preserve it.
old_spindle=json.loads((P/'body_back_wiper_motor_positions.json').read_text())
old_origin=next(i['p'] for i in old_spindle['instances'] if i['id']=='output-spindle')
finish('output-spindle',shaft,ref+' (в составе)','Выходной вал заднего стеклоочистителя','Rear wiper output spindle','reducer',origin=tuple(v*1000 for v in old_origin),ex=(-.04,0,-.13))
bush=ringz('rear_wiper.spindle_bronze_sleeve',4.65,6.15,18.0,(x,y,-3412.8),bronze)
finish('spindle-bushing',[bush],ref+' (в составе; условная втулка)','Бронзовая направляющая втулка выходного вала','Rear wiper output spindle sleeve','reducer',ex=(-.06,.04,-.08))
boot=lathe('rear_wiper.moulded_weather_boot',[(4.7,-12),(7.0,-12),(10.2,-7.5),(15,-4.8),(15,-2.2),(10.75,-1.7),(10.75,4.2),(7.2,5.6),(5.1,5.6)],(x,y,oz0),rub)
finish('spindle-boot',[boot],ref+' (в составе)','Резиновый защитный чехол вала дворника','Rear wiper molded spindle weather boot','reducer',ex=(-.065,-.02,-.14))
finish('pivot-washer',[ringz('rear_wiper.external_pivot_washer',5.1,9.5,1.4,(x,y,oz0-15.2),br)],'85143-13060','Шайба оси заднего стеклоочистителя','Rear wiper pivot washer','reducer',ex=(0,-.035,-.12))
# Motor cup from photo: rounded elongated silver pressed body, genuine
# hollow interior along X with raised rear bearing housing.
mx0=x+77;mx1=x+149
mouter=rr(my,mz,29,29,8);minner=rr(my,mz,25.3,25.3,7)
cup=xprism('rear_wiper.motor_pressed_rounded_rectangular_case',mouter,mx0,mx1,st)
cut(cup,xprism('_open_motor_cup',minner,mx0-4,mx1-2.5,st))
cut(cup,ax('_rear_motor_bearing_passage',5.15,12,(mx1-1,my,mz),br))
cap=ringx('rear_wiper.motor_raised_rear_bearing_boss',5.15,7.8,4.3,(mx1+2.1,my,mz),st)
finish('motor-cup',[cup,cap],ref+' (в составе)','Полый металлический корпус электродвигателя','Rear wiper pressed metal motor cup','motor',ex=(.12,0,.045))
# Black moulded mating end cap between gear housing and motor. Open
# centre and two mounting holes, not an electrical circuit reproduction.
motorface=xprism('rear_wiper.motor_black_end_plate',rr(my,mz,29,29,6),x+70.6,mx0-.3,dark)
cut(motorface,ax('_true_shaft_passage',5.2,16,(mx0-3,my,mz),br))
for dy in (-10,10):cut(motorface,ax('_end_plate_mount_bore',2.15,20,(mx0-3,my+dy,mz),br))
finish('motor-end-plate',[motorface],ref+' (в составе)','Торцевая пластина электродвигателя','Rear wiper motor end plate','motor',ex=(.07,.06,.07))
finish('motor-bearing',[ringx('rear_wiper.motor_plain_bearing',2.65,5.0,3.7,(0,0,0),bronze)],ref+' (в составе; условная втулка)','Втулка вала электродвигателя','Rear wiper motor shaft sleeve',origin=(0,0,0))
for j,xx in enumerate((x+74.6,mx1+1.9)):reuse('motor-bearing-'+str(j+1),'motor-bearing',(xx,my,mz),'motor',(.06+(j*.06),.08,0))
# Internal representative shaft, wound rotor, two magnets, and illustrative
# worm and wheel. No claim of OEM counts, electrical spec or kinematics.
finish('motor-shaft',[ax('rear_wiper.motor_armature_shaft',2.45,129.0,(x+89,my,mz),br)],ref+' (учебный внутренний элемент)','Вал якоря электродвигателя','Illustrative rear wiper armature shaft','motor-internal',ex=(.10,-.07,.04))
def gearpoly(n,root,tip,cx,cy):
 return [(cx+r*cos(2*pi*(k+u)/n),cy+r*sin(2*pi*(k+u)/n)) for k in range(n) for u,r in [(0,root),(.20,root),(.34,tip),(.66,tip),(.80,root)]]
rotor=xprism('rear_wiper.generic_laminated_rotor',gearpoly(10,6.2,8.25,my,mz),x+91,x+127,lam)
cut(rotor,ax('_rotor_shaft_bore',2.58,44,(x+109,my,mz),br))
finish('rotor-core',[rotor],ref+' (учебный внутренний элемент)','Пакет пластин якоря','Illustrative rotor lamination stack','motor-internal',ex=(.13,.055,.06))
# Distinct volumetric windings around the slots; generous clearances.
coils=[]
for k in range(10):
 a=2*pi*(k+.5)/10
 def q(t,r,dx):return (x+109+dx,my+r*cos(a+t),mz+r*sin(a+t))
 pts=[q(-.065,8.7,-17.5),q(-.10,9.0,-18.8),q(.10,9.0,-18.8),q(.065,8.7,-17.5),q(.065,8.7,17.5),q(.10,9.0,18.8),q(-.10,9.0,18.8),q(-.065,8.7,17.5)]
 coils.append(tube('rear_wiper.armature_copper_loop_'+str(k+1),pts,.38,copper,True,12))
finish('rotor-windings',coils,ref+' (условные витки, не схема)','Обмотки якоря (учебная геометрия)','Illustrative armature windings','motor-internal',ex=(.10,.1,-.06))
def arc(n,ri,ro,a,b,x0,x1,mat):
 poly=[(my+ro*cos(a+(b-a)*i/48),mz+ro*sin(a+(b-a)*i/48)) for i in range(49)]+[(my+ri*cos(b-(b-a)*i/48),mz+ri*sin(b-(b-a)*i/48)) for i in range(49)]
 return xprism(n,poly,x0,x1,mat)
for n,a in [('upper',0),('lower',pi)]:
 finish('magnet-'+n,[arc('rear_wiper.stator_arc_'+n,10.0,12.4,a-pi*.40,a+pi*.40,x+90,x+130,ferrite)],ref+' (учебный внутренний элемент)','Дуговой магнит статора '+('1' if n=='upper' else '2'),'Illustrative motor stator magnet '+n,'motor-internal',ex=(.13,.075 if n=='upper' else -.075,.035))
wheel=prism('rear_wiper.illustrative_toothed_reduction_wheel',gearpoly(38,15.8,17.6,gx,gy),ivory,-3402,-3395.6)
cut(wheel,az('_wheel_central_bore',3.7,22,(gx,gy,-3399),br))
cut(wheel,az('_illustrative_eccentric_pin_bore',2.55,22,(x+30,y+8,-3399),br))
finish('reduction-wheel',[wheel],ref+' (учебная шестерня; число зубьев условно)','Зубчатое колесо редуктора (учебное)','Illustrative toothed reduction wheel','reducer-internal',ex=(.02,.055,.12))
finish('gear-axle',[az('rear_wiper.reduction_wheel_axle',3.45,10.2,(gx,gy,-3399),br)],ref+' (учебный элемент)','Ось зубчатого колеса','Illustrative reduction wheel axle','reducer-internal',ex=(.04,.025,.13))
wormroot=ringx('rear_wiper.worm_root',2.65,2.95,28,(x+38,my,mz),lam)
vs=[];fs=[];N=320
for i in range(N+1):
 a=2*pi*7.5*i/N;xx=x+38-13+26*i/N
 for r,dx in [(2.95,-.85),(3.8,-.35),(3.8,.35),(2.95,.85)]:vs.append((xx+dx,my+r*cos(a),mz+r*sin(a)))
for i in range(N):
 for k in range(4):l=(k+1)%4;fs.append((4*i+k,4*i+l,4*(i+1)+l,4*(i+1)+k))
fs.extend([(3,2,1,0),tuple(range(4*N,4*N+4))])
finish('worm',[wormroot,mesh('rear_wiper.generic_helical_worm',vs,fs,lam,True)],ref+' (учебная геометрия; не передаточное отношение)','Червяк редуктора (учебный)','Illustrative helical worm','reducer-internal',ex=(.06,-.05,.09))
# Illustrative visible internal link pieces between the reducer wheel and
# output spindle, only to explain general oscillating wiper architecture.
# The true eccentric geometry/kinematics of this unit is unverified.
cp=poly_round([(x-8,y-7),(x+6,y-8),(x+18,y+1),(x+19,y+13),(x+9,y+14),(x-6,y+8)],5,12)
crank=prism('rear_wiper.illustrative_output_crank_plate',cp,st,-3398,-3395.9)
for xx,yy,r in [(x,y,4.65),(x+14,y+8,2.55)]:cut(crank,az('_crank_actual_bore',r,16,(xx,yy,-3397),br))
finish('output-crank',[crank],ref+' (учебный внутренний элемент)','Кривошип выходного вала (учебный)','Illustrative output crank plate','reducer-internal',ex=(-.04,.075,.12))
link=flat('rear_wiper.illustrative_connecting_link',x+22,y+8,24,8.5,-3394.8,-3392.6,st,4)
for xx in (x+14,x+30):cut(link,az('_link_pivot_bore',2.55,14,(xx,y+8,-3393),br))
finish('connecting-link',[link],ref+' (учебный внутренний элемент)','Соединительная тяга редуктора (учебная)','Illustrative reducer connecting link','reducer-internal',ex=(.01,.09,.13))
finish('link-pin',[az('rear_wiper.illustrative_link_pin_shank',2.25,9,(0,0,0),br),az('rear_wiper.illustrative_link_pin_head',3.5,1.1,(0,0,5.05),br)],ref+' (учебный элемент)','Палец тяги редуктора','Illustrative reducer linkage pin',origin=(0,0,0))
for j,xx in enumerate((x+14,x+30)):reuse('link-pin-'+str(j+1),'link-pin',(xx,y+8,-3397.0),'reducer-internal',((j-.5)*.075,.05,.14))
# Representative commutator and brush components on the motor axis.
cc=x+84.5
finish('commutator-hub',[ringx('rear_wiper.commutator_insulating_hub',2.62,4.0,6.4,(cc,my,mz),dark)],ref+' (учебный внутренний элемент)','Изоляционная втулка коллектора','Illustrative commutator hub','motor-internal',ex=(.12,-.06,.06))
a0=-pi/10+.035;a1=pi/10-.035
seg=[(5.25*cos(a0+(a1-a0)*k/16),5.25*sin(a0+(a1-a0)*k/16)) for k in range(17)]+[(4.12*cos(a1-(a1-a0)*k/16),4.12*sin(a1-(a1-a0)*k/16)) for k in range(17)]
finish('commutator-segment',[xprism('rear_wiper.copper_commutator_segment',seg,-3.05,3.05,copper)],ref+' (учебная ламель)','Медная ламель коллектора','Illustrative copper commutator segment',origin=(0,0,0))
for j in range(10):reuse('commutator-segment-'+str(j+1),'commutator-segment',(cc,my,mz),'motor-internal',(.095,.065*cos(2*pi*j/10),.065*sin(2*pi*j/10)),rot=(2*pi*j/10,0,0))
holder=[ringx('rear_wiper.brush_holder_annular_plate',5.6,12.35,1.8,(x+79.5,my,mz),dark)]
for sg in (-1,1):
 h=box('rear_wiper.open_graphite_brush_guide',(x+83.9,my+sg*7.8,mz),(6.7,4.7,4.8),dark,.5)
 cut(h,box('_open_brush_guide_channel',(x+84.0,my+sg*7.8,mz),(5.0,9,3.5),dark,.2))
 holder.append(h)
finish('brush-holder',holder,ref+' (учебный внутренний элемент)','Щёткодержатель и две направляющие','Illustrative motor brush holder','motor-internal',ex=(.12,.06,.1))
carbon=material('Graphite brush',(.12,.13,.14,1),.12,.72)
finish('brush',[box('rear_wiper.graphite_brush',(0,0,0),(4.4,3.0,3.1),carbon,.2)],ref+' (учебный элемент)','Графитовая щётка','Illustrative motor graphite brush',origin=(0,0,0))
for j,sg in enumerate((-1,1)):reuse('brush-'+str(j+1),'brush',(cc-.3,my+sg*7.05,mz),'motor-internal',(.08,sg*.08,.09))
pts=[(1.05*cos(2*pi*5*i/100),-1.4+2.8*i/100,1.05*sin(2*pi*5*i/100)) for i in range(101)]
finish('brush-spring',[tube('rear_wiper.brush_coil_spring',pts,.22,br,N=12)],ref+' (учебный элемент)','Пружина щётки','Illustrative motor brush spring',origin=(0,0,0))
for j,sg in enumerate((-1,1)):reuse('brush-spring-'+str(j+1),'brush-spring',(cc,my+sg*10.35,mz),'motor-internal',(.08,sg*.10,.07),rot=(0,0,0) if sg>0 else (pi,0,0))
# Relay enclosure photographed on the carrier and short illustrative pigtail.
rx=x-46;ry=y+4;rz=-3401.0
relay=box('rear_wiper.blue_relay_hollow_enclosure',(rx,ry,rz),(29,27,24),blue,2)
cut(relay,box('_open_relay_base',(rx,ry,rz+2),(25,23,23),blue,1.5))
finish('relay-case',[relay],'85940-46010 (в составе)','Корпус реле заднего стеклоочистителя','Rear wiper relay housing','electrical',ex=(-.105,.05,.02))
relaybase=box('rear_wiper.relay_base_plate',(rx,ry,rz+13.25),(24.6,22.5,2.0),dark,.7)
finish('relay-base',[relaybase],'85940-46010 (в составе)','Основание реле','Rear wiper relay base','electrical',ex=(-.075,-.035,.075))
conn=box('rear_wiper.relay_connector_shell',(rx-19.5,ry,rz+5),(9,17,12),dark,1.8)
cut(conn,box('_connector_cavity',(rx-23,ry,rz+5),(10,12,8),dark,1))
finish('relay-connector',[conn],'85940-46010 (в составе; корпус)','Корпус разъёма реле','Rear wiper relay connector housing','electrical',ex=(-.13,-.02,.02))
leads=[]
for j,mat in enumerate((dark,red,yellow)):
 # Pigtail runs visibly along the back of plate; routing and colors
 # are representative, not a calibrated circuit or actual connector pinout.
 dy=j*2.2;pts=[(rx+15.8,ry-4+dy,rz-7),(x-28,y-18+dy,-3415),(x-4,y-26+dy,-3415.5),(x+31,y-28+dy,-3415),(x+57,y-24+dy,-3414.2),(x+67,my+dy,-3413.9)]
 leads.append(tube('rear_wiper.illustrative_pigtail_lead_'+str(j+1),pts,.75,mat,N=16))
finish('pigtail',leads,ref+' (условный жгут; распиновка неизвестна)','Короткий жгут моторчика (условный)','Illustrative rear wiper pigtail','electrical',ex=(-.05,-.07,.11))
(P/'body_back_wiper_motor_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(spindle=[x,y,oz0],mounts=mounts,motorAxis=[my,mz],gearAxis=[gx,gy],coverScrews=screwxy)),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_WIPER_MOTOR_ASSETS',len(assets),'PHYSICAL',len(instances))
