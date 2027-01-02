"""Original Toyota Raum EXZ10 instrument panel registers (550247-A).
Three catalog assemblies are represented by shell portions plus non-numbered
illustrative internal pieces. No measured dimensions or actual mechanism
travel; register rear sockets reserve interfaces for the separate air ducts.
"""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent
src=(P/'build_instrument_panel.py').read_text().split('# Lower exterior edge')[0]
exec(src.replace("body-instrument-panel-","body-dash-vent-"))
frame=mat('Dark grey instrument register bezel',(.075,.081,.088),0,.64)
tex(frame,166,(.27,.275,.28))
shell=mat('Instrument register matte black moulding',(.024,.027,.03),0,.78)
slatmat=mat('Charcoal satin moulded louvers',(.049,.054,.06),0,.53)
knobmat=mat('Textured charcoal adjustment tab',(.035,.038,.041),0,.66)
markmat=mat('Moulded raised grip indicators',(.185,.185,.185),0,.61)
assets={};inst=[];ports=[];mounts=[]
def asset(n,objs,ref,ru,en,origin,group,explode):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=explode))
def place(id,n,p,r,g,ex):
 inst.append(dict(id=id,asset=n,p=[round((p[0]+CX)/1000,8),round(p[1]/1000,8),round(p[2]/1000,8)],r=r,group=g,ex=ex))
def circle(x,y,r,N=48):return [(x+r*math.cos(2*math.pi*k/N),y+r*math.sin(2*math.pi*k/N)) for k in range(N)]
def hollowduct(id,x,s,w,h,backw,backh,depth=36):
 # Open two-ended tubular duct, from the front bezel to a smaller rear
 # socket. A true folded collar at -depth; no blocked back or decorative face.
 rings=[(w+3.3,h+3.3,-2.4),(w+3.3,h+3.3,-6.2),
 (backw+4,backh+4,-depth+6),(backw+6,backh+6,-depth+3),
 (backw+6,backh+6,-depth),(backw,backh,-depth),
 (backw,backh,-depth+5),(w,h,-8),(w,h,-2.4)]
 vv=[];ff=[]
 for a,b,d in rings:
  R=rr(x,s,a,b,min(5,b/5));N=len(R);vv.extend(point(px,ps,d) for px,ps in R)
 for j in range(len(rings)):
  for k in range(N):
   i=(j+1)%len(rings);l=(k+1)%N;ff.append((j*N+k,j*N+l,i*N+l,i*N+k))
 q=mesh('register.'+id+'.open_tapered_rear_socket',vv,ff,shell,True)
 ports.append(dict(id=id,x=x,s=s,w=w,h=h,backw=backw,backh=backh,depth=depth));return q
def mount_tab(id,x,s):
 q=solid('register.'+id+'.pierced_mount_tab',rr(x,s,12,10,2.5),[circle(x,s,3.45)],-12,-10,frame,3)
 mounts.append(dict(id=id,x=x,s=s,off=-9.7));return q
# Center register assembly: two air channels, two true central switch
# apertures (the hazard switch and lower switch/blank are separate later).
# The existing estimated dash opening is 267x41; this follows its datum.
xs=[-70,70];cs=147;cw,ch=108,30
centralholes=[rr(x,cs,cw,ch,4.8) for x in xs]+[rr(0,cs+8.3,25,12,2),rr(0,cs-8.3,25,12,2)]
q=solid('register.center.curved_dual_bezel_open_switch_slots',rr(0,cs,263,38,7),centralholes,-2,1,frame,5)
obs=[q]+[hollowduct('center-'+k,x,cs,cw,ch,99,26,37) for k,x in zip(('lh','rh'),xs)]
# Four mounting tabs kept behind the panel rather than painted on its skin.
for i,(x,s) in enumerate([(-111,cs+25),(111,cs+25),(-111,cs-25),(111,cs-25)],1):
 obs.append(mount_tab('center-'+str(i),x,s))
