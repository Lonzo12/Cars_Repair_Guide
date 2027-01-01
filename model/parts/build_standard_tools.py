"""Original EXZ10 standard tool pouch, hand tools and folding steel stopper.
Catalogue 090044-B and part-number photos; illustrative dimensions/fit."""
import json,math
from collections import Counter
from pathlib import Path
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('import os\nrail_only')[0].replace("'body-quarter-'+n+'.glb'","'body-tools-'+n+'.glb'"))
helpers=(P/'build_standard_jack.py').read_text()
exec(helpers[helpers.index('def circle('):helpers.index('def cap_outline(')])
exec(helpers[helpers.index('def rev('):helpers.index("for typ,y,h in [('base'")])
fabric=material('Charcoal woven tool-pouch vinyl',(.075,.080,.082,1),.0,.90)
lining=material('Matte tool pouch lining',(.052,.057,.06,1),0,.95)
strap=material('Black retaining webbing',(.030,.034,.037,1),0,.9)
metal=material('Satin zinc plated hand-tool steel',(.58,.61,.60,1),.77,.36)
darksteel=material('Hardened tool steel',(.30,.335,.34,1),.76,.40)
plastic=material('Ribbed black screwdriver handle',(.035,.042,.048,1),.02,.63)
chockmat=material('Dark zinc-coated steel stopper',(.25,.28,.26,1),.64,.5)
bagG=Vector((-260,283,-3065));chockG=Vector((80,283,-3070))
assets={};instances=[]
def finish(n,obs,ru,en,ref,ex,kind='bag',origin=None):
 save(n,obs,origin=origin);assets[n]=dict(ru=ru,en=en,ref=ref)
 p=Vector(pos[n]);G=bagG if kind=='bag' else chockG
 # Y rotation maps tool long direction to actual Z footprint.
 if kind=='bag':p=Vector((p.z,p.y,-p.x));r=[0,pi/2,0]
 else:r=[0,0,0]
 p+=G*.001;instances.append(dict(id=n,asset=n,p=list(p),r=r,ex=ex,kind=kind))
def rect(x,z,L,W,frac=.1):
 return rounded_polygon([(x-L/2,z-W/2),(x+L/2,z-W/2),(x+L/2,z+W/2),(x-L/2,z+W/2)],frac,10)
def extrude(n,L,y,t,mat):
 return pierced(n,L,[],lambda x,z,d:(x,y+d,z),t,mat)
# Real hollow envelope body: concentric outer and inner contours joined
# across rolled upper rim; bottom and inside base separately capped.
outline=rect(0,0,374,174,.085);N=len(outline);V=[];F=[]
for y,sx,sz in [(0.65,.976,.961),(2.3,1,1),(32.8,1,1),(34.0,.995,.992),(34.0,.985,.971),(32.3,.980,.977),(3.0,.980,.977)]:
 V += [(x*sx,y,z*sz) for x,z in outline]
for k in range(6):
 for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
F.extend([tuple(reversed(range(N))),tuple(range(6*N,7*N))])
obs=[mesh('tool_pouch.integral_hollow_envelope_body',V,F,fabric,True)]
flap=rect(0,-2,371,168,.085)
obs.append(extrude('tool_pouch.integral_fold_over_rounded_flap',flap,34.35,1.65,fabric))
# Rolled binding and continuous band on the outer surface; seam is part
# of sewn pouch, not a second interchangeable bag variant.
obs.append(tube('tool_pouch.integral_sewn_perimeter',[(x*.995,33.7,z*.995) for x,z in outline],.66,lining,True,10))
# Ribbon formed around cross-section with real inner opening.
sec=rounded_polygon([(-87,-.15),(87,-.15),(87,36.7),(-87,36.7)],.10,8)
inner=rounded_polygon([(-85.8,1.0),(85.8,1.0),(85.8,35.6),(-85.8,35.6)],.10,8)
obs.append(pierced('tool_pouch.integral_centre_retaining_band',sec,[inner],lambda z,y,d:(-9+d,y,z),18,strap))
finish('bag',obs,'Штатная сумка инструментов с центральным ремешком','Standard tool pouch with centre retaining band','09120-16030',[0,.20,0])
# L-shaped genuine hollow hex socket, integrated curved rod and flattened tip.
# Main handle runs along X near one long side of pouch.
points=[(-150,18.5,-31),(-150,18.5,-46)]+[(-135+15*cos(a),18.5,-46+15*sin(a)) for a in [pi+pi*k/24 for k in range(13)]]+[(140,18.5,-61),(155,18.5,-61)]
# arc above includes initial repeated point; remove exact adjacent duplicates
points=[p for k,p in enumerate(points) if k==0 or math.dist(p,points[k-1])>.1]
obs=[tube('wheel_wrench.integral_L_bend_steel_rod',points,5.0,metal,False,32)]
# Hexagonal inner walls with finite back and mouth edge. Across flats
# 21.6 mm visual clearance to existing illustrative 21.30 mm wheel nut.
N=96;V=[];F=[]
def hexr(a):return 10.8/cos((a+pi/6)%(pi/3)-pi/6)
for z,kind,r in [(-32,'round',6.2),(-28,'round',13.8),(-12,'round',14.6),(-10,'round',13.9),(-10,'hex',0),(-25,'hex',0)]:
 for j in range(N):
  a=2*pi*j/N;rr=hexr(a) if kind=='hex' else r;V.append((-150+rr*cos(a),18.5+rr*sin(a),z))
