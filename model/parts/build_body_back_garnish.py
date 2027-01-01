"""Original rear licence garnish and paired T10 lamp unit shells, EXZ10.
Use the current rear swing-door datum and actual sheet-metal apertures.
Dimensions, retention and optics are illustrative, not factory CAD."""
from pathlib import Path
from math import pi,sin,cos,sqrt,exp
import json,math,bpy,bmesh
from mathutils import Vector
P=Path(__file__).resolve().parent
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0].replace("'body-roof-'+n+'.glb'","'body-back-garnish-'+n+'.glb'"))
exec('from math import exp,sqrt\n'+(P/'build_body_back_door.py').read_text().split('from math import exp,sqrt',1)[1].split('instances=[]')[0])
paint=material('Silver painted exterior licence garnish polymer',(.51,.58,.63,1),.31,.34)
black=material('Black lamp carrier and moulded socket',(.028,.033,.037,1),.03,.55)
clear=material('Clear prismatic licence lens',(.88,.94,.99,.56),.02,.17)
chrome=material('Licence lamp polished reflector',(.76,.81,.86,1),.78,.26)
contact=material('Copper-alloy lamp terminal',(.58,.34,.12,1),.81,.31)
steel=material('Galvanized mounting fasteners',(.58,.63,.67,1),.77,.33)
rub=material('Elastomer sealing gasket and plate pads',(.024,.029,.033,1),0,.80)
grey=material('Pale grey lamp connector polymer',(.23,.26,.28,1),.05,.57)
wire1=material('Illustrative brown insulated lead',(.25,.12,.055,1),0,.59)
wire2=material('Illustrative ivory insulated lead',(.65,.64,.54,1),0,.59)
assets={};instances=[]
def finish(n,obs,ru,en,ref,origin=None):
 save(n,obs,origin);assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(n,asset,p,group,ex=(0,.04,-.08),visible=True,rot=(0,0,0)):
 instances.append(dict(id=n,asset=asset,p=[round(v,9) for v in p],r=list(rot),ex=list(ex),group=group,visible=visible))
def part(n,obs,ru,en,ref,g,ex=(0,.04,-.08),visible=True):
 finish(n,obs,ru,en,ref);put(n,n,pos[n],g,ex,visible)
def mm(p):return [v/1000 for v in p]
def ringZ(name,profile,mat,n=64,origin=(0,0,0),smooth=True):
 V=[];F=[];x,y,z=origin
 for r,d in profile:
  V.extend((x+r*cos(2*pi*i/n),y+r*sin(2*pi*i/n),z+d) for i in range(n))
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(n):l=(i+1)%n;F.append((j*n+i,j*n+l,k*n+l,k*n+i))
 return mesh(name,V,F,mat,smooth)
def shaft(name,r,lo,hi,mat,pitch=.8,N=48):
 V=[];F=[];M=max(8,round((hi-lo)/pitch*16))
 for j in range(M+1):
  z=lo+(hi-lo)*j/M;edge=min(1,(z-lo)/(.7*pitch),(hi-z)/(.7*pitch))
  for i in range(N):
   a=2*pi*i/N;v=((z-lo)/pitch-i/N)%1;ridge=max(0,1-abs(v-.5)/.30);rad=r-.23*edge*(1-ridge)
   V.append((rad*cos(a),rad*sin(a),z))
 for j in range(M):
  for i in range(N):l=(i+1)%N;F.append((j*N+i,j*N+l,(j+1)*N+l,(j+1)*N+i))
 F.extend([tuple(reversed(range(N))),tuple(range(M*N,(M+1)*N))])
 return mesh(name,V,F,mat,True)
# Curved wide external garnish: tapered ends, thick moulded visible
# exterior, lower light overhang and a narrow upper return against body.
def face(u,v):
 t=2*u-1;x=CX+258*t
 taper=1-.63*sm((abs(t)-.86)/.14)
 yc=577.0-2.4*t*t
 y=yc+(v-.5)*36*taper
 # Rounded rear-facing gently bulged surface, crest at center.
 offset=(3.8+18.5*sin(pi*v)**.82+10.4*(1-v)**1.8)*(1-.50*sm((abs(t)-.83)/.17))
 z=surface(x,y)-offset
 return x,y,z
