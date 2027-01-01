"""Photo-informed rear power-window switch, EXZ10/EXZ15 generation.
Original educational geometry of the exterior and generic isolated internal
contacts. No Toyota circuit, pin assignment, performance or repair claims.
Local coordinate d is outward from the installed door trim; y up, z along door.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split('# Common width')[0])
bezelmat=material('Graphite textured molded switch bezel',(.084,.094,.104,1),.035,.62)
keymat=material('Matte charcoal tactile rocker',(.050,.057,.064,1),.025,.52)
ivory=material('Aged ivory molded switch case',(.68,.61,.43,1),.025,.63)
white=material('Ivory connector plug',(.76,.75,.70,1),.015,.66)
darkpoly=material('Black molded actuator carrier',(.048,.053,.061,1),.025,.72)
steel=material('Zinc coated retention spring steel',(.48,.52,.55,1),.77,.37)
bright=material('Bright pivot and return spring steel',(.68,.71,.73,1),.81,.30)
bronze=material('Illustrative copper alloy contacts',(.70,.39,.16,1),.76,.37)
silver=material('Silver contact button',(.79,.81,.82,1),.78,.30)
def rounded(y,z,h,w,r,N=12):
 q=[]
 for cy,cz,a in ((y+h/2-r,z+w/2-r,0),(y-h/2+r,z+w/2-r,pi/2),(y-h/2+r,z-w/2+r,pi),(y+h/2-r,z-w/2+r,3*pi/2)):
  for k in range(N+1):
   t=a+pi*k/(2*N);q.append((cy+r*cos(t),cz+r*sin(t)))
 return q
def loft(n,stations,mat,closed=False,cap=True):
 # stations d, y centre, z centre, height, length, radius. Ring profile is closed.
 polys=[]
 for d,y,z,h,w,r in stations:
  polys.append([(d(yy,zz) if callable(d) else d,yy,zz) for yy,zz in rounded(y,z,h,w,r)])
 N=len(polys[0]);K=len(polys);fs=[]
 for j in range(K if closed else K-1):
  k=(j+1)%K
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 if not closed and cap:fs.extend((tuple(reversed(range(N))),tuple(range((K-1)*N,K*N))))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def rr(n,d0,d1,h,w,r,mat,y=0,z=0):return loft(n,[(d0,y,z,h,w,r),(d1,y,z,h,w,r)],mat)
def axial(n,r,h,p,mat,N=64):
 q=cyl(n,r,h,p,mat,N=N);q.rotation_euler.y=pi/2;return q
def ringx(n,ri,ro,h,p,mat):
 q=axial(n,ro,h,p,mat);cut(q,axial('_real_circular_opening',ri,h+5,p,mat));return q
def export(n,obs,center=(0,0,0)):
 save(n,obs,center);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-switch-'+n+'.glb'))
# One-piece rounded graphite fascia (actual photos: recessed well and raised
# central rocker, wide curved lip). True open throat and integral pivot towers.
q=loft('slide_switch.curved_bezel_with_open_well',[
 (-.45,0,0,36.0,52.0,6.7),(-1.6,0,0,36.0,52.0,6.7),
 (-3.3,0,0,35.2,51.3,6.9),(-5.0,0,0,32.6,48.1,6.6),
 (-5.8,0,0,28.6,43.7,6.0),(-5.95,0,0,23.5,35.6,3.5),
 (-5.2,0,0,21.8,34.0,3.2),(1.25,0,0,21.2,33.5,3.1),
 (1.25,0,0,25.4,40.4,3.5),(-.45,0,0,25.4,40.4,3.5)
],bezelmat,closed=True)
obs=[q]
# Short bearing towers integral to the bezel, with actual Y-directed bores.
for sign in (-1,1):
 t=box('slide_switch.integral_pivot_tower',(0,sign*10.0,0),(2.65,1.1,5.7),bezelmat,.32)
 cut(t,cyl('_transverse_pivot_bore',1.08,7,(0,sign*10,0),bright,48));obs.append(t)
export('bezel',obs)
# Curved rocking paddle with a separate raised tactile ridge. Neck bore
# transverse in Y; no manufacturer logo. All is one molded piece.
q=loft('slide_switch.contoured_rocking_paddle',[
 (2.2,0,0,15,13,2.4),(.7,0,0,17.7,23.4,3.3),
 (-2.35,0,0,18.7,29.2,3.5),
 (lambda y,z:-3.1-.8*(1-(abs(z)/14.4)**2),0,0,18.5,28.8,3.4),
 (-4.4,0,0,17.9,12.0,2.5),(-6.2,0,0,17.5,8.6,2.5),
 (-6.7,0,0,16.4,7.0,2.1)
],keymat)
cut(q,cyl('_paddle_transverse_bore',1.08,24,(0,0,0),bright,48))
export('rocker',[q])
export('pivot',[cyl('slide_switch.separate_rocker_axis',.925,21.0,(0,0,0),bright,64)])
# Ivory main case: open both sides until separately selectable base/carrier,
# rounded corners. Window in rearward wall mates with the side connector.
q=loft('slide_switch.hollow_ivory_case',[
 (3.4,0,0,22.4,37.5,3),(10.85,0,0,22.4,37.5,3),
 (10.85,0,0,19.6,34.7,1.8),(3.4,0,0,19.6,34.7,1.8)
],ivory,closed=True)
cut(q,box('_side_connector_case_window',(8.0,0,18.65),(6.5,14.2,5.0),ivory,.75))
# Two shallow molded ribs on the side walls, inside the switch opening.
obs=[q,loft('slide_switch.dark_upper_case_collar',[(1.5,0,0,22.4,37.5,3),(3.32,0,0,22.4,37.5,3),(3.32,0,0,19.6,34.7,1.8),(1.5,0,0,19.6,34.7,1.8)],darkpoly,closed=True)]
for sy in (-1,1):
 for z in (-10,10):
  obs.append(box('slide_switch.integral_case_stiffener',(6.6,sy*11.45,z),(6.0,.45,2.0),ivory,.15))
export('case',obs)
# Real pierced U-shaped pressed retainer, separately selectable on both ends.
# Photo confirms two slender legs and centre window. Model avoids trim/steel.
q=box('slide_switch.pressed_retainer_bridge',(7.25,0,0),(6.5,18.5,.68),steel,.17)
cut(q,box('_retainer_central_window',(7.0,0,0),(3.6,5.2,3.1),steel,.35))
for y in (-6.2,6.2):cut(q,box('_retainer_flexure_slot',(6.2,y,0),(4.7,1.45,3),steel,.45))
# Spring legs and hooked ends are part of the same stamping.
obs=[q]
for y in (-8.1,8.1):
 # plate (d,z) with slight hook engaging after the card, extruded across y.
 prof=[(2.8,.30),(3.7,.30),(4.6,.92),(6.0,.92),(6.0,.23),(4.8,.23),(4.0,-.42),(2.8,-.42)]
 v=[(d,y+dy,z) for dy in (-1.1,1.1) for d,z in prof];N=len(prof)
 obs.append(mesh('slide_switch.spring_clip_hook',v,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],steel))
export('spring-clip',obs)
# Insulating actuator guide and base, separated. Real holes through carrier.
q=rr('slide_switch.pierced_actuator_carrier',3.2,4.4,19.1,34.15,1.8,darkpoly)
for zz in (-8.0,8.0):cut(q,axial('_actuator_stem_bore',1.50,5,(3.8,0,zz),darkpoly))
export('carrier',[q])
q=rr('slide_switch.molded_contact_base',11.05,12.2,22.1,37.2,3,ivory)
# Illustrative isolated pad pockets, never an asserted actual circuit.
for zz in (-8.0,8.0):
 for yy in (-3.3,3.3):cut(q,box('_contact_pocket',(11.02,yy,zz),(0.75,3.1,3.4),ivory,.30))
export('base',[q])
# Two generic return stacks. Repeated instances rather than duplicate files.
export('plunger',[axial('slide_switch.pom_actuator_stem',1.17,5.0,(0,0,0),white,48),
 axial('slide_switch.integral_thrust_flange',2.25,.5,(2.7,0,0),white,48)])
pts=[(-.85+1.7*j/120,1.72*cos(2*pi*3.75*j/120),1.72*sin(2*pi*3.75*j/120)) for j in range(121)]
export('return-spring',[tube('slide_switch.continuous_helical_return_spring',pts,.24,bright,N=12)])
q=box('slide_switch.isolated_moving_bridge',(0,0,0),(.62,9.8,3.1),bronze,.2)
obs=[q]
for yy in (-3.3,3.3):obs.append(axial('slide_switch.integral_silver_contact',1.10,.32,(.47,yy,0),silver,40))
export('contact-bridge',obs)
export('fixed-contact',[box('slide_switch.stationary_copper_land',(0,0,0),(.35,2.8,3.0),bronze,.12),axial('slide_switch.fixed_silver_button',1.02,.26,(-.30,0,0),silver,40)])
# Lateral open connector housing (ivory, just as in reference photo).
# Form a rounded open socket along Z; inside remains hollow, five illustrative
# unassigned blade sites. No actual terminal numbering or wiring diagram.
q=box('slide_switch.side_connector_shroud',(8.0,0,22.25),(8.0,15.0,7.0),ivory,.75)
cut(q,box('_true_socket_cavity',(8.0,0,22.4),(5.7,12.4,10.5),ivory,.65))
# Small locating ledge integral with shell, outside opening.
export('connector',[q,box('slide_switch.integral_connector_key_lug',(4.1,0,23.2),(.6,3.0,2.2),ivory,.13)])
export('terminal',[box('slide_switch.generic_plated_blade',(0,0,0),(.70,1.10,5.0),bronze,.12)])
# Detached white mating shell: real cavity and five slots without pinout.
q=box('slide_switch.mating_connector_shell',(8.0,0,29.6),(7.6,14.6,7.15),white,.7)
cut(q,box('_mating_cavity',(8.0,0,26.9),(5.9,12.7,6.0),white,.5))
for y in (-4.4,-2.2,0,2.2,4.4):cut(q,box('_unassigned_terminal_pocket',(8.0,y,31.3),(1.35,1.45,5.1),white,.16))
export('plug',[q])
# placement at the already modeled canonical card opening. RH and LH use
# the same catalog part; rotate 180 around Y to face the correct cabin.
D=json.loads((P/'body_slide_trim_positions.json').read_text())['datum'];inst=[]
for side,s in [('rh',1),('lh',-1)]:
 center=D[side]['switch'];rot=[0,0,0] if s>0 else [0,pi,0]
 def add(n,id,g,p=(0,0,0),ex=(0,0,0),rr=None):
  inst.append(dict(name=n,id=id+'-'+side,p=[round((center[k]+p[k]*(s if k!=1 else 1))*S,9) for k in range(3)],side=side,g=g,ex=[s*ex[0],ex[1],s*ex[2]],rot=rr or rot))
 # Vertical offsets make the layers visually distinct when exploded.
 add('bezel','bezel','outer',ex=(-.038,.036,0))
 add('rocker','rocker','outer',ex=(-.058,.087,.010))
 add('pivot','pivot','outer',ex=(-.043,.073,.040))
 add('case','case','housing',ex=(.004,-.018,0))
 add('spring-clip','clip-a','housing',p=(0,12.1,0),ex=(.021,.036,.021),rr=[-pi/2,0,0] if s>0 else [pi/2,pi,0])
 add('spring-clip','clip-b','housing',p=(0,-12.1,0),ex=(.021,-.036,-.021),rr=[pi/2,0,0] if s>0 else [-pi/2,pi,0])
 add('carrier','carrier','mechanism',ex=(-.020,.006,0))
 add('base','base','housing',ex=(.044,-.046,0))
 for j,z in enumerate((-8.0,8.0)):
  add('plunger','plunger-'+str(j),'mechanism',p=(4.85,0,z),ex=(-.033,.020,z*.002))
  add('return-spring','spring-'+str(j),'mechanism',p=(5.75,0,z),ex=(-.015,.012,z*.0028))
  add('contact-bridge','bridge-'+str(j),'contacts',p=(9.15,0,z),ex=(.015,-.008,z*.0035))
  for k,y in enumerate((-3.3,3.3)):
   add('fixed-contact','fixed-'+str(j)+'-'+str(k),'contacts',p=(10.58,y,z),ex=(.032,-.028+y*.004,z*.0035))
 add('connector','connector','connector',ex=(.008,.004,.055))
 add('plug','plug','connector',ex=(.015,.005,.087))
 for j,y in enumerate((-4.4,-2.2,0,2.2,4.4)):
  add('terminal','terminal-'+str(j),'connector',p=(8.0,y,23.2),ex=(.012,y*.003,.069))
(P/'body_slide_switch_positions.json').write_text(json.dumps(dict(assets=pos,instances=inst,datum=D),indent=2)+'\n')
print('SLIDE_SWITCH_ASSETS',len(pos),'INSTANCES',len(inst))