for k in range(5):
 for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
V.extend([(-150,18.5,-32),(-150,18.5,-25)])
for j in range(N):
 l=(j+1)%N;F.append((6*N,l,j));F.append((6*N+1,5*N+j,5*N+l))
obs.append(mesh('wheel_wrench.integral_blind_hex_socket',V,F,metal,True))
tip=rounded_polygon([(150,-66),(163,-68),(169,-66),(169,-56),(163,-54),(150,-56)],.15,8)
obs.append(extrude('wheel_wrench.integral_flattened_end',tip,15.9,5.2,metal))
finish('wheel-wrench',obs,'Штатный Г-образный баллонный ключ с шестигранным гнездом','L-shaped wheel nut box wrench','09150-40010',[-.10,.09,-.13])
# Two actual open-ended spanners. Each U-notch is real boundary geometry;
# angled heads and oval shank are integral to the same physical tool.
def head(cx,cz,size,R,angle,y,thick):
 alpha=math.asin(size/(2*R));L=[(R*cos(a),R*sin(a)) for a in [alpha+(2*pi-2*alpha)*k/72 for k in range(73)]]
 L += [(-size*.26,-size/2),(-size*.56,0),(-size*.26,size/2)]
 def f(x,z):return cx+x*cos(angle)-z*sin(angle),cz+x*sin(angle)+z*cos(angle)
 return extrude('spanner.integral_open_jaw', [f(x,z) for x,z in L],y,thick,metal)
for n,cx,L,w,sz1,sz2,R1,R2 in [('spanner-8-10',-80,92,6.2,8,10,9.8,11.6),('spanner-12-14',69,118,8.3,12,14,13.1,15.0)]:
 z=52;obs=[head(cx-L/2,z,sz1,R1,pi+pi/15,4,4.2),head(cx+L/2,z,sz2,R2,-pi/15,4,4.2)]
 sh=rounded_polygon([(cx-L/2+2,z-w/2),(cx+L/2-2,z-w/2),(cx+L/2-2,z+w/2),(cx-L/2+2,z+w/2)],.10,8)
 obs.append(extrude('spanner.integral_waisted_shank',sh,4.4,3.4,metal))
 finish(n,obs,'Рожковый ключ '+str(sz1)+'×'+str(sz2)+' мм','Open-ended spanner '+str(sz1)+'×'+str(sz2)+' mm','99914-10810' if sz1==8 else '99914-11214',[.08 if sz1==12 else -.08,.08,.13])