cover=sheet('back_garnish.curved_painted_outer_shell',face,120,35,(0,0,1.7),paint)
# Narrow top transition closes the shallow rear cap top without covering
# the existing central emblem mounting points above y615.
def top_return(u,v):
 x,y,z=face(u,1);return x,y-1.4*v,z+1.6*v
upper=sheet('back_garnish.integral_upper_turned_lip',top_return,120,8,(0,-.65,0),paint)
# Separate continuous sections of the integral lower return leave two
# genuine downward windows opposite the rectangular lamp apertures.
lowers=[]
for a,b,label in [(-1,-125/258,'lh'),(-81/258,81/258,'centre'),(125/258,1,'rh')]:
 def lower(u,v,a=a,b=b):
  x,y,z=face((blend(a,b,u)+1)/2,0)
  # Keep enough room for the rearward optical wedge.
  return x,y+.9*v,z+8.8*v*(1-.84*sm((abs(x-CX)/258-.8)/.2))
 lowers.append(sheet('back_garnish.lower_return_'+label,lower,36,10,(0,.8,0),paint))
# Mounting towers integrated in moulded shell align exactly with the
# three already-pierced body locations (one central bolt and two side clips, per repair manual p.167).
mounts=[];hardware_datum=[]
for j,dx in enumerate((-236,0,236),1):
 x=CX+dx;y=568;z=outer_z(x,y)
 _,_,rear=face((dx/258+1)/2,.25)
 # Cavity behind cosmetic exterior. Ring is moulded into cover inside.
 start=rear+1.6;end=z-1.5
 assert end>start
 bore=2.9 if j==2 else 3.12
 # Back of each tower follows the real steeply curved door press.
 # The captive head/clip collar has an actual wider recess.
 K=64;V=[];F=[];headSeat=z-19.5 if j==2 else z-11.5
 for r,mode in [(5.9,'start'),(5.9,'end'),(bore,'end'),(bore,'seat'),(4.95,'seat'),(4.95,'start')]:
  for i in range(K):
   a=2*pi*i/K;xx=x+r*cos(a);yy=y+r*sin(a)
   zz=start if mode=='start' else headSeat if mode=='seat' else outer_z(xx,yy)-2.7
   # For the central clip the upper rim may approach the head seat,
   # so preserve a positive socket-wall length everywhere.
   if mode=='end':zz=max(start+2.2,zz)
   V.append((xx,yy,zz))
 for k in range(6):
  l=(k+1)%6
  for i in range(K):j2=(i+1)%K;F.append((k*K+i,k*K+j2,l*K+j2,l*K+i))
 tower=mesh('back_garnish.integral_mount_tower_'+str(j),V,F,paint,True)
 mounts.append(tower);hardware_datum.append((j,x,y,z,start,end))
