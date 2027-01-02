"""Original educational models: Toyota Raum EXZ10 740220D / 840978A,
same-generation ashtray photo and OEM 85500-12240 product photographs.
The aggregate references label only their non-duplicated housing/tray portions.
No measured CAD, thermoelectric circuit, operational travel or exact fit claim.
"""
from pathlib import Path
import math,json,bpy,bmesh
from mathutils import Vector
P=Path(__file__).resolve().parent
src=(P/'build_lower_instrument_trim.py').read_text().split('assets={}')[0]
exec(src.replace('body-lower-instrument-trim-','body-ash-lighter-'))
steel2=mat('Ash receiver galvanized shell',(.49,.51,.53),.77,.34)
traymat=mat('Dark pressed ash tray',(.085,.09,.092),.62,.55)
trim=mat('Medium grey ashtray face',(.18,.19,.205),0,.74)
tex(trim,165,(.42,.43,.44))
bright=mat('Polished socket stainless shell',(.65,.68,.70),.89,.24)
contact=mat('Socket rear insulated terminal block',(.047,.051,.055),0,.55)
lensmat=mat('Pale blue translucent indicator polymer',(.48,.68,.78),0,.35)
lensmat.node_tree.nodes.get('Principled BSDF').inputs['Transmission Weight'].default_value=.18
element=mat('Dark heater face, visual only',(.08,.072,.065),.65,.5)
assets={};instances=[]
def add(n,objs,ref,ru,en,origin,group,ex):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 instances.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=ex))
# Ashtray face follows B163's actual aperture; rounded and slightly convex.
ax,as_=45,-42
A=surface(ax,as_); ay,az=float(A.y),float(A.z)
def shrink(L,c,f):return [tuple(c[k]+(p[k]-c[k])*f for k in (0,1)) for p in L]
face=solid('ashtray.curved_med_gray_pull_face',rr(ax,as_,103,46,6),[],-3.6,2.9,trim,5)
# Rear mounting ears, kept as separated molded features with real holes.
# The inner face shape follows the donor tray handle; the OEM fasteners
# are mounted from behind, in approximate positions.
ears=[]
for x in (ax-36,ax+36):
 e=box('ashtray.face_rear_mount_ear',(x,ay-7,az+10.9),(15,10,10.8),trim,.75)
 cut(e,cyl('_screw_bore',1.9,16,(x,ay-7,az+10.9),steel2,'Z',32))
 ears.append(e)
add('door',[face,*ears],'74112-44010-B4','Лицевая крышка пепельницы с ручкой','Door, front ash receptacle',(ax,ay,az),'ashtray',[0,0,-.17])
# Sheet-metal receiver: true inverted U with folded side guides and rear
# contour; front edge sits behind the fascia. Three pierced top points.
# It represents the fixed portion of 74110E; the nested tray is separate.
z0,z1=az+29,az+122
X=ax; Y=ay+15
prof=[(-52,-11),(-52,15),(-49,18),(49,18),(52,15),(52,-11),(47,-11),(47,-8),(49.7,-8),(49.7,14),(48,15.7),(-48,15.7),(-49.7,14),(-49.7,-8),(-47,-8),(-47,-11)]
shell=sweep('ashtray.receiver_open_folded_steel_shell',[(X,Y,z0),(X,Y,z1)],prof,steel2)
mounts=[(ax-10,z0+18),(ax+35,z0+18),(ax,z1-18)]
for x,z in mounts:cut(shell,cyl('_true_mount_hole',2.8,22,(x,Y+18,z),steel2,'Y',32))
# Rear stop plate across the upper lip, two open underside guide flanges.
stop=box('ashtray.receiver_rear_stop',(ax,Y+5,z1+1.7),(97,16,3),steel2,.6)
# A visible pressed-in retention opening near back, in the rear stop.
cut(stop,cyl('_stop_opening',3.8,10,(ax,Y+5,z1+1.7),steel2,'Z',32))
add('receiver',[shell,stop],'74110-46010-B1','Неподвижный металлический корпус пепельницы (часть узла)','Fixed receiver portion of front ash receptacle assembly',(ax,Y,(z0+z1)/2),'ashtray',[0,.11,.03])
# The tray open at the top, single manifold formed shell with rim and
# sealed floor. Rounded tapered walls and comb-style front ledge.
def ring(x0,x1,z0,z1,r,N=8):
 out=[]
 for x,z,a in [(x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)]:
  for k in range(N+1):
   t=math.radians(a+90*k/N);out.append((x+r*math.cos(t),z+r*math.sin(t)))
 return out