asset('center-shell',obs,'55660-46010-B1','Центральный дефлектор: рамка и два открытых корпуса (часть узла)','Center instrument panel register housing portion',tuple(surface(0,cs)),'housing',[0,0,.12])
# Left/passenger and right/driver side registers have different proportions
# in the existing approximate scene, not measured original sizes.
sides=[('lh',-605,207,111,47,-1,'55670-46010-B1'),('rh',649,188,55,44,1,'55650-46010-B1')]
for side,x,s,w,h,sg,ref in sides:
 # Wheel on the outboard side. Both socket and wheel pocket have real holes.
 ww=11 if w>70 else 8
 vw=w-ww-12;vh=h-9
 px=x-sg*(ww+3)/2;wx=x+sg*(w/2-ww/2-4)
 q=solid('register.'+side+'.curved_open_bezel',rr(x,s,w-3,h-3,9 if w>70 else 6),[rr(px,s,vw,vh,5),rr(wx,s,ww,h-14,3)],-2,1,frame,5)
 obs=[q,hollowduct(side,px,s,vw,vh,vw-5,vh-5,30)]
 # Open wheel pocket: flanged U channel behind the actual side opening.
 obs.extend([solid('register.'+side+'.wheel_pocket_side_'+str(k),rr(wx+k*(ww/2+.8),s,1.3,h-16,.4),[],-10,-2.5,shell,4) for k in (-1,1)])
 for i,st in enumerate((s+h/2+5,s-h/2-5),1):
  obs.append(mount_tab(side+'-'+str(i),px,st))
 asset(side+'-shell',obs,ref,('Левый пассажирский' if side=='lh' else 'Правый водительский')+' дефлектор: открытый корпус (часть узла)','Side instrument panel register housing portion',tuple(surface(x,s)),'housing',[sg*.09,0,.10])
# Integral pivot ends and tapered chord, real 3D blade, one reusable asset
# per different aperture width/height. Local pivot axis X for front blades.
def aero(n,span,depth,vertical=False):
 N=24;v=[];f=[]
 for x,a,b in [(-span/2,.79,.79),(-span/2+1.0,.79,.79),(-span/2+2.3,1.0,depth/2), (span/2-2.3,1.0,depth/2),(span/2-1,.79,.79),(span/2,.79,.79)]:
  for k in range(N):
   t=2*math.pi*k/N; y=a*math.cos(t);z=b*math.sin(t)
   # Fuller rounded leading edge, taper trailing edge.
   if b>1 and z>0:y*=.6+.4*(1-z/b)
   v.append((y,x,z) if vertical else (x,y,z))
 for j in range(5):
  for k in range(N):l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 f.extend([tuple(reversed(range(N))),tuple(range(5*N,6*N))])
 q=mesh(n,v,f,slatmat,True);return q
# Each blade is actually separately inspectable. No OEM service number is
# claimed for the internal molded components.
# Use rear collar size for the vertical blade spans; front slats fit the
# front opening with integral pivot ends and a small clearance.
for typ,p in [('center',ports[0]),('lh',ports[2]),('rh',ports[3])]:
 width=p['w'];height=p['h']
 for k,span,depth,vert in [('horizontal',width-10,9,False),('vertical',min(p['backh']-8,14) if typ=='lh' else p['backh']-8,8,True)]:
  n=typ+'-'+k+'-blade';q=aero('register.'+n+'.tapered_integral_pivots',span,depth,vert)
  r=('Центрального' if typ=='center' else 'Левого' if typ=='lh' else 'Правого')
  asset(n,[q],None,('Горизонтальная' if not vert else 'Вертикальная')+' ламель '+r.lower()+' дефлектора','Register vane, internal illustrative component',(0,0,0),None,[0,0,0])
# Adjustment grip fits on a front vane by a true U profile. Separate
# instancing for each port; actual gear link and motion not asserted.
def grip():
 profile=[(-4.3,-2),(-4.3,2.4),(4.3,2.4),(4.3,-2),(2.7,-2),(2.7,.8),(-2.7,.8),(-2.7,-2)]
 # across X/Y profile extruded along z; open U throat at bottom.
 vv=[(x,y,z) for z in (-2.7,2.7) for x,y in profile];N=len(profile)
 ff=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 q=mesh('register.adjustment_grip_open_U',vv,ff,knobmat)
 ribs=[box('register.adjustment_grip_rib_'+str(k),(k*2.2,3.05,-1.4),(1.1,1.0,2.4),markmat,.2) for k in (-1,0,1)]
 return [q,*ribs]
asset('grip',grip(),None,'Рукоятка направления потока','Air-direction adjustment tab, illustrative internal component',(0,0,0),None,[0,0,0])
# Side thumbwheel, ribbed radial outline and genuine central round bore.
def wheel():
 N=72;v=[];f=[]
 for y,r,inner in [(-2.6,4.0,False),(-2.1,4.5,False),(2.1,4.5,False),(2.6,4.0,False),(2.6,1.2,True),(-2.6,1.2,True)]:
  for k in range(N):
   a=2*math.pi*k/N;rad=r if inner else r-.38*(k%3==0);v.append((rad*math.cos(a),y,rad*math.sin(a)))
 for j in range(6):
  for k in range(N):l=(k+1)%N;i=(j+1)%6;f.append((j*N+k,j*N+l,i*N+l,i*N+k))
 return mesh('register.open_axle_bore_ribbed_thumbwheel',v,f,knobmat,True)
