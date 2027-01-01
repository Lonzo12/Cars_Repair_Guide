"""Original EXZ10 rear side-swing hinges and check strap.
Catalog confirms handedness and two/three mounting bolt pattern; section and
fits are an educational reconstruction, not factory CAD or load validation."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
exec('def inner_z(x,y):'+(P/'build_body_back_door.py').read_text().split('def inner_z(x,y):')[1].split('def i_face')[0])
from mathutils import Vector
st=material('Silver zinc-coated pressed hinge steel',(.51,.55,.58,1),.67,.41)
dk=material('Dark E-coated hinge arm',(.16,.19,.21,1),.6,.44)
bronze=material('Sintered bronze plain bearing',(.56,.36,.16,1),.65,.46)
br=material('Machined zinc hinge pin and bolt',(.68,.71,.73,1),.82,.33)
A=Vector((0,270,76)).normalized();Q=Vector((0,-76,270)).normalized();X=Vector((1,0,0))
def point(c,x,t,q):return Vector(c)+x*X+t*A+q*Q
def cyldir(n,r,h,p,d,mat,N=48):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler=Vector(B(d)).to_track_quat('Z','Y').to_euler();return o
def ring(n,r0,r1,h,p,d,mat):
 o=cyldir(n,r1,h,p,d,mat,64);cut(o,cyldir('_real_through_bore',r0,h+6,p,d,br,64));return o
def radial(n,c,poly,t0,t1,mat):
 vs=[point(c,x,t,q) for t in (t0,t1) for x,q in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
 return mesh(n,vs,fs,mat)
def face(n,c,poly,q0,q1,mat):
 vs=[point(c,x,t,q) for q in (q0,q1) for x,t in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
 return mesh(n,vs,fs,mat)
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.13),visible=True):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-hinges-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex,visible)
def reuse(n,asset,p,group,ex,rotation=(0,0,0)):
 inst(n,asset,[v*.001 for v in p],group,ex)
 instances[-1]['r']=list(rotation)
def flange(n,x,y,w,h,th,mat,offset):
 return sheet(n,lambda u,v:(x+(u-.5)*w,y+(v-.5)*h,inner_z(x+(u-.5)*w,y+(v-.5)*h)+offset),24,36,(0,0,th),mat)
def bolt(n,r,length,head):
 # Flange bolt seating plane z=0, shank pointing -Z.
 return [cyl(n+'.shank',r,length,(0,0,-length/2),br,axis='Z'),cyl(n+'.flange',head+1.5,1.35,(0,0,.675),br,axis='Z'),cyl(n+'.hex_head',head,4,(0,0,3.35),br,N=6,axis='Z')]
finish('door-bolt',bolt('rear_hinge.m8_flange_bolt',3.85,17.0,6.3),'90105-08115','Болт М8 петли со стороны двери','M8 rear hinge door flange bolt',origin=(0,0,0))
finish('body-bolt',bolt('rear_hinge.m8_body_flange_bolt',3.85,12,6.3),'90105-08115 / 08187','Болт М8 петли со стороны кузова','M8 rear hinge body flange bolt',origin=(0,0,0))
finish('pin',[cyldir('rear_hinge.coaxial_pin',4.9,47,(0,0,0),A,br),cyldir('rear_hinge.riveted_head',7.5,2.3,A*24.7,A,br),cyldir('rear_hinge.swaged_end',6.6,1.9,-A*24.5,A,br)],'в составе петли 68801 / 68803','Ось шарнира задней двери','Back door hinge pin',origin=(0,0,0))
finish('fork-bush',[ring('rear_hinge.fork_bronze_through_sleeve',5.08,6.55,10.6,(0,0,0),A,bronze)],'в составе петли 68801 / 68803','Втулка наружной проушины петли','Outer hinge fork sleeve',origin=(0,0,0))
finish('centre-bush',[ring('rear_hinge.centre_bronze_through_sleeve',5.08,6.55,14.4,(0,0,0),A,bronze)],'в составе петли 68801 / 68803','Втулка центральной проушины петли','Centre hinge sleeve',origin=(0,0,0))
finish('thrust-washer',[ring('rear_hinge.axial_thrust_ring',5.15,9.4,1.15,(0,0,0),A,br)],'в составе петли; условная деталь','Упорное кольцо петли','Hinge thrust washer',origin=(0,0,0))
axis_data=[]
# The photo shows two door-facing bolts and the exposed three-hole body
# leaf with a middle side lobe. Use same common inclined axis for both.
for lev,y,z,x in [('upper',775,-3338,538.55),('lower',505,-3414,550.55)]:
 c=Vector((600,y,z));g=lev;ref='68801-46020' if lev=='upper' else '68803-46020';ru=('верхней' if lev=='upper' else 'нижней')
 flange0=flange('rear_hinge.'+lev+'.curved_door_leaf',x,y,22,54,3.5,dk,3.0)
 seat=[];boss=[]
 for dy in (-17,17):
  cut(flange0,zhole('_actual_door_mount_bore',x,y+dy,4.55))
  h=max(inner_z(x+8*math.cos(i*pi/16),y+dy+8*math.sin(i*pi/16)) for i in range(32))+7.2
  lo=h-5.0
  boss.append(ring('rear_hinge.'+lev+'.bolt_seating_boss',4.55,7.9,h-lo,(x,y+dy,(h+lo)/2),(0,0,1),dk))
  seat.append(h+.3)
 # Central arm bridges inward face with pivot barrel, leaving two mounts free.
 p=Vector((x+8,y,inner_z(x+8,y)+7.0));v=p-c;xx=v.dot(X);qq=v.dot(Q)
 arm=radial('rear_hinge.'+lev+'.integral_central_arm',c,[(xx-2,qq),(xx-2,qq+5),(xx+12,qq+9),(-7,11),(3,10),(8,5),(3,-7),(-8,-5),(xx+12,qq)],-6.8,6.8,dk)
 cut(arm,cyldir('_axis_bore',6.7,22,c,A,br))
 central=ring('rear_hinge.'+lev+'.central_barrel',6.7,10.3,15.0,c,A,dk)
 finish('door-leaf-'+lev,[flange0,arm,central,*boss],ref+' (в составе)','Подвижная часть '+ru+' правой петли','Door side '+lev+' RH hinge leaf',g,ex=(-.055,0,-.055))
 # Three-lobed rounded exposed body leaf (two upright holes and side lobe).
 poly=poly_round([(3,-29),(24,-29),(25,-14),(33,-10),(34,10),(25,14),(24,29),(3,29)],8,12)
 holes=[(15,-18),(15,18),(24,0)]
 shift=-9 if lev=='lower' else 0
 poly=[(x+shift,t) for x,t in poly];holes=[(x+shift,t) for x,t in holes]
 leaf=face('rear_hinge.'+lev+'.three_lobed_body_flange',c,poly,22,26,st)
 for xx,t in holes:cut(leaf,cyldir('_body_flange_mount_bore',4.55,30,point(c,xx,t,24),Q,br))
 forks=[leaf]
 for t in (-16,16):
  q=point(c,0,t,0)
  barrel=ring('rear_hinge.'+lev+'.outer_barrel',6.7,10.5,11.0,q,A,st)
  a=radial('rear_hinge.'+lev+'.formed_fork_arm',c,[(-3,-8),(8,-6),(11,9),(7,22),(7,26),(2,26),(-5,12),(-8,3)],t-5.0,t+5.0,st)
  cut(a,cyldir('_fork_through_bore',6.7,30,q,A,br))
  for xh,th in holes:cut(a,cyldir('_mount_socket_clearance',8.1,55,point(c,xh,th,24),Q,br))
  forks.extend([barrel,a])
 finish('body-leaf-'+lev,forks,ref+' (в составе)','Неподвижная часть '+ru+' правой петли','Body side '+lev+' RH hinge leaf',g,ex=(.07,.035,.05))
 # Corresponding body-side land has its own three bores and folded return,
 # interpolated toward the existing quarter panel without altering it.
 plate=face('rear_hinge.'+lev+'.body_mounting_land',c,[(x+shift,t) for x,t in poly_round([(3,-33),(30,-33),(37,0),(30,33),(3,33)],8,12)],28.0,31.5,steel)
 for xx,t in holes:cut(plate,cyldir('_three_jamb_mount_bores',4.55,35,point(c,xx,t,29),Q,br))
 bend=radial('rear_hinge.'+lev+'.jamb_return_flange',c,[(x+shift,q) for x,q in [(28,28.5),(32,28.5),(38,36),(38,41),(34,41),(34,37),(28,33)]],-27,27,steel)
 finish('jamb-'+lev,[plate,bend],'в составе кузова; условный усилитель','Правая кузовная опора '+ru+' петли','Rear right '+lev+' hinge body mounting land',g,ex=(.12,0,.075))
 # Adjustment spacer has real mounting holes. Silhouette follows leaf.
 shim=face('rear_hinge.'+lev+'.adjusting_shim',c,poly,26.3,27.7,br)
 for xx,t in holes:cut(shim,cyldir('_shim_mount_bore',4.65,30,point(c,xx,t,27),Q,br))
 finish('shim-'+lev,[shim],'68875-46010 / 46020','Регулировочная проставка '+ru+' петли','Rear '+lev+' hinge adjustment spacer',g,ex=(.065,.075,.065))
 reuse('pin-'+lev,'pin',c,g,(0,.085,.023))
 for j,t in enumerate((-16,16)):reuse('fork-bush-'+lev+'-'+str(j+1),'fork-bush',c+t*A,g,(0,t*.004,t*.001))
 reuse('centre-bush-'+lev,'centre-bush',c,g,(-.02,.045,0))
 for j,t in enumerate((-9.5,9.5)):reuse('thrust-washer-'+lev+'-'+str(j+1),'thrust-washer',c+t*A,g,(0,t*.007,t*.002))
 for j,dy in enumerate((-17,17)):reuse('door-bolt-'+lev+'-'+str(j+1),'door-bolt',(x,y+dy,seat[j]),g,(-.025,dy*.0025,-.09))
 # Seat body bolts on outer face, shank pointing forward (+Q). Rotate
 # local -Z onto +Q with X rotation of pi + inclined-axis angle.
 for j,(xx,t) in enumerate(holes):
  reuse('body-bolt-'+lev+'-'+str(j+1),'body-bolt',point(c,xx,t,21.8),g,(.04,t*.002,-.075),rotation=(pi+math.atan(76/270),0,0))
 axis_data.append(dict(level=lev,p=list(c),axis=list(A),door=[x,y],bodyHoles=[list(point(c,xx,t,24)) for xx,t in holes]))
# Door check strap: visible folded link, open housing and two mounting screws.
g='check';xx=CX+646;yy=610;zz=inner_z(xx,yy)
ref='68650-46011'
base=flange('rear_check.curved_two_bolt_mount',xx,yy,40,50,2.3,dk,4.0)
# True slot and two bores remain open through the housing mounting face.
rr_cut(base,'_strap_open_slot',xx,yy,34,15,4)
checkseat=[];checkboss=[]
for dy in (-19,19):
 cut(base,zhole('_check_mount_bore',xx,yy+dy,3.8))
 h=max(inner_z(xx+6.7*math.cos(i*pi/16),yy+dy+6.7*math.sin(i*pi/16)) for i in range(32))+7.0
 lo=inner_z(xx,yy+dy)+4.8
 checkboss.append(ring('rear_check.seating_boss',3.8,6.6,h-lo,(xx,yy+dy,(h+lo)/2),(0,0,1),dk))
 checkseat.append(h+.3)
# The compact box is an open folded pocket behind the face, not a solid block.
shell=box('rear_check.open_formed_housing',(xx,yy,zz-22),(35,21,18),dk,2)
cut(shell,box('_open_guide_passage',(xx,yy,zz-22),(29,14,32),dk,1.3))
finish('check-housing',[base,shell,*checkboss],ref+' (в составе)','Корпус ограничителя задней двери','Rear swing door check housing',g,ex=(-.07,0,-.09))
# Body-side pivot, placed on small separate return plate; simple strap on
# centreline with actual bore, no unsupported assertion of kinematics.
pivot=Vector((589,yy,-3345))
def check_flat(n,poly,y0,y1,mat):
 vs=[(x,y,z) for y in (y0,y1) for x,z in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
 return mesh(n,vs,fs,mat)
link=check_flat('rear_check.bent_flat_link',poly_round([(xx-9,zz-32),(xx+1,zz-34),(xx+17,zz+7),(579,-3350),(589,-3354),(598,-3348),(598,-3340),(589,-3336),(576,-3341),(xx+9,zz+4)],4,10),yy-2.6,yy+2.6,st)
cut(link,cyl('_pivot_through_hole',4.15,18,pivot,br))
finish('check-link',[link],ref+' (в составе)','Тяга ограничителя распашной двери','Rear swing door check strap',g,ex=(0,-.065,-.085))
fl=box('rear_check.body_mount_plate',(610,yy,-3330),(34,24,3.1),steel,3)
for x in (603,619):cut(fl,cyl('_body_check_bolt_bore',3.45,20,(x,yy,-3330),br,axis='Z'))
forks=[fl]
for dy in (-5.2,5.2):
 q=check_flat('rear_check.body_fork_ear',poly_round([(580,-3345),(589,-3355),(601,-3346),(610,-3333),(606,-3331.8),(596,-3340),(584,-3338)],4,9),yy+dy-1.5,yy+dy+1.5,dk)
 cut(q,cyl('_body_check_pivot_bore',4.15,18,pivot,br))
 for xx2 in (603,619):cut(q,cyl('_check_bolt_access_clearance',7.1,32,(xx2,yy,-3330),br,axis='Z'))
 forks.append(q)
finish('check-bracket',forks,ref+' (в составе)','Кузовной кронштейн ограничителя','Rear swing door check body bracket',g,ex=(.06,.05,.08))
finish('check-pin',[cyl('rear_check.pivot_pin',3.9,14,(0,0,0),br),cyl('rear_check.pin_head',6.3,1.6,(0,7.9,0),br),cyl('rear_check.pin_retainer',5.8,1.5,(0,-7.85,0),br)],ref+' (в составе)','Ось тяги ограничителя','Rear check strap pivot pin',origin=(0,0,0))
reuse('check-pin','check-pin',pivot,g,(0,.07,0))
finish('check-bolt',bolt('rear_check.m6_bolt',3.1,12.5,5.0),'90109-06261 / 06305 (пример крепежа)','Болт крепления ограничителя','Rear check mounting bolt',origin=(0,0,0))
for j,dy in enumerate((-19,19)):reuse('check-door-bolt-'+str(j+1),'check-bolt',(xx,yy+dy,checkseat[j]),g,(-.025,dy*.002,-.07))
for j,x in enumerate((603,619)):reuse('check-body-bolt-'+str(j+1),'check-bolt',(x,yy,-3331.75),g,(.04,.04,-.05),rotation=(pi,0,0))
# Separate formed body support under the check bracket.
support=box('rear_check.pierced_body_support',(610,yy,-3326.3),(37,28,3.5),steel,2)
for x in (603,619):cut(support,cyl('_check_support_bore',3.45,20,(x,yy,-3326.3),br,axis='Z'))
finish('check-support',[support],'в составе кузова; условная опора','Правая кузовная опора ограничителя','Rear check body mounting land',g,ex=(.10,0,.12))
(P/'body_back_hinges_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,axes=axis_data,check=dict(door=[xx,yy],pivot=list(pivot))),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_HINGES_ASSETS',len(assets),'PHYSICAL',len(instances))