def trayloft():
 front=az+15;back=z1-7
 pr=[(ay-15,ax-40,ax+40,front+5,back-5,6),
 (ay-12,ax-41,ax+41,front+4,back-4,6),
 (ay+7,ax-44,ax+44,front+1,back-1,7),
 (ay+10,ax-46,ax+46,front,back,7),
 (ay+12,ax-46,ax+46,front,back,7),
 (ay+12,ax-43,ax+43,front+3,back-3,5),
 (ay+8,ax-41,ax+41,front+4,back-4,5),
 (ay-10,ax-37,ax+37,front+8,back-8,4)]
 v=[];f=[]
 for y,x0,x1,za,zb,r in pr:
  r=ring(x0,x1,za,zb,r);N=len(r);v.extend((x,y,z) for x,z in r)
 for j in range(len(pr)-1):
  for k in range(N):l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 f.extend([tuple(reversed(range(N))),tuple(range((len(pr)-1)*N,len(pr)*N))])
 return mesh('ashtray.open_tapered_drawer_with_rolled_rim',v,f,traymat,True)
tray=trayloft()
for x in (ax-36,ax+36):cut(tray,cyl('_tray_front_screw_access',3.45,22,(x,ay-7,az+23),steel2,'Z',48))
# Comb ledge seen in drawing and donor; actual gaps between individual ridges.
ledge=box('ashtray.front_rest_strip',(ax,ay+8,az+27),(73,3,6),traymat,.6)
teeth=[box('ashtray.integral_ledge_rib_%02d'%i,(ax-32+i*5.8,ay+11,az+27),(2.5,2.5,5),steel2,.35) for i in range(12)]
add('tray',[tray,ledge,*teeth],'74102-44010-B4','Выдвижной лоток пепельницы с открытой чашей (часть узла)','Drawer portion of front ash receptacle assembly',(ax,ay,az+65),'ashtray',[0,0,-.10])
# Individual fasteners, true cross head recess and tapered screw tip.
# Their indicative shapes are not thread specifications.
def screw(n,d,l,head,h):
 K=48;pitch=.85 if d>4 else .65;N=round(l/pitch*16);vv=[];ff=[]
 for j in range(N+1):
  y=-l+l*j/N;fade=min(1,j/6,(N-j)/6)
  taper=.6+.4*min(1,j/12)
  for k in range(K):
   ang=2*math.pi*k/K;phase=((y+l)/pitch-k/K)%1
   ridge=max(0,1-abs(phase-.5)/.32)
   rad=taper*(d/2-.23*fade*(1-ridge));vv.append((rad*math.cos(ang),y,rad*math.sin(ang)))
 for j in range(N):
  for k in range(K):
   m=(k+1)%K;ff.append((j*K+k,j*K+m,(j+1)*K+m,(j+1)*K+k))
 ff.extend([tuple(reversed(range(K))),tuple(range(N*K,(N+1)*K))])
 out=[mesh(n+'.illustrative_helical_thread',vv,ff,zinc,True)]
 q=cyl(n+'.head',head/2,h,(0,h/2+.1,0),zinc,'Y',48)
 for a,b in ((head*.65,head*.18),(head*.18,head*.65)):
  cut(q,box('_cross_recess',(0,h*.82+.1,0),(a,h*.7,b),zinc))
 out.append(q);return out
def fast(n,ref,ru,en,objs,locs):
 save(n,objs,(0,0,0));assets[n]=dict(ref=ref,ru=ru,en=en)
 for i,(x,y,z,r) in enumerate(locs,1):
  instances.append(dict(id=f'{n}-{i}',asset=n,p=[(x+CX)/1000,y/1000,z/1000],r=r,group='fasteners',ex=[0,.07,0]))
