"""Photo-based EXZ10 exterior rear swing door handle.
Original static educational geometry of visible service pieces, no functional
lock internals, actual key profile or physical actuation reconstruction."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
exec('def inner_z(x,y):'+(P/'build_body_back_door.py').read_text().split('def inner_z(x,y):')[1].split('def i_face')[0])
plastic=material('Black satin moulded rear handle',(.046,.052,.054,1),.12,.45)
carrier_mat=material('Charcoal glass-filled polymer',(.082,.087,.09,1),.1,.58)
st=material('Zinc plated visible support steel',(.51,.55,.56,1),.68,.42)
br=material('Bright passivated shaft and fastener',(.68,.71,.73,1),.82,.32)
rb=material('Black elastomer mounting seal',(.026,.03,.033,1),.02,.79)
ny=material('Nylon hinge thrust washer',(.72,.69,.58,1),.04,.63)
ref='69090-46010 / 46020 (варианты)'
x=CX-523;y=602
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.10)):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-handle-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex)
def reuse(n,asset,p,g,ex=(0,.06,-.07),rot=(0,0,0)):
 inst(n,asset,[v*.001 for v in p],g,ex);instances[-1]['r']=list(rot)
def rr(cx,cy,w,h,r=8):
 return poly_round([(cx-w/2,cy-h/2),(cx+w/2,cy-h/2),(cx+w/2,cy+h/2),(cx-w/2,cy+h/2)],r,16)
def loft(n,sections,mat):
 rings=[rr(cx,cy,w,h,r) for dz,cx,cy,w,h,r in sections];N=len(rings[0])
 vs=[(xx,yy,outer_z(xx,yy)+sections[k][0]) for k,v in enumerate(rings) for xx,yy in v]
 fs=[tuple(reversed(range(N))),tuple(range((len(rings)-1)*N,len(rings)*N))]
 for j in range(len(rings)-1):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 q=mesh(n,vs,fs,mat,True);triang(q);return q
def curved_ring(n,poly,inside,lo,hi,mat):
 N=len(poly);R=9;vs=[]
 for dz in (lo,hi):
  for j in range(R+1):
   t=j/R
   for a,b in zip(poly,inside):
    xx=a[0]*(1-t)+b[0]*t;yy=a[1]*(1-t)+b[1]*t
    vs.append((xx,yy,outer_z(xx,yy)+dz))
 L=(R+1)*N;fs=[]
 for j in range(R):
  for i in range(N):
   k=(i+1)%N;a=j*N+i;b=j*N+k;c=(j+1)*N+k;d=(j+1)*N+i
   fs.extend(((a,b,c,d),(L+a,L+d,L+c,L+b)))
 for i in range(N):
  k=(i+1)%N;fs.extend(((i,L+i,L+k,k),(R*N+i,R*N+k,L+R*N+k,L+R*N+i)))
 return mesh(n,vs,fs,mat,True)
def az(n,r,h,p,mat,N=48):return cyl(n,r,h,p,mat,N,'Z')
def ax(n,r,h,p,mat,N=48):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
def ringz(n,ri,ro,h,p,mat):
 q=az(n,ro,h,p,mat,64);cut(q,az('_real_circular_bore',ri,h+5,p,mat));return q
def ringx(n,ri,ro,h,p,mat):
 q=ax(n,ro,h,p,mat,64);cut(q,ax('_real_axis_bore',ri,h+7,p,mat));return q
def flangehole(o,xx,yy,r):cut(o,zhole('_real_mount_hole',xx,yy,r))
mounts=[x-75,x+75];gx=x-14;cx=x+58
# Separate gasket with real central passage and two mounting holes.
g=curved_ring('rear_handle.formed_weather_gasket',rr(x,y,186,42,9),rr(x,y,139,31.8,12),-2.6,-.55,rb)
triang(g)
for xx in mounts:flangehole(g,xx,y,3.6)
finish('gasket',[g],ref+' (в составе)','Наружная прокладка ручки багажника','Rear door handle weather gasket','outer',ex=(0,-.035,-.035))
# Rounded elongated black fascia, with actual separate paddle and circular
# decorative cylinder-face openings. Follow the crowned rear skin.
b=loft('rear_handle.black_elongated_moulded_bezel',[(-3.2,x,y,184,40,10),(-5.1,x,y,184,40,10),(-8.2,x,y,180,36,9),(-9.4,x,y,173,33,8)],plastic)
rr_cut(b,'_paddle_true_opening',gx,y,108,26.5,6)
flangehole(b,cx,y,10.0)
for xx in mounts:
 # Blind mounting sockets; exterior metalface is left solid.
 cut(b,az('_blind_bolt_seat',3.25,6.5,(xx,y,outer_z(xx,y)-2.6),plastic))
finish('bezel',[b],ref+' (в составе)','Чёрная наружная окантовка ручки','Elongated molded rear handle bezel','outer',ex=(0,.055,-.075))
# Curved rounded lift paddle with separate visible gap along the bezel.
p=loft('rear_handle.curved_rounded_pull_paddle',[(.6,gx,y,103,23,5.5),(-4,gx,y,104,23.7,6),(-10,gx,y,104,23.7,6),(-13.6,gx,y+.5,101,20,5.4),(-14.8,gx,y+1,96,17,5)],plastic)
axis_y=y+7;axis_z=outer_z(x,y)+13.0;eye_x=[x-44,x+18]
moving=[p]
# Two static external mounting eyes with true coaxial through-bores.
for xx in eye_x:
 lug=ringx('rear_handle.paddle_integral_pivot_eye',2.72,4.9,5.0,(xx,axis_y,axis_z),carrier_mat)
 # The rectangular molded neck bridges from paddle to axis inside opening.
 start=outer_z(xx,axis_y)+.1
 bridge=box('rear_handle.molded_neck',(xx,axis_y,(start+axis_z)/2),(5.0,5.4,axis_z-start),plastic,.7)
 cut(bridge,ax('_neck_axis_clearance',2.72,12,(xx,axis_y,axis_z),br))
 moving.extend([lug,bridge])
finish('paddle',moving,ref+' (в составе)','Подъёмная наружная рукоятка','Rear door exterior lift paddle','outer',ex=(0,.08,-.12))
# Backing flange in the door, open central opening; two fork support ears
# per movable eye. Visible external support geometry only.
c=curved_ring('rear_handle.inner_moulded_backing_frame',rr(x,y,176,38,8),rr(x,y,137,30,11),2.1,5.2,carrier_mat)
triang(c)
for xx in mounts:flangehole(c,xx,y,3.6)
obs=[c];ears=[]
for xx in eye_x:
 for d in (-5.7,5.7):
  ex=xx+d;ears.append(ex)
  lug=ringx('rear_handle.fixed_fork_axis_eye',2.73,5.3,3.0,(ex,axis_y,axis_z),carrier_mat)
  # Root extends up onto the backing frame, keeping the paddle opening clear.
  block=box('rear_handle.fork_root',(ex,axis_y+7.5,(axis_z+outer_z(ex,y+16)+5.8)/2),(3,15,abs(axis_z-outer_z(ex,y+16)-5.8)+1.1),carrier_mat,.6)
  cut(block,ax('_fork_axis_clearance',2.73,12,(ex,axis_y,axis_z),br))
  obs.extend((lug,block))
finish('carrier',obs,ref+' (в составе)','Внутренний каркас и вилки оси наружной ручки','Rear handle inner carrier and pivot forks','inner',ex=(0,.06,.095))
# Long illustrative pivot shaft and washers; no verified actual motion.
pin_mid=(eye_x[0]+eye_x[1])/2
length=(eye_x[1]-eye_x[0])+16.8
pin=[ax('rear_handle.long_pivot_shaft',2.5,length,(0,0,0),br,64),ax('rear_handle.shaft_rivet_head',3.9,1.3,(-length/2-.65,0,0),br),ax('rear_handle.shaft_rolled_end',3.3,.9,(length/2+.45,0,0),br)]
finish('pivot-pin',pin,ref+' (в составе)','Ось ручки задней двери','Rear door handle pivot shaft',origin=(0,0,0))
reuse('pivot-pin','pivot-pin',(pin_mid,axis_y,axis_z),'inner',(.105,.03,.04))
finish('thrust-washer',[ringx('rear_handle.axis_thrust_ring',2.72,4.0,.8,(0,0,0),ny)],ref+' (условный элемент)','Упорная шайба оси ручки','Rear handle pivot thrust washer',origin=(0,0,0))
for j,xx in enumerate(eye_x):
 for k,d in enumerate((-3.75,3.75)):reuse('washer-'+str(j+1)+'-'+str(k+1),'thrust-washer',(xx+d,axis_y,axis_z),'inner',((j-.5)*.07,.035+(k*.018),.04))
# Visible wound return spring, generic illustration not actual spring spec.
spx=pin_mid+1.5
pts=[(spx-6,axis_y+7.1,axis_z)]
for j in range(153):
 a=2*pi*5.6*j/152;pts.append((spx-6+12*j/152,axis_y+3.7*cos(a),axis_z+3.7*sin(a)))
pts.append((spx+6,axis_y-6.3,axis_z+.3))
finish('return-spring',[tube('rear_handle.visible_coiled_return_spring',pts,.55,br,N=16)],ref+' (в составе; форма условна)','Витая возвратная пружина ручки','Rear handle illustrative return spring','inner',ex=(.035,-.055,.07))
# Opaque dummy cylinder housing, visible front cap only; no key-slot
# profile, wafers or functioning lock/coupling.
cz=outer_z(cx,y);opaque=az('rear_handle.opaque_cylinder_shell',8.2,15,(cx,y,cz+1.1),br,64)
cap=az('rear_handle.circular_visible_metal_cap',9.0,2.1,(cx,y,cz-7.5),br,64)
finish('cylinder',[opaque,cap],ref+' (в составе; непрозрачный макет)','Наружный корпус цилиндра с круглой крышкой','Opaque exterior cylinder service shell','cylinder',ex=(.065,.025,-.09))
finish('cylinder-seal',[ringz('rear_handle.circular_elastomer_trim_seal',8.4,9.8,1.0,(cx,y,cz-5.8),rb)],ref+' (в составе)','Кольцевая прокладка цилиндра','Cylinder face trim seal','cylinder',ex=(.045,-.035,-.045))
# Stamped inner cylindrical support with real circular clearance.
cb=prism('rear_handle.cylinder_formed_backing_bracket',rr(cx,y,28,26,6),st,cz+6.7,cz+8.6)
cut(cb,az('_circular_support_clearance',8.45,20,(cx,y,cz+8),st,64))
cut(cb,az('_mount_head_clearance_notch',6.65,26,(x+75,y,cz+8),st,64))
finish('cylinder-support',[cb],ref+' (в составе; условная опора)','Опорная пластина корпуса цилиндра','Rear handle cylinder mounting support','cylinder',ex=(.075,.04,.07))
# Rounded visible stamped external link-side plate from photo, without
# reconstructing the operating linkage or the lock mechanism.
platepoly=poly_round([(x+27,y-26),(x+51,y-29),(x+75,y-24),(x+79,y-12),(x+63,y-7),(x+35,y-12)],5,12)
z=outer_z(x+45,y)+24
plate=prism('rear_handle.external_stamped_support_plate',platepoly,st,z,z+2.1)
for xx,yy,r in [(x+36,y-20,3),(x+66,y-19,3.2),(x+54,y-15,2.3),(x+51,y-23,2.0)]:cut(plate,az('_external_bracket_service_bore',r,16,(xx,yy,z),br))
finish('support-plate',[plate],ref+' (в составе; форма оценочная)','Наружная штампованная пластина задней стороны ручки','Stamped visible rear handle support plate','inner',ex=(.025,-.07,.10))
# Existing shared OEM clip model is a distinct physical instance, not a
# new catalogue part. It is shown separately for inspection, no linked rod.
reuse('rod-clip','reuse:rod-clip',(x+51,y-23,z+9),'inner',(.065,-.09,.06),rot=(0,pi/2,0))
# Rear screw seats on the actual two holes. Shank points toward exterior.
def screw(n,r,L,R):
 return [az(n+'.shank',r,L,(0,0,-L/2),br),az(n+'.flange',R+1,1.2,(0,0,.6),br),az(n+'.hex_head',R,3.1,(0,0,2.75),br,6)]
finish('mount-bolt',screw('rear_handle.m6_mount',2.9,10,5.2),'90105-06082','Болт крепления наружной ручки','Rear handle mounting flange bolt',origin=(0,0,0))
for j,xx in enumerate(mounts):
 zz=max(outer_z(xx+6.3*cos(i*pi/32),y+6.3*sin(i*pi/32)) for i in range(64))+5.7
 reuse('mount-bolt-'+str(j+1),'mount-bolt',(xx,y,zz),'inner',((j-.5)*.18,-.04,.09))
(P/'body_back_handle_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(center=[x,y],paddle=[gx,y],cylinder=[cx,y,cz],boltMounts=mounts,axis=[axis_y,axis_z],eyes=eye_x,ears=ears,support=[x+45,y-19,z])),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_HANDLE_ASSETS',len(assets),'PHYSICAL',len(instances))