part('garnish',[cover,upper,*lowers,*mounts],'Наружная окрашенная накладка над номером задней двери','Painted back door license garnish with molded mounting towers','76801-46010 / 76801-46020','garnish',(0,.055,-.14))
# Central captive bolt: single concealed nut, two end clips as in
# the removal drawing. Not a visible plate bolt.
finish('garnish-bolt',[shaft('garnish_bolt.threaded_shank',2.55,-20,18,steel),cyl('garnish_bolt.captive_head',4.5,2.2,(0,0,-21.1),steel,N=6,axis='Z')],'Закладной болт наружной накладки','Back door garnish captive bolt','90109-05043',(0,0,0))
finish('garnish-nut',[ringZ('garnish_nut.open_hex_profile',[(4.7,0),(4.7,3.8),(4.2,4.3),(3.12,4.3),(3.12,0)],steel,n=6,smooth=False)],'Гайка крепления наружной накладки','Back door garnish retaining nut','90179-05011 / 90178-A0005',(0,0,0))
for j,x,y,z,start,end in hardware_datum:
 if j!=2:continue
 side='centre'
 # Conforming ring spacer closes the gap between the sloping pressed
 # sheet and axial nut. This is a teaching seat, not a factory spec.
 K=64;rout=4.75;rin=2.9
 zflat=max(outer_z(x+rout*cos(2*pi*i/K),y+rout*sin(2*pi*i/K)) for i in range(K))+2.6
 V=[];F=[]
 for r,mode in [(rout,'curve'),(rout,'flat'),(rin,'flat'),(rin,'curve')]:
  for i in range(K):
   a=2*pi*i/K;xx=x+r*cos(a);yy=y+r*sin(a);zz=zflat if mode=='flat' else outer_z(xx,yy)+2.4
   V.append((xx,yy,zz))
 for k in range(4):
  l=(k+1)%4
  for i in range(K):i2=(i+1)%K;F.append((k*K+i,k*K+i2,l*K+i2,l*K+i))
 spacer=mesh('garnish_ring.conforming_sealing_spacer_'+side,V,F,rub,True)
 part('garnish-ring',[spacer],'Кольцо центрального крепления накладки','Back door garnish central mounting ring','90562-04007','hardware',(0,.04,.075),False)
 put('garnish-bolt-'+str(j),'garnish-bolt',mm((x,y,z)),'hardware',(0,.04,-.10),False)
 put('garnish-nut-'+str(j),'garnish-nut',mm((x,y,zflat+.3)),'hardware',(0,.04,.11),False)
# Side push-retainers has actual tapered stem and four moulded fins,
# without pretending to reconstruct the production clip dimensions.
def clipcore():
 q=ringZ('garnish_clip.hollow_tapered_stem',[(2.55,-17),(2.55,-14),(4.6,-14),(4.6,-12),(2.55,-12),(2.85,1.0),(2.2,5.0),(1.35,6.2),(1.05,5.6),(1.05,-17)],black)
 fins=[]
 for a in (0,pi/2,pi,3*pi/2):
  # Curved retaining lip kept within the modeled 6.5 mm body aperture.
  v=[(r*cos(a)-w*sin(a),r*sin(a)+w*cos(a),z) for r,z,w in [(2.5,.3,-.45),(3.04,1.6,-.45),(2.6,4.0,-.45),(2.0,4.8,-.45),(2.5,.3,.45),(3.04,1.6,.45),(2.6,4.0,.45),(2.0,4.8,.45)]]
  fins.append(mesh('garnish_clip.elastic_fin',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],black))
 return [q,*fins]
finish('garnish-clip',clipcore(),'Боковая клипса наружной накладки','Back door garnish side push clip','76817-12050',(0,0,0))
for j,x,y,z,*_ in hardware_datum:
 if j==2:continue
 put('garnish-clip-'+('lh' if j==1 else 'rh'),'garnish-clip',mm((x,y,z)),'hardware',(0,.055,-.12),False)
# Pair of interchangeable rubber pads at the lower pressed pocket, not a
# fictitious registered number plate. Pads conform to the existing skin.
for sg,side,label in [(-1,'lh','Левая'),(1,'rh','Правая')]:
 x0=CX+sg*115;y0=474
 def pad(u,v):
  x=x0+(2*u-1)*12;y=y0+(2*v-1)*7
  return x,y,outer_z(x,y)-3.8
 q=sheet('plate_cushion.moulded_rubber_pad_'+side,pad,10,8,(0,0,3.1),rub,True)
 part('plate-cushion-'+side,[q],label+' резиновая подушка номерного знака',side.upper()+' rear license plate cushion','75129-28020','garnish',(sg*.045,-.04,-.07))
# Licence bulb units: common actual T10 same as front position bulb,
# retained as two additional physical instances of that existing asset.
# Each unit uses an open carrier and clear prism-like lens. Coordinates
# below are local to the centre of the existing 42x16 mm body opening.
def rect(w,h,rad=2.0,n=12,cy=0):
 return poly_round([(-w/2,cy-h/2),(w/2,cy-h/2),(w/2,cy+h/2),(-w/2,cy+h/2)],rad,n)
def profile_ring(name,rings,mat):
 K=len(rings[0]);assert all(len(r)==K for r in rings);V=[p for ring in rings for p in ring];F=[]
 for j in range(len(rings)):
  k=(j+1)%len(rings)
  for i in range(K):l=(i+1)%K;F.append((j*K+i,j*K+l,k*K+l,k*K+i))
 return mesh(name,V,F,mat,True)