# Top screws face upward; their shanks are shorter than the receiver depth.
fast('receiver-screw','93567-55016','Винт крепления металлического корпуса пепельницы','Ash receptacle mounting screw',screw('receiver_screw',4.6,12,9,2.6),[(x,Y+18.25,z,[0,0,0]) for x,z in mounts])
# Face screws along Z (heads at rear); shaft enters the aligned bores.
fast('door-screw','90164-30007','Винт крепления лицевой крышки пепельницы','Ash tray front door screw',screw('door_screw',3.1,9,6.2,2.1),[(x,ay-7,az+23.3,[math.pi/2,0,0]) for x in (ax-36,ax+36)])
# Lighter components in the true B163 aperture. Construct round parts in
# a local tangent frame rather than using the unfolded ellipse.
L=surface(-89,-42);axis=normal(-89,-42).normalized();u=(Vector((1,0,0))-axis*axis.x).normalized();v=axis.cross(u).normalized()
if v.y<0:v=-v
# All z in the following profile is distance outward along the socket axis.
def LP(x,y,z):return tuple(L+u*x+v*y+axis*z)
def revolve(n,profile,m,N=64,arc=360,start=0):
 # Closed radial/axial section or solid axis capped by two single vertices.
 verts=[];loops=[]
 for r,z in profile:
  if not r:
   loops.append([len(verts)]);verts.append(LP(0,0,z))
  else:
   ring=[]
   for i in range(N+(arc<360)):
    a=math.radians(start+arc*i/N);ring.append(len(verts));verts.append(LP(r*math.cos(a),r*math.sin(a),z))
   loops.append(ring)
 faces=[]
 close=all(len(s)>1 for s in loops)
 pairs=list(zip(loops,loops[1:]))+([(loops[-1],loops[0])] if close else [])
 for a,b in pairs:
  for k in range(N):
   j=(k+1)%len(a) if len(a)>1 else 0;l=(k+1)%len(b) if len(b)>1 else 0
   if len(a)==1:faces.append((a[0],b[l],b[k]))
   elif len(b)==1:faces.append((a[k],a[j],b[0]))
   else:faces.append((a[k],a[j],b[l],b[k]))
 if arc<360:
  assert close
  faces.extend([tuple(s[0] for s in loops),tuple(s[-1] for s in reversed(loops))])
 return mesh(n,verts,faces,m,True)
def localbox(n,x,y,z,s,m,bevel=.4):
 q=box(n,(0,0,0),s,m,bevel)
 # transform boxes into the socket tangent frame, preserving dimensions.
 for vv in q.data.vertices:
  a,b,c=vv.co;vv.co=B(LP(x+a*1000,y+c*1000,z-b*1000))
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
 return q
# Old bezel lies from -27 to -21.9; steel lip has shallow clearance in
# front and a reduced throat through it. Rear body expands behind the trim.
socket=revolve('lighter.steel_socket_hollow_open_front',[(0,-67),(7.2,-67),(9.25,-64),(9.25,-32),(7.7,-28),(7.7,-22.5),(10.0,-20.8),(10.0,-19),(8.1,-18.5),(6.5,-20),(6.5,-29),(7.55,-33),(7.55,-60),(0,-60)],bright)
# Side openings are actual cutouts in the body behind the front lens.
for x in (-9,9):
 cut(socket,localbox('_side_window',x,0,-49,(7,7,10),bright,.5))
