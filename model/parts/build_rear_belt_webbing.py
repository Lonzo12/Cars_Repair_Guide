"""Original rear outer parked textile ribbon and external visual fittings.
EXZ10 manual p149 locates guide near forward rear-quarter garnish.
No measured CAD, real fastening/strength, operation, installation or repair.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
front_src=(P/'build_front_belt_webbing.py').read_text()
# Original visual helper definitions and material textures.
exec(front_src[:front_src.index('# The guide\'s upper eye')].replace("'body-front-belt-webbing-'","'body-rear-belt-webbing-'"))
AX=687.2;AY=924;AZ=-2632;LOWX=548;LOWY=180.28;LOWZ=-2555
ref='73360-46020-C0 / 73370-46020-C0 · часть сборки'
# External bent eye contains a genuine mounting bore and web passage.
L=roundcorners([(11,-10),(11,10),(5,13),(-12,13),(-21,28),(-40,28),(-44,22),(-44,-22),(-40,-28),(-21,-28),(-12,-13),(5,-13)],.16)
H=[circle(0,0,5.8,56),rr(-33,0,10.8,48.8,4.1)]
q=dense_panel('rear_shoulder_guide.open_eye_and_webbing_passage',L,H,lambda y,z,d:(d,y,z),2.0,steel,2)
finish('guide',[q],'Металлическая верхняя направляющая заднего ремня','Rear shoulder guide, visual exterior',ref,(0,0,0))
q=dense_panel('rear_shoulder_guide.polymer_rounded_slot',rr(-33,0,18,55,5.1),[rr(-33,0,9.5,47.7,3.7)],lambda y,z,d:(-2.15+d,y,z),1.85,grey,2)
finish('guide-surround',[q],'Полимерная окантовка верхней направляющей заднего ремня','Rear shoulder guide polymer surround',ref,(0,0,0))
# Backing plate fits the existing analytic upper quarter contour. Static
# external visual support only: no actual restraint structure asserted.
def uy(y,z,sg):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 b=614.15+.018*(-z-1434.6);oy=(b+359.85)/1000
 low=842.5-119*(abs(oldx)/2.0225)**9-49*((oy-.62)/.42)**2-9*exp(-((oy-.547)/.032)**2)-12*exp(-((oy-.264)/.036)**2)
 if sg<0:low+=21*exp(-((b-485)/120)**4-((z+2580)/120)**4)
 w=1000*(.798-.226*(oldy-.95)+.013*sin((oldy-.95)*5.7))+14
 t=smoothstep((y-b)/115);return low*(1-t)+w*t
for side,sg in [('rh',1),('lh',-1)]:
 obs=[pierced(side+'.guide_backing.pierced_face',rr(0,0,24,29,4),[circle(0,0,5.8,56)],lambda y,z,d:(714-AX+d,y,z),1.65,steel)]
 for k in (-1,1):
  V=[];F=[];nu=12;nv=10
  for l in (0,1):
   for j in range(nv+1):
    for i in range(nu+1):
     u=i/nu;y=-9+18*j/nv;z=k*(11.8+1.1*u)
     end=uy(AY+y,AZ+sg*z,sg)-AX-2.0
     V.append(((715.45-AX)+(end-(715.45-AX))*u,y,z+k*l*1.2))
  N=(nu+1)*(nv+1)
  for j in range(nv):
   for i in range(nu):
    a=j*(nu+1)+i;b=a+nu+1;F.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
  E=list(range(nu+1))+[(j+1)*(nu+1)+nu for j in range(nv)]+[nv*(nu+1)+i for i in range(nu-1,-1,-1)]+[j*(nu+1) for j in range(nv-1,0,-1)]
  F.extend((a,E[(j+1)%len(E)],E[(j+1)%len(E)]+N,a+N) for j,a in enumerate(E))
  obs.append(mesh(side+'.illustrative_guide_support_return_'+str(k),V,F,steel))
 finish('guide-support-'+side,obs,'Условная опора верхней направляющей заднего ремня '+('справа' if sg>0 else 'слева'),'Illustrative rear shoulder guide backing support '+side.upper(),'Условный элемент; OEM и точное исполнение не подтверждены',(0,0,0))
# Separate generic external bolts, deliberately without operational thread
# representation and without OEM dimensions or mechanical specifications.
h2=(P/'build_front_seat_tracks.py').read_text();exec(h2[h2.index('def radial('):h2.index('lev=[(-17,4.4')])
def makebolt(n,length,label):
 lev=[(-length,4.55,'round'),(-length+.7,4.8,'round'),(-1.8,4.8,'round'),(-.2,4.9,'round'),(0,9.1,'round'),(1.3,9.1,'round'),(1.5,6.9,'hex'),(5.5,6.9,'hex'),(6.0,6.45,'hex')]
 finish(n,[radial(n+'.plain_shank_flanged_hex_exterior',lev,steel)],label,'Illustrative exterior '+n.replace('-',' '),'Условный крепёж; OEM и размеры не подтверждены',(0,0,0))
makebolt('guide-bolt',30.7,'Условный болт верхней направляющей заднего ремня')
makebolt('lower-bolt',10,'Условный болт нижней проушины заднего ремня')
# Open lower eye aligned to new visual aperture in the center side plate.
# Bends towards outside of vehicle; upper slot receives the stationary ribbon.
def lower_y(x):return 29*smoothstep((x-11)/14)
L=roundcorners([(-14,-8),(-13,10),(-5,14),(11,14),(21,26),(35,26),(40,20),(40,-20),(35,-26),(21,-26),(11,-14),(-5,-14)],.16)
H=[circle(0,0,5.65,56),rr(30,0,8.6,47.7,3.7)]
q=dense_panel('rear_lower_anchor.bent_eye_and_open_webbing_slot',L,H,lambda x,z,d:(x,lower_y(x)+d,z),2.1,gold,2)
finish('lower-anchor',[q],'Нижняя проушина наружного заднего ремня','Rear outer lower anchor, exterior visual',ref,(0,0,0))
# Exterior tongue and separate polymer surround use rear-specific visual names.
L=roundcorners([(9,-25.7),(9,25.7),(-7,25.7),(-15,14),(-38,12),(-42,8),(-42,-8),(-38,-12),(-15,-14),(-7,-25.7)],.18)
H=[rr(0,0,6.2,47.2,2.4),rr(-31,0,9.7,7,1.8)]
q=dense_panel('rear_belt_tongue.pierced_exterior_metal_plate',L,H,lambda x,z,d:(x,-1.05+d,z),2.1,steel,2)
finish('tongue',[q],'Металлический язычок заднего ремня (внешний вид)','Rear belt latch tongue, exterior visual',ref,(0,0,0))
q=dense_panel('rear_belt_tongue.polymer_loop_surround',rr(0,0,19.5,54.5,4.4),[rr(0,0,6.8,46.9,2.5)],lambda x,z,d:(x,1.35+d,z),2.5,black,2)
finish('tongue-surround',[q],'Полимерная накладка язычка заднего ремня','Rear belt tongue polymer surround',ref,(0,0,0))
# One continuous original static ribbon per side. Shared hidden route exits
# the existing exterior-only B150 retractor, crosses behind the panel and
# passes through the actual horizontal opening. Parked descending branches
# follow the virtual panel contour; LH differs to avoid modeled washer relief.
exec(front_src[front_src.index('def rounded_path('):front_src.index('path=rounded_path(stations)')])
# Smooth analytic ascending branch; continuously differentiable lateral
# transitions avoid folded/self-intersecting ribbon edges around tight bends.
def ascending(y):
 x=748-2*smoothstep((y-445)/65)+33*smoothstep((y-596)/50)-37*smoothstep((y-680)/174)
 z=-2708+92*smoothstep((y-420)/120)-22*smoothstep((y-550)/110)+6*smoothstep((y-690)/100)
 return Vector((x,y,z))
Nasc=math.ceil((870-406.8)/2)
rise=[ascending(406.8+(870-406.8)*j/Nasc) for j in range(Nasc+1)]
shared=[tuple(rise[-1]),(737,879,-2632),(731,887,-2632),(724,891,-2632),(677,891,-2632),(670,885,-2632),(670,866,-2632),
 (688,804,-2625),(690,745,-2612),(686,681,-2598),(675,625,-2587)]
right=[(666,588,-2582),(655,540,-2577),(645,470,-2575),(637,410,-2574),(640,355,-2570),(640,320,-2564),(624,282,-2555),(596,247,-2555),(578,224,-2555),(578,205,-2555)]
left=[(650,588,-2582),(591,540,-2577),(552,490,-2575),(530,456,-2574),(522,416,-2574),(530,377,-2570),(548,340,-2564),(560,309,-2560),(570,281,-2555),(577,247,-2555),(578,224,-2555),(578,205,-2555)]
# Reuse only the closed ribbon extrusion algorithm, but different datum/path.
ss=front_src[front_src.index('def ribbon('):front_src.index('def pl(')].replace('Vector((700,550,-1520))','Vector((650,550,-2600))')
exec(ss)
def pl(n,asset,side,x,y,z,group,e,r=None):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=r if r is not None else [0,0 if sg>0 else pi,0],side=side,group=side+'-'+group,ex=[-sg*e[0],e[1],e[2]]))
datum=[]
for side,sg in [('rh',1),('lh',-1)]:
 path=rise[:-1]+rounded_path(shared+(right if sg>0 else left))
 # Tongue positioned on the straight-ish descending branch above the
 # more curved LH trim-relief route; independent visual component.
 tongue=min((q for k,q in enumerate(path) if k>len(path)*.46 and q.y<680),key=lambda q:abs(q.y-645))
 r='73360-46020-C0' if sg>0 else '73370-46020-C0'
 finish('ribbon-'+side,[ribbon(side,sg)],'Наружная текстильная лента '+('правого' if sg>0 else 'левого')+' заднего ремня (статическая компоновка)','Static continuous rear outer belt webbing '+side.upper(),r+' · часть сборки',(0,0,0))
 pl('ribbon','ribbon-'+side,side,650,550,-2600,'ribbon',[.18,0,0])
 pl('guide','guide',side,AX,AY,AZ,'guide',[.08,.055,0]);pl('guide-surround','guide-surround',side,AX,AY,AZ,'guide',[.12,.055,0])
 pl('guide-support','guide-support-'+side,side,AX,AY,AZ,'guide',[-.08,.045,0])
 pl('guide-bolt','guide-bolt',side,AX-.2,AY,AZ,'guide',[.14,.067,0],[0,0,sg*pi/2])
 pl('tongue','tongue',side,tongue.x,tongue.y,tongue.z,'tongue',[.11,0,0]);pl('tongue-surround','tongue-surround',side,tongue.x,tongue.y,tongue.z,'tongue',[.15,.035,0])
 pl('lower-anchor','lower-anchor',side,LOWX,LOWY,LOWZ,'lower',[.06,-.065,0]);pl('lower-bolt','lower-bolt',side,LOWX,LOWY+2.35,LOWZ,'lower',[.13,.045,0])
 datum.append(dict(side=side,guide=[AX,AY,AZ],lower=[LOWX,LOWY,LOWZ],tongue=list(tongue),path=[list(q) for q in path]))
(P/'rear_belt_webbing_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('REAR_BELT_WEBBING',len(assets),len(instances),'samples',len(path))
