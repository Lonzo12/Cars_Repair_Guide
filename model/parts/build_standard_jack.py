"""Original visual reconstruction of Toyota Raum 09111-46010 scissor jack
and 09113-52010 crank, from EXZ10 EPC and photographed 2001 unit.
Static folded educational model, not load-rated CAD or jacking instruction."""
import json,math
from collections import Counter
from pathlib import Path
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('import os\nrail_only')[0].replace("'body-quarter-'+n+'.glb'","'body-jack-'+n+'.glb'"))
paint=material('Olive grey painted stamped steel',(.20,.225,.123,1),.53,.47)
dark=material('Darker painted folded steel',(.135,.15,.085,1),.49,.51)
steel=material('Bright zinc plated screw and thrust bearing',(.55,.56,.52,1),.8,.35)
shaft=material('Dark lubricated screw steel',(.265,.28,.25,1),.78,.40)
rod=material('Dark steel jack crank',(.21,.225,.21,1),.7,.36)
assets={};ins=[]
# All parts expressed in the same millimetre jack datum. Actual common
# placement is an estimated type-1 forward tool-bag location (not confirmed).
G=Vector((-103.45,246,-2714))
def finish(n,obs,ru,en,ref,ex,place=None):
 save(n,obs);assets[n]=dict(ru=ru,en=en,ref=ref)
 p=[a+b*.001 for a,b in zip(pos[n],G if place is None else place)]
 ins.append(dict(id=n,asset=n,p=p,r=[0,0,0],ex=ex))
def circle(x,y,r,N=48):
 return [(x+r*cos(2*pi*i/N),y+r*sin(2*pi*i/N)) for i in range(N)]
def pierced(n,outline,holes,fn,thickness,mat,smooth=False):
 loops=[outline,*holes];pts=[];edges=[];faces=[]
 for L in loops:
  k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)))
  f=list(range(k,k+len(L)))
  if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))<0:f.reverse()
  faces.append(f)
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 F=[tuple(f) for f,o in zip(F,of) if len(f)==3 and 0 in o and len(o)==1]
 used=sorted(set(k for f in F for k in f));mp={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(mp[k] for k in f) for f in F];N=len(V)
 vs=[fn(u,v,d) for d in (0,thickness) for u,v in V]
 fs=F+[tuple(N+k for k in reversed(f)) for f in F]
 ct=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
 fs.extend((a,b,b+N,a+N) for (a,b),num in ct.items() if num==1)
 return mesh(n,vs,fs,mat,smooth)
def cap_outline(L,r0=10,r1=10):
 return [(r0*cos(a),r0*sin(a)) for a in [pi/2+pi*k/32 for k in range(33)]]+[(L+r1*cos(a),r1*sin(a)) for a in [-pi/2+pi*k/32 for k in range(33)]]
# Four pressed channels. Eyes extend beyond web so each genuine pivot
# hole is accessible; staggered cheek widths nest at folded outer pivots.
dat={}
for name,side,upper in [('upper-left',-1,True),('upper-right',1,True),('lower-left',-1,False),('lower-right',1,False)]:
 A=Vector((126*side,43));D=Vector((14*side,70 if upper else 15))-A;L=D.length;u=D.normalized();v=Vector((-u.y,u.x));sg=1 if u.x>0 else -1
 def point(a,b,z):
  q=A+u*a+v*b;return (q.x,q.y,z)
 w=20.4 if upper else 13.4;t=3.0;obs=[]
 for sig in (-1,1):
  z0=sig*w if sig>0 else -w-t
  obs.append(pierced('jack_arm.'+name+'.pierced_cheek',cap_outline(L),[circle(0,0,6.05),circle(L,0,6.05)],lambda a,b,d:point(a,b,z0+d),t,paint))
 # U-shaped web with an actual round inspection/lightening aperture on
 # the top/bottom. Fold edges join cheeks along their inner margins.
 V=sg*(8.0 if upper else -8.0);d=sg*(1.8 if upper else -1.8)
 web=rounded_polygon([(16,-w-.16),(L-16,-w-.16),(L-16,w+.16),(16,w+.16)],.035,6)
 obs.append(pierced('jack_arm.'+name+'.pressed_channel_web',web,[circle(31,0,3.5),circle(L-31,0,3.5)],lambda a,z,h:point(a,V+h,z),d,paint))
 finish(name,obs,('Верхний' if upper else 'Нижний')+' '+('левый' if side<0 else 'правый')+' рычаг ножничного домкрата',name.replace('-',' ').title()+' stamped jack arm','09111-46010 (элемент реконструкции)',[side*.10,.105 if upper else -.08,.035 if upper else -.035])
 dat[name]=dict(side=side,upper=upper,A=list(A),B=list(A+D),bore=6.05)