rear=revolve('lighter.socket_insulating_rear_end',[(0,-71),(7.2,-71),(8.1,-69),(8.1,-67.2),(0,-67.2)],contact)
term=localbox('lighter.external_blade_terminal',0,0,-74.9,(4.4,.9,7),bright,.3)
# Label the aggregate reference for the socket portion only; insert below.
add('socket',[socket,rear,term],'85500-12240','Металлическое гнездо прикуривателя (часть узла)','Socket portion of cigarette lighter assembly',tuple(L-axis*45),'lighter',[-.08,.05,0])
# Indicator lens: pale open ring and tangential light guide, matching
# OEM photo. Socket body passes through with actual annular clearance.
lens=revolve('lighter_indicator.open_annular_light_guide',[(9.7,-42),(13.6,-42),(14.2,-40),(14.2,-34),(13.0,-31),(9.7,-31)],lensmat)
guide=localbox('lighter_indicator.rectangular_light_guide',0,17.3,-40,(9,5,9),lensmat,1)
add('lens',[lens,guide],'85533-26010','Световод индикатора прикуривателя с открытым кольцом','Lens, cigarette lighter indicator',tuple(L-axis*36),'lighter',[0,.08,-.03])
# Rear C-shaped protective carrier with open throat and external plug shell.
# The diagram and actual photo are shape references, not wiring data.
cover=revolve('lighter_cover.open_C_shaped_protector',[(14.7,-51),(17,-51),(17,-42.4),(14.7,-42.4)],contact,64,248,-214)
plug=localbox('lighter_cover.external_open_connector_housing',0,18.6,-56,(13,9,18),contact,.7)
cut(plug,localbox('_open_connector_mouth',0,18.6,-64.5,(9,5.5,8),contact,.4))
add('cover',[cover,plug],'85513-12020','Защитный корпус и кожух разъёма прикуривателя','Cover, cigarette lighter',tuple(L-axis*47),'lighter',[.10,.06,.04])
# Removable knob and heating-element face. Solid lathed knob, metal cup,
# visual dark spiral inside a genuine recess; no electrical spec/simulation.
knob=revolve('lighter_insert.round_grip',[(0,-19),(6.05,-19),(6.05,-15),(7.7,-13),(8.3,-11),(8.6,-8),(8.4,-6.5),(6.9,-5.8),(0,-5.8)],black)
cup=revolve('lighter_insert.stainless_element_cup',[(0,-56),(4.5,-56),(5.9,-54.4),(6.0,-52),(5.9,-32),(5.8,-27),(6,-23),(6,-19.3),(0,-19.3)],bright)
# Decorative spiral on the distal recessed visual element surface:
# tiny non-contiguous geometry avoids false electrical claims. It is
# carried slightly behind the center disc to remain individually visible.
disc=revolve('lighter_insert.dark_element_face',[(0,-57.6),(5.3,-57.6),(5.3,-56.3),(0,-56.3)],element)
# Low-relief original pictogram (simple cigarette silhouette, not texture).
markmat=mat('Moulded grip symbol',(.076,.08,.086),0,.6)
symbols=[localbox('lighter_insert.cigarette_pictogram',0,-1.8,-5.55,(8.2,1.1,.3),markmat,.1),
 localbox('lighter_insert.filter_mark',3.5,-1.8,-5.25,(1.1,1.4,.23),markmat,.08)]
# Two curves of raised smoke, shallow on the knob face.
def tube_strip(n,pts,r,m):
 vv=[];ff=[];N=8
 for k,(x,y,z) in enumerate(pts):
  a=Vector(pts[max(0,k-1)]);b=Vector(pts[min(len(pts)-1,k+1)]);t=(b-a).normalized();normal2=Vector((-t.y,t.x,0)).normalized()
  for j in range(N):
   a=2*math.pi*j/N;w=Vector((x,y,z))+r*(math.cos(a)*normal2+math.sin(a)*Vector((0,0,1)));vv.append(LP(*w))
 for k in range(len(pts)-1):
  for j in range(N):l=(j+1)%N;ff.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 ff.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))]);return mesh(n,vv,ff,m,True)
symbols.append(tube_strip('lighter_insert.smoke_relief',[(-2.2+1.0*math.sin(i*.42),-.2+i*.44,-5.30) for i in range(11)],.23,markmat))
spiral=tube_strip('lighter_insert.visual_spiral',[((.8+i*.031)*math.cos(i*.16),(.8+i*.031)*math.sin(i*.16),-57.90) for i in range(125)],.16,bright)
add('element',[knob,cup,disc,spiral,*symbols],'85520-28010','Съёмная ручка и нагревательный элемент прикуривателя','Knob and element assembly, cigarette lighter',tuple(L-axis*32),'lighter',[0,0,-.12])
(P/'ash_lighter_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,ashCenter=[ax,ay,az],lighterCenter=list(L),lighterAxis=list(axis),lighterU=list(u),lighterV=list(v),mounts=mounts),ensure_ascii=False,indent=2)+'\n')
print('ASH_LIGHTER_ASSETS',len(assets),len(instances))