def rr(w,h,z,cy=0,rad=2):
 return [(x,y,z) for x,y in rect(w,h,rad,12,cy)]
# Through rectangular main carrier shell, open in front and rear.
main=profile_ring('licence_lamp.open_rectangular_carrier',[rr(39,13.4,-16),rr(39,13.4,2.0),rr(36,11.9,2.0),rr(36,11.9,-16)],black)
# End plate with real round socket passage and rectangular perimeter.
# Sample the exact rounded rectangular outline on uniformly spaced rays,
# so the circular socket hole is actually circular, not a chord shortcut.
raw=rect(39,13.4,2);outline=[];C=[]
for i in range(128):
 a=2*pi*i/128;dx,dy=cos(a),sin(a);ts=[]
 for j,(x,y) in enumerate(raw):
  x1,y1=raw[(j+1)%len(raw)];ex,ey=x1-x,y1-y;de=dx*ey-dy*ex
  if abs(de)<1e-10:continue
  t=(x*ey-y*ex)/de;q=(x*dy-y*dx)/de
  if t>0 and -1e-8<=q<=1+1e-8:ts.append(t)
 t=min(ts);outline.append((dx*t,dy*t));C.append((6*dx,6*dy))
bplate=profile_ring('licence_lamp.socket_bearing_frame',[
 [(x,y,2.1) for x,y in outline],[(x,y,4.0) for x,y in outline],[(x,y,4.0) for x,y in C],[(x,y,2.1) for x,y in C]],black)
# Shape of polished inner trough, actual hollow centre, no photometry.
reflection=profile_ring('licence_lamp.chromed_inner_reflector',[rr(35,11.45,-15.7),rr(13.9,11.45,-1.6),rr(12.6,10.85,-1.5),rr(34.0,10.85,-15.6)],chrome)
finish('lamp-housing',[main,bplate],'Корпус фонаря подсветки номера с отверстием патрона','License plate lamp open carrier','81270-12501 / 81270-12503 (в составе)',(0,0,0))
finish('lamp-reflector',[reflection],'Внутренний отражатель фонаря номера','License plate lamp inner reflector','81270-12501 / 81270-12503 (в составе)',(0,0,0))
# Clear moulded lens: the downward outer window slopes from its upper
# edge, with a genuine hollow cavity and mild prism ribs on the inside.
outer=rect(38.1,17.8,2.5,18,-3.4);K=len(outer);cx=0;cy=-3.4;R=11;V=[];F=[]
for layer in (0,1):
 for j in range(1,R+1):
  t=j/R
  for k,(x,y) in enumerate(outer):
   xx=x*t;yy=cy+(y-cy)*t
   z=-24.3+.25*(yy-cy)+1.8*layer-1.8*(1-t*t)
   if layer:z+=.3*cos(k*2*pi/9)*sin(j*pi*.78)*t
   V.append((xx,yy,z))
 V.append((0,cy,-26.1+1.8*layer))
M=R*K+1
for b in (0,M):
 for i in range(K):F.append((b+R*K,b+i,b+(i+1)%K))
 for j in range(R-1):
  for i in range(K):a=b+j*K;l=(i+1)%K;F.append((a+i,a+l,a+K+l,a+K+i))
