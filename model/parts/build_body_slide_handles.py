"""Original, static EXZ10 rear sliding exterior handle reconstructions.
Photo/EPC-informed external shape; mounting and small hardware estimated.
No lock internals or function claimed."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
plastic=material('Satin black exterior handle',(.045,.051,.058,1),.12,.43)
grey=material('Zinc plated stamped handle support',(.42,.47,.51,1),.76,.42)
bright=material('Bright handle hardware',(.68,.71,.74,1),.8,.32)
liner=material('Dark recessed handle bowl',(.025,.029,.033,1),.02,.65)
seal=material('Thin handle weather gasket',(.025,.029,.033,1),.01,.88)
nylon=material('Hinge thrust nylon',(.70,.66,.52,1),.0,.67)
Y=522;Z=-1684;BY=516;mounts=(-1745,-1620)
HY=526;PY=530;hinges=(-1718,-1650)
instances=[];datum={}
def save_h(n,objs,origin=None):
 save(n,objs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-handle-'+n+'.glb'))
def rounded(y,z,h,w,r,N=16):
 q=[]
 for cy,cz,a in ((y+h/2-r,z+w/2-r,0),(y-h/2+r,z+w/2-r,pi/2),(y-h/2+r,z-w/2+r,pi),(y+h/2-r,z-w/2+r,3*pi/2)):
  for k in range(N+1):
   t=a+pi*k/(2*N);q.append((cy+r*cos(t),cz+r*sin(t)))
 return q
def contour(n,s,sections,mat,closed=True,cap=False):
 # Real curved strips around the hand opening, following the outer sheet.
 polys=[rounded(y,z,h,w,r) for x,y,z,h,w,r in sections];N=len(polys[0])
 vs=[pt(s,y,z,sections[j][0]) for j,p in enumerate(polys) for y,z in p];fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  i=(j+1)%len(polys)
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,i*N+l,i*N+k))
 if cap:fs.extend((tuple(reversed(range(N))),tuple(range((len(polys)-1)*N,len(polys)*N))))
 return mesh(n,vs,fs,mat,True)
def curv_ring(n,s,outer,inner,lo,hi,mat):
 # Extra radial subdivisions retain a real gap to the curved steel.
 sections=[]
 for x,ts in [(lo,range(13)),(hi,range(12,-1,-1))]:
  for j in ts:
   t=j/12;sections.append((x,*[mix(a,b,t) for a,b in zip(outer,inner)]))
 return contour(n,s,sections,mat)
def axial(n,r,h,p,mat,axis='x',N=48):
 o=cyl(n,r,h,p,mat,N=N)
 if axis=='x':o.rotation_euler.y=pi/2
 elif axis=='z':o.rotation_euler.x=pi/2
 return o
def ring(n,ri,ro,h,p,mat,axis='x'):
 q=axial(n,ro,h,p,mat,axis);cut(q,axial('_through_bore',ri,h+8,p,mat,axis));return q
def own(n,obs,side,g,ex):
 save_h(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
# Reusable small hardware. Nominal screw shown without a thread spec.
save_h('mount-screw',[axial('slide_handle.mount.shank',3.0,9.7,(-1.65,0,0),bright),axial('slide_handle.mount.hex',5.2,2.8,(-8.05,0,0),bright,N=6)],(0,0,0))
save_h('mount-washer',[ring('slide_handle.mount.washer',3.25,6.4,0.9,(0,0,0),bright)],(0,0,0))
save_h('hinge-pin',[axial('slide_handle.pin.shaft',1.5,15.0,(0,0,0),bright,'z'),axial('slide_handle.pin.head',2.45,.9,(0,0,-8.1),bright,'z')],(0,0,0))
save_h('long-hinge-pin',[axial('slide_handle.long_pin.shaft',1.5,23.0,(0,0,4),bright,'z'),axial('slide_handle.long_pin.head',2.45,.9,(0,0,-8.1),bright,'z')],(0,0,0))
save_h('hinge-spacer',[ring('slide_handle.hinge.nylon_spacer',1.72,2.7,.65,(0,0,0),nylon,'z')],(0,0,0))
# Four-turn illustrative spring. Separate spring, not a functional spec.
pts=[(2.4*cos(8*pi*j/128),2.4*sin(8*pi*j/128),-3.25+6.5*j/128) for j in range(129)]
save_h('return-spring',[tube('slide_handle.spring.volume',[(3.8,0,-3.25),*pts,(3.8,0,3.25)],.32,bright,N=12)],(0,0,0))
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s>0 else [0,pi,0]
 D=datum[side]={'mounts':[],'hinges':[]}
 # Rubber perimeter sits ~0.5 mm outboard of the sheet. An open inner
 # passage avoids filling either the actual stamping aperture or the bowl.
 O=(Y,Z,41,154,9);I=(Y,Z,31,107,9)
 q=curv_ring('slide_handle.'+side+'.perimeter_gasket',s,O,I,.45,1.45,seal)
 for z in mounts:cut(q,axial('_gasket_bore',4.5,18,pt(s,BY,z),bright))
 own('gasket-'+side,[q],side,'outer',ex(.033,-.033))
 # Rounded outer bezel; inner opening is a physical opening and the
 # outer profile is tapered on its visible face.
 q=contour('slide_handle.'+side+'.rounded_bezel',s,[(1.85,*O),(2.4,Y,Z,42,155,9),(4.8,Y,Z,40,152,9),(6.4,Y,Z,37,147,8),(7.1,Y,Z,35,142,7),(6.8,Y,Z,28,100,7),(2.1,Y,Z,29,102,7),(1.85,*I)],plastic)
 # Blind tapped-looking pockets terminate before the exterior face.
 for z in mounts:cut(q,axial('_blind_mount_pocket',3.5,7.9,pt(s,BY,z,-.0),bright))
 own('bezel-'+side,[q],side,'outer',ex(.077,.035))
 # Shallow, separately removable recessed cup: nested rounded contours
 # close the floor and form real curved side walls. Cross section follows
 # the 104 x 34 mm aperture; exact recess depth is estimated.
 q=contour('slide_handle.'+side+'.recessed_finger_bowl',s,[
  (-13,Y-1,Z,2,4,.9),(-13,Y-1,Z,7,62,3),(-11,Y-1,Z,20,89,6),(-3,Y,Z,25,96,7),
  (1.65,Y,Z,30.6,106.6,8.9),(1.65,Y,Z,22.7,94.2,6.2),(-2,Y,Z,22.4,93.5,6.4),
  (-9.7,Y-1,Z,17.2,86.5,5.5),(-11.7,Y-1,Z,7,59,3),(-11.7,Y-1,Z,2,4,.9)],liner,closed=False,cap=True)
 own('finger-bowl-'+side,[q],side,'outer',ex(-.048,-.064))
 # Stamped internal support ring; bolts pass through existing skin and
 # gasket. The genuine door opening remains clear.
 q=curv_ring('slide_handle.'+side+'.stamped_support_plate',s,(Y,Z,42,151,9),(Y,Z,36,110,10),-4.2,-2.0,grey)
 for z in mounts:cut(q,axial('_support_mount_bore',4,25,pt(s,BY,z),bright))
 own('support-'+side,[q],side,'inner',ex(-.075,.015))
 # Paddle occupies only the upper half of the working opening; lower
 # finger access and a true shadowed gap remain visible.
 q=contour('slide_handle.'+side+'.rounded_lift_paddle',s,[(6.6,PY,Z,10.5,91,4.6),(7.5,PY,Z,12,94,5.4),(10.7,PY,Z,12,94,5.4),(13.0,PY,Z,9.5,88,4.5)],plastic,closed=False,cap=True)
 obs=[q];forks=[]
 for j,z in enumerate(hinges):
  x=pt(s,HY,z,1.0)[0];p=(x,HY,z);D['hinges'].append(p)
  # Two eyes attached to the paddle, and independent fork pieces.
  lug=ring('slide_handle.paddle.hinge_eye',1.72,2.85,3.6,p,grey,'z')
  bridge=box('slide_handle.paddle.integral_ear',(x+s*4.3,HY+1.3,z),(5.8,4.0,3.6),plastic,.35)
  cut(bridge,axial('_hinge_clear',1.72,10,p,grey,'z'));obs.extend((lug,bridge))
  for dz in (-4.65,4.65):
   p2=(x,HY,z+dz)
   ear=ring('slide_handle.fixed_fork.eye',1.72,3.0,2.6,p2,grey,'z')
   # Fixed roots point towards the upper lip, leaving the separate paddle clear.
   root=box('slide_handle.fixed_fork.formed_root',(x-s*2.7,HY+1.5,z+dz),(4.2,2.6,2.6),grey,.35)
   cut(root,axial('_fork_clear',1.72,10,p2,grey,'z'));forks.extend((ear,root))
  add('long-hinge-pin' if j==0 else 'hinge-pin','hinge-pin-'+str(j),side,p,'inner',ex(-.05,.035,.048*(-1 if j==0 else 1)))
  for k,dz in enumerate((-2.6,2.6)):
   add('hinge-spacer','hinge-spacer-'+str(j)+'-'+str(k),side,(x,HY,z+dz),'inner',ex(-.042,.055,.034*(-1 if k==0 else 1)))
 # Spring set axially on first hinge axis, separated from fork and pin.
 z=hinges[0]+11.5;p=(pt(s,HY,hinges[0],1)[0],HY,z)
 add('return-spring','return-spring',side,p,'inner',ex(-.06,-.055,-.05))
 own('paddle-'+side,obs,side,'outer',ex(.118,.061))
 own('hinge-fork-'+side,forks,side,'inner',ex(-.092,.046))
 for j,z in enumerate(mounts):
  p=pt(s,BY,z);D['mounts'].append(p)
  add('mount-washer','mount-washer-'+str(j),side,pt(s,BY,z,-5.9),'inner',ex(-.06,-.036,.04*(-1 if j==0 else 1)),rx)
  add('mount-screw','mount-screw-'+str(j),side,pt(s,BY,z,0),'inner',ex(-.112,-.046,.055*(-1 if j==0 else 1)),rx)
 D['bowl']=pt(s,Y-4,Z);D['rim']=pt(s,Y-17,Z);D['paddle']=pt(s,PY,Z)
(P/'body_slide_handle_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('SLIDE_HANDLE_ASSETS',len(pos),'INSTANCES',len(instances))
