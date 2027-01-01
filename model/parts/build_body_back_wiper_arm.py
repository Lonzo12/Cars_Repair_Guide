"""Original rear wiper arm and conventional 400 mm blade, EXZ10 2000.
Static leftward park position per vehicle photo and fitment table; approximate
dimensions, cross-sections, fit and spring/clip form, no kinematic validation."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
from mathutils import Vector
paint=material('E-coated black stamped wiper steel',(.035,.039,.043,1),.56,.43)
metal=material('Bright pin and spring steel',(.55,.59,.62,1),.79,.34)
rubber=material('Matte wiping elastomer',(.019,.023,.027,1),.02,.76)
plastic=material('Black molded adapter and pivot cap',(.042,.046,.050,1),.04,.56)
armref='85241-46010';bladeref='85242-60050'
x0=CX+83;y0=615;z0=surface(x0,y0)
bx=x0-255;by=y0+97;L=400.0
d=Vector((-.8,.6,0));e=Vector((-.6,-.8,0))
base=Vector((x0,y0,z0-25))
H=base+25*d
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.10)):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-wiper-arm-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex)
def reuse(n,asset,p,g,ex=(0,.06,-.07),rot=(0,0,0)):
 inst(n,asset,[v*.001 for v in p],g,ex);instances[-1]['r']=list(rot)
def az(n,r,h,p,mat,N=64):return cyl(n,r,h,p,mat,N,'Z')
def ay(n,r,h,p,mat,N=64):return cyl(n,r,h,p,mat,N)
def cyldir(n,r,h,p,v,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler=Vector(B(v)).to_track_quat('Z','Y').to_euler();return o
def ringz(n,ri,ro,h,p,mat):
 q=az(n,ro,h,p,mat);cut(q,az('_actual_bore',ri,h+6,p,mat));return q
def ringdir(n,ri,ro,h,p,v,mat):
 q=cyldir(n,ro,h,p,v,mat);cut(q,cyldir('_actual_axis_bore',ri,h+6,p,v,mat));return q
def rr(cx,cy,w,h,r=5):return poly_round([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],r,14)
def at(t,w,h):return Vector((x0,y0,z0))+t*d+w*e+Vector((0,0,h))
def loc_prism(n,p,zlo,zhi,mat):
 poly=[tuple(at(t,w,0)[:2]) for t,w in p]
 return prism(n,poly,mat,z0+zlo,z0+zhi)
def blade_z(s):return surface(bx+s,by)
def extrude_blade(n,a,b,profile,fn,mat,N=100):
 # Section in Y/Z, gently conforming along the actual back-glass crown.
 v=[];f=[];M=len(profile)
 for j in range(N+1):
  s=a+(b-a)*j/N
  z=blade_z(s)+fn(s)
  for dy,dz in profile:v.append((bx+s,by+dy,z+dz))
 for j in range(N):
  for i in range(M):k=(i+1)%M;f.append((j*M+i,j*M+k,(j+1)*M+k,(j+1)*M+i))
 f.extend((tuple(reversed(range(M))),tuple(range(N*M,(N+1)*M))))
 return mesh(n,v,f,mat,True)
def channel(n,a,b,width,dep,t,fn,mat):
 w=width/2
 return extrude_blade(n,a,b,[(-w,0),(w,0),(w,dep),(w-t,dep),(w-t,t),(-w+t,t),(-w+t,dep),(-w,dep)],fn,mat,80)
def bladehole(q,s,dz,r):
 cut(q,ay('_blade_real_transverse_pivot_bore',r,45,(bx+s,by,blade_z(s)+dz),metal))
# Full molded rubber refill, two true side rail grooves and thin wiping lip.
profile=[(-4.1,-15),(4.1,-15),(4.1,-13.6),(2.1,-13.6),(2.1,-12.0),(4.0,-12.0),(4.0,-10.8),(1.3,-10.8),(1.2,-8.9),(2.0,-8.2),(.65,-5.3),(-.65,-5.3),(-2.0,-8.2),(-1.2,-8.9),(-1.3,-10.8),(-4,-10.8),(-4,-12),(-2.1,-12),(-2.1,-13.6),(-4.1,-13.6)]
finish('rubber',[extrude_blade('rear_wiper_blade.full_400mm_rubber_and_grooves',-200,200,profile,lambda s:0,rubber,144)],'85214-10100','Резиновая лента задней щётки 400 мм','400 mm rear wiper rubber refill with rail grooves','blade',ex=(0,-.065,-.045))
# Two individual spring steel backings, same model, canonical physical copies.
rail=extrude_blade('rear_wiper_blade.flexible_spring_steel_backing',-196.5,196.5,[(-.75,-13.25),(.75,-13.25),(.75,-12.35),(-.75,-12.35)],lambda s:0,metal,128)
finish('backing-rail',[rail],'85224-10200','Пружинная пластина резиновой ленты заднего дворника','Rear wiper blade spring steel backing rail',origin=(bx,by,blade_z(0)))
for j,dy in enumerate((-3.1,3.1)):
 reuse('backing-rail-'+str(j+1),'backing-rail',(bx,by+dy,blade_z(0)),'blade',((j-.5)*.04,dy*.013,-.035))
# Main arch, pressed open U-section and real central adapter aperture.
def mh(s):return -32+7*(abs(s)/104)**1.7
main=channel('rear_wiper_blade.main_open_pressed_bridge',-110,110,12.2,5.8,1.2,mh,paint)
rr_cut(main,'_actual_adapter_open_clevis',bx,by,40,9.6,3.1)
pivots=(-104,104)
for s in pivots:bladehole(main,s,-21.0,1.7)
bladehole(main,0,-30.6,1.9)
# Side clevis extends outward around the adapter and transverse pin.
cheeks=[]
for dy in (-5.55,5.55):
 q=box('rear_wiper_blade.central_stamped_clevis', (bx,by+dy,blade_z(0)-31),(35,1.3,12),paint,.5)
 cut(q,ay('_central_adapter_bore',1.9,25,(bx,by,blade_z(0)-30.6),metal))
 cheeks.append(q)
finish('main-yoke',[main,*cheeks],bladeref+' (в составе)','Основной штампованный каркас задней щётки','Rear blade main stamped bridge and adapter clevis','blade',ex=(0,.055,.07))
# Two secondary rocker frames, independently inspectable. Integral claws
# physically wrap around the rubber profile without covering rail channels.
for sig,tag in [(-1,'lh'),(1,'rh')]:
 c=104*sig
 def sh(s):return -22.9+2.5*(abs(s-c)/87)**1.5
 lo,hi=sorted((sig*18,sig*192))
 q=channel('rear_wiper_blade.secondary_rocker_'+tag,lo,hi,8.6,4.4,1.1,sh,paint)
 bladehole(q,c,-21.0,1.65);objs=[q]
 for ss in (sig*23,sig*187):
  for sy in (-1,1):
   z=blade_z(ss)
   objs.append(box('rear_wiper_blade.integral_claw_cheek',(bx+ss,by+sy*4.9,z-14.2),(9,1.25,8.8),paint,.4))
   objs.append(box('rear_wiper_blade.integral_claw_return',(bx+ss,by+sy*3.5,z-10.15),(9,2.65,1.0),paint,.3))
 finish('secondary-'+tag,objs,bladeref+' (в составе)','Вторичный балансир щётки '+('левый' if sig<0 else 'правый'),'Rear blade secondary rocker '+tag,'blade',ex=(sig*.085,.075,.045))
finish('rocker-pin',[ay('rear_wiper_blade.transverse_rocker_pin',1.45,13.0,(0,0,0),metal),ay('rear_wiper_blade.rivet_head_left',2.4,.8,(0,-6.9,0),metal),ay('rear_wiper_blade.rivet_head_right',2.4,.8,(0,6.9,0),metal)],bladeref+' (в составе)','Заклёпка оси балансира щётки','Rear blade rocker pivot rivet',origin=(0,0,0))
for j,s in enumerate(pivots):reuse('rocker-pin-'+str(j+1),'rocker-pin',(bx+s,by,blade_z(s)-21.0),'blade',((j-.5)*.12,.045,.1))
finish('adapter-pin',[ay('rear_wiper_blade.adapter_pivot_pin',1.65,13.05,(0,0,0),metal),ay('rear_wiper_blade.adapter_pin_head_a',2.45,.9,(0,-7.0,0),metal),ay('rear_wiper_blade.adapter_pin_head_b',2.45,.9,(0,7.0,0),metal)],bladeref+' (в составе)','Поперечная ось адаптера щётки','Rear blade adapter pivot pin',origin=(0,0,0))
cz=blade_z(0)-30.6
reuse('adapter-pin','adapter-pin',(bx,by,cz),'adapter',(.015,.045,.10))
# U-hook adapter based on the conventional attachment. Actual rear
# manufacturer attachment dimensions and release geometry are unverified.
ad=ringdir('rear_wiper_blade.open_adapter_pivot_bore',1.9,5.0,8.0,(bx,by,cz),(0,1,0),plastic)
guide=box('rear_wiper_blade.adapter_inner_guide',(bx+10.6,by,cz),(12,8.1,7.2),plastic,1.0)
finish('adapter',[ad,guide],bladeref+' (условный U-адаптер)','Адаптер U-образного крючка задней щётки','Illustrative rear wiper U-hook adapter','adapter',ex=(.03,.075,-.075))
tab=box('rear_wiper_blade.adapter_release_tab',(bx+19.3,by,cz+3.5),(5,7.5,1.7),plastic,.45)
finish('release-tab',[tab],bladeref+' (условный фиксатор)','Язычок фиксатора адаптера задней щётки','Illustrative adapter release tab','adapter',ex=(.065,.05,.065))
# Separate splined base hub with real bore, side fork and transverse pivot.
hub=ringz('rear_wiper_arm.splined_head_collar',5.15,12.8,8.1,(x0,y0,z0-20.45),paint)
forks=[hub]
basepoly=poly_round([(7,-8),(17,-8),(25,-9),(32,-8),(32,8),(25,9),(17,8),(7,8)],4,12)
q=loc_prism('rear_wiper_arm.cast_base_neck',basepoly,-27.5,-17.0,paint)
# Open shared channel for moving hinge eye at distal end, not a solid block.
cut(q,loc_prism('_open_clevis_middle',[(18,-5.5),(36,-5.5),(36,5.5),(18,5.5)],-35,-12,metal))
cut(q,az('_nut_head_access_clearance',8.8,24,(x0,y0,z0-27),metal))
cut(q,cyldir('_base_transverse_pivot_bore',2.7,45,H,e,metal))
forks.append(q)
for w in (-7.25,7.25):forks.append(ringdir('rear_wiper_arm.fixed_hinge_ear',2.7,4.9,3.0,H+w*e,e,paint))
finish('arm-base',forks,armref+' (в составе)','Шлицевая головка и неподвижная вилка поводка','Rear arm splined mounting head and pivot clevis','arm',ex=(.05,-.02,-.095))
# M6-style visually stepped fastener, approximate shape. Real torque not given.
nut=az('rear_wiper_arm.hex_flange_nut',6.6,6.2,(x0,y0,z0-28.8),metal,6)
cut(nut,az('_nut_true_through_bore',3.15,16,(x0,y0,z0-28.8),metal))
fl=ringz('rear_wiper_arm.nut_integral_flange',3.15,8.4,1.2,(x0,y0,z0-25.4),metal)
finish('arm-nut',[nut,fl],'90179-06158','Гайка крепления заднего поводка','Rear wiper arm flange nut','arm',ex=(.065,-.02,-.14))
# Rounded hollow black cover, mouth open to arm extension.
cap=flatcap=loc_prism('rear_wiper_arm.rounded_hollow_head_cover',poly_round([(-15,-14),(16,-14),(21,-8),(21,8),(16,14),(-15,14)],8,14),-38,-16,plastic)
cut(cap,loc_prism('_open_inner_cap_cavity',poly_round([(-13.6,-13.1),(14,-13.1),(19,-7),(19,7),(14,13.1),(-13.6,13.1)],6,14),-35.8,-10,plastic))
cut(cap,loc_prism('_real_arm_neck_relief',[(7,-10.6),(27,-10.6),(27,10.6),(7,10.6)],-35.2,-10,plastic))
finish('arm-cover',[cap],'85292-44020','Защитная крышка головки заднего поводка','Rear wiper arm hollow head cap','arm',ex=(.085,.07,-.16))
# Curved pressed steel arm; follows the rear glass/door surface and tapers
# to the hook. Cross-sections are a true open channel, not a block.
nodes=[(H.x,H.y,H.z),(x0-41,y0+32,surface(x0-41,y0+32)-25),(x0-85,y0+65,surface(x0-85,y0+65)-27),(x0-118,y0+84,surface(x0-118,y0+84)-30),(x0-151,by,surface(x0-151,by)-34),(bx+28,by,cz-7.5)]
def interp_path(t):
 v=t*(len(nodes)-1);j=min(len(nodes)-2,int(v));u=v-j
 a=Vector(nodes[max(0,j-1)]);b=Vector(nodes[j]);c=Vector(nodes[j+1]);dd=Vector(nodes[min(j+2,len(nodes)-1)])
 return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-dd)*u*u+(-a+3*b-3*c+dd)*u*u*u)
def along(t):
 p=interp_path(t);v=interp_path(min(1,t+.0008))-interp_path(max(0,t-.0008));v.z=0;v.normalize()
 n=Vector((-v.y,v.x,0));return p,n
def sweep_arm(n,t0,t1,mat):
 v=[];f=[];M=8;N=100
 for j in range(N+1):
  u=j/N;t=t0+(t1-t0)*u;p,nv=along(t)
  w=(16.0-7.0*u)*.5;dep=7.2*(1-u)+3.0*u;th=1.2
  for lat,dz in [(-w,0),(w,0),(w,dep),(w-th,dep),(w-th,th),(-w+th,th),(-w+th,dep),(-w,dep)]:v.append(tuple(p+lat*nv+Vector((0,0,dz))))
 for i in range(N):
  for k in range(M):l=(k+1)%M;f.append((i*M+k,i*M+l,(i+1)*M+l,(i+1)*M+k))
 f.extend((tuple(reversed(range(M))),tuple(range(N*M,(N+1)*M))))
 return mesh(n,v,f,mat,True)
arm=sweep_arm('rear_wiper_arm.tapered_open_pressed_shank',.10,1.0,paint)
eye=ringdir('rear_wiper_arm.moving_hinge_bush',2.7,5.0,9.0,H,e,paint)
# Curved bridge immediately beyond hinge connects moving eye to shank.
bridge=loc_prism('rear_wiper_arm.hinge_leaf_bridge',poly_round([(26,-4.5),(38,-4.5),(38,4.5),(26,4.5)],3,10),-25.0,-20.7,paint)
cut(bridge,cyldir('_moving_hinge_axis_clearance',2.7,35,H,e,metal))
finish('arm-shank',[arm,eye,bridge],armref+' (в составе)','Подвижный штампованный поводок заднего стеклоочистителя','Rear wiper tapered hinged pressed arm','arm',ex=(0,.10,-.10))
pin=[cyldir('rear_wiper_arm.hinge_pin',2.45,18.5,H,e,metal),cyldir('rear_wiper_arm.pin_head_a',3.45,.9,H-e*9.7,e,metal),cyldir('rear_wiper_arm.pin_head_b',3.45,.9,H+e*9.7,e,metal)]
finish('arm-hinge-pin',pin,armref+' (в составе)','Ось шарнира поводка','Rear wiper arm hinge pivot shaft','arm',ex=(.055,.065,-.06))
# Physical wound spring, approximate geometry, inside open shank.
pts=[]
for j in range(241):
 t=.12+(.36-.12)*j/240;p,n=along(t);a=2*pi*11*j/240
 pts.append(tuple(p+n*(2.45*cos(a))+Vector((0,0,4.25+2.45*sin(a)))))
finish('arm-spring',[tube('rear_wiper_arm.visible_extension_spring',pts,.48,metal,N=16)],armref+' (в составе; пружина условна)','Витая пружина прижима поводка','Illustrative rear wiper arm extension spring','arm',ex=(0,-.09,.06))
# Real open J-shaped hook with rectangular swept section (9x3 visual).
pts=[(bx+27.8,by,cz-7.5),(bx+16,by,cz-7.5),(bx+1,by,cz-7.5)]
for j in range(1,65):
 a=pi*j/64;pts.append((bx-7.5*sin(a),by,cz-7.5*cos(a)))
pts.extend([(bx+7,by,cz+7.5),(bx+11.5,by,cz+7.5)])
def sweep_hook():
 v=[];f=[]
 for i,p in enumerate(pts):
  tangent=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)]);tangent.normalize()
  n=Vector((-tangent.z,0,tangent.x));p=Vector(p)
  for dy,dz in [(-4.5,-1.5),(4.5,-1.5),(4.5,1.5),(-4.5,1.5)]:v.append(tuple(p+Vector((0,dy,0))+dz*n))
 for i in range(len(pts)-1):
  for j in range(4):k=(j+1)%4;f.append((i*4+j,i*4+k,(i+1)*4+k,(i+1)*4+j))
 f.extend([(3,2,1,0),tuple(range((len(pts)-1)*4,len(pts)*4))])
 return mesh('rear_wiper_arm.actual_open_j_hook',v,f,paint,True)
finish('hook',[sweep_hook()],armref+' (в составе; пример U 9x3)','U-образный крючок заднего поводка','Illustrative 9x3 open J hook','arm',ex=(.04,.075,-.11))
(P/'body_back_wiper_arm_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(pivot=[x0,y0,z0],bladeCenter=[bx,by,blade_z(0)],bladeLength=L,rockerPivots=list(pivots),hinge=list(H),hingeAxis=list(e),adapter=[bx,by,cz])),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_WIPER_ARM_ASSETS',len(assets),'PHYSICAL',len(instances))
