"""Original motor/reducer educational reconstruction for EXZ10.
Actual assembly type and references from EPC and repair manual; internal sizes,
winding/gear count and pinout are illustrative, not measured or tested."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_window_regulator.py').read_text().split('# Standard repeated physical components')[0])
# Override output prefix, never overwrite existing regulator asset.
def save(n,obs,origin=None):
 _original_save('regulator-motor-'+n,obs,origin)
 pos[n]=pos.pop('regulator-motor-'+n)
 (OUT/('body-side-regulator-motor-'+n+'.glb')).rename(OUT/('body-door-motor-'+n+'.glb'))
from math import sqrt
copper=material('Enamelled copper armature wire',(.62,.25,.075,1),.72,.34)
commat=material('Copper commutator segments',(.72,.34,.12,1),.77,.30)
ferrite=material('Ferrite permanent magnet',(.14,.15,.17,1),.18,.74)
carbon=material('Carbon brush graphite',(.12,.12,.13,1),.16,.70)
plastic=material('Gearbox glass-filled nylon',(.12,.13,.14,1),.05,.64)
polymer=material('Ivory reduction gear polymer',(.81,.77,.60,1),.03,.56)
aluminum=material('Cast alloy motor reducer',(.50,.54,.57,1),.65,.45)
lam=material('Rotor lamination stack',(.31,.35,.38,1),.75,.44)
seal=material('Reducer elastomer seal',(.035,.04,.043,1),.02,.79)
# Sector tooth centre and matching reconstructed pinion pitch. Shaft datum
# is common chassis millimetres, with X lateral distance from CX.
theta=pi*.045+pi/44*16.5
PY=310+69.7*cos(theta);PZ=-1180+69.7*sin(theta)
MY=22.45
MX=771.0
MOUNTS=[(-21,14),(18,13),(-14,-22)]
instances=[]
def atp(s,x,y,z):return at(s,x,PY+y,PZ+z)
def ox(n,r,h,p,mat,N=64):return axis(n,r,h,p,mat,N)
def oz(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.x=pi/2;return o
def ringz(n,ri,ro,h,p,mat):
 q=oz(n,ro,h,p,mat);cut(q,oz('_z_bore',ri,h+4,p,mat));return q
def ringx(n,ri,ro,h,p,mat):
 q=ox(n,ro,h,p,mat);cut(q,ox('_x_bore',ri,h+4,p,mat));return q
def extrude(n,poly,lo,hi,axis,mat):
 # Arbitrary 2D cross-section in Y/Z or X/Y, solid through thickness.
 vs=[(x,y,z) for t in (lo,hi) for x,y,z in [(t,a,b) if axis=='X' else (a,b,t) for a,b in poly]]
 N=len(poly);fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def gearpoly(nt,rr,rt,start=0):
 return [(r*cos(start+2*pi*(k+u)/nt),r*sin(start+2*pi*(k+u)/nt)) for k in range(nt) for u,r in [(0,rr),(.18,rr),(.32,rt),(.68,rt),(.82,rr)]]
def own(n,objs,side,g,ex):
 # Reuse identical physical internals/externals rather than duplicating
 # GLBs for left/right assemblies. Only asymmetric cast cases are unique.
 key=n.rsplit('-',1)[0]
 if key.startswith('terminal-'):key='terminal'
 if key.startswith('brush-guide-'):key='brush-guide'
 shared_keys={'reducer-cover','pinion','gear-guard','motor-cup','brush-plate','connector','terminal','brush-guide'}
 if key not in shared_keys:key=n
 bpy.context.view_layer.update()
 vv=[o.matrix_world@Vector(p) for o in objs for p in o.bound_box]
 center=[1000*(min(q[k] for q in vv)+max(q[k] for q in vv))/2 for k in range(3)]
 origin=(center[0],center[2],-center[1])
 if key not in pos:save(key,objs,origin)
 else:
  for o in objs:bpy.data.objects.remove(o,do_unlink=True)
 rot=[0,0,0]
 if side=='lh' and key in ('reducer-cover','connector'):rot=[0,pi,0]
 if side=='lh' and key=='gear-guard':rot=[0,0,pi]
 instances.append(dict(name=key,id=n,p=[round(x*.001,9) for x in origin],side=side,g=g,ex=ex,rot=rot))
def shared(n,objs):save(n,objs,(0,0,0))
def inst(n,tag,s,side,x,y,z,g,ex,rot=None):
 instances.append(dict(name=n,id=tag+'-'+side,p=[round(a*.001,9) for a in atp(s,x,y,z)],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def bolt(n,r,length,rh):
 return [ox(n+'.shank',r,length,(0,0,0),bright),ox(n+'.flange',rh+1,1,(-length/2-.6,0,0),bright),ox(n+'.hex',rh,2.6,(-length/2-2.45,0,0),bright,6)]
# Shared parts. Reduction gear is a physical wheel with radial teeth, not
# a texture. Tooth profile is approximated and not a verified gear design.
q=extrude('motor.reducer.36_tooth_polymer_wheel',gearpoly(36,15.7,18.05),-4,4,'X',polymer);cut(q,ox('_wheel_through_bore',3.6,18,(0,0,0),bright));shared('reduction-wheel',[q])
shared('output-shaft',[ox('motor.reducer.output_shaft',3.35,51.5,(0,0,0),bright)])
shared('output-bushing',[ringx('motor.reducer.output_bushing',3.55,4.85,5.0,(0,0,0),zinc)])
shared('output-washer',[ringx('motor.output.thrust_washer',3.55,6.1,1.0,(0,0,0),bright)])
q=ringx('motor.reducer.case_gasket',19.35,21.7,.4,(0,0,0),seal)
for a in (0,2*pi/3,4*pi/3):cut(q,ox('_gasket_screw_hole',2.35,6,(0,20.35*cos(a),20.35*sin(a)),bright))
shared('case-seal',[q])
shared('motor-bolt',bolt('motor.regulator_mount_bolt',2.95,23.4,4.7))
shared('cover-bolt',bolt('motor.gearbox_cover_screw',1.9,4.8,3.0))
shared('shaft-bearing',[ringz('motor.armature.sleeve_bearing',2.65,5.25,3.5,(0,0,0),zinc)])
# Armature shaft runs along the motor axis; worm fits over its free end.
shared('armature-shaft',[oz('motor.armature.shaft',2.45,91.5,(0,0,0),bright)])
# Worm has a true helical trapezoidal ridge, with the bore left open.
q=ringz('motor.worm.root',2.65,3.02,28,(0,0,0),darksteel)
vs=[];fs=[];turns=9;N=turns*40
for j in range(N+1):
 a=2*pi*j/40;z=-13+26*j/N
 for r,dz in [(2.96,-1.0),(4.22,-.45),(4.22,.45),(2.96,1.0)]:
  vs.append((r*cos(a),r*sin(a),z+dz))
for j in range(N):
 for k in range(4):
  l=(k+1)%4;fs.append((4*j+k,4*j+l,4*(j+1)+l,4*(j+1)+k))
fs.extend([(3,2,1,0),tuple(range(4*N,4*N+4))])
shared('worm',[q,mesh('motor.worm.helical_thread',vs,fs,darksteel,True)])
# Ten actual rotor slots with copper coils independently represented.
q=extrude('motor.armature.laminated_core',gearpoly(10,6.9,8.55),-14,14,'Z',lam);cut(q,oz('_armature_bore',2.58,40,(0,0,0),bright))
# Laminated stack end plates visible separately as the same physical core.
shared('rotor-core',[q])
# Each loop is a continuous closed wire routed around a tooth, with end
# turns beyond the iron core. No electrical circuit or winding spec claimed.
pts=[(0,7.6,-14.8),(.55,9.0,-16.8),(1.35,9.35,-14.8),(1.35,9.35,14.8),(.55,9.0,16.8),(0,7.6,14.8),(-1.35,9.35,14.8),(-1.35,9.35,-14.8),(-.55,9.0,-16.8)]
shared('winding',[tube('motor.enamelled_copper.turn',pts,.48,copper,True,12)])
# Commutator hub and ten separate copper contact segments.
shared('commutator-hub',[ringz('motor.commutator.insulator',2.58,4.15,6.5,(0,0,0),plastic)])
def annular_segment(n,ri,ro,a0,a1,h,mat,N=30):
 poly=[(ro*cos(a0+(a1-a0)*k/N),ro*sin(a0+(a1-a0)*k/N)) for k in range(N+1)]+[(ri*cos(a1-(a1-a0)*k/N),ri*sin(a1-(a1-a0)*k/N)) for k in range(N+1)]
 return extrude(n,poly,-h/2,h/2,'Z',mat)
shared('commutator-segment',[annular_segment('motor.commutator.copper_segment',4.2,5.35,-pi/10+.035,pi/10-.035,6.3,commat,10)])
shared('magnet',[annular_segment('motor.stator.ferrite_magnet',10.35,13.0,-pi*.43,pi*.43,34,ferrite,48)])
shared('brush',[box('motor.graphite_brush',(0,0,0),(3.4,3.5,4.6),carbon,.2)])
# Actual spring turns around local X, used on both opposed brushes.
pts=[(2.5*(j/120-.5),1.3*cos(2*pi*5*j/120),1.3*sin(2*pi*5*j/120)) for j in range(121)]
shared('brush-spring',[tube('motor.brush.spring',pts,.20,bright,N=10)])
# axial shaft retainers, two annular washers
shared('armature-washer',[ringz('motor.armature.thrust_washer',2.6,4.2,.7,(0,0,0),bright)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s>0 else [0,pi,0]
 # True open cast reducer shell, with output bearing neck and three
 # independent pierced mounting bosses that pass canonical stamped panel.
 q=ox('motor.'+side+'.reducer_cast_shell',22.0,22,atp(s,771,0,0),aluminum)
 cut(q,ox('_main_wheel_cavity',19.35,38,atp(s,760,0,0),aluminum))
 cut(q,ox('_output_shaft_passage',4.95,48,atp(s,771,0,0),bright))
 cut(q,oz('_worm_chamber_intersection',5.35,43,atp(s,MX,MY,0),grey))
 for dy,dz in MOUNTS:cut(q,ox('_motor_mounting_passage',3.45,50,atp(s,771,dy,dz),bright))
 for a in (0,2*pi/3,4*pi/3):cut(q,ox('_cover_screw_passage',2.15,12,atp(s,761,20.35*cos(a),20.35*sin(a)),bright))
 nose=ringx('motor.reducer.output_neck',4.95,7.10,16.4,atp(s,790.25,0,0),aluminum)
 collar=ringz('motor.reducer.worm_tunnel',5.4,7.4,38,atp(s,MX,MY,0),aluminum)
 cut(collar,ox('_wheel_relief',19.4,30,atp(s,771,0,0),aluminum))
 # The casing is open inboard. Worm tunnel and the motor end ring share
 # their coaxial bore and open internally to the wheel cavity.
 neck=ringz('motor.reducer.motor_flange',5.45,13.7,3,atp(s,MX,MY,20.6),aluminum)
 objs=[q,nose,collar,neck]
 for dy,dz in MOUNTS:
  objs.append(ringx('motor.reducer.mounting_boss',3.4,5.6,16.0,atp(s,790.55,dy,dz),aluminum))
  inst('motor-bolt','motor-bolt'+str(dy),s,side,790.4,dy,dz,'mounts',ex(.10,.045),[0,pi,0] if s>0 else [0,0,0])
 own('reducer-case-'+side,objs,side,'reducer',ex(-.10,-.045))
 # Stamped inboard removable circular cover, with actual shaft clearance.
 q=ringx('motor.'+side+'.removable_reducer_cover',3.65,22.0,1.4,atp(s,758.85,0,0),grey)
 # Three external screw holes on the cover rim, no fake fastener impressions.
 for a in (0,2*pi/3,4*pi/3):
  y,z=20.35*cos(a),20.35*sin(a)
  cut(q,ox('_cover_screw_hole',2.15,10,atp(s,758.85,y,z),bright))
  inst('cover-bolt','cover-screw'+str(round(a,2)),s,side,760.5,y,z,'reducer',ex(-.12,.015),rx)
 own('reducer-cover-'+side,[q],side,'reducer',ex(-.13,-.035))
 inst('case-seal','case-gasket',s,side,759.77,0,0,'reducer',ex(-.12,.035))
 inst('reduction-wheel','wheel',s,side,771,0,0,'reducer',ex(-.10,.065))
 inst('output-shaft','output-axis',s,side,786.3,0,0,'reducer',ex(.10,-.035))
 inst('output-bushing','output-bush',s,side,795.25,0,0,'reducer',ex(.09,.02))
 inst('output-washer','output-thrust',s,side,776.0,0,0,'reducer',ex(.09,.045))
 # Output pinion phase aligned to a tooth of the existing sector. The root
 # and tip are modelled as full volumes, with radial pitch clearly estimated.
 poly=gearpoly(11,6.35,8.85,theta+pi)
 pp=[(PY+y,PZ+z) for y,z in poly]
 q=plate('motor.'+side+'.output_pinion_11_teeth',s,810.4,3.2,pp,darksteel);cut(q,ox('_pinion_shaft_bore',3.58,20,atp(s,810.4,0,0),bright))
 own('pinion-'+side,[q],side,'reducer',ex(.11,.04))
 # Protective cap open toward the mating sector, with two flexible lugs.
 q=ox('motor.'+side+'.gear_guard_cap',13.4,1.4,atp(s,815.1,0,0),plastic)
 # Cap surrounds the outside face, leaving the pinion and the sector
 # accessible when removed. Two short clip catches are integral.
 objs=[q]
 for yy,zz in [(-9,10),(9,10)]:
  objs.append(box('motor.gear_guard.clip',atp(s,812.8,yy,zz),(3.0,3.2,3.5),plastic,.35))
 own('gear-guard-'+side,objs,side,'mounts',ex(.12,.055))
 # Motor shell: genuine hollow cylindrical stamped steel cup with distal
 # bearing flange, open at the reducer. Stator is independently removable.
 c=oz('motor.'+side+'.steel_motor_cup',14.6,55.1,atp(s,MX,MY,49.75),grey)
 cut(c,oz('_stator_lumen',13.25,60,atp(s,MX,MY,46),grey))
 cut(c,oz('_rear_axial_bearing_access',5.45,12,atp(s,MX,MY,75.8),bright))
 # Motor mounting collar is distinct from the cast reducer.
 rim=ringz('motor.motor_shell.flanged_mouth',13.20,15.0,1.5,atp(s,MX,MY,22.95),grey)
 own('motor-cup-'+side,[c,rim],side,'stator',ex(-.055,0,.12))
 # Brush plate with open central shaft/commutator cavity, plus two holders.
 p=ringz('motor.'+side+'.brush_holder_plate',6.0,12.9,1.6,atp(s,MX,MY,24.4),plastic)
 own('brush-plate-'+side,[p],side,'electrical',ex(-.09,.045,.12))
 # Connector housing referenced by overall motor shape, pin count not
 # identified as factory variant; two external contacts illustrate power.
 q=box('motor.'+side+'.connector_shell',atp(s,MX-22.4,MY,30.3),(15,12,10),plastic,1.4)
 cut(q,box('_connector_open_socket',atp(s,MX-27.4,MY,30.3),(12,9,8),plastic,.6))
 own('connector-'+side,[q],side,'electrical',ex(-.12,.04,.04))
 for j,dy in enumerate((-2.5,2.5)):
  q=box('motor.connector.terminal',atp(s,MX-25.8,MY+dy,30.3),(8,1.35,1.0),commat,.16)
  own('terminal-'+str(j+1)+'-'+side,[q],side,'electrical',ex(-.14,.04,.025*(j-.5)))
 # Carefully separated actual brush guides with the spring/brush in lumen.
 for sign in (-1,1):
  x=MX+sign*8.1
  q=box('motor.brush.guide_box',atp(s,x,MY,30),(5.0,5.4,6.2),plastic,.35)
  cut(q,box('_open_brush_guide',atp(s,x,MY,30),(7.0,3.9,5.0),plastic,.12))
  own('brush-guide-'+('a' if sign<0 else 'b')+'-'+side,[q],side,'electrical',ex(sign*.09,.055,.08))
  inst('brush','brush-'+str(sign),s,side,MX+sign*7.15,MY,30,'electrical',ex(sign*.095,.04,.08))
  inst('brush-spring','spring-'+str(sign),s,side,MX+sign*10.45,MY,30,'electrical',ex(sign*.11,.045,.08))
 # Stator and rotor occupy different volumes, with 10 separate copper loops
 # and insulated commutator segments around the real shaft.
 for k in range(2):
  inst('magnet','stator-magnet'+str(k),s,side,MX,MY,51,'stator',ex((-.07 if k==0 else .07),.05,.09),[0,0,k*pi])
 inst('rotor-core','armature-core',s,side,MX,MY,52.2,'rotor',ex(.075,0,.13),[0,0,0])
 for k in range(10):
  a=k*2*pi/10
  inst('winding','coil'+str(k+1),s,side,MX,MY,52.2,'rotor',ex(.07*cos(a),.07*sin(a),.13),[0,0,a])
  inst('commutator-segment','segment'+str(k+1),s,side,MX,MY,30,'electrical',ex(.065*cos(a),.065*sin(a),.10),[0,0,a])
 inst('commutator-hub','commutator-hub',s,side,MX,MY,30,'electrical',ex(.06,.045,.09))
 inst('armature-shaft','armature-shaft',s,side,MX,MY,30.18,'rotor',ex(.09,.03,.16))
 inst('worm','worm',s,side,MX,MY,0,'reducer',ex(.10,.06,-.08))
 for j,z in enumerate((18.6,74.0)):
  inst('shaft-bearing','armature-bearing'+str(j),s,side,MX,MY,z,'rotor',ex(.07,.03,.15 if j else -.06))
 for j,z in enumerate((22.8,71.2)):
  inst('armature-washer','armature-washer'+str(j),s,side,MX,MY,z,'rotor',ex(.08,.035,.14 if j else -.045))
(P/'front_regulator_motor_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(y=PY,z=PZ,mounts=MOUNTS)),indent=2)+'\n')
print('FRONT_REGULATOR_MOTOR_ASSETS',len(pos),'INSTANCES',len(instances),'DATUM',PY,PZ)
