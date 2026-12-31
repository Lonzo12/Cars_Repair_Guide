"""Original simplified EXZ10 door latch exterior and striker service parts.
Static approximate service geometry only; no functional locking internals."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_front_doors.py').read_text().split("for side,s in")[0])
steel=material('Brushed zinc plated latch steel',(.56,.60,.63,1),.78,.36)
silver=material('Bright passivated striker steel',(.73,.76,.78,1),.82,.28)
case=material('Black reinforced latch case',(.073,.079,.083,1),.08,.48)
seal=material('Black gasket',(.032,.036,.040,1),.02,.78)
press=material('Stamped latch mounting steel',(.37,.43,.46,1),.70,.44)
_base_save=save
def save(n,obs,origin=None):
 _base_save('doorlatch-'+n,obs,origin)
 pos[n]=pos.pop('doorlatch-'+n)
 (OUT/('body-side-doorlatch-'+n+'.glb')).rename(OUT/('body-door-latch-'+n+'.glb'))
def a(s,x,y,z):return (CX+s*x,y,z)
def az(n,r,h,p,mat,N=48):return cyl(n,r,h,p,mat,N,'Z')
def ring(n,ri,ro,h,p,mat):
 q=az(n,ro,h,p,mat);cut(q,az('_bore',ri,h+6,p,mat));return q
def roundpoly(x,y,w,h,r,N=12):
 q=[]
 for xx,yy,t in ((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,pi/2),(x-w/2+r,y-h/2+r,pi),(x+w/2-r,y-h/2+r,3*pi/2)):
  q += [(xx+r*cos(t+pi*j/(2*N)),yy+r*sin(t+pi*j/(2*N))) for j in range(N+1)]
 return q
def plate(n,s,x,y,w,h,r,zfn,lo,hi,mat):
 poly=roundpoly(x,y,w,h,r);N=len(poly);v=[a(s,xx,yy,zfn(xx,yy)+dz) for dz in (lo,hi) for xx,yy in poly]
 return mesh(n,v,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],mat)
Y=460;X=790
# Approximate fore edge of the reconstructed B pillar. This is a presentation
# datum, not a physical adjustment specification.
def pillar_z(x,y):return -1463.6-.25*(x-790)-.071*(y-460)
def flat(x,y):return -1444
BOLT_Y=(440,480); LATCH_MOUNTS=((801,434),(819,434),(810,486))
instances=[]
def own(n,obs,side,g,ex):save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,s,side,p,g,ex,rot=None):instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save(n,obs,(0,0,0))
# Service screws, solid illustrative shanks with recessed drive, not a
# specification for the actual safety-critical fastener.
def screw(n,r,ln,rr,h,mat):
 sh=az(n+'.shank',r,ln,(0,0,0),mat)
 hd=az(n+'.flanged_head',rr,h,(0,0,ln/2+h/2+.1),mat)
 cut(hd,az('_illustrative_drive_recess',2.05,h*.75,(0,0,ln/2+h+.15),case,6))
 return [sh,hd]
shared('striker-screw',screw('striker.mount',3.2,12,5.3,3.0,silver))
shared('latch-screw',screw('latch.mount',2.7,10,4.5,2.3,steel))
shared('striker-washer',[ring('striker.washer',3.7,5.7,.8,(0,0,0),steel)])
shared('latch-washer',[ring('latch.washer',3.2,4.7,.7,(0,0,0),steel)])
# U bar is visible exterior stamped/welded striker component.
# Generic bent bar and mounting plate; no lock engagement simulation.
pts=[(0,-9,-7.6),(0,-9,2)]
pts += [(0,-6+3*cos(pi-(pi/2)*j/12),2+3*sin(pi-(pi/2)*j/12)) for j in range(1,13)]
pts += [(0,6,5)]
pts += [(0,6+3*cos(pi/2-(pi/2)*j/12),2+3*sin(pi/2-(pi/2)*j/12)) for j in range(1,13)]
pts += [(0,9,-7.6)]
shared('striker-bar',[tube('striker.u_bar',pts,2.7,silver,N=24)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 # Thin shaped reinforcement on the pillar; a separate gasket and actual
 # fastener holes. Plane follows the existing model's folded front face.
 for name,lo,hi,mat in [('striker-shim',.65,1.35,seal),('striker-plate',1.6,4.3,silver)]:
  q=plate('striker.'+side+'.'+name,s,X,Y,16,57,5,pillar_z,lo,hi,mat)
  for y in BOLT_Y:cut(q,az('_striker_mount_bore',4.25,30,a(s,X,y,pillar_z(X,y)),steel))
  if name=='striker-plate':
   for yy in (Y-9,Y+9):cut(q,az('_striker_bar_seat',2.94,20,a(s,X,yy,pillar_z(X,yy)),steel))
  own(name+'-'+side,[q],side,'striker',ex(-.025,.025,-.045 if name.endswith('shim') else -.025))
 add('striker-bar','striker-bar',s,side,a(s,X,Y,pillar_z(X,Y)+10.5),'striker',ex(-.045,0,-.015))
 for j,y in enumerate(BOLT_Y):
  top=pillar_z(X,y)+4.3
  # Orient the separate washer against the slanted mounting face.
  rot=[-.071,s*.245,0]
  def along(d):return a(s,X+d*sin(.245),y+d*sin(.071)*cos(.245),top+d*cos(.071)*cos(.245))
  add('striker-washer','striker-washer'+str(j),s,side,along(.65),'striker',ex(-.035,.04,.035),rot)
  add('striker-screw','striker-bolt'+str(j),s,side,along(-4.15),'striker',ex(-.065,.065,.07),rot)
 # Rear edge closing plate in the existing gap between the inner/outer skin.
 q=plate('latch.'+side+'.rear_door_closing_flange',s,810,460,31,75,6,flat,-1.6,0,press)
 for x,y in LATCH_MOUNTS:cut(q,az('_latch_mount_bore',3.3,25,a(s,x,y,-1444),steel))
 # Real open central inspection aperture with no functional engagement shape.
 cut(q,box('_latch_service_aperture',a(s,810,460,-1444),(17,37,15),press,2.0))
 own('edge-flange-'+side,[q],side,'mount',ex(.05,-.08,-.045))
 # External backing/gasket, folded face and an intentionally opaque shell.
 for name,lo,hi,mat in [('case-gasket',.25,1.15,seal),('latch-face',1.35,3.4,steel)]:
  q=plate('latch.'+side+'.'+name,s,810,460,30,72,5,flat,lo,hi,mat)
  for x,y in LATCH_MOUNTS:cut(q,az('_mount_bore',3.3,25,a(s,x,y,-1444),steel))
  cut(q,box('_external_service_opening',a(s,810,460,-1444),(17,37,20),steel,2))
  own(name+'-'+side,[q],side,'latch',ex(.05,.03,.035 if name=='latch-face' else .015))
 q=box('latch.'+side+'.opaque_molded_housing',a(s,810,460,-1438.5),(24,48,3.4),case,1.2)
 # Cosmetic embosses on sealed case, no reproduced security mechanism.
 for x,y in LATCH_MOUNTS:cut(q,az('_case_fastener_clearance',3.3,18,a(s,x,y,-1438),steel))
 ribs=[box('latch.case.molded_rib',a(s,810,yy,-1436.12),(17,1.2,1.0),case,.35) for yy in (447,453,459,465,471)]
 own('housing-'+side,[q,*ribs],side,'latch',ex(.075,.09,.08))
 for j,(x,y) in enumerate(LATCH_MOUNTS):
  add('latch-washer','latch-washer'+str(j),s,side,a(s,x,y,-1446.2),'mount',ex(.03,-.025,-.055),[0,pi,0])
  add('latch-screw','latch-bolt'+str(j),s,side,a(s,x,y,-1441.55),'mount',ex(.06,-.075,-.08),[0,pi,0])
(P/'front_door_latch_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(x=X,y=Y,strikerMountY=BOLT_Y,latchMounts=LATCH_MOUNTS)),indent=2)+'\n')
print('FRONT_DOOR_LATCH_ASSETS',len(pos),'INSTANCES',len(instances))