# Slip-joint pliers: two separate shaped levers, serrations and true pin
# holes. Stowed closed, approximate jaws, no mechanical simulation.
cx=-56;cz=10
for sig in (-1,1):
 # Each jaw is the positive or negative z half, with genuine tooth profile.
 L=[(-67,19),(-50,14),(-27,7),(-8,3),(-4,-5),(4,-7),(12,1),(27,1)]
 for i in range(12):L += [(28+i*1.7,2.9 if i%2==0 else 1.0)]
 L += [(49,2),(52,6),(49,11),(36,12),(23,9),(12,10),(6,11),(-7,9),(-25,15),(-49,23),(-65,25)]
 L=[(cx+x,cz+sig*z) for x,z in L]
 def f(x,z,d):
  xx=x-cx;t=smooth((xx-14)/9);base=(7.1 if sig<0 else 12.5)*(1-t)+9.65*t
  return (x,base+d,z)
 q=pierced('pliers.pierced_forged_serrated_lever',L,[circle(cx,cz,3.25,48)],f,5,metal)
 finish('pliers-'+('lower' if sig<0 else 'upper'),[q],('Нижняя' if sig<0 else 'Верхняя')+' губка и рукоять клещей','Lower pliers lever' if sig<0 else 'Upper pliers lever','99913-11500 (элемент реконструкции)',[0,.10 if sig>0 else .04,sig*.10])
# Swaged pivot rivet, actual through-hole in both forged levers.
# Axis Y implemented using concentric rings, solid caps.
def revolveY(n,cx,cz,prof,mat,N=64):
 V=[];F=[]
 for y,r in prof:
  V += [(cx+r*cos(2*pi*j/N),y,cz+r*sin(2*pi*j/N)) for j in range(N)]
 for k in range(len(prof)-1):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 F.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
 return mesh(n,V,F,mat,True)
q=revolveY('pliers.separate_swaged_pivot',cx,cz,[(5.6,3.7),(6.1,4.8),(6.9,4.8),(7.0,3.0),(17.6,3.0),(17.7,4.8),(18.5,4.8),(19.1,3.7)],darksteel)
finish('pliers-pin',[q],'Ось шарнира клещей','Pliers pivot rivet','99913-11500 (элемент реконструкции)',[0,.17,.02])
# Replaceable double-ended screwdriver bit and black fluted handle.
# Blind receiving hex bore in front face with a real depth; shaft end is
# inserted, not built into the handle; illustrative tip geometry.
cy=14;cz=12
# x=13..79 handle, front at 79. ring profile closes back, then inner bore
N=64;V=[];F=[]
for x,r,kind in [(15,6.5,'round'),(18,9.5,'fluted'),(24,10.1,'fluted'),(61,10.1,'fluted'),(71,8.3,'fluted'),(76,8.5,'round'),(79,8.0,'round'),(79,3.65,'hex'),(61,3.65,'hex')]:
 for j in range(N):
  a=2*pi*j/N;rad=r-1.0*(.5+.5*cos(8*a)) if kind=='fluted' else (r/cos((a+pi/6)%(pi/3)-pi/6) if kind=='hex' else r)
  V.append((x,cy+rad*cos(a),cz+rad*sin(a)))
for k in range(8):
 for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
V.extend([(15,cy,cz),(61,cy,cz)])
for j in range(N):
 l=(j+1)%N;F.append((9*N,l,j));F.append((9*N+1,8*N+j,8*N+l))
finish('screwdriver-handle',[mesh('screwdriver.fluted_handle_with_blind_hex_socket',V,F,plastic,True)],'Рифлёная рукоятка отвёртки','Fluted screwdriver handle','99915-10700 (элемент реконструкции)',[.08,.09,.02])
# The left end is a flattened blade inserted into reversible receiver;
# exposed end is an explicitly formed four-flute Phillips-style tip.
N=48;V=[];F=[]
for x,r,kind in [(61.5,2.6,'flat'),(65,2.9,'hex'),(80,2.9,'hex'),(143,2.8,'round'),(149,2.7,'cross'),(157,1.6,'cross'),(159,.55,'cross')]:
 for j in range(N):
  a=2*pi*j/N;rr=r/(cos((a+pi/6)%(pi/3)-pi/6)) if kind=='hex' else (r*(.57+.43*abs(cos(2*a))**4) if kind=='cross' else r)
  yy=rr*cos(a);zz=rr*sin(a)
  if kind=='flat':yy*=.35
  V.append((x,cy+yy,cz+zz))
for k in range(6):
 for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
