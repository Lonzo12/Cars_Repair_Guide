"""Original first generation EXZ10 front outside door handles and housing.
External service components based on EPC and manual p.139. Approximate
educational geometry, not a factory CAD, actual lock/key profile or procedure."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_front_doors.py').read_text().split("for side,s in")[0])
_base_save=save
def save(n,obs,origin=None):
 _base_save('doorhandle-'+n,obs,origin)
 pos[n]=pos.pop('doorhandle-'+n)
 (OUT/('body-side-doorhandle-'+n+'.glb')).rename(OUT/('body-door-handle-'+n+'.glb'))
from math import sin,cos,pi
from mathutils import Vector
plastic=material('Black satin door handle molded polymer',(.045,.050,.052,1),.12,.44)
darksteel=material('Dark coated handle steel',(.23,.26,.28,1),.70,.45)
bright=material('Plated door handle fastener steel',(.67,.71,.74,1),.77,.33)
grey=material('Zinc coated handle support plate',(.48,.53,.56,1),.72,.39)
seal=material('Black elastomer handle gasket',(.035,.039,.042,1),.02,.82)
nylon=material('Rod retainer polyamide',(.72,.69,.50,1),.05,.67)
chrome=material('Door lock cylinder external stainless face',(.72,.76,.78,1),.83,.27)
Y=522;Z=-1316;BY=516
GRIP=-1297;LOCK=-1371;MOUNTS=(-1400,-1232)
HA=-1341;HB=-1253;HY=Y+8
instances=[]
def at(s,x,y,z):return (CX+s*x,y,z)
def ax(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
def az(n,r,h,p,mat,N=48):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.x=pi/2;return o
def ringx(n,ri,ro,h,p,mat):
 q=ax(n,ro,h,p,mat);cut(q,ax('_through_bore',ri,h+4,p,mat));return q
def ringz(n,ri,ro,h,p,mat):
 q=az(n,ro,h,p,mat);cut(q,az('_through_bore',ri,h+4,p,mat));return q
def rounded(y,z,h,w,r,N=12):
 # Circumference in the plane of the door. Rounded corners, not cubes.
 q=[]
 for cy,cz,a in ((y+h/2-r,z+w/2-r,0),(y-h/2+r,z+w/2-r,pi/2),(y-h/2+r,z-w/2+r,pi),(y+h/2-r,z-w/2+r,3*pi/2)):
  for k in range(N+1):
   t=a+pi*k/(2*N)
   q.append((cy+r*cos(t),cz+r*sin(t)))
 return q
def shaped(n,s,poly,lo,hi,mat):
 # Use common body curvature at actual vertex positions.
 vs=[pt(s,y,z,x) for x in (lo,hi) for y,z in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def curved_ring(n,s,outer,inner,lo,hi,mat,R=8):
 N=len(outer);vs=[]
 for x in (lo,hi):
  for j in range(R+1):
   t=j/R
   for a,b in zip(outer,inner):
    y=a[0]*(1-t)+b[0]*t;z=a[1]*(1-t)+b[1]*t
    vs.append(pt(s,y,z,x))
 L=(R+1)*N;fs=[]
 for j in range(R):
  for k in range(N):
   l=(k+1)%N;a=j*N+k;b=j*N+l;c=(j+1)*N+l;d=(j+1)*N+k
   fs.extend(((a,b,c,d),(L+a,L+d,L+c,L+b)))
 for k in range(N):
  l=(k+1)%N;a=R*N+k;b=R*N+l
  fs.extend(((k,L+k,L+l,l),(a,b,L+b,L+a)))
 return mesh(n,vs,fs,mat,True)
def loft(n,s,sections,mat):
 # Slightly tapered molded contours, with closed end faces.
 polys=[rounded(y,z,h,w,r) for x,y,z,h,w,r in sections];N=len(polys[0])
 vs=[pt(s,y,z,sections[j][0]) for j,p in enumerate(polys) for y,z in p]
 fs=[tuple(reversed(range(N))),tuple(range((len(polys)-1)*N,len(polys)*N))]
 for j in range(len(polys)-1):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 return mesh(n,vs,fs,mat,True)
def planar_loft(n,s,sections,xbase,mat):
 # The molded bezel is nearly flat. Planar caps avoid asymmetric Boolean
 # artifacts when a non-planar N-gon is cut by multiple apertures.
 polys=[rounded(y,z,h,w,r) for x,y,z,h,w,r in sections];N=len(polys[0])
 vs=[at(s,xbase+sections[j][0],y,z) for j,p in enumerate(polys) for y,z in p]
 fs=[tuple(reversed(range(N))),tuple(range((len(polys)-1)*N,len(polys)*N))]
 for j in range(len(polys)-1):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 return mesh(n,vs,fs,mat,True)
def own(n,obs,side,g,ex):
 save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,tag,s,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=tag+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save(n,obs,(0,0,0))
# Shared fasteners and hardware, no duplicated left/right model files.
shared('handle-bolt',[ax('handle.mount.shank',3.1,13,(0,0,0),bright),ax('handle.mount.flange',5.6,1.1,(-7.15,0,0),bright),ax('handle.mount.hex',5.0,3.3,(-9.4,0,0),bright,6)])
shared('hinge-pin',[az('handle.hinge.pin',2.45,19.6,(0,0,0),bright),az('handle.hinge.pin_head',3.9,1.1,(0,0,-10.45),bright),az('handle.hinge.pin_end',3.0,.65,(0,0,10.25),bright)])
shared('long-pin',[az('handle.hinge.long_pin',2.45,29,(0,0,0),bright),az('handle.hinge.pin_head',3.9,1.1,(0,0,-15.1),bright),az('handle.hinge.pin_end',3.2,.8,(0,0,15.0),bright)])
# Small torsion spring actual coil volume, editorial shape not spring spec.
pts=[(3.15*cos(2*pi*4*j/100),3.15*sin(2*pi*4*j/100),-3+6*j/100) for j in range(101)]
pts=[(5.7,0,-3),*pts,(5.7,0,3)]
shared('return-spring',[tube('handle.return_spring',pts,.42,bright,N=12)])
shared('hinge-washer',[ringz('handle.hinge.thrust_washer',2.65,4.1,.6,(0,0,0),nylon)])
# Generic external service cylinder. The opaque body intentionally contains
# no actual lock wafer/key geometry. Front slot is only a visual indication.
body=ax('door_lock.cylinder.opaque_service_body',8.55,22,(0,0,0),chrome)
# A shallow retaining groove distinguishes the clip location, without
# exposing security-sensitive internals or reconstructing a bitting.
cut(body,ringx('_exterior_retaining_groove',7.3,9.1,2.3,(-4.2,0,0),grey))
face=ax('door_lock.cylinder.front_face',9.65,2.7,(12.55,0,0),chrome)
cut(face,box('_nonfunctional_cosmetic_slot',(13.9,0,0),(1.5,1.7,8.0),darksteel,.55))
shared('lock-cylinder',[body,face])
# C-shaped stamped retaining clip; actual open mouth and separate rim.
a0=pi*.19;a1=2*pi-pi*.19
poly=[(10.5*cos(a0+(a1-a0)*k/64),10.5*sin(a0+(a1-a0)*k/64)) for k in range(65)]+[(7.5*cos(a1-(a1-a0)*k/64),7.5*sin(a1-(a1-a0)*k/64)) for k in range(65)]
vs=[(x,y,z) for x in (-.8,.8) for y,z in poly];N=len(poly)
shared('cylinder-clip',[mesh('door_lock.cylinder_retainer_C_clip',vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],grey)])
shared('cylinder-seal',[ringx('door_lock.cylinder_rubber_seal',8.75,10.2,1.2,(0,0,0),seal)])
# Small generic rod-end clip, a real through passage rather than a painted hole.
q=box('handle.link_nylon_clip',(0,0,0),(6.4,9.5,7.4),nylon,.7);cut(q,ax('_rod_link_bore',1.85,15,(0,0,0),bright))
shared('rod-clip',[q,ringx('handle.clip.integral_snap_stem',1.25,1.7,5.4,(4.9,0,0),nylon)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s==1 else [0,pi,0]
 # Gasket follows outer skin with cutouts for the moving service unit.
 q=curved_ring('handle.'+side+'.weather_gasket',s,rounded(Y,Z,42,184,9),rounded(Y,Z,35,144,10),.65,1.3,seal)
 for z in MOUNTS:cut(q,ax('_gasket_bolt_hole',4.5,20,pt(s,BY,z),grey))
 own('gasket-'+side,[q],side,'outer',ex(.06,-.04))
 # Close-fitting fascia: actual separate paddle and cylinder apertures.
 q=planar_loft('handle.'+side+'.outer_bezel',s,[(3.3,Y,Z,40,180,9),(4.9,Y,Z,40,180,9),(6.6,Y,Z,37,175,8),(7.3,Y,Z,35,170,7.5)],depth(Y,Z),plastic)
 cut(q,planar_loft('_paddle_opening',s,[(-12,Y,GRIP,27,108,6),(18,Y,GRIP,27,108,6)],depth(Y,Z),grey))
 cut(q,ax('_cylinder_opening',10.4,36,pt(s,Y,LOCK),grey))
 for z in MOUNTS:
  # Blind fastener seats from the inside; the visible face stays intact.
  cut(q,ax('_blind_bolt_seat',3.55,12,pt(s,BY,z,-1.7),grey))
 own('bezel-'+side,[q],side,'outer',ex(.1,.045))
 # Curved moving handle paddle, open grip seam with generous corner radii.
 q=loft('handle.'+side+'.lift_paddle',s,[(2.4,Y,GRIP,24,103,5.5),(5.1,Y,GRIP,24.5,105,6),(9.6,Y,GRIP,23,103,5.5),(11.5,Y,GRIP,18,97,5)],plastic)
 objs=[q]
 for z in (HA,HB):
  x=depth(HY,z)-4.0
  lug=ringz('handle.paddle.hinge_eye',2.72,4.25,4.1,at(s,x,HY,z),darksteel)
  bridge=box('handle.paddle.integral_bridge',at(s,x+4.0,HY,z),(8.3,5.0,4.1),plastic,.55)
  cut(bridge,az('_hinge_bore',2.72,15,at(s,x,HY,z),bright))
  objs.extend((lug,bridge))
 own('paddle-'+side,objs,side,'outer',ex(.13,.08))
 # Inner base plate surrounds the true panel aperture. Behind it, two
 # coaxial fork pairs retain the movable flap, independent of the fascia.
 q=shaped('handle.'+side+'.stamped_base_support',s,rounded(Y,Z,40,180,8),-4.9,-2.0,grey)
 cut(q,shaped('_base_aperture',s,rounded(Y,Z,34,144,9),-12,8,grey))
 for z in MOUNTS:
  cut(q,ax('_base_bolt_hole',4.4,25,pt(s,BY,z),bright))
 objs=[q]
 for z in (HA,HB):
  x=depth(HY,z)-4.0
  for dz in (-4.6,4.6):
   lug=ringz('handle.support.fixed_hinge_eye',2.72,5.0,3.0,at(s,x,HY,z+dz),grey)
   bridge=box('handle.support.fixed_hinge_root',at(s,x-2.4,HY+5,z+dz),(3.7,4.5,3),grey,.45)
   cut(bridge,az('_fork_bore',2.72,12,at(s,x,HY,z+dz),bright));objs.extend((lug,bridge))
 own('base-'+side,objs,side,'inner',ex(-.085,.05))
 # Dedicated cylinder support bracket (item 5 in the manual). The real
 # circular opening aligns with the separate cylinder and outer bezel.
 x=depth(Y,LOCK)
 q=box('handle.'+side+'.cylinder_support_bracket',at(s,x-6.0,Y,LOCK),(2.6,28,30),grey,2)
 cut(q,ax('_support_cylinder_bore',9.0,20,at(s,x-6,Y,LOCK),grey))
 own('cylinder-bracket-'+side,[q],side,'lock',ex(-.09,-.035))
 # Cylinder rear clip is placed in the explicitly reconstructed groove.
 add('lock-cylinder','cylinder',s,side,at(s,x-7.1,Y,LOCK),'lock',ex(.12,.025),rx)
 add('cylinder-clip','retainer',s,side,at(s,x-11.3,Y,LOCK),'lock',ex(-.105,.06),rx)
 add('cylinder-seal','face-seal',s,side,at(s,x+3.45,Y,LOCK),'lock',ex(.08,-.045),rx)
 # Hinges have separate shaft, axial spacers and return spring. Estimated
 # static assembled position, not an assertion of verified real movement.
 for z,key in ((HA,'a'),(HB,'b')):
  x=depth(HY,z)-4.0
  add('long-pin' if key=='a' else 'hinge-pin','hinge-pin-'+key,s,side,at(s,x,HY,z+8 if key=='a' else z-3.8),'inner',ex(-.08,.05,.04))
  for j,dz in enumerate((-2.55,2.55)):
   add('hinge-washer','hinge-spacer-'+key+str(j),s,side,at(s,x,HY,z+dz),'inner',ex(-.05,.035,.025*(j-.5)))
  if key=='a':add('return-spring','return-spring',s,side,at(s,x,HY,z+12),'inner',ex(-.07,.075,.05))
 for z in MOUNTS:
  x=depth(BY,z)
  add('handle-bolt','base-bolt'+str(z),s,side,at(s,x-3.0,BY,z),'inner',ex(-.11,-.04),rx)
 # Separate lever has its own coaxial eye on extended hinge B.
 # Its bent outline follows the door cavity below the glass carrier.
 z=HB-8.6;px=depth(HY,HB)-4.0;hx=px-7.8;ly=Y-13
 eye=ringz('handle.link.hinge_eye',2.72,4.6,2.6,at(s,px,HY,z),grey)
 poly=[(px-3.7,HY-2),(px+3.2,HY-2),(px+2.2,Y-1),(hx+2.5,ly-3),(hx-2.5,ly-4),(hx-4.0,ly+2),(px-3.7,Y-1)]
 N=len(poly);vs=[at(s,xx,yy,zz) for zz in (z-1.3,z+1.3) for xx,yy in poly]
 arm=mesh('handle.link.formed_lever',vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],darksteel)
 cut(arm,az('_link_hinge_bore',2.72,14,at(s,px,HY,z),bright))
 lug=box('handle.link.rod_eye',at(s,hx,ly,z),(2.8,8.5,8.0),grey,.8)
 cut(lug,ax('_rod_clip_eye',2.1,14,at(s,hx,ly,z),bright))
 cut(arm,ax('_rod_clip_through_arm',2.1,14,at(s,hx,ly,z),bright))
 own('link-arm-'+side,[eye,arm,lug],side,'inner',ex(-.12,-.055))
 add('rod-clip','rod-clip',s,side,at(s,hx-7.5,ly,z),'inner',ex(-.14,-.065),rx)
(P/'front_door_handle_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(y=Y,z=Z,grip=GRIP,cylinder=LOCK,mounts=MOUNTS,mountY=BY)),indent=2)+'\n')
print('FRONT_DOOR_HANDLE_ASSETS',len(pos),'INSTANCES',len(instances))
