"""Original static, single-guide sliding door window regulator for EXZ10.
Manual p141 depicts a single upright guide and distinct lower motor. Internal
cable layout is informed by photos; internal ratio and dimensions are unverified; not an operational CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
steel=material('Bright stamped regulator guide',(.53,.58,.63,1),.78,.34)
cast=material('Cast motor reduction housing',(.40,.44,.49,1),.62,.45)
black=material('Moulded black carriage polymer',(.085,.093,.105,1),.06,.6)
mtr=material('Pressed dark gray motor shell',(.19,.22,.24,1),.62,.42)
seal=material('Elastomer end seal',(.035,.039,.044,1),.01,.85)
copper=material('Enamelled copper armature winding',(.69,.28,.09,1),.79,.35)
commat=material('Commutator copper contacts',(.76,.39,.14,1),.76,.29)
ferrite=material('Dark ferrite stator magnet',(.12,.13,.15,1),.10,.73)
carbon=material('Graphite brush',(.105,.11,.115,1),.12,.69)
lam=material('Laminated electrical steel armature',(.36,.40,.44,1),.75,.40)
cream=material('Ivory glass carriage polymer',(.78,.73,.52,1),.01,.60)
yellow=material('Yellow nylon cable end ferrules',(.72,.59,.19,1),.02,.58)
cablemat=material('Bright steel flexible cable',(.60,.63,.66,1),.77,.36)
motorsteel=material('Rounded pressed zinc motor can',(.48,.51,.53,1),.67,.44)
wire=material('Black insulated motor pigtail',(.04,.045,.05,1),.02,.65)
def save_r(n,objs,origin=None):
 save(n,objs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-reg-'+n+'.glb'))
def ring(n,r,ri,h,p,mat):
 o=cyl_x(n,r,h,p);o.data.materials.clear();o.data.materials.append(mat);cut(o,cyl_x('_bore',ri,h+6,p));return o
def rod(n,r,h,p,mat=zinc):
 o=cyl_x(n,r,h,p);o.data.materials.clear();o.data.materials.append(mat);return o
def xy(s,w,y,z):return (CX+s*w,y,z)
def inner_w(s,y,z):
 u=.5;v=.5
 for i in range(12):
  u=cl((edge(y,0)-15-z)/(edge(y,0)-edge(y,1)-30))
  v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 return depth(y,z,s)-47+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)-1.8
def railz(y):return interp(y,[(300,-2018),(355,-2015),(470,-2003),(590,-1996)])-4*sin(pi*cl((y-300)/290))**2
def section(n,s,prof,ys,mat):
 N=len(prof);v=[xy(s,750+x,y,railz(y)+z) for y in ys for x,z in prof]
 f=[tuple(reversed(range(N))),tuple(range((len(ys)-1)*N,len(ys)*N))]
 for j in range(len(ys)-1):
  for i in range(N):k=(i+1)%N;f.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 return mesh(n,v,f,mat)
def pierced_plate(n,s,w,y,z,h,bore,mat,th=2,width=28):
 q=box(n,xy(s,w,y,z),(th,h,width),mat,1);cut(q,cyl_x('_true_through_bore',bore,th+8,xy(s,w,y,z)));return q
# Model compact hardware once, with X as the attachment axis.
q=ring('regulator.guide_roller.actual_axle_bore',8.0,2.95,6,(0,0,0),black);save_r('roller',[q],(0,0,0))
q=rod('regulator.roller_pin',2.65,17,(0,0,0));save_r('pin',[q],(0,0,0))
q=ring('regulator.guide_end_stop.pierced',6.3,2.9,4,(0,0,0),seal);save_r('stop',[q],(0,0,0))
q=rod('regulator.mount_screw.shank',3.55,13,(0,0,0));h=rod('regulator.mount_screw.hex_head',6.2,3.4,(8.2,0,0)); # actual hex rather than fake threaded geometry
bpy.data.objects.remove(h,do_unlink=True);h=cyl('regulator.mount_screw.hex',6.2,3.4,(8.2,0,0),zinc,N=6);h.rotation_euler.y=pi/2
save_r('bolt',[q,h],(0,0,0))
q=ring('regulator.mount_washer',7.3,3.85,1.5,(0,0,0),zinc);save_r('washer',[q],(0,0,0))
q=ring('regulator.mount_nut',6.5,3.85,4.0,(0,0,0),zinc);save_r('nut',[q],(0,0,0))
def turned(n,profile,p,mat,N=64):
 # Profile in axial X and radius; closed surface has true central bore.
 K=len(profile);vs=[];fs=[]
 for a,r in profile:
  for k in range(N):
   t=2*pi*k/N;vs.append((p[0]+a,p[1]+r*cos(t),p[2]+r*sin(t)))
 for i in range(K):
  j=(i+1)%K
  for k in range(N):l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(n,vs,fs,mat,True)
def hollow_open(n,points,r,ri,mat,N=20):
 pts=[Vector(p) for p in points];v=[];f=[]
 for j,p in enumerate(pts):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();a=d.cross(Vector((1,0,0))).normalized();b=d.cross(a).normalized()
  for rad in (r,ri):v.extend([tuple(p+rad*(cos(2*pi*k/N)*a+sin(2*pi*k/N)*b)) for k in range(N)])
 for j in range(len(pts)-1):
  for m in (0,1):
   for k in range(N):
    l=(k+1)%N;a=j*2*N+m*N;b=a+2*N
    f.append((a+k,a+l,b+l,b+k) if m==0 else (a+k,b+k,b+l,a+l))
 for j in (0,len(pts)-1):
  for k in range(N):
   l=(k+1)%N;a=j*2*N;f.append((a+k,a+N+k,a+N+l,a+l))
 return mesh(n,v,f,mat,True)
def along_path(pts,s):return [xy(s,*p) for p in pts]
def rotbox(n,s,w,y,z,d,mat,b,ang):
 o=box(n,xy(s,w,y,z),d,mat,b);o.rotation_euler.x=ang;return o
# One physical model per shared sheave, axle and hardware. Pulley's
# flanges are stepped and the groove is open, not painted on.
q=turned('regulator.cable_guide.grooved_sheave',[(-2.7,3.2),(-2.7,10.5),(-1.5,10.5),(-1.25,8.25),(1.25,8.25),(1.5,10.5),(2.7,10.5),(2.7,3.2)],(0,0,0),cream);save_r('cable-pulley',[q],(0,0,0))
q=rod('regulator.cable_pulley.axle',2.95,11,(0,0,0));save_r('cable-pulley-pin',[q],(0,0,0))
q=ring('regulator.cable_pulley.thrust_washer',4.9,3.15,1,(0,0,0),zinc);save_r('cable-pulley-washer',[q],(0,0,0))
# Shared generic internals. The photos establish the exterior only;
# contemporary ASMO patent describes this architecture, not these sizes.
def ringy(n,ro,ri,h,mat,p=(0,0,0)):
 q=cyl(n,ro,h,p,mat,N=64);cut(q,cyl('_through_bore',ri,h+6,p,mat,N=64));return q
def poly_y(n,poly,lo,hi,mat):
 N=len(poly);v=[(x,t,z) for t in (lo,hi) for x,z in poly]
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(k,(k+1)%N,N+(k+1)%N,N+k) for k in range(N)]
 return mesh(n,v,f,mat)
def poly_x(n,poly,lo,hi,mat):
 N=len(poly);v=[(t,y,z) for t in (lo,hi) for y,z in poly]
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(k,(k+1)%N,N+(k+1)%N,N+k) for k in range(N)]
 return mesh(n,v,f,mat)
def polar(n,ri,ro,a0,a1,h,mat,N=36):
 pp=[(ro*cos(a0+(a1-a0)*i/N),ro*sin(a0+(a1-a0)*i/N)) for i in range(N+1)]+[(ri*cos(a1-(a1-a0)*i/N),ri*sin(a1-(a1-a0)*i/N)) for i in range(N+1)]
 return poly_y(n,pp,-h/2,h/2,mat)
def toothpoly(N,rr,rt):
 return [(r*cos(2*pi*(k+u)/N),r*sin(2*pi*(k+u)/N)) for k in range(N) for u,r in [(0,rr),(.20,rr),(.32,rt),(.68,rt),(.80,rr)]]
def local(n,os):save_r(n,os,(0,0,0))
q=ringy('motor.armature.rear_brass_bush',4.3,1.98,2.6,zinc);local('rear-bearing',[q])
q=ringy('motor.armature.front_brass_bush',4.25,1.98,2.4,zinc);local('front-bearing',[q])
q=ringy('motor.armature.thrust_washer',3.6,1.98,.65,steel);local('armature-washer',[q])
q=cyl('motor.armature.separate_steel_shaft',1.80,32.4,(0,0,0),steel,N=48);local('armature-axis',[q])
q=poly_y('motor.armature.eight_slotted_laminations',toothpoly(8,5.65,7.35),-6.5,6.5,lam);cut(q,cyl('_armature_shaft_bore',1.93,18,(0,0,0),zinc));local('armature-core',[q])
# Three distinct closed enamelled turns around each actual tooth; adjacent
# slot sides use opposite angular offsets, and end turns clear the iron.
obs=[];pitch=2*pi/8
for j,r in enumerate((6.30,6.88,7.46)):
 a=.080;b=pitch-.080;T=7.75+.51*j
 pts=[(r*cos(a),-T,r*sin(a)),(r*cos(a),T,r*sin(a))]
 for k in range(1,10):
  t=a+(b-a)*k/9;pts.append((r*cos(t),T,r*sin(t)))
 pts.append((r*cos(b),-T,r*sin(b)))
 for k in range(1,9):
  t=b-(b-a)*k/9;pts.append((r*cos(t),-T,r*sin(t)))
 obs.append(tube('motor.armature.copper_turn_'+str(j+1),pts,.205,copper,True,12))
local('armature-winding',obs)
q=polar('motor.stator.curved_ferrite_arc',8.55,10.65,-pi*.42,pi*.42,16.5,ferrite,48);local('stator-magnet',[q])
q=ringy('motor.commutator.insulating_hub',2.80,1.95,3.9,black);local('commutator-hub',[q])
q=polar('motor.commutator.copper_segment',2.86,3.78,-pi/8+.035,pi/8-.035,3.75,commat,20);local('commutator-segment',[q])
q=box('motor.carbon_brush',(0,0,0),(2.65,2.45,3.1),carbon,.2);local('carbon-brush',[q])
q=box('motor.brush.hollow_rectangular_guide',(0,0,0),(4.0,3.75,4.5),black,.35);cut(q,box('_brush_channel',(0,0,0),(6.5,2.8,3.5),black,.12));local('brush-guide',[q])
pts=[(2.35*(j/120-.5),.96*cos(2*pi*5*j/120),.96*sin(2*pi*5*j/120)) for j in range(121)]
local('brush-spring',[tube('motor.brush.actual_helical_spring',pts,.15,steel,N=10)])
q=ringy('motor.brush.insulating_holder_plate',9.6,4.55,1.1,black);local('brush-plate',[q])
q=ringy('motor.front.mounting_flange',9.9,4.5,1.9,cast);local('motor-front-flange',[q])
q=ringy('motor.armature.shaft_coupler',3.25,1.98,3.0,steel);local('shaft-coupler',[q])
q=cyl('motor.reducer.separate_worm_axis',1.80,39,(0,0,0),steel,N=48);local('worm-axis',[q])
q=ringy('motor.reducer.worm_base',2.1,1.95,22.5,steel);v=[];f=[];N=8*48
for j in range(N+1):
 a=2*pi*j/48;t=-10.5+21*j/N
 for r,dt in ((2.08,-.82),(2.82,-.34),(2.82,.34),(2.08,.82)):v.append((r*cos(a),t+dt,r*sin(a)))
for j in range(N):
 for k in range(4):l=(k+1)%4;f.append((4*j+k,4*j+l,4*(j+1)+l,4*(j+1)+k))
f.extend([(3,2,1,0),tuple(range(4*N,4*N+4))]);local('worm',[q,mesh('motor.reducer.real_helical_ridge',v,f,steel,True)])
q=poly_x('motor.reducer.32_tooth_illustrative_wheel',toothpoly(32,9.3,10.65),-2.85,2.85,cream);cut(q,cyl_x('_wheel_output_bore',5.35,16,(0,0,0)));local('reduction-wheel',[q])
q=ring('motor.reducer.output_thrust_ring',7.4,5.35,.8,(0,0,0),steel);local('output-thrust-ring',[q])
q=ringy('motor.reducer.worm_end_bushing',3.7,1.98,2.0,zinc);local('worm-bushing',[q])
q=box('motor.connector.brass_terminal',(0,0,0),(4.2,1.45,1.3),commat,.12);local('motor-terminal',[q])
q=rod('motor.cover.screw_shank',1.54,5.8,(0,0,0));b=rod('motor.cover.low_head',2.6,1.6,(-3.85,0,0));cut(b,box('_slotted_screw_drive',(-4.5,0,0),(1.2,.65,4.7),zinc));local('motor-cover-screw',[q,b])
def motor_ex(n,j,s):
 # Motor internals are millimetre-scale, not door-scale. Keep separate
 # exploded vectors to distinguish windings, brush parts and shaft stack.
 if n in ('armature-winding','commutator-segment'):
  a=2*pi*(int(j)-1)/8;r=.020 if n=='armature-winding' else .014
  return [s*r*cos(a),-.012 if n=='armature-winding' else .018,r*sin(a)]
 if n=='stator-magnet':return [s*(.034 if int(j)==1 else -.034),-.010,.006]
 if n in ('carbon-brush','brush-guide','brush-spring'):
  f={'carbon-brush':.016,'brush-guide':.026,'brush-spring':.037}[n]
  return [s*f*(1 if int(j)==2 else -1),.008,.010]
 if n=='armature-washer':return [s*.009,-.035 if j=='rear' else .023,-.012]
 if n=='output-thrust-ring':return [s*(.009 if j=='rear' else .039),.006,-.008]
 if n=='motor-terminal':return [s*-.028,.012,(int(j)-1.5)*.022]
 if n=='motor-cover-screw':return [s*-.021,.012 if int(j)>0 else -.012,-.013]
 return [s*{
  'armature-axis':.010,'rear-bearing':.012,'front-bearing':.010,'armature-core':0.,
  'commutator-hub':0.,'brush-plate':0.,'motor-front-flange':.002,'shaft-coupler':.012,
  'worm-axis':-.018,'worm':.019,'worm-bushing':.012,'reduction-wheel':.028
 }.get(n,.018),{
  'armature-axis':-.043,'rear-bearing':-.040,'front-bearing':.011,'armature-core':-.018,
  'commutator-hub':.016,'brush-plate':.024,'motor-front-flange':.031,'shaft-coupler':.037,
  'worm-axis':.010,'worm':.008,'worm-bushing':.023,'reduction-wheel':.004
 }.get(n,.015),{
  'armature-axis':-.007,'rear-bearing':-.013,'front-bearing':-.017,'armature-core':0.,
  'commutator-hub':.009,'brush-plate':.019,'motor-front-flange':-.010,'shaft-coupler':.005,
  'worm-axis':-.005,'worm':0.,'worm-bushing':-.008,'reduction-wheel':.007
 }.get(n,.008)]
datum={};shared=[];gg=json.loads((P/'body_slide_glazing_positions.json').read_text())
for side,s in [('rh',1),('lh',-1)]:
 def save_side(n,obs):save_r(n+'-'+side,obs)
 def I(n,w,y,z,j='',rev=False,ex=None):
  shared.append(dict(name=n,id=n+'-'+side+('-'+str(j) if j else ''),side=side,p=[x*.001 for x in xy(s,w,y,z)],rot=[0,pi if ((s<0)^rev) else 0,0],ex=ex or [s*.075,.03,.035]))
 # Rolled C-section, actual open slit for axle and finite-thickness end.
 prof=[(-8,-12),(8,-12),(8,-4.5),(6,-4.5),(6,-10),(-6,-10),(-6,10),(6,10),(6,4.5),(8,4.5),(8,12),(-8,12)]
 q=section('regulator.'+side+'.open_C_profile',s,prof,list(range(300,591,5)),steel);save_side('guide',[q])
 # Static carriage in closed-glass position: the two rolling surfaces and
 # link do not claim Toyota's internal gearing or dynamic travel.
 y=569;z=railz(y)
 I('roller',750,y,z);I('pin',756.8,y,z)
 # Separate polymer stop pads in the rail ends.
 I('stop',750,309,railz(309),1);I('stop',750,585,railz(585),2)
 shoe=[x for x in gg['shared'] if x['id']=='shoe-'+side+'-2'][0]['p']
 sw=(shoe[0]*1000-CX)*s;sy=shoe[1]*1000-14.5;sz=shoe[2]*1000
 p= pierced_plate('regulator.carrier.mounting_eye',s,sw-3.1,sy,sz,17,4.2,steel,2.4,22)
 a=pierced_plate('regulator.carrier.axle_eye',s,762.5,y,z,22,2.9,steel,2,18)
 # Bent continuous narrow strap connecting eye plates without passing
 # through the lower belt reinforcement or the glass edge.
 def bridge(u,v):
  W=mix(763.85,sw-3.1,max(0,(u-.35)/.65));Y=mix(y+9,sy+.5,min(1,u/.35))
  return xy(s,W,Y,z+mix(-6,6,v)+15*cl(u/.35))
 b=sheet('regulator.carrier.offset_bridge',bridge,12,2,(0,-1.8,0),steel,False)
 save_side('carrier',[p,a,b])
 I('bolt',sw-4.0,sy,sz,'shoe',rev=True)
 I('washer',sw-6.5,sy,sz,'shoe',rev=True)
 # Rail mounting foot plates and standoffs connect to established holes.
 mounts=[(505,-1998),(327,-2018),(354,-2018)]
 dd=[]
 for k,(my,mz) in enumerate(mounts,1):
  mw=inner_w(s,my,mz)
  # on inboard face of inner press; separate flange plus narrow offset arm
  q=pierced_plate('regulator.mount_'+str(k)+'.flange',s,mw-3.5,my,mz,19,4.5,steel,2,23)
  # offset tabs with genuine connecting web, positioned clear of screw
  W0=759.2;W1=mw-4.65;zz=railz(my);jz=mz-10
  def tab(u,v):return xy(s,mix(W0,W1,u),my+mix(-7,7,v),mix(zz-11.0,jz,u))
  b=sheet('regulator.mount_'+str(k)+'.offset_tab',tab,12,3,(0,0,-1.6),steel,False)
  save_side('mount-'+str(k),[q,b])
  I('bolt',mw-.5,my,mz,k,rev=True);I('washer',mw-5.8,my,mz,k,rev=True);I('nut',mw+5.7,my,mz,k)
  dd.append(xy(s,mw,my,mz))
 # Separate motor shell and reduction cover at the lower guide.
 # Motor is on cabin-facing side rather than occupying door glass path.
 mw=inner_w(s,339,-2052);W=727;my=339;mz=-2060
 ang=.30;mc_y=my-43.5;mc_z=mz-28.0
 def motor_point(t,x=0,b=0):return (W+x,mc_y+t*cos(ang)-b*sin(ang),mc_z+t*sin(ang)+b*cos(ang))
 def M(n,t,x=0,b=0,theta=0,j='',ex=None):
  # Local Y-axis parts are shared by both handed motors.
  w,y,z=motor_point(t,x,b)
  shared.append(dict(name=n,id=n+'-'+side+('-'+str(j) if j else ''),side=side,p=[a*.001 for a in xy(s,w,y,z)],rot=[ang,-theta if s>0 else theta,0],g='internals',ex=motor_ex(n,j,s)))
 def X(n,w,y,z,j='',rev=False):
  shared.append(dict(name=n,id=n+'-'+side+('-'+str(j) if j else ''),side=side,p=[a*.001 for a in xy(s,w,y,z)],rot=[0,pi if ((s<0)^rev) else 0,0],g='internals',ex=motor_ex(n,j,s)))
 q=box('regulator.motor.cast_reduction_case',xy(s,W,my,mz),(18,51,52),cast,8)
 cut(q,box('_actual_open_reducer_wheel_compartment',xy(s,W-7,my,mz),(23,43,43),cast,6.8))
 cut(q,cyl_x('_motor_output_counterbore',12,4.2,xy(s,W+8.5,my,mz)))
 cut(q,cyl_x('_coaxial_output_shaft_passthrough',5.65,30,xy(s,W,my,mz)))
 tw,ty,tz=motor_point(26)
 bore=cyl('_worm_motor_neck_tunnel',4.55,28,xy(s,tw,ty,tz),cast,N=64);bore.rotation_euler.x=ang;cut(q,bore)
 for dy,dz in [(-20,-20),(20,20)]:cut(q,cyl_x('_cover_screw_pilot',1.85,9,xy(s,W-7.0,my+dy,mz+dz)))
 save_side('motor-case',[q])
 q=ring('regulator.motor.output_bearing',11.1,5.5,5,xy(s,W+10.7,my,mz),cast);save_side('motor-output-bearing',[q])
 q=rod('regulator.motor.output_stub',5.1,24,xy(s,W+9,my,mz));save_side('motor-output-stub',[q])
 q=box('regulator.motor.separate_reducer_cover',xy(s,W-10.4,my,mz),(2.4,49,50),mtr,7)
 for dy,dz in [(-20,-20),(20,20)]:
  cut(q,cyl_x('_cover_fastener_bore',2.1,12,xy(s,W-10.4,my+dy,mz+dz)))
  X('motor-cover-screw',W-9.0,my+dy,mz+dz,str(dy))
 save_side('motor-cover',[q])
 q=rotbox('regulator.motor.rounded_rectangular_steel_can',s,W,mc_y,mc_z,(26,30,27),motorsteel,5,ang)
 cut(q,rotbox('_open_can_inner_cavity',s,W,mc_y+1.2,mc_z+.4,(22.8,30,23.8),motorsteel,4,ang))
 save_side('motor-can',[q])
 ew,ey,ez=motor_point(-16.65)
 q=rotbox('regulator.motor.separate_rounded_endcap',s,ew,ey,ez,(25.2,2.6,26.3),black,.9,ang);save_side('motor-endcap',[q])
 q=box('regulator.motor.two_position_connector_shell',xy(s,W-20,my-46,mc_z),(12,13,14),black,2)
 cut(q,box('_actual_two_position_socket_cavity',xy(s,W-25,my-46,mc_z),(8,9,10),black,.8));save_side('motor-connector',[q])
 q=tube('regulator.motor.short_pigtail',[xy(s,W-28,my-46,mc_z),xy(s,W-31,my-49,mc_z+10),xy(s,W-32,my-55,mc_z+24),xy(s,W-32,my-58,mc_z+37)],2.2,wire,N=14);save_side('motor-lead',[q])
 # Stationary magnets and rotor. The rotor shaft stops short of the
 # closed back wall and couples coaxially to the separate worm shaft.
 M('armature-axis',2.7);M('rear-bearing',-12.25);M('front-bearing',15.8)
 M('armature-washer',-9.9,j='rear');M('armature-washer',13.2,j='front')
 M('armature-core',-2.0)
 for j in range(8):M('armature-winding',-2.0,theta=2*pi*j/8,j=j+1,ex=[s*.09,.025+.008*j,.045])
 for j in range(2):M('stator-magnet',-2.1,theta=j*pi,j=j+1,ex=[s*(.10 if j==0 else -.10),-.04,.02])
 M('commutator-hub',10.0)
 for j in range(8):M('commutator-segment',10.0,theta=2*pi*j/8,j=j+1,ex=[s*.11,.045+.005*j,-.035])
 for j,sign in enumerate((-1,1),1):
  M('carbon-brush',10.0,x=sign*5.2,j=j)
  M('brush-guide',10.0,x=sign*6.45,j=j)
  M('brush-spring',10.0,x=sign*7.95,j=j)
 M('brush-plate',13.65)
 M('motor-front-flange',15.75)
 M('shaft-coupler',19.15)
 M('worm-axis',39.0)
 M('worm',45.2)
 M('worm-bushing',57.7)
 X('reduction-wheel',W,my,mz)
 X('output-thrust-ring',W-3.4,my,mz,'rear');X('output-thrust-ring',W+3.4,my,mz,'front')
 for j,dz in enumerate((-2.3,2.3),1):X('motor-terminal',W-23.4,my-46,mc_z+dz,j)
 # Lower motor support links the case to existing fourth real panel mount.
 q=pierced_plate('regulator.motor.side_mount_flange',s,mw-3.5,my,-2052,22,4.5,steel,2,30)
 def mt(u,v):return xy(s,mix(W+9.8,mw-4.65,u),my+mix(-6,6,v),mix(mz+24,-2052-12.5,cl((u-.35)/.65)))
 b=sheet('regulator.motor.mounting_offset_web',mt,12,4,(0,0,-1.7),steel,False)
 save_side('motor-mount',[q,b])
 I('bolt',mw-.5,my,-2052,'motor',rev=True);I('washer',mw-5.8,my,-2052,'motor',rev=True);I('nut',mw+5.7,my,-2052,'motor')
 # Photo-informed cable hardware is mounted to the cabin face of the
 # physical C guide. Independent parts remain selectable; estimated
 # cable routing in a single closed reference pose (not a working rig).
 pw=736.4;top=580;low=310;tz=railz(top);lz=railz(low);R=9.35
 for suffix,yy,zz in [('upper',top,tz),('lower',low,lz)]:
  I('cable-pulley',pw,yy,zz,suffix)
  I('cable-pulley-pin',pw,yy,zz,suffix)
  for j,ww in enumerate((pw-3.25,pw+3.25),1):I('cable-pulley-washer',ww,yy,zz,suffix+'-'+str(j))
  # Separate open-ended steel fork pierces two cheeks for the same axle.
  # Web is beyond the tangency envelope; no solid disc under pulley.
  q=pierced_plate('regulator.cable_'+suffix+'.inboard_fork_cheek',s,pw-5.4,yy,zz,23,3.25,steel,1.4,23)
  b=pierced_plate('regulator.cable_'+suffix+'.outboard_fork_cheek',s,pw+4.5,yy,zz,23,3.25,steel,1.4,23)
  save_side('pulley-fork-'+suffix,[q,b])
 # Nylon carrier insert on back of guide, open-sided rather than a solid
 # block around the rail; two independent cable-end pockets.
 q=box('regulator.carrier.cream_polymer_back',xy(s,733.0,556,railz(556)),(3.5,15,21),cream,2)
 for zz in (-9.35,9.35):
  cut(q,cyl_x('_carrier_end_pocket',3,18,xy(s,733,556,railz(556)+zz)))
 save_side('cable-carrier-insert',[q])
 # Drum housing coaxial with existing output stub; real annular shell
 # with two cable exit slots; drum is separate, with two distinct grooves.
 dw=744.5;cy=my;cz=mz
 q=ring('regulator.cable_drum.annular_outer_shell',20.4,18.4,10.2,xy(s,dw,cy,cz),cast)
 for ww,dy in [(743.0,14.8),(746.5,-14.8)]:
  cut(q,box('_cable_exit_port',xy(s,ww,cy+dy,cz+15.5),(5.2,7.0,20),cast,.5))
 save_side('drum-shell',[q])
 q=turned('regulator.cable_drum.two_separate_grooves',[(s*a,r) for a,r in [(-4.0,5.45),(-4.0,16.2),(-3.0,16.2),(-2.8,13.45),(-.4,13.45),(-.15,16.2),(.65,16.2),(.90,13.45),(3.1,13.45),(3.35,16.2),(4.0,16.2),(4.0,5.45)]],xy(s,dw,cy,cz),black)
 save_side('drum-spool',[q])
 q=ring('regulator.cable_drum.removable_round_cover',19.8,5.7,1.6,xy(s,dw+6.3,cy,cz),steel);save_side('drum-cover',[q])
 q=ring('regulator.cable_drum.central_cover_plug',8,5.5,2.5,xy(s,dw+8.6,cy,cz),black);save_side('drum-cover-bush',[q])
 # Separate cable paths on both sides of rail. Upper return wraps the
 # exposed upper sheave while lower return passes around lower sheave.
 # Drum tangent entry at the two respective grooves.
 top_arc=[(pw,top+R*cos(t),tz+R*sin(t)) for t in [pi/2-pi*k/28 for k in range(29)]]
 low_arc=[(pw,low+R*cos(t),lz+R*sin(t)) for t in [pi/2+pi*k/28 for k in range(29)]]
 up=[(pw,568,railz(568)+R)]+top_arc+[(pw,y,railz(y)-R) for y in (560,530,490,450,415)]
 up_tail=[(pw,415,railz(415)-R),(735.8,393,-2021),(736,376,-2029),(739,360,-2037),(743,353.8,-2045),(743,353.8,-2060)]
 up+=up_tail[1:]
 up +=[(743,cy+14.8*cos(t),cz-14.8*sin(t)) for t in [pi/2*k/20 for k in range(1,21)]]
 down=[(pw,545,railz(545)+R)]+[(pw,y,railz(y)+R) for y in (515,470,430,380,350,330)]+low_arc
 down_tail=[(pw,low,lz-R),(738,316,-2035),(742,320,-2042),(746.5,324.2,-2048),(746.5,324.2,-2060)]
 down+=down_tail[1:]
 down +=[(746.5,cy-14.8*cos(t),cz-14.8*sin(t)) for t in [pi/2*k/20 for k in range(1,21)]]
 for key,path,sheath,nextp in [('upper',up,up_tail[:4],up_tail[4]),('lower',down,down_tail[1:3],down_tail[3])]:
  q=tube('regulator.cable.'+key+'_continuous_steel_core',along_path(path,s),.90,cablemat,N=14);save_side('cable-'+key,[q])
  q=hollow_open('regulator.cable.'+key+'_hollow_Bowden_sheath',along_path(sheath,s),2.35,1.22,wire);save_side('sheath-'+key,[q])
  # Small hollow yellow ferrule at the end, with actual cable passage.
  last=Vector(sheath[-1]);d=(Vector(nextp)-last).normalized()
  pts=[tuple(last+d*t) for t in ((2.0,5.3) if key=='upper' else (1.0,3.6))]
  q=hollow_open('regulator.cable.'+key+'_nylon_ferrule',along_path(pts,s),3,1.25,yellow);save_side('ferrule-'+key,[q])
 # Two separately selected pale end blocks on carrier; their cable
 # bores are open. These are placement estimates, not tension specs.
 for key,y0 in [('upper',568),('lower',545)]:
  z0=railz(y0)+R
  q=box('regulator.cable.'+key+'_end_block',xy(s,pw,y0,z0),(3.5,6.0,6.8),cream,1)
  cut(q,cyl('_open_cable_anchor_hole',1.65,12,xy(s,pw,y0,z0),cream,N=36))
  save_side('end-block-'+key,[q])
 datum[side]=dict(pulleys=[xy(s,pw,y,z) for y,z in ((top,tz),(low,lz))],drum=xy(s,dw,cy,cz),sheaths=[along_path(up_tail[:4],s),along_path(down_tail[1:3],s)],motorCan=xy(s,W,mc_y,mc_z),motorAngle=ang,wormCenter=xy(s,*motor_point(45.2)),gearCenter=xy(s,W,my,mz),roller=xy(s,750,y,z),shoe=xy(s,sw,sy,sz),mounts=dd,rail=[xy(s,750,y,railz(y)) for y in (320,450,540)],motor=xy(s,W,my,mz),motorMount=xy(s,mw,my,-2052))
(P/'body_slide_regulator_positions.json').write_text(json.dumps(dict(assets=pos,shared=shared,datum=datum),indent=2)+'\n')
print('SLIDE_REGULATOR',len(pos),len(shared))