F.extend([tuple(reversed(range(N))),tuple(range(6*N,7*N))])
finish('screwdriver-bit',[mesh('screwdriver.reversible_flat_and_cross_tip_steel_bit',V,F,darksteel,True)],'Двусторонний стержень отвёртки: плоский и крестообразный','Reversible slotted and cross-tip screwdriver shaft','99915-10700 (элемент реконструкции)',[.24,.09,.02])
# Three-plate folding steel wheel stopper with two genuine hinge axes.
# Geometric folded pose and separate illustrative opened view (not load
# or locking certification). Pin axes in the actual base hinge ears.
def ringZ(n,xc,yc,z0,z1,R,r,mat,N=48):
 V=[(xc+rr*cos(2*pi*j/N),yc+rr*sin(2*pi*j/N),z) for z,rr in [(z0,R),(z1,R),(z1,r),(z0,r)] for j in range(N)]
 F=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 return mesh(n,V,F,mat,True)
obs=[extrude('wheel_stopper.integral_ground_plate',rect(0,0,112,75,.09),0,1.4,chockmat)]
piv=[(-45,5.4),(45,10.8)]
for x,y in piv:
 for side in (-1,1):
  z0=27 if side>0 else -31
  L=rounded_polygon([(x-8,1.3),(x-6,y+4),(x+6,y+4),(x+8,1.3)],.12,8)
  obs.append(pierced('wheel_stopper.integral_pierced_hinge_lug',L,[circle(x,y,2.5,48)],lambda X,Y,d:(X,Y,z0+d),4,chockmat))
finish('chock-base',obs,'Нижняя штампованная пластина складного упора','Folding wheel stopper base plate','09184-00010 (элемент реконструкции)',[0,-.06,0],kind='chock',origin=(0,0,0))
# Each moving plate is in its own hinge coordinates, origin exactly at
# the pivot for the alternate open assembly.
for n,sig,L,xc,yc in [('chock-face',1,84,-45,5.4),('chock-brace',-1,67,45,10.8)]:
 outline=rect(sig*(L+5)/2,0,L-5,52,.09);obs=[extrude('wheel_stopper.integral_stamped_plate',outline,-1,2,chockmat)]
 obs.append(ringZ('wheel_stopper.integral_hollow_hinge_knuckle',0,0,-25.5,25.5,3.8,2.5,chockmat))
 # Integral raised reinforcement ribs: X on contact plate as EPC.
 if sig>0:
  for sg in (-1,1):
   obs.append(tube('wheel_stopper.integral_embossed_diagonal',[(14,1.05,sg*16),(42,1.95,0),(69,1.05,-sg*16)],1.0,chockmat,False,12))
 else:
  for z in (-17,17):
   obs.append(box('wheel_stopper.integral_brace_bead',(-37,1.55,z),(45,1.3,2.0),chockmat,.45))
 # short rolled transition joining plate to hinge
 obs.append(box('wheel_stopper.integral_hinge_transition',(sig*4.35,0,0),(3.1,2,49),chockmat,.35))
 save(n,obs,origin=(0,0,0));assets[n]=dict(ru='Наклонная опорная пластина с рёбрами' if sig>0 else 'Складная задняя распорка упора',en='Embossed wheel contact plate' if sig>0 else 'Folding wheel stopper brace',ref='09184-00010 (элемент реконструкции)')
 instances.append(dict(id=n,asset=n,p=list((chockG+Vector((xc,yc,0)))*.001),r=[0,0,0],ex=[sig*.08,.09,0],kind='chock',openRotation=[0,0,math.radians(51 if sig>0 else -58)]))
pin=rev('wheel_stopper.separate_hinge_pin',[(-32.7,3.25),(-32.1,3.7),(-31.2,3.7),(-31.1,2.3),(31.1,2.3),(31.2,3.7),(32.1,3.7),(32.7,3.25)],'Z',(0,0,0),metal)
save('chock-pin',[pin],origin=(0,0,0));assets['chock-pin']=dict(ru='Ось шарнира складного упора',en='Folding stopper hinge pin',ref='09184-00010 (элемент реконструкции)')
for i,(x,y) in enumerate(piv,1):
 instances.append(dict(id='chock-pin-'+str(i),asset='chock-pin',p=list((chockG+Vector((x,y,0)))*.001),r=[0,0,0],ex=[0,.08,.12*(-1 if i==1 else 1)],kind='chock'))
(P/'standard_tools_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(bagOrigin=list(bagG),chockOrigin=list(chockG),pliersPivot=[cx,cz],chockPivot=piv)),ensure_ascii=False,indent=2)+'\n')
print('STANDARD_TOOLS_ASSETS',len(assets),len(instances))
