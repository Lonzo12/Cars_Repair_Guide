"""Original EXZ10 door hinge/check components on established common body datum.
Illustrative internals and fits; OEM references identify service assemblies,
not measured dimensions or a validated repair procedure."""
import json,math
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_hinge.py').read_text().split('# Left/right assembly subcomponents')[0].replace('body-hinge-','body-door-hinge-'))
A=Vector((0,1,.5)).normalized()
Q=Vector((0,-.5,1)).normalized()
CX=-103.45
instances=[]
def save_new(n,objs,p=None):
 save(n,objs,p)
def at(s,x,y,z):return Vector((CX+s*x,y,z))
def cyldir(n,r,h,p,d,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler=Vector(B(d)).to_track_quat('Z','Y').to_euler();return o
def ring(n,r0,r1,h,p,d,mat):
 o=cyldir(n,r1,h,p,d,mat);cut(o,cyldir('_through_bore',r0,h+4,p,d,bright));return o
def radial(n,center,s,poly,t0,t1,mat,axis=A,q=Q):
 vs=[tuple(center+Vector((s*x,0,0))+q*z+axis*t) for t in (t0,t1) for x,z in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def add(n,inst,p,g,side,ex,rot=(0,0,0)):
 instances.append(dict(name=n,id=inst,p=[round(x*.001,9) for x in p],g=g,side=side,ex=list(ex),rot=list(rot)))
def own(n,obs,g,side,ex):
 save_new(n,obs);instances.append(dict(name=n,id=n,p=pos[n],g=g,side=side,ex=list(ex),rot=[0,0,0]))
def bolt_x(n,r,L,R):
 return [cyldir(n+'.shank',r,L,(L/2,0,0),(1,0,0),bright),cyldir(n+'.washer',R+1.5,1.3,(-.65,0,0),(1,0,0),bright),cyldir(n+'.hex_head',R,3.8,(-3.25,0,0),(1,0,0),bright,N=6)]
save_new('pillar-bolt',bolt_x('door.hinge.pillar_bolt',3.9,7.0,6.5),(0,0,0))
save_new('door-bolt',bolt_x('door.hinge.door_bolt',3.9,8.3,6.2),(0,0,0))
save_new('hinge-pin',[cyldir('door.hinge.pin_shank',4.9,41,(0,0,0),A,bright),cyldir('door.hinge.pin_head',7,2.4,21.7*A,A,bright),cyldir('door.hinge.pin_swaged_end',6.4,1.8,-21.4*A,A,bright)],(0,0,0))
save_new('fork-bush',[ring('door.hinge.fork_sleeve',5.1,6.5,9.6,(0,0,0),A,bronze)],(0,0,0))
save_new('centre-bush',[ring('door.hinge.centre_sleeve',5.1,6.5,13.6,(0,0,0),A,bronze)],(0,0,0))
# Distinct closed check strap cylinder bearing models, springs, and stop rubber.
check_axis=Vector((1,0,0))
save_new('check-roller',[ring('check.roller_tube',2.55,5.5,10,(0,0,0),check_axis,bronze)],(0,0,0))
save_new('check-roller-pin',[cyldir('check.roller_pin',2.4,29,(0,0,0),check_axis,bright),cyldir('check.roller_pin_head',3.6,1.4,(6.7,0,0),check_axis,bright)],(0,0,0))
def coil(n,r,w,h,turns):
 pts=[(r*cos(2*pi*turns*j/(turns*24)),h*j/(turns*24)-h/2,r*sin(2*pi*turns*j/(turns*24))) for j in range(turns*24+1)]
 return tube(n,pts,w,springmat,N=10)
save_new('check-spring',[coil('check.spring',4.2,.6,4.7,4)],(0,0,0))
save_new('check-follower',[box('check.spring_follower',(0,0,0),(13,.6,11),steel,.25)],(0,0,0))
save_new('check-pivot',[cyldir('check.pivot',3.9,16,(0,0,0),(0,1,0),bright),cyldir('check.pivot_head',6.3,1.5,(0,8.8,0),(0,1,0),bright),cyldir('check.pivot_retainer',5.8,1.3,(0,-8.7,0),(0,1,0),bright)],(0,0,0))
for side,s in [('rh',1),('lh',-1)]:
 rot=(0,0,0) if s==1 else (0,pi,0)
 for lev,y,zp,bz,dz,bx,dx in [('lower',320,-673,-620,-732,816,781.5),('upper',430,-618,-575,-677,816.8,785.8)]:
  g=lev+'-'+side;centre=at(s,750,y,zp)
  # Real fork, two coaxial lugs and flange with two independent mounting bores.
  # Width/length of the service assemblies is estimated from the aperture.
  bp=at(s,bx,y,bz);dp=at(s,dx,y,dz)
  base=box('door.hinge.'+g+'.pillar_flange',bp,(3.2,50,27),steel,2.2)
  for dy in (-12,12):cut(base,cyldir('_pillar_flange_bore',4.5,25,at(s,bx,y+dy,bz+dy*.5),(1,0,0),bright))
  objs=[base]
  for t in (-15,15):
   pp=centre+A*t
   fork=ring('door.hinge.'+g+'.fork_sleeve',6.7,10.4,10,pp,A,steel)
   # Bent arm extends inward from mounting land; solid lug has a coaxial bore.
   arm=radial('door.hinge.'+g+'.fork_arm',centre,s,[(0,4),(8,4),(45,31),(bx-750-1.6,42),(bx-750-1.6,52),(45,44),(2,10)],t-4.4,t+4.4,steel)
   cut(arm,cyldir('_fork_bore',6.7,14,pp,A,bright))
   for dy in (-12,12):cut(arm,cyldir('_mount_tool_clearance',8.4,45,at(s,bx-12,y+dy,bz+dy*.5),(1,0,0),bright))
   if lev=='upper':cut(arm,cyldir('_adjacent_check_bolt_clearance',8.4,45,at(s,805,388,-594),(1,0,0),bright))
   objs.extend([fork,arm])
  own('pillar-leaf-'+g,objs,g,side,(s*.045,0,.048))
  base=box('door.hinge.'+g+'.door_flange',dp,(3.2,50,26),steel,2.2)
  for dy in (-12,12):cut(base,cyldir('_door_flange_bore',4.5,25,at(s,dx,y+dy,dz+dy*.5),(1,0,0),bright))
  lug=ring('door.hinge.'+g+'.centre_lug',6.7,10.2,14,centre,A,darksteel)
  arm=radial('door.hinge.'+g+'.door_arm',centre,s,[(0,-4),(8,-4),(18,-29),(dx-750-1.6,-57),(dx-750-1.6,-66),(18,-42),(2,-10)],-6.6,6.6,darksteel)
  cut(arm,cyldir('_door_lug_bore',6.7,22,centre,A,bright))
  for dy in (-12,12):cut(arm,cyldir('_mount_tool_clearance',8.2,35,at(s,dx-10,y+dy,dz+dy*.5),(1,0,0),bright))
  own('door-leaf-'+g,[base,lug,arm],g,side,(-s*.052,0,-.065))
  add('hinge-pin','pin-'+g,centre,g,side,(0,.074,.037))
  add('fork-bush','fork-bush-a-'+g,centre-A*15,g,side,(0,-.045,-.0225))
  add('fork-bush','fork-bush-b-'+g,centre+A*15,g,side,(0,.045,.0225))
  add('centre-bush','centre-bush-'+g,centre,g,side,(s*.032,.035,0))
  for j,dy in enumerate((-12,12),1):
   add('pillar-bolt','pillar-bolt-'+g+'-'+str(j),at(s,bx-1.65,y+dy,bz+dy*.5),g,side,(-s*.064,.018*(2*j-3),.025),rot)
   add('door-bolt','door-bolt-'+g+'-'+str(j),at(s,dx-1.65,y+dy,dz+dy*.5),g,side,(-s*.064,.018*(2*j-3),-.025),rot)
 # Door check: a body-side mount and fork in between upper/lower hinges.
 g='check-'+side; y=375
 base=box('door.check.'+side+'.pillar_flange',at(s,816.8,y,-600.5),(3.2,37,27),steel,2)
 for yy,zz in [(362,-607),(388,-594)]:cut(base,cyldir('_check_pillar_mount_bore',4.5,25,at(s,816.8,yy,zz),(1,0,0),bright))
 pivot=at(s,748,375,-650)
 objs=[base]
 for dy in (-6,6):
  pp=pivot+Vector((0,dy,0))
  q=radial('door.check.'+side+'.bracket_fork',pivot,s,[(0,4),(8,4),(42,35),(66.5,46),(66.5,51),(43,45),(0,9)],dy-1.8,dy+1.8,steel,Vector((0,1,0)),Vector((0,0,1)))
  cut(q,cyl('_check_pivot_bore',4.3,22,pp,bright))
  for yy,zz in [(362,-607),(388,-594)]:cut(q,cyldir('_mount_tool_clearance',8.4,45,at(s,805,yy,zz),(1,0,0),bright))
  objs.extend([q,ring('check.pivot_eye',4.3,7.5,3.6,pp,(0,1,0),steel)])
 own('check-bracket-'+side,objs,g,side,(s*.05,.04,.07))
 # Link with rounded integral pivot eye, profiled flat steel strap, stop at rear.
 q=radial('door.check.'+side+'.detent_link',pivot,s,[(-5,-2),(5,-2),(4,-17),(4,-35),(3,-46),(4.4,-58),(4.4,-70),(4,-82),(6,-96),(-6,-96),(-4,-82),(-4.4,-70),(-4.4,-58),(-3,-46),(-4,-35),(-4,-17)],-2.7,2.7,darksteel,Vector((0,1,0)),Vector((0,0,1)))
 cut(q,cyl('_check_strap_pivot_bore',4.3,20,pivot,bright))
 eye=ring('check.strap_eye',4.3,7.2,5.4,pivot,(0,1,0),steel)
 own('check-link-'+side,[q,eye],g,side,(0,-.05,.055))
 stop=box('check.'+side+'.rubber_stop',at(s,748,y,-751),(20,14,8),rubber,2.0);cut(stop,box('_stop_slot',at(s,748,y,-751),(12,6.2,19),darksteel,1))
 own('check-stop-'+side,[stop],g,side,(0,-.025,-.070))
 # The casing has a real longitudinal clearance and removable stamped cover.
 housing=box('check.'+side+'.open_casing',at(s,748,y,-712),(27,46,35),darksteel,2.2)
 cut(housing,box('_longitudinal_detent_passage',at(s,748,y,-712),(19.8,43.8,48),bright,1.5))
 cut(housing,box('_service_side_opening',at(s,734,y,-712),(22,43,26),bright,1.0))
 for dy in (-8.8,8.8):cut(housing,cyldir('_roller_support_bore',2.6,40,at(s,748,y+dy,-712),(1,0,0),bright))
 flange=box('check.'+side+'.door_mounting_flange',at(s,784.5,y,-706.5),(3,38,24),steel,2)
 for yy,zz in [(362,-713),(388,-700)]:cut(flange,cyldir('_check_door_mount_bore',4.5,20,at(s,784.5,yy,zz),(1,0,0),bright))
 for dy in (-5,5):
  bridge=box('check.'+side+'.integral_mounting_arm',at(s,773,y+dy,-706.5),(20,4,11),steel,1.0)
  # Each arm stays outboard of the open casing inner wall.
  # Integrate as part of the casing to show the fastening points.
  for yy,zz in [(362,-713),(388,-700)]:cut(bridge,cyldir('_mount_tool_clearance',8.2,40,at(s,774,yy,zz),(1,0,0),bright))
  if dy<0: bridges=[bridge]
  else: bridges.append(bridge)
 own('check-housing-'+side,[housing,flange,*bridges],g,side,(s*.06,0,-.04))
 cover=box('check.'+side+'.removable_cover',at(s,733.2,y,-712),(2.6,44,27),steel,2)
 for dy in (-8.8,8.8):cut(cover,cyldir('_cover_roller_bore',2.6,12,at(s,733.2,y+dy,-712),(1,0,0),bright))
 own('check-cover-'+side,[cover],g,side,(-s*.05,0,-.025))
 for sign,dy in [('top',8.8),('bottom',-8.8)]:
  add('check-roller','check-roller-'+sign+'-'+side,at(s,748,y+dy,-712),g,side,(s*.018,.055 if dy>0 else -.055,0))
  add('check-roller-pin','check-roller-pin-'+sign+'-'+side,at(s,748,y+dy,-712),g,side,(-s*.04,.018 if dy>0 else -.018,.025),rot)
  # Springs illustrate detent compliance, not real measured spring rates.
  add('check-spring','check-spring-'+sign+'-'+side,at(s,748,y+(18.2 if dy>0 else -18.2),-712),g,side,(0,.065 if dy>0 else -.065,.018))
  add('check-follower','check-follower-'+sign+'-'+side,at(s,748,y+(14.75 if dy>0 else -14.75),-712),g,side,(0,.048 if dy>0 else -.048,-.025))
 add('check-pivot','check-pivot-'+side,pivot,g,side,(0,.055,0))
 for j,(yy,zz) in enumerate([(362,-607),(388,-594)],1):add('pillar-bolt','check-pillar-bolt-'+side+'-'+str(j),at(s,815.15,yy,zz),g,side,(-s*.05,.025*(2*j-3),.02),rot)
 for j,(yy,zz) in enumerate([(362,-713),(388,-700)],1):add('door-bolt','check-door-bolt-'+side+'-'+str(j),at(s,782.95,yy,zz),g,side,(-s*.05,.025*(2*j-3),-.02),rot)
(P/'front_door_hinge_positions.json').write_text(json.dumps({'assets':pos,'instances':instances},indent=2)+'\n')
print('FRONT_DOOR_HINGE_ASSETS',len(pos),'INSTANCES',len(instances))