# Base with flared foot and two pierced pressed cheeks; top saddle with a
# real open U-shaped pinch-weld slot and two separately pierced pivot axes.
base=box('jack_base.integral_rounded_ground_plate',(0,1.8,0),(110,3.6,66),dark,1.3);obs=[base]
base_outline=rounded_polygon([(-56,3.5),(-33,20),(-24,26),(24,26),(33,20),(56,3.5)],.10,8)
for s in (-1,1):
 z=20 if s>0 else -23.4
 obs.append(pierced('jack_base.integral_pierced_side_flange',base_outline,[circle(-14,15,6.0),circle(14,15,6.0)],lambda a,b,d:(a,b,z+d),3.4,paint))
finish('base',obs,'Штампованная опорная подошва домкрата','Pressed jack base','09111-46010 (элемент реконструкции)',[0,-.16,0])
saddle_outline=rounded_polygon([(-29,59),(-29,103),(-9.5,103),(-9.5,91),(9.5,91),(9.5,103),(29,103),(29,59)],.07,8);obs=[]
for s in (-1,1):
 z=26.3 if s>0 else -29.4
 obs.append(pierced('jack_saddle.integral_slotted_cheek',saddle_outline,[circle(-14,70,6.0),circle(14,70,6.0)],lambda a,b,d:(a,b,z+d),3.1,paint))
for s in (-1,1):
 obs.append(box('jack_saddle.integral_contact_pad',(19.25*s,101.1,0),(19.4,3.5,53),paint,1.1))
finish('saddle',obs,'Опорная головка с открытым пазом кузовного шва','Slotted lifting saddle','09111-46010 (элемент реконструкции)',[0,.24,0])
# Pivot journals, rotationally symmetric model with separate pins for
# inner hinges. Rolled head ends are part of pin, not fictitious washers.
def rev(n,prof,axis,center,mat,N=64):
 x,y,z=center;V=[];F=[]
 for h,r in prof:
  for i in range(N):
   a=2*pi*i/N;q=(r*cos(a),r*sin(a),h)
   if axis=='X':q=(h,r*cos(a),r*sin(a))
   V.append((x+q[0],y+q[1],z+q[2]))
 for k in range(len(prof)-1):
  for i in range(N):j=(i+1)%N;F.append((k*N+i,k*N+j,(k+1)*N+j,(k+1)*N+i))
 F.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
 return mesh(n,V,F,mat,True)
for typ,y,h in [('base',15,23.55),('saddle',70,29.55)]:
 name=typ+'-pin'
 p=[(-h-1.8,7.4),(-h-1.1,8.8),(-h-.05,8.8),(-h,5.65),(h,5.65),(h+.05,8.8),(h+1.1,8.8),(h+1.8,7.4)]
 q=rev('jack_pivot.integral_rolled_head_pin',p,'Z',(0,0,0),steel)
 save(name,[q],origin=(0,0,0))
 assets[name]=dict(ru=('Нижняя' if typ=='base' else 'Верхняя')+' ось шарнира домкрата',en=typ+' pivot pin',ref='09111-46010 (элемент реконструкции)')
 for side in (-1,1):
  ins.append(dict(id=name+'-'+('left' if side<0 else 'right'),asset=name,p=[(G.x+14*side)*.001,(G.y+y)*.001,G.z*.001],r=[0,0,0],ex=[side*.045,.035 if typ=='saddle' else -.035,side*.14]))
# Helical surface around X. The nut's bore is an independently closed
# cutter with a little visual clearance, and no real load/fit claim.
def thread_surface(n,x0,x1,NX,root,depth,fade,mat,N=48):
 V=[];F=[]
 for k in range(NX+1):
  x=x0+(x1-x0)*k/NX
  for j in range(N):
   a=2*pi*j/N;phase=((x+118)/2.8-j/N)%1
   ridge=1-abs(2*phase-1);r=root+depth*fade(x)*ridge
   V.append((x,43+r*cos(a),r*sin(a)))
 for k in range(NX):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 F.extend([tuple(reversed(range(N))),tuple(range(NX*N,(NX+1)*N))])
 return mesh(n,V,F,mat,True)
