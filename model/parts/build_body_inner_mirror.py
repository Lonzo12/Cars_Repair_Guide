"""Toyota Raum EXZ10 interior day/night mirror, EPC 871255-A.
Original educational approximation from photos of removed assembly.
Common-datum glass, housing, pivot, spring plate and fasteners."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_headlining.py').read_text().split("q=sheet('headlining")[0])
from math import sqrt
plastic=material('Light bluish gray molded mirror housing',(.51,.53,.55,1),.015,.67)
dark=material('Dark charcoal textured mirror tab',(.065,.073,.084,1),.03,.69)
backmat=material('Black molded internal mirror carrier',(.14,.15,.16,1),.02,.72)
silver=material('Polished prismatic mirror rear silvering',(.81,.87,.91,1),.99,.055)
gasket=material('Gray resilient mirror glazing edge',(.23,.25,.26,1),.02,.86)
steel=material('Stamped plated steel bracket and spring',(.56,.60,.64,1),.8,.36)
gold=material('Zinc chromated mounting screw',(.66,.58,.40,1),.77,.42)
instances=[];assets={};probes=[]
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,0,-.10),visible=True):
 save(n,obs,origin)
 (OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-inner-mirror-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex,visible)
def inst(n,asset,p,group,ex=(0,0,-.10),visible=True):
 instances.append(dict(id=n,asset=asset,p=[round(x,9) for x in p],r=[0,0,0],ex=list(ex),group=group,visible=visible))
def cap(n,r,h,p,mat,N=64):
 return cyl(n,r,h,p,mat,N=N)
def zcyl(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N=N,axis='Z');bpy.context.view_layer.update();return o
def xcyl(n,r,h,p,mat,N=48):
 o=cyl(n,r,h,p,mat,N=N);o.rotation_euler.y=pi/2;bpy.context.view_layer.update();return o
Y=1028;Z=-1092;BALLY=1038;BALLZ=-1066
ref='87810-12270-B7 / B0 (в составе)'
# Rounded rectangular parallel rings; front (rearwards) broad and back
# tapered. The open front and actual inner volume are not painted planes.
def outline(w,h,r,N=16):
 out=[]
 for cx,cy,start in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,pi/2),(-w/2+r,-h/2+r,pi),(w/2-r,-h/2+r,3*pi/2)]:
  for j in range(N):
   a=start+pi/2*j/N
   out.append((cx+r*cos(a),cy+r*sin(a)))
 return out
def ringloft(n,rings,mat,closed=False,ends=True,slopes=None):
 vs=[];fs=[]
 for j,(z,w,h,r) in enumerate(rings):
  for a,b in outline(w,h,r):
   vs.append((CX+a,Y+b,z+(slopes[j]*b if slopes else 0)))
 N=len(vs)//len(rings)
 for j in range(len(rings) if closed else len(rings)-1):
  k=(j+1)%len(rings)
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 if ends and not closed:fs.extend([tuple(reversed(range(N))),tuple(range((len(rings)-1)*N,len(rings)*N))])
 return mesh(n,vs,fs,mat,True)
# Closed rear wall and continuous front boundary around an open cavity.
outer=[(-1092,236,65,18),(-1089,240,66,19),(-1080,237,64,19),(-1073,227,57,17.5),(-1067,207,47,16)]
inner=[(-1072,201,42,14.5),(-1077,219,51,16),(-1082,230,58,18),(-1092,230,59,17.2)]
# Use two caps at back (outer and inner) and bridge front rim.
vs=[];fs=[];N=64
for z,w,h,r in outer+inner:
 for a,b in outline(w,h,r):vs.append((CX+a,Y+b,z))
for start,end in ((0,len(outer)-1),(len(outer),len(outer)+len(inner)-1)):
 for j in range(start,end):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
for i in range(N):k=(i+1)%N;a=(len(outer)+len(inner)-1)*N;fs.append((i,k,a+k,a+i))
fs.extend([tuple(range((len(outer)-1)*N,len(outer)*N)),tuple(reversed(range(len(outer)*N,(len(outer)+1)*N)))])
housing=mesh('inner-mirror.tapered_solid_shell_open_face',vs,fs,plastic,True)
# Real round joint aperture in the back and bottom lever slot.
bpy.context.view_layer.objects.active=housing
md=housing.modifiers.new('Triangulate molded shell','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=md.name)
cut(housing,zcyl('_ball_socket_opening',13.9,30,(CX,BALLY,-1069),steel))
cut(housing,box('_day_night_lever_slot',(CX,Y-31,-1083),(22,17,15),dark,1.2))
# Preserve flat rear and inner planes, with rounded perimeter normals.
for f in housing.data.polygons:
 zs=[-1000*housing.data.vertices[i].co.y for i in f.vertices]
 if max(zs)-min(zs)<.01:f.use_smooth=False
finish('housing',[housing],ref,'Корпус салонного зеркала с полостью','Tapered hollow inside mirror housing','mirror',ex=(0,0,.10))
# Glass actual finite wedge section, reflective surface oriented toward cabin.
glass=ringloft('inner-mirror.polished_prismatic_glass',[(-1093.25,227.5,55.3,16.2),(-1088.1,227.0,54.8,16.0)],silver,slopes=[.021,0])
finish('glass',[glass],ref,'Призматическое стекло салонного зеркала','Prismatic day/night mirror glass','mirror',ex=(0,.045,-.20))
# Finite annular soft edge of glass not a duplicate solid pane.
seal=ringloft('inner-mirror.glass_edge_open_ring',[(-1091.7,229.45,58.35,17.0),(-1088.7,229.25,58.1,16.9),(-1088.7,228.2,56.0,16.3),(-1091.7,228.2,56.0,16.3)],gasket,closed=True,ends=False)
finish('glass-edge',[seal],ref,'Упругая окантовка зеркального элемента','Open mirror glazing edge','mirror',ex=(.085,.02,-.16))
# Educational internal support behind mirror. A real thick plate with two
# oval reliefs and central pivot lever passage; not an asserted OEM design.
carrier=ringloft('inner-mirror.carrier_backup_plate',[(-1087.1,223,50.2,15),(-1084.7,223,50.2,15)],backmat)
for x in (CX-75,CX+75):cut(carrier,zcyl('_carrier_relief',5,9,(x,Y,-1085.5),plastic))
cut(carrier,box('_lever_carrier_slot',(CX,Y-22,-1085.3),(24,12,10),dark,2))
finish('carrier',[carrier],ref,'Внутренняя опорная пластина зеркала (условно)','Illustrative internal mirror carrier','mirror',ex=(.065,.07,-.12))
# Back ball socket with a genuine spherical clearance and front-facing
# entry for ball stem. Integral external housing flange.
def zring(n,profile,mat,N=64):
 vs=[(CX+r*cos(2*pi*i/N),BALLY+r*sin(2*pi*i/N),BALLZ+z) for z,r in profile for i in range(N)]
 fs=[]
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(N):l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 return mesh(n,vs,fs,mat,True)
# 8.6 mm ball; inner saddle follows radius 9.25 mm.
zs=[-8.1,-6.,-3.,0,3.,6.1]
outer=[(-8.1,12.7),(-6.,13.3),(-3.,12.1),(0,12.1),(3.,11.6),(6.1,9.7)]
inside=[(z,sqrt(9.35**2-z*z)) for z in reversed(zs)]
socket=zring('inner-mirror.open_ball_saddle',outer+inside,backmat)
finish('ball-socket',[socket],ref,'Шаровая опора корпуса зеркала (условно)','Illustrative open ball socket','pivot',ex=(.06,.04,.12))
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.0086,location=B((CX,BALLY,BALLZ)));ball=bpy.context.object;ball.name='inner-mirror.adjustment_ball';ball.data.materials.append(steel)
for f in ball.data.polygons:f.use_smooth=True
stud=zcyl('inner-mirror.ball_stud',3.2,13.2,(CX,BALLY,-1053.6),steel)
finish('ball-stud',[ball,stud],ref,'Шарнирный палец с шаром','Ball pivot and integral stud','pivot',ex=(0,.07,.14))
# Lever tab, molded ribbed thumb piece, a pivot boss with an actual bore,
# a separate cross-pin and detent leaf (simplified, not claimed as OEM).
lever=box('inner-mirror.day_night_thumb_tab',(CX,Y-38,-1083),(16.6,18,6),dark,2)
pivot=xcyl('inner-mirror.lever_boss',4.15,17.5,(CX,Y-23.5,-1083),dark)
cut(pivot,xcyl('_lever_pivot_bore',2.1,26,(CX,Y-23.5,-1083),steel))
for j in range(4):
 # Raised thumb ribs along rearward face.
 z=-1086.5; y=Y-44+j*3.0
 # genuine ridges constrained to the exposed thumb tab.
 # keep tiny clearance from frame when lever is at rest.
 rib=box('inner-mirror.lever_thumb_rib',(CX,y,z-0.25),(12.8,1.1,1),dark,.25)
 if j==0:ribs=[]
 ribs.append(rib)
finish('day-night-lever',[lever,pivot]+ribs,ref,'Рычажок переключения день/ночь','Day/night anti-glare lever','lever',ex=(0,-.15,-.07))
pin=xcyl('inner-mirror.lever_cross_pin',1.8,21,(CX,Y-23.5,-1083),steel)
finish('lever-pin',[pin],ref,'Ось рычажка зеркала','Day/night lever pivot pin','lever',ex=(.09,-.08,.01))
# Spring-like internal detent, formed strip not an asserted factory design.
def strip(n,points,width,thick,mat):
 vs=[];fs=[]
 for y,z in points:
  for dx,dy in [(-width/2,-thick/2),(width/2,-thick/2),(width/2,thick/2),(-width/2,thick/2)]:vs.append((CX+dx,y+dy,z))
 for j in range(len(points)-1):
  for k in range(4):l=(k+1)%4;fs.append((j*4+k,j*4+l,(j+1)*4+l,(j+1)*4+k))
 fs.extend([(0,3,2,1),tuple(range((len(points)-1)*4,len(points)*4))])
 return mesh(n,vs,fs,mat)
detent=strip('inner-mirror.formed_detent_leaf',[(Y-18,-1082.0),(Y-18,-1079.5),(Y-15.6,-1077.5),(Y-15.6,-1075.0)],9.5,.8,steel)
finish('lever-detent',[detent],ref,'Условная пружинная пластина рычажка','Illustrative lever detent spring','lever',ex=(-.07,-.04,.09))
# Roof mount / arm. The actual removed assembly has a broad open mount
# tray, a tapered arm with shallow recessed ribbed back, separate spring
# plate and two cross-recess screws. Local height is derived from headliner.
MZ=-1138;MY=inner_y(CX,MZ);plateY=MY-3.2
base=box('inner-mirror.stay_open_mount_tray',(CX,plateY-5,MZ),(46,10,56),plastic,4)
cut(base,box('_actual_recess_in_tray',(CX,plateY-1.6,MZ),(35.2,7.0,43.5),plastic,2))
for dx in (-12,12):cut(base,cap('_actual_screw_passage',3.7,24,(CX+dx,plateY-5,MZ),gold))
# Sloping molded arm, broad proximal profile and narrow rounded distal
# pivot-stud end. Swept rounded rectangular cross-section in Y/Z.
def arm(n,sections):
 vs=[];fs=[];N=64
 pts=[Vector((CX,y,z)) for y,z,w,h in sections]
 for j,(y,z,w,h) in enumerate(sections):
  tangent=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  across=Vector((1,0,0));normal=tangent.cross(across).normalized()
  for u,v in outline(w,h,min(4,h*.35)):
   vs.append(tuple(pts[j]+u*across+v*normal))
 for j in range(len(sections)-1):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(sections)-1)*N,len(sections)*N))])
 return mesh(n,vs,fs,plastic,True)
armbody=arm('inner-mirror.tapered_integral_stay',[(plateY-7,-1114,33,12),(plateY-14,-1107,31,12),(1091,-1092,25,12),(1069,-1064,21,13),(1051,-1047,17,15),(1042,-1045,15,13),(1038,-1047,13,11)])
# Real stud receiver at distal end.
cut(armbody,zcyl('_stud_receiving_bore',3.55,23,(CX,BALLY,-1050.0),steel))
# Open tapered recess on the visible back of the stay as in removed-part photo.
# The cutter follows the arm slope and leaves a continuous floor.
pocket=arm('_actual_tapered_molded_stay_recess',[(plateY-13,-1104.3,20.5,7.8),(1095,-1087.7,18.5,7.8),(1073,-1059.8,14.3,8.5),(1058,-1047.8,8.5,7.7)])
cut(armbody,pocket)
finish('stay',[base,armbody],ref,'Кронштейн салонного зеркала с монтажным лотком','Tapered inner mirror stay with pierced mount tray','mount',ex=(-.05,.10,.09))
# OEM 74372-30030: flat pierced stamped plate + two hooked edge fingers.
plate=box('inner-mirror.spring_plate',(CX,plateY+.4,MZ),(33.8,1.6,40.5),steel,1.5)
for dx in (-12,12):cut(plate,cap('_real_spring_plate_bore',3.7,8,(CX+dx,plateY+.4,MZ),gold))
obs=[plate]
for dx in (-10,10):
 # bent spring fingers leading under tray lip; short formed metal tabs
 obs += [box('inner-mirror.spring_bent_tab',(CX+dx,plateY-.8,MZ-18),(7.5,2.5,4.4),steel,.5),box('inner-mirror.spring_hook_tip',(CX+dx,plateY-2.3,MZ-19.4),(7.5,2.8,2.2),steel,.35)]
finish('spring-plate',obs,'74372-30030','Пружинная монтажная пластина зеркала с двумя отверстиями','Inner mirror stamped spring plate','mount',ex=(.06,.11,-.02))
# Separate rounded trim cover snaps around tray, open top and actual neck
# notch at the forward edge. Dark shallow central inset reflects photo.
cover=box('inner-mirror.stay_cover_open_shell',(CX,plateY-13.0,MZ),(53.6,13,63.6),plastic,4)
cut(cover,box('_cover_hollow',(CX,plateY-8.0,MZ),(48.3,14,58.3),plastic,3))
cut(cover,box('_cover_stay_exit',(CX,plateY-13.8,MZ+25),(37,20,24),plastic,2.5))
# Dark inset separate element integral to cover model, not purported electronics.
cut(cover,box('_cover_inset_recess',(CX,plateY-19.2,MZ-5),(28,3.2,31),plastic,3))
inset=box('inner-mirror.cover_dark_insert',(CX,plateY-19.35,MZ-5),(27.2,2.5,30.2),dark,2.5)
finish('stay-cover',[cover,inset],'87834-16010-B1','Крышка кронштейна салонного зеркала','Inner mirror stay trim cover','mount',ex=(0,-.15,-.09))
# Reusable 90154-50005 cross-recess screw, actual opening and helix.
head=cap('inner-mirror.screw.pan_head',4.65,2.7,(0,-1.35,0),gold)
for d in ((6.2,1.6,1.2),(1.2,1.6,6.2)):cut(head,box('_actual_cross_recess',(0,-2.72,0),d,gold,.11))
shank=cap('inner-mirror.screw.shank',2.25,15,(0,7.5,0),gold)
vs=[];fs=[];N=220
for j in range(N+1):
 t=j/N;a=2*pi*10*t;y=.5+14*t
 for dr,dy in [(0,-.36),(.42,0),(0,.35)]:vs.append(((2.25+dr)*cos(a),y+dy,(2.25+dr)*sin(a)))
for j in range(N):
 for i in range(3):k=(i+1)%3;fs.append((j*3+i,j*3+k,(j+1)*3+k,(j+1)*3+i))
fs.extend([(0,2,1),(3*N,3*N+1,3*N+2)])
finish('mount-screw',[head,shank,mesh('inner-mirror.screw.helical_thread',vs,fs,gold,True)],'90154-50005','Крестовой винт крепления салонного зеркала','Inner mirror stay cross-recess screw',origin=(0,0,0))
for j,dx in enumerate((-12,12),1):
 inst('mount-screw-'+str(j),'mount-screw',[(CX+dx)*.001,(plateY-10.2)*.001,MZ*.001],'mount',(dx*.007,-.11,-.04),False)
 probes.append(dict(p=[CX+dx,plateY,MZ],kind='mount'))
(P/'body_inner_mirror_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,probes=probes,datum=dict(cx=CX,y=Y,z=Z,ballY=BALLY,ballZ=BALLZ,mountY=plateY,mountZ=MZ)),ensure_ascii=False,indent=2)+'\n')
print('INNER_MIRROR_ASSETS',len(assets),'PHYSICAL',len(instances))