for i in range(K):a=(R-1)*K+i;b=(R-1)*K+(i+1)%K;F.append((a,b,b+M,a+M))
lens=mesh('licence_lamp.clear_prismatic_downward_lens',V,F,clear,True)
# Clear side skirt connects the optical window to the rectangular
# carrier; lower part projects down into the open underside.
skirt=profile_ring('licence_lamp.clear_side_skirt',[rr(38.1,13.0,-16.3,0),[(x,y,-24.3+.25*(y-cy)) for x,y in rect(38.1,17.8,2.5,12,cy)],[(x,y,-22.4+.25*(y-cy)) for x,y in rect(35.3,15.0,2.0,12,cy)],rr(35.4,10.4,-16.3,0)],clear)
finish('lamp-lens',[lens,skirt],'Прозрачный нижний рассеиватель подсветки номера','License plate lamp downward clear prismatic lens','81271-12501 / 81271-12503',(0,0,0))
# Shared removable T10 wedge socket, true hollow center and connector
# cavity. Short visible lead ends are generic, without real pinout.
neck=ringZ('licence_socket.open_twist_neck',[(5.55,2.0),(5.55,4.4),(7.5,4.4),(7.5,6.6),(5.15,6.6),(5.15,9.5),(4.2,9.5),(4.2,2.0)],grey)
connector=profile_ring('licence_socket.hollow_L_connector_shell',[rr(14,10,8.8),rr(14,10,14.4),rr(11,7.2,14.4),rr(11,7.2,9.0)],grey)
locktab=box('licence_socket.keying_tab',(6.4,0,5.6),(2.1,4.5,2.1),grey,.45)
finish('lamp-socket',[neck,connector,locktab],'Поворотный патрон и корпус разъёма T10','T10 license plate lamp socket and connector housing','81275-12501',(0,0,0))
finish('lamp-terminal',[box('licence_socket.separate_contact',(0,0,0),(.8,2.1,5.4),contact,.12)],'Контакт патрона лампы подсветки','License plate lamp socket terminal','81275-12501 (в составе)',(0,0,0))
# A small visible lead from the connector -- not a full wiring diagram.
# Stops before inner panel, wire colours not established from EPC.
finish('lamp-lead',[tube('licence_socket.short_lead_a',[(2.05,0,14.5),(2.05,0,15.2),(3.3,0,16),(7.8,0,16)],.62,wire1),tube('licence_socket.short_lead_b',[(-2.05,0,14.5),(-2.05,0,15.2),(-.6,-1.7,16),(5.3,-1.7,16)],.62,wire2)],'Короткие провода патрона подсветки (условные цвета)','License lamp short pigtail (illustrative colours)','81275-12501 (в составе)',(0,0,0))
# Handed flexible ring conforms to the *actual* steeply curved door
# around the rectangular cutout, seat is not a solid painted picture.
lightdata=[]
for sg,side,label in [(-1,'lh','Левый'),(1,'rh','Правый')]:
 x=CX+sg*103;y=567;z=outer_z(x,y);lightdata.append(dict(side=side,p=[x,y,z]))
 outer=rect(47,21,4,12);inner=rect(42.2,16.2,4,12)
 def sealring(poly,off):return [(x+u,y+v,outer_z(x+u,y+v)+off) for u,v in poly]
 seal=profile_ring('licence_lamp.curved_body_gasket_'+side,[sealring(outer,-2.8),sealring(outer,-1.6),sealring(inner,-1.6),sealring(inner,-2.8)],rub)
 part('lamp-gasket-'+side,[seal],label+' уплотнитель фонаря номера',side.upper()+' licence plate lamp body gasket','81270-12501 / 81270-12503 (в составе)','lights',(sg*.04,.03,-.075),False)
 for kind,ex,vis in [('lamp-housing',(sg*.05,0,-.060),True),('lamp-reflector',(sg*.065,-.025,-.095),True),('lamp-lens',(sg*.075,-.05,-.12),True),('lamp-socket',(sg*.05,.035,.085),False),('lamp-lead',(sg*.10,.035,.11),False)]:
  put(kind+'-'+side,kind,mm((x,y,z-8.5)),'lights',ex,vis)
 # T10 existing model's +Y points rearwards (−Z) with X rotation −90°.
 put('lamp-bulb-'+side,'reuse:T10',mm((x,y,z-8.5+1.25)),'lights',(sg*.065,.03,.07),True,(-pi/2,0,0))
 for j,dx in enumerate((-2.1,2.1),1):put('lamp-terminal-'+side+'-'+str(j),'lamp-terminal',mm((x+dx,y,z-8.5+12.0)),'lights',(sg*.07,.045,.105),False)
(P/'body_back_garnish_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,lightData=lightdata,hardwareDatum=hardware_datum),indent=2)+'\n')
print('BACK_GARNISH_ASSETS',len(assets),'PHYSICAL',len(instances))