# Outer trunnion barrels with through lead-screw passage, journals and
# integral riveted heads (left thrust side, right nut side).
for s in (-1,1):
 x=s*126;y=43
 barrel=rev('jack_trunnion.pierced_cross_barrel',[(-12.6,9.5),(12.6,9.5)],'Z',(x,y,0),dark)
 hole=cyl('_screw_bore',6.5,40,(x,y,0),steel,N=64,axis='Y');hole.rotation_euler.y=pi/2
 cut(barrel,hole)
 obs=[barrel]
 if s>0:
  # Integral internal threaded wall follows a continuous helix; its
  # outer wall joins the cross-drilled body inside the bore.
  N=64;K=64;V=[];F=[]
  for wall in (0,1):
   for k in range(K+1):
    xx=x-6.5+13*k/K
    for j in range(N):
     a=2*pi*j/N;phase=((xx+118)/2.8-j/N)%1;ridge=1-abs(2*phase-1)
     r=6.53 if wall else 4.95+1.25*ridge
     V.append((xx,y+r*cos(a),r*sin(a)))
  H=(K+1)*N
  for wall in (0,H):
   for k in range(K):
    for j in range(N):l=(j+1)%N;F.append((wall+k*N+j,wall+k*N+l,wall+(k+1)*N+l,wall+(k+1)*N+j))
  for k in (0,K):
   for j in range(N):a=k*N+j;b=k*N+(j+1)%N;F.append((a,b,H+b,H+a))
  obs.append(mesh('jack_trunnion.integral_helical_nut_wall',V,F,shaft,True))
 for d in (-1,1):
  # Finite axial shoulder / journal and rolled head; slight separation
  # from cheeks prevents fake press-fit overlap.
  prof=[(12.5,5.65),(23.55,5.65),(23.66,9.0),(24.65,9.0),(25.5,7.5)]
  if d<0:prof=[(-h,r) for h,r in reversed(prof)]
  obs.append(rev('jack_trunnion.integral_outer_journal',prof,'Z',(x,y,0),steel))
 finish('trunnion-'+('left' if s<0 else 'right'),obs,('Упорный' if s<0 else 'Резьбовой')+' поперечный шарнир винта','Thrust trunnion' if s<0 else 'Nut trunnion','09111-46010 (элемент реконструкции)',[s*.15,.035,0])
# Lead screw: explicit continuous wrapped helical flanks, not rings.
# End regions pass through the reconstructed trunnion bores.
def fade(x):return max(0,min(1,(x+118)/4))
q=thread_surface('jack_screw.continuous_helical_thread',-149,136,920,4.55,1.25,fade,shaft)
# Forked drive eye visible in the 2001 EXZ10 photo.
obs=[q,box('jack_screw.integral_eye_bridge',(-153,43,0),(12,15,15),steel,1.25)]
eye_outline=rounded_polygon([(-171,34),(-158,34),(-148,39),(-148,47),(-158,52),(-171,52)],.15,8)
for s in (-1,1):
 z=5.2 if s>0 else -8.4
 obs.append(pierced('jack_screw.integral_open_drive_eye',eye_outline,[circle(-163,43,4.5)],lambda a,b,d:(a,b,z+d),3.2,steel))
finish('lead-screw',obs,'Ходовой винт с винтовой резьбой и вилкой привода','Lead screw with helical thread and forked drive eye','09111-46010 (элемент реконструкции)',[-.21,0,0])
# Separate thrust collar with genuine X-axis bore.
def ringX(n,x0,x1,R,r,mat,N=64):
 V=[(x,43+rr*cos(2*pi*j/N),rr*sin(2*pi*j/N)) for x,rr in [(x0,R),(x1,R),(x1,r),(x0,r)] for j in range(N)]
 F=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 return mesh(n,V,F,mat,True)
finish('thrust-collar',[ringX('jack_screw.separate_thrust_collar',-143.2,-136.0,8.1,5.0,steel)],'Упорная втулка ходового винта','Lead screw thrust collar','09111-46010 (элемент реконструкции)',[-.23,.035,.045])
# Single continuous bent wire crank, hooked end and offset turn handle.
# Stowed next to jack, not fitted to the drive eye during storage.
points=[(-161+9*cos(a),5,3+9*sin(a)) for a in [pi/5+1.60*pi*i/36 for i in range(37)]]
points += [(-146,5,0),(-84,5,0),(54,5,0),(68,5,4),(96,5,29),(110,5,33),(167,5,33)]
q=tube('jack_crank.continuous_hooked_bent_steel_rod',points,3.2,rod,False,20)
finish('crank',[q],'Штатная кривошипная рукоятка домкрата с крюком','Hooked jack crank handle','09113-52010',[0,.18,.16],place=Vector((-103.45,282,-2653)))
(P/'standard_jack_positions.json').write_text(json.dumps(dict(assets=assets,instances=ins,datum=dict(armPivots=dat,jackOrigin=list(G),crankOrigin=[-103.45,282,-2653])),ensure_ascii=False,indent=2)+'\n')
print('STANDARD_JACK_ASSETS',len(assets))
