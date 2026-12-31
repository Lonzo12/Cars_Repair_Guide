"""Original illustrative two-motor external mirror adjustment mechanism.
Toyota EXZ10 EPC identifies the complete mirror, not the actual actuator.
General architecture informed by an actuator manufacturer's photo. No
factory electrical ratings, dimensions, pinout, travel, gear spec or repair."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('mirroradjust-'+n,obs,origin)
 pos[n]=pos.pop('mirroradjust-'+n)
 (OUT/('body-side-mirroradjust-'+n+'.glb')).rename(OUT/('body-mirror-adjust-'+n+'.glb'))
black=material('Dark molded mirror actuator housing',(.07,.082,.088,1),.03,.60)
nylon=material('Ivory molded drive and bearing polymer',(.73,.71,.60,1),.025,.61)
white=material('Ivory plastic gear teeth',(.81,.79,.70,1),.025,.54)
steel=material('Bright small motor and shaft steel',(.64,.68,.70,1),.78,.36)
iron=material('Dark motor laminated rotor steel',(.27,.30,.32,1),.80,.45)
magnet=material('Dark ferrite permanent magnet',(.145,.135,.13,1),.14,.71)
copper=material('Copper motor winding',(.69,.32,.12,1),.78,.37)
bronze=material('Copper alloy commutator and contacts',(.65,.43,.18,1),.75,.35)
rubber=material('Black flexible bellows and grommet',(.045,.047,.049,1),.015,.81)
MX=933;MY=678;MZ=-690
GEARS=[(-22,0),(0,22)]
MOTORS=[(-10.5,-17,0),(17,10.5,pi/2)]
SUPPORTS=[(33*cos(a*pi/180),33*sin(a*pi/180),end,sx,sy) for a,end,sx,sy in [(0,71.28,-.145,-.007),(135,64.87,.21,-.265),(265,60.15,.128,1.175)]]
# Shared local geometry. Axis of mirror is common Z; motors along common Y.
def atD(s,x,y,d):return at(s,MX+x,MY+y,MZ+d)
def ringy(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_bore',ri,h+4,p,mat,64));return q
def rz(n,profile,mat,N=72):
 vs=[(r*cos(2*pi*j/N),r*sin(2*pi*j/N),d) for d,r in profile for j in range(N)];fs=[]
 for k in range(len(profile)):
  l=(k+1)%len(profile)
  for j in range(N):i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 return mesh(n,vs,fs,mat,True)
def ry(n,profile,mat,N=72):
 vs=[(r*cos(2*pi*j/N),d,r*sin(2*pi*j/N)) for d,r in profile for j in range(N)];fs=[]
 for k in range(len(profile)):
  l=(k+1)%len(profile)
  for j in range(N):i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 return mesh(n,vs,fs,mat,True)
def yloft(n,sections,mat,closed=False,caps=()):
 polys=[[(x,y,z) for x,z in rounded(0,0,w,l,r)] for y,w,l,r in sections];N=len(polys[0]);fs=[]
 for k in range(len(polys) if closed else len(polys)-1):
  l=(k+1)%len(polys)
  for j in range(N):i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 for k in caps:fs.append(tuple(range(k*N,(k+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
# Miniature motor shared parts with closed material walls and genuinely open
# ends, real bearing bores, illustrative rotor/coil/commutator separate.
q=yloft('adjuster.motor.drawn_can',[
 (-9.2,11.45,10.55,2.8),(9.2,11.45,10.55,2.8),
 (9.2,10.35,9.45,2.35),(-9.2,10.35,9.45,2.35)
 ],steel,closed=True)
shared('motor-can',[q])
q=yloft('adjuster.motor.front_bearing_plate',[(9.35,11.4,10.5,2.8),(10.15,11.4,10.5,2.8)],steel,caps=(0,1))
cut(q,cyl('_motor_front_bearing_bore',1.16,5,(0,9.8,0),steel,48))
shared('motor-front-plate',[q])
q=yloft('adjuster.motor.insulated_rear_endcap',[(-10.45,11.25,10.35,2.7),(-9.4,11.25,10.35,2.7)],nylon,caps=(0,1))
cut(q,cyl('_motor_rear_bearing_bore',1.16,4,(0,-10,0),steel,48))
for xx in (-3.3,3.3):cut(q,box('_terminal_exit',(xx,-10,0),(1.8,4,1.4),steel,.18))
shared('motor-rear-cap',[q])
shared('motor-bearing',[ringy('adjuster.motor.cylindrical_plain_bearing',.88,1.12,.65,(0,0,0),bronze)])
shared('motor-shaft',[cyl('adjuster.motor.steel_armature_shaft',.79,29.2,(0,3.2,0),steel,48)])
# Two genuine arc-shaped permanent magnet halves, separated from the rotor.
def magnet_arc(n,a):
 N=44;vs=[]
 for y in (-6.1,6.1):
  for r in (4.12,4.63):
   for j in range(N+1):
    t=a-.83+1.66*j/N;vs.append((r*cos(t),y,r*sin(t)))
 M=N+1;fs=[]
 for j in range(N):
  k=j+1;fs.extend(((j,k,M+k,M+j),(2*M+j,3*M+j,3*M+k,2*M+k),(j,2*M+j,2*M+k,k),(M+j,M+k,3*M+k,3*M+j)))
 fs.extend(((0,M,3*M,2*M),(N,2*M+N,3*M+N,M+N)))
 return mesh(n,vs,fs,magnet,True)
# Mirror magnet pieces share one asset, magnet halves on two sides.
shared('motor-magnet-a',[magnet_arc('adjuster.motor.ferrite_arc_A',0)])
shared('motor-magnet-b',[magnet_arc('adjuster.motor.ferrite_arc_B',pi)])
# Laminated three-lobe rotor, genuine axial bore. Original teaching geometry.
N=96;vs=[];fs=[]
for yy in (-5.5,5.0):
 for j in range(N):
  a=2*pi*j/N;r=2.45+.85*(.5+.5*cos(3*a))**3
  vs.append((r*cos(a),yy,r*sin(a)))
fs=[tuple(range(N)),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
q=mesh('adjuster.motor.three_pole_laminated_rotor',vs,fs,iron,True);cut(q,cyl('_armature_shaft_bore',.9,15,(0,0,0),steel,48));shared('armature-core',[q])
# Three distinct copper bundles between lobes and independent end turns.
obs=[]
for j in range(3):
 a=pi/3+2*pi*j/3
 for k in range(5):
  aa=a+(k-2)*.085
  obs.append(tube('adjuster.motor.copper_slot_turn_%d_%d'%(j,k),[(3.52*cos(aa),-5.35,3.52*sin(aa)),(3.52*cos(aa),4.85,3.52*sin(aa))],.16,copper,N=10))
for yy in (-6.0,5.5):
 obs.append(ry('adjuster.motor.copper_end_turn',[(yy-.23,1.65),(yy-.23,3.48),(yy+.23,3.48),(yy+.23,1.65)],copper))
shared('armature-winding',obs)
shared('commutator',[ringy('adjuster.motor.commutator_annulus',.94,2.2,1.75,(0,-7.3,0),bronze)])
shared('motor-brush',[box('adjuster.motor.carbon_brush',(0,0,0),(1.2,1.4,1.4),iron,.18)])
shared('motor-terminal',[box('adjuster.motor.blade_terminal',(0,0,0),(1.25,4.8,.85),bronze,.14)])
# Original worm with genuine cylindrical bore and helical raised tooth.
q=ringy('adjuster.worm.toothed_core',.93,1.97,7.2,(0,0,0),white)
pts=[(2.22*cos(2*pi*4.25*j/170),-3.45+6.9*j/170,2.22*sin(2*pi*4.25*j/170)) for j in range(171)]
shared('worm',[q,tube('adjuster.worm.helical_ridge',pts,.30,white,N=14)])
# Annular wheel: 32 volumetric teeth and a true central threaded-link
# aperture, not a texture. Static clearance, not a torque/gear specification.
def wheel(n):
 N=128;vs=[];fs=[]
 for dep in (-2.35,2.35):
  for j in range(N):
   a=2*pi*j/N;r=8.6 if j%4 in (1,2) else 7.9;vs.append((r*cos(a),r*sin(a),dep))
  for j in range(N):
   a=2*pi*j/N;vs.append((3.47*cos(a),3.47*sin(a),dep))
 for j in range(N):
  k=(j+1)%N;fs.extend(((j,k,N+k,N+j),(2*N+j,3*N+j,3*N+k,2*N+k),(j,2*N+j,2*N+k,k),(N+j,N+k,3*N+k,3*N+j)))
 return mesh(n,vs,fs,white,True)
shared('reduction-wheel',[wheel('adjuster.annular_32_tooth_reduction_wheel')])
shared('gear-thrust-ring',[ringz('adjuster.gear_thrust_ring',3.45,6.9,.7,(0,0,0),nylon)])
def ball(n,r,p,mat):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=r*S,location=B(p));o=bpy.context.object;o.name=n;o.data.materials.append(mat)
 for f in o.data.polygons:f.use_smooth=True
 return o
# Link with genuine raised thread and integral ball end, static estimate.
pts=[(2.84*cos(2*pi*6*j/180),2.84*sin(2*pi*6*j/180),-4.8+18*j/180) for j in range(181)]
shared('lead-link',[az('adjuster.link.core',2.50,22.0,(0,0,4.9),nylon,64),tube('adjuster.link.raised_thread',pts,.24,white,N=12),ball('adjuster.link.articulated_end',3.05,(0,0,-7.35),nylon)])
# Lower and upper end ball cups with genuine concave open mouths, illustrated.
shared('link-receiver',[rz('adjuster.link_receiver.concave_socket',[(0,4.7),(3.8,4.7),(4.3,3.35),(2.6,3.35),(.75,2.35),(0,1.9)],nylon)])
shared('link-receiver-spacer',[ringz('adjuster.receiver_support_spacer',2.1,4.65,2.1,(0,0,0),nylon)])
shared('link-bellows',[rz('adjuster.link_bellows.corrugated_wall',[(0,3.55),(0,4.75),(.45,5.05),(.85,4.45),(1.30,5.0),(1.75,4.55),(2.25,5.05),(2.6,4.7),(2.6,3.55)],rubber)])
# Central ball and hollow cup, distinct, with positive static clearance.
shared('central-ball',[az('adjuster.central_boss',3.1,3.0,(0,0,-4.8),nylon,48),ball('adjuster.central_spherical_pivot',5.7,(0,0,0),nylon)])
shared('central-socket',[rz('adjuster.central_spherical_socket',[(0,7.7),(5.6,7.1),(7.0,4.7),(7.0,1.65),(5.6,2.5),(3.75,4.5),(1.5,5.72),(0,5.92)],nylon)])
# Reusable mounting screws, separate heads and actual simple axial shanks.
q=az('adjuster.long_cover_screw_head',2.4,1.25,(0,0,-.8),steel,48)
cut(q,box('_cross_recess_a',(0,0,-1.25),(3.3,.65,.65),steel,.15));cut(q,box('_cross_recess_b',(0,0,-1.25),(.65,3.3,.65),steel,.15))
shared('cover-screw',[q,az('adjuster.long_cover_screw_shank',1.15,26.7,(0,0,13.35),steel,48)])
# The non-functional insulating contact block and blades illustrate the
# actuator input; no pin numbering, electrical ratings or schematic.
q=box('adjuster.connector_hollow_block',(0,0,0),(9.8,6.4,7.0),black,.6)
cut(q,box('_connector_open_mouth',(0,0,2.5),(7.7,4.75,5.5),black,.42))
for xx in (-2.5,0,2.5):cut(q,box('_connector_terminal_bore',(xx,0,-1.9),(1.25,.95,5.0),black,.10))
shared('connector-shell',[q])
shared('connector-blade',[box('adjuster.connector_blade',(0,0,0),(1.05,.7,5.1),bronze,.12)])
# Actual per-side housing, with separate rear cover, through link and mount
# apertures. Shared small components use common engine/vehicle datum.
def local_zring(n,s,ri,ro,d,h,x,y,mat):return ringz(n,ri,ro,h,atD(s,x,y,d),mat)
def cradle_column(n,s,x,y,end,sx,sy):
 # A hollow taper whose distal rim follows the measured reconstructed shell's
 # local slope. Ends within sub-mm visual clearance of the inner paint shell.
 # Not a measured factory attachment.
 N=64;vs=[]
 for d,r,tilt in [(37.7,3.05,0),(end,3.05,1),(end,1.5,1),(37.7,1.5,0)]:
  for j in range(N):
   a=2*pi*j/N;dx=r*cos(a);dy=r*sin(a);vs.append(atD(s,x+dx,y+dy,d+tilt*(sx*dx+sy*dy)))
 fs=[]
 for k in range(4):
  l=(k+1)%4
  for j in range(N):i=(j+1)%N;fs.append((k*N+j,k*N+i,l*N+i,l*N+j))
 return mesh(n,vs,fs,black,True)
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x*.52,y*.52,z*.52]
 # All Z-axis shared symmetric parts maintain common +Z forward on LH.
 def place(n,tag,x,y,d,g,exv,rot=None):add(n,tag,s,side,atD(s,x,y,d),g,exv,rot or [0,0,0])
 # Outer ring base and front wall. Open rear for real access, gear passages.
 shell=local_zring('adjuster.'+side+'.hollow_outer_wall',s,35.45,37,24.65,19.0,0,0,black)
 base=az('adjuster.'+side+'.front_case_plate',36.9,1.8,atD(s,0,0,34.45),black,96)
 for x,y in GEARS:cut(base,az('_forward_threaded_link_clearance',3.8,8,atD(s,x,y,34.45),black,48))
 for x,y,*_ in SUPPORTS:cut(base,az('_case_mount_aperture',1.45,7,atD(s,x,y,34.45),black,48))
 towers=[shell,base]
 for j,(x,y,*_) in enumerate(SUPPORTS):
  towers.append(local_zring('adjuster.integral_long_screw_tower',s,1.45,2.4,24.1,17.8,x,y,black))
  place('cover-screw','cover-screw'+str(j),x,y,13.1,'mount',ex(.10,.11,-.07))
 own('case-'+side,towers,side,'case',ex(.055,.025,.09))
 cover=az('adjuster.'+side+'.pierced_rear_cover',36.9,1.5,atD(s,0,0,14.1),black,96)
 cut(cover,az('_central_pivot_opening',7.95,8,atD(s,0,0,14.1),black,64))
 for x,y in GEARS:cut(cover,az('_lead_link_exit',3.85,8,atD(s,x,y,14.1),black,64))
 for x,y,*_ in SUPPORTS:cut(cover,az('_cover_screw_hole',1.45,8,atD(s,x,y,14.1),black,48))
 own('cover-'+side,[cover],side,'case',ex(-.04,.035,-.105))
 # Annular internal mounting frame and genuine bores, separate three
 # sloped hollow posts approach interior shell to anchor module.
 cradle=local_zring('adjuster.'+side+'.internal_support_frame',s,30.25,35.9,36.55,1.9,0,0,black)
 pieces=[cradle]
 for j,(x,y,end,sx,sy) in enumerate(SUPPORTS):
  cut(cradle,az('_cradle_mount_passage',1.5,7,atD(s,x,y,36.55),steel,48))
  pieces.append(cradle_column('adjuster.support_post_'+str(j),s,x,y,end,sx,sy))
 own('cradle-'+side,pieces,side,'mount',ex(.12,-.06,.16))
 # Central ball/socket and two orthogonal threaded link systems. Cups rest
 # near the existing separate mirror backing plate without duplication.
 place('central-ball','central-ball',0,0,12.15,'links',ex(0,.12,-.14))
 place('central-socket','central-socket',0,0,13.3,'links',ex(.025,.08,-.095))
 for j,(x,y) in enumerate(GEARS):
  place('reduction-wheel','wheel'+str(j),x,y,24.55,'gear',ex(.065,.08,.05))
  place('gear-thrust-ring','thrust'+str(j),x,y,27.3,'gear',ex(.045,.105,.085))
  place('lead-link','link'+str(j),x,y,16.8,'links',ex(.02,.11,-.12))
  place('link-receiver','receiver'+str(j),x,y,5.95,'links',ex(-.025,.075,-.17))
  if j==0:place('link-receiver-spacer','receiver-spacer',x,y,4.75,'links',ex(-.045,.045,-.19))
  place('link-bellows','bellows'+str(j),x,y,10.52,'links',ex(.045,.065,-.09))
 # Two motors with real internal elements assembled at right angles.
 # Local Y points towards the worm; left motor angle mirrors X but not Z.
 for j,(x,y,angle) in enumerate(MOTORS):
  a=angle*s;rot=[0,0,a]
  def motpoint(u,v,w):return (x+(cos(a)*u-sin(a)*v)*s,y+sin(a)*u+cos(a)*v,24.55+w)
  def motor(n,tag,u,v,w,g,expl):
   xx,yy,d=motpoint(u,v,w);place(n,tag+str(j),xx,yy,d,g,expl,rot)
  motor('motor-can','motor-can',0,0,0,'motor',ex(.09,.05,.08))
  motor('motor-front-plate','front-plate',0,0,0,'motor',ex(.07,.095,.08))
  motor('motor-rear-cap','rear-cap',0,0,0,'motor',ex(.11,-.09,.04))
  motor('motor-bearing','front-bearing',0,9.75,0,'motor',ex(.13,.095,.06))
  motor('motor-bearing','rear-bearing',0,-9.95,0,'motor',ex(.13,-.11,.04))
  motor('motor-shaft','shaft',0,0,0,'motor',ex(.15,.10,.02))
  motor('motor-magnet-a','magnet-a',0,0,0,'motor',ex(.15,-.035,.08))
  motor('motor-magnet-b','magnet-b',0,0,0,'motor',ex(-.15,-.035,.08))
  motor('armature-core','core',0,0,0,'motor',ex(.175,.055,.035))
  motor('armature-winding','winding',0,0,0,'motor',ex(.19,.025,.07))
  motor('commutator','commutator',0,0,0,'motor',ex(.19,-.08,.025))
  for k,u in enumerate((-3.15,3.15)):
   motor('motor-brush','brush'+str(k)+'-',u,-7.35,0,'motor',ex(.19,-.1,.04))
   motor('motor-terminal','terminal'+str(k)+'-',u,-11.4,0,'motor',ex(.2,-.13,.06))
  motor('worm','worm',0,14.2,0,'gear',ex(.10,.125,.025))
 # Compact illustrative input connection sits at an unused quadrant near
 # front wall. Contacts separately inspectable. No wiring assignments.
 place('connector-shell','connector',17,-18,39.0,'connector',ex(.14,-.13,.12))
 for j,x in enumerate((14.5,17,19.5)):place('connector-blade','connector-blade'+str(j),x,-18,39.4,'connector',ex(.18,-.15,.12))
(P/'front_mirror_adjuster_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(center=[MX,MY,MZ],gears=GEARS,motors=MOTORS,supports=SUPPORTS)),indent=2)+'\n')
print('FRONT_MIRROR_ADJUSTERS',len(pos),len(instances))