asset('thumbwheel',[wheel()],None,'Колёсико заслонки бокового дефлектора','Side register thumbwheel, illustrative internal component',(0,0,0),None,[0,0,0])
# The transverse front blades are neutral horizontal, while their normals
# are aligned to the local face direction for the current curved datum.
def frame_rotation(x,s):
 u=(surface(x+.1,s)-surface(x-.1,s)).normalized()
 v=surface(x,s+.1)-surface(x,s-.1);v=(v-u*u.dot(v)).normalized()
 w=u.cross(v).normalized()
 M=Matrix((u,v,w)).transposed()
 r=M.to_euler('ZYX')
 R=Matrix.Rotation(r.x,3,'X')@Matrix.Rotation(r.y,3,'Y')@Matrix.Rotation(r.z,3,'Z')
 assert max(abs(M[a][b]-R[a][b]) for a in range(3) for b in range(3))<1e-5
 return [r.x,r.y,r.z]
for p in ports:
 id=p['id'];typ='center' if id.startswith('center') else id;x=p['x'];s=p['s'];w=p['w'];h=p['h']
 # Horizontal slats occupy the actual front air opening. Start just
 # behind bezel; no collision with rear vertical blades.
 H=5 if typ=='center' else 5
 ycoords=[s+(k-(H-1)/2)*(h-11)/(H-1) for k in range(H)]
 for k,sp in enumerate(ycoords,1):
  v0=point(x,sp,-8.4)
  place(f'{id}-h-{k}',typ+'-horizontal-blade',v0,frame_rotation(x,sp),'slats',[0,(k-3)*.026,-.095-.012*k])
 for k in range(4 if typ=='center' else 3):
  count=4 if typ=='center' else 3;xp=x+(k-(count-1)/2)*(w-12)/count
  v0=point(xp,s,-23.0)
  place(f'{id}-v-{k+1}',typ+'-vertical-blade',v0,frame_rotation(xp,s),'slats',[(k-(count-1)/2)*.035,.10+.012*k,.08])
 # Tab on center slat, slightly offset to avoid a spurious intersection;
 # throat open, not a functional snap fit.
 gr=Vector(point(x,s,-.7))
 place(id+'-grip','grip',gr,frame_rotation(x,s),'controls',[0,-.085,-.145])
for side,x,s,w,h,sg,ref in sides:
 ww=11 if w>70 else 8;wx=x+sg*(w/2-ww/2-4)
 # Knurled wheel stands vertical in the side cutout.
 place(side+'-thumbwheel','thumbwheel',point(wx,s,-5.5),[0,0,math.pi/2],'controls',[sg*.07,0,-.06])
# OEM 93568-15014, two each at sides, four at center, cross recess and
# illustrative helical thread. Local axis +Y points outward at the head.
def screw():
 N=44;K=180;vv=[];ff=[];l=11;pitch=.83
 for j in range(K+1):
  y=-l+l*j/K;fade=min(1,j/8,(K-j)/8)
  for k in range(N):
   a=2*math.pi*k/N;q=(y/pitch-k/N)%1;r=(1.9-.24*fade*(1-max(0,1-abs(q-.5)/.29)))*(.65+.35*min(1,j/13))
   vv.append((r*math.cos(a),y,r*math.sin(a)))
 for j in range(K):
  for k in range(N):z=(k+1)%N;ff.append((j*N+k,j*N+z,(j+1)*N+z,(j+1)*N+k))
 ff.extend([tuple(reversed(range(N))),tuple(range(K*N,(K+1)*N))])
 q=mesh('register_screw.illustrative_helical_shank',vv,ff,zinc,True)
 hd=cyl('register_screw.cross_recess_head',3.65,2.4,(0,1.3,0),zinc,'Y',48)
 for a,b in [(4.8,1.1),(1.1,4.8)]:cut(hd,box('_cross_drive',(0,2.0,0),(a,1.35,b),zinc))
 return [q,hd]
asset('mount-screw',screw(),'93568-15014','Винт крепления дефлектора','Register mounting screw',(0,0,0),None,[0,0,0])
for m in mounts:
 n=normal(m['x'],m['s']);r=[math.atan2(n.z,n.y),0,math.asin(-n.x)]
 place(m['id']+'-screw','mount-screw',point(m['x'],m['s'],m['off']),r,'fasteners',[0,.08,.08])
(P/'dash_vent_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,ports=ports,mounts=mounts),ensure_ascii=False,indent=2)+'\n')
print('DASH_VENT_ASSETS',len(assets),len(inst))
