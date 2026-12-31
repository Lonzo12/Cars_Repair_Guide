"""Original EXZ10 front door electric actuator exterior and pigtail.
Photo/catalog-informed visual model only (not measured factory geometry).
Opaque module body: no actual lock internals, functional link, circuitry,
pinout, adjustment or bypass procedure."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split("# Shared fasteners")[0])
def save(n,obs,origin=None):
 _base_save('actuator-'+n,obs,origin)
 pos[n]=pos.pop('actuator-'+n)
 (OUT/('body-side-actuator-'+n+'.glb')).rename(OUT/('body-door-actuator-'+n+'.glb'))
blk=material('Actuator case black reinforced polymer',(.045,.05,.056,1),.06,.52)
covermat=material('Actuator satin cover',(.065,.07,.075,1),.10,.40)
steel=material('Yellow zinc actuator support steel',(.53,.50,.33,1),.72,.42)
bright=material('Bright zinc hardware',(.67,.71,.74,1),.78,.33)
nylon=material('Ivory connector nylon',(.80,.79,.72,1),.04,.58)
retainer=material('Connector gray retaining insert',(.33,.35,.36,1),.04,.65)
rubber=material('Matte black pigtail sheath',(.028,.031,.035,1),.02,.78)
gasket=material('Dark gray sealing gasket',(.095,.10,.105,1),.02,.72)
contact=material('Illustrative brass connector contacts',(.68,.56,.24,1),.78,.34)
colors=[material('Generic insulation '+name,color,.02,.55) for name,color in [('red',(.64,.075,.055,1)),('green',(.07,.36,.13,1)),('cream',(.70,.67,.53,1)),('black',(.038,.040,.045,1))]]
Y=455;Z=-1363
MOUNTS=[(490,-1395,785.82),(490,-1320,787.77),(425,-1411,790.47)]
CASE_MOUNTS=[(449,-1395),(466,-1375),(448,-1335)]
# Smooth explicitly rounded asymmetrical tapered silhouette traced as a
# generic outline from the photo, not copied CAD.
raw=[(437,-1401),(433,-1385),(433,-1353),(438,-1337),(445,-1321),(460,-1321),(466,-1336),(473,-1352),(478,-1382),(474,-1398),(463,-1408),(444,-1408)]
def smoothpoly(poly,N=9,f=.24):
 out=[]
 for j,p in enumerate(poly):
  a=poly[(j-1)%len(poly)];b=poly[(j+1)%len(poly)]
  q=(p[0]+f*(a[0]-p[0]),p[1]+f*(a[1]-p[1]));r=(p[0]+f*(b[0]-p[0]),p[1]+f*(b[1]-p[1]))
  for i in range(N+1):
   u=i/N;out.append(((1-u)**2*q[0]+2*(1-u)*u*p[0]+u*u*r[0],(1-u)**2*q[1]+2*(1-u)*u*p[1]+u*u*r[1]))
 return out
outline=smoothpoly(raw)
def profile(s,x,scale,poly=outline):
 return [at(s,x,Y+scale*(y-Y),Z+scale*(z-Z)) for y,z in poly]
def poly_loft(n,s,sections,mat,poly=outline,closed=False,caps=True):
 ps=[profile(s,x,k,poly) for x,k in sections];N=len(ps[0]);fs=[]
 for j in range(len(ps) if closed else len(ps)-1):
  k=(j+1)%len(ps)
  for l in range(N):
   m=(l+1)%N;fs.append((j*N+l,j*N+m,k*N+m,k*N+l))
 if caps and not closed:fs.extend((tuple(reversed(range(N))),tuple(range((len(ps)-1)*N,len(ps)*N))))
 return mesh(n,[p for q in ps for p in q],fs,mat,True)
def ringy(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_through_bore',ri,h+6,p,mat,64));return q
def own(n,obs,side,g,ex):save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,s,side,p,g,ex,rot=None):instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save(n,obs,(0,0,0))
def screw(n,r,l,rh,hh,mat):
 sh=ax(n+'.solid_shank',r,l,(0,0,0),mat)
 hd=ax(n+'.recessed_head',rh,hh,(-l/2-hh/2-.1,0,0),mat)
 for d in ((hh*1.3,rh,.8),(hh*1.3,.8,rh)):
  cut(hd,box('_generic_cross_recess',(-l/2-hh,0,0),d,mat,.10))
 return [sh,hd]
shared('mount-screw',screw('actuator.mount',2.8,17,4.8,2.4,bright))
shared('case-screw',screw('actuator.cover',1.6,10,3.1,1.8,bright))
shared('mount-washer',[ringx('actuator.mount_washer',3.15,5.25,.75,(0,0,0),bright)])
shared('captive-nut',[ringx('actuator.captive_nut',3.1,5.1,3.1,(0,0,0),steel)])
for n,h in [('spacer-short',.65),('spacer-medium',2.35),('spacer-long',5.7)]:
 shared(n,[ringx('actuator.mount_spacer',3.2,4.3,h,(0,0,0),retainer)])
# Cable outlet boot with a real bore and visible molded ribs.
boot=ringz('actuator.pigtail_grommet',2.85,4.8,7,(0,0,0),rubber)
ribs=[ringz('actuator.grommet_rib',2.85,5.4,.8,(0,0,z),rubber) for z in (-2,0,2)]
shared('outlet-boot',[boot,*ribs])
shared('cable-clip',[ringy('actuator.harness_clip',3.0,4.2,5.0,(0,0,0),retainer)])
# A separate generic terminal; no assigned pin function or wiring diagram.
shared('connector-terminal',[box('actuator.connector.generic_contact',(0,0,0),(1.1,1.5,9.2),contact,.17),box('actuator.connector.terminal_retainer',(0,0,3.8),(1.8,2.1,1.1),contact,.18)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s==1 else [0,pi,0]
 # Separate bent support bracket, integrated stamped tabs and true bores.
 bpoly=smoothpoly([(416,-1408),(416,-1381),(428,-1373),(431,-1330),(476,-1309),(500,-1310),(500,-1334),(482,-1344),(482,-1380),(503,-1385),(503,-1408),(470,-1418),(424,-1418)],7,.20)
 q=poly_loft('actuator.'+side+'.support_bracket',s,[(782.0,1),(784.0,1)],steel,bpoly)
 for yy,zz,_ in MOUNTS:cut(q,ax('_bracket_fastener_bore',3.45,25,at(s,783,yy,zz),bright))
 # Large central lightening slot, retained metal perimeter.
 cut(q,box('_bracket_lightening_aperture',at(s,783,455,-1373),(12,23,46),steel,3))
 own('support-'+side,[q],side,'mount',ex(.085,.04,.02))
 # Opaque body/core and separate external cover, watertight molded case
 # profile with a seam. No internal mechanism or a functional lock link.
 q=poly_loft('actuator.'+side+'.opaque_molded_core',s,[(769.5,1.0),(772.5,1.02),(779.0,1.0),(781.5,.94)],blk)
 for yy,zz in CASE_MOUNTS:cut(q,ax('_cover_screw_passage',1.9,27,at(s,775,yy,zz),bright))
 cut(q,az('_rubber_boot_seat',5.65,16,at(s,774,452,-1318),blk))
 own('housing-'+side,[q],side,'case',ex(.075,.035,.035))
 q=poly_loft('actuator.'+side+'.cover_seal',s,[(768.6,.985),(769.2,.985),(769.2,.89),(768.6,.89)],gasket,closed=True,caps=False)
 own('gasket-'+side,[q],side,'case',ex(-.065,-.035,0))
 q=poly_loft('actuator.'+side+'.removable_opaque_cover',s,[(764.6,.88),(766.0,.98),(768.35,1.0)],covermat)
 for yy,zz in CASE_MOUNTS:cut(q,ax('_cover_screw_hole',1.95,28,at(s,766,yy,zz),bright))
 # Fine external ribs and raised rectangular identifier pad; no false OEM label.
 ribs=[box('actuator.cover.molded_rib',at(s,764.12,yy,-1366),(1.0,1.15,27),covermat,.35) for yy in (445,448,451)]
 pad=box('actuator.cover.identifier_pad',at(s,764.05,460,-1354),(1.0,6.5,19),covermat,.5)
 own('cover-'+side,[q,*ribs,pad],side,'case',ex(-.13,.07,-.035))
 for j,(yy,zz) in enumerate(CASE_MOUNTS):
  add('case-screw','case-screw'+str(j),s,side,at(s,769.3,yy,zz),'case',ex(-.17,.08,.035*(j-1)),rx)
 for j,(yy,zz,xx) in enumerate(MOUNTS):
  n,h=[('spacer-short',.65),('spacer-medium',2.35),('spacer-long',5.7)][j]
  add(n,'spacer'+str(j),s,side,at(s,784.18+h/2,yy,zz),'mount',ex(.055,-.03,.025))
  add('mount-washer','washer'+str(j),s,side,at(s,781.35,yy,zz),'mount',ex(-.06,.06,0),rx)
  add('mount-screw','bolt'+str(j),s,side,at(s,789.35,yy,zz),'mount',ex(-.11,.07,.025),rx)
  add('captive-nut','nut'+str(j),s,side,at(s,xx+4.7,yy,zz),'mount',ex(.095,-.065,.04),rx)
 # Cable exit at the forward end: round boot and curved black sheath. Static
 # externally visible pigtail shape, neither harness routing nor pinout verified.
 add('outlet-boot','outlet-boot',s,side,at(s,774,452,-1317.0),'harness',ex(.025,-.055,.025))
 points=[(774,452,-1320.4),(774,452,-1310),(773,454,-1304),(771,462,-1297),(769,477,-1290),(769,492,-1290),(769,508,-1290),(769,518,-1297),(768,525,-1310),(768,527,-1325),(768,527,-1338),(768,523,-1347)]
 # Rounded quadratic bends retain the same endpoints and run through the
 # straight region of the clip, avoiding polygonal cable kinks.
 soft=[points[0]]
 for j in range(1,len(points)-1):
  a,b,c=points[j-1:j+2];f=.32
  q=tuple(b[k]+f*(a[k]-b[k]) for k in range(3));r=tuple(b[k]+f*(c[k]-b[k]) for k in range(3))
  for i in range(11):
   u=i/10;soft.append(tuple((1-u)**2*q[k]+2*(1-u)*u*b[k]+u*u*r[k] for k in range(3)))
 soft.append(points[-1])
 pts=[at(s,*p) for p in soft]
 own('pigtail-'+side,[tube('actuator.'+side+'.pigtail_sheath',pts,2.55,rubber,N=24)],side,'harness',ex(-.08,.11,.02))
 add('cable-clip','cable-clip',s,side,at(s,769,491,-1290),'harness',ex(-.045,.10,.04))
 # Separate off-white connector; open shroud, rear shell and retainer.
 # Position is illustrative and contacts are visually generic.
 CXN=768;CYN=521;CZN=-1366
 q=box('actuator.'+side+'.connector_shroud',at(s,CXN,CYN,CZN),(13.5,16.5,19.8),nylon,1.5)
 cut(q,box('_actual_shroud_cavity',at(s,CXN,CYN,CZN-5.4),(10.5,13,19.2),nylon,.9))
 # Rear has four genuine passages. Positions deliberately generic, no pinout.
 for dx,dy in [(-2.6,-3.0),(-2.6,3.0),(2.6,-3.0),(2.6,3.0)]:
  cut(q,box('_connector_terminal_passage',at(s,CXN+dx,CYN+dy,CZN+8),(2.45,2.6,16),nylon,.2))
 key=box('actuator.connector.external_latch_tab',at(s,CXN,CYN+8.9,CZN-1.5),(6.2,2.0,10),nylon,.5)
 own('connector-shell-'+side,[q,key],side,'connector',ex(-.095,.12,-.07))
 q=box('actuator.'+side+'.rear_wire_retainer',at(s,CXN,CYN,-1354.4),(12.2,15.2,2.7),retainer,.55)
 slots=[(-2.6,-3.0),(-2.6,3.0),(2.6,-3.0),(2.6,3.0)]
 for dx,dy in slots:cut(q,box('_retainer_wire_hole',at(s,CXN+dx,CYN+dy,-1354.4),(2.6,2.8,8),retainer,.25))
 own('connector-retainer-'+side,[q],side,'connector',ex(.035,.08,.07))
 for j,(dx,dy) in enumerate(slots):
  add('connector-terminal','terminal'+str(j),s,side,at(s,CXN+dx,CYN+dy,-1365.8),'connector',ex(-.11,.07,-.14-.012*j))
  # A few colored exposed wire ends near the connector, purely visual.
  pp=[at(s,CXN+dx*.45,523+dy*.42,-1348.9),at(s,CXN+dx*.8,522+dy*.75,-1351.0),at(s,CXN+dx,CYN+dy,-1353.0)]
  own('wire'+str(j)+'-'+side,[tube('actuator.'+side+'.generic_wire_end_'+str(j),pp,.52,colors[j],N=16)],side,'harness',ex(-.08,.09+.012*j,.07))
(P/'front_lock_actuator_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(y=Y,z=Z,mounts=MOUNTS,coverMounts=CASE_MOUNTS,connector=[CXN,CYN,CZN])),indent=2)+'\n')
print('FRONT_LOCK_ACTUATOR_ASSETS',len(pos),'INSTANCES',len(instances))
