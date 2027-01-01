"""Original educational visual exterior of front/rear closure assemblies.
Catalog confirms distinct handed service assemblies; all contours and positions
are illustrative. Opaque bodies, no functional internal security geometry."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
steel=material('Passivated steel closure face',(.60,.64,.67,1),.81,.35)
silver=material('Bright galvanized striker',(.74,.76,.78,1),.82,.31)
case=material('Dark molded closure module',(.067,.076,.085,1),.09,.47)
seal=material('Black closure mounting seal',(.035,.039,.044,1),.01,.80)
press=material('Stamped closure mounting support',(.37,.43,.46,1),.70,.45)
def xyz(s,x,y,z):return (CX+s*x,y,z)
def save_l(n,obs,origin=None):
 save(n,obs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-latch-'+n+'.glb'))
def axial(n,r,h,p,mat,N=48):return cyl(n,r,h,p,mat,N,'Z')
def ring(n,ri,ro,h,p,mat):
 o=axial(n,ro,h,p,mat);cut(o,axial('_bore',ri,h+8,p,mat));return o
def rounded(x,y,w,h,r,N=12):
 q=[]
 for xx,yy,t in ((x+w/2-r,y+h/2-r,0),(x-w/2+r,y+h/2-r,pi/2),(x-w/2+r,y-h/2+r,pi),(x+w/2-r,y-h/2+r,3*pi/2)):
  q.extend([(xx+r*cos(t+pi*j/(2*N)),yy+r*sin(t+pi*j/(2*N))) for j in range(N+1)])
 return q
def layer(n,s,x,y,w,h,r,zfn,lo,hi,mat):
 p=rounded(x,y,w,h,r);N=len(p);v=[xyz(s,xx,yy,zfn(xx,yy)+d) for d in (lo,hi) for xx,yy in p]
 return mesh(n,v,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],mat)
def loft(n,s,sections,zfn,mat):
 polys=[rounded(x,y,w,h,r) for d,x,y,w,h,r in sections];N=len(polys[0]);vs=[xyz(s,x,y,zfn(x,y)+sections[j][0]) for j,p in enumerate(polys) for x,y in p]
 fs=[tuple(reversed(range(N))),tuple(range((len(polys)-1)*N,len(polys)*N))]
 for j in range(len(polys)-1):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 return mesh(n,vs,fs,mat,True)
instances=[];datum={}
def own(n,obs,side,g,ex):
 save_l(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save_l(n,obs,(0,0,0))
# Visible fasteners with generic hex recesses, not actual threads or torque spec.
def screw(n,r,rr,ln,h,mat):
 sh=axial(n+'.shank',r,ln,(0,0,-ln/2),mat)
 head=axial(n+'.head',rr,h,(0,0,h/2+.1),mat,N=48)
 cut(head,axial('_illustrative_recess',rr*.42,h*.65,(0,0,h+.15),case,6))
 return [sh,head]
shared('face-screw',screw('slide_closure.face_screw',2.55,4.65,7.1,2.2,steel))
shared('face-washer',[ring('slide_closure.face_washer',2.85,4.9,.7,(0,0,0),steel)])
shared('striker-screw',screw('slide_closure.striker_screw',3.0,5.0,4.1,2.6,silver))
shared('striker-washer',[ring('slide_closure.striker_washer',3.3,5.35,.8,(0,0,0),silver)])
# Separate generic rounded external loop, unrelated to real engagement
# geometry. The two catalog reference types have distinct visual plates.
def loop(n,w,h,r):
 pts=[(0,-w/2,0),(0,-w/2,h-r)]
 pts += [(0,-w/2+r+r*cos(pi-pi/2*j/12),h-r+r*sin(pi-pi/2*j/12)) for j in range(1,13)]
 pts += [(0,w/2-r,h)]
 pts += [(0,w/2-r+r*cos(pi/2-pi/2*j/12),h-r+r*sin(pi/2-pi/2*j/12)) for j in range(1,13)]
 pts += [(0,w/2,0)]
 shared(n,[tube('slide_closure.rounded_exterior_loop',pts,2.5,silver,N=20)])
loop('front-loop',17,7.0,3.8);loop('rear-loop',22,9.0,4.6)
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 D=datum[side]={}
 for end in ('front','rear'):
  front=end=='front';f=1 if front else -1
  # These approximate placements are reconciled to the old stylized door,
  # not to an actual vehicle latch engagement or adjustment procedure.
  y=420 if front else 398
  x=772 if front else depth(y,-2450,s)-72
  z=-1584 if front else -2449
  h=62 if front else 74;w=30 if front else 32
  key=end+'-'+side
  flat=lambda xx,yy:z
  D[end]={'face':xyz(s,x,y,z),'mounts':[],'strikerMounts':[]}
  mounts=[(x-7,y-h/2+8),(x+7,y+h/2-8)]
  # Contoured steel return plate is separate from original door sheets.
  # Avoid reproducing a security/release aperture; only ordinary screw bores.
  q=layer('slide_closure.'+key+'.door_return_plate',s,x,y,w,h,4,flat,-f*3.4,-f*1.7,press)
  for xx,yy in mounts:cut(q,axial('_return_mount_clearance',3.0,24,xyz(s,xx,yy,z),steel))
  # Small bent extension on the illustrative return plate reaches the
  # adjacent inner-panel edge. It is kept clear of the continuous seal.
  if front:
   def wing(u,v):
    yy=y-17+34*v
    return xyz(s,x+14+1.6*u,yy,z-2.6-8.8*u)
  else:
   def wing(u,v):
    yy=y-20+40*v
    xx=mix(x+w/2-.15,depth(yy,-2450,s)-47.5,u)
    return xyz(s,xx,yy,z+2.55-4.4*smooth(min(1,4*u)))
  tab=sheet('slide_closure.'+key+'.formed_return_tab',wing,18,12,(0,0,.85),press,True)
  own('return-'+key,[q,tab],side,end,ex(-.065,-.045,-f*.07))
  q=layer('slide_closure.'+key+'.perimeter_seal',s,x,y,w-1.3,h-1.5,4.2,flat,-f*1.35,-f*.55,seal)
  for xx,yy in mounts:cut(q,axial('_seal_mount_clearance',3.0,24,xyz(s,xx,yy,z),steel))
  own('gasket-'+key,[q],side,end,ex(.045,-.055,-f*.045))
  q=layer('slide_closure.'+key+'.face_plate',s,x,y,w-2,h-2,4,flat,-f*.15,f*1.95,steel)
  for xx,yy in mounts:cut(q,axial('_face_mount_clearance',3.0,20,xyz(s,xx,yy,z),steel))
  # Visual shallow press mark, nonfunctional and no locking opening.
  cut(q,box('_shallow_press_mark',xyz(s,x,y,z+f*1.9),(9,h*.39,1.05),steel,1.3))
  own('face-'+key,[q],side,end,ex(.065,.055,f*.075))
  # Distinct front/rear black encapsulated service bodies with a stepped
  # contour and rounded edges. Do not model inner latches/cams/links.
  sections=[(-f*3.75,x,y,w-3,h-3,4.3),(-f*5.4,x,y,w-2,h-4,4.5),(-f*(14 if front else 20),x-.8,y+1,w-5,h-9,4.3),(-f*(18 if front else 25),x-.8,y+1,w-8,h-15,3.5)]
  q=loft('slide_closure.'+key+'.opaque_service_housing',s,sections,flat,case)
  for xx,yy in mounts:cut(q,axial('_housing_fastener_pocket',3.1,18,xyz(s,xx,yy,z-f*4.0),steel))
  # Small ribs on the opaque back surface, molded into one housing model.
  rz=z-f*(18.55 if front else 25.55)
  ribs=[box('slide_closure.'+key+'.molded_rear_rib',xyz(s,x-.8,y+dy,rz),(w-13,1.5,.9),case,.28) for dy in (-11,-5,1,7,13)]
  own('housing-'+key,[q,*ribs],side,end,ex(-.10,.09,-f*.085))
  for j,(xx,yy) in enumerate(mounts):
   D[end]['mounts'].append(xyz(s,xx,yy,z));rot=[0,0,0] if f>0 else [0,pi,0]
   add('face-washer','face-washer-'+end+str(j),side,xyz(s,xx,yy,z+f*2.45),end,ex(.08,.035,f*.115),rot)
   add('face-screw','face-bolt-'+end+str(j),side,xyz(s,xx,yy,z+f*2.95),end,ex(.12,.06,f*.145),rot)
  # Existing B-pillar has an oblique aft return face; rear quarter has
  # an open leading edge. Use an independent illustrative formed return.
  # Body-side flange is nominally opposite the door edge module only.
  if front:
   sx,sy=793,420
   def body_z(xx,yy):return -1561.1+.25*(xx-785)-.016*(yy-430)
   # Negative z points towards the sliding door from the B pillar.
   sf=-1;lo=1.3
  else:
   sx,sy=depth(y,-2470,s)-69,398
   def body_z(xx,yy):return -2484
   sf=1;lo=0
  plateW=20 if front else 26;plateH=50 if front else 59
  bys=(sy-18,sy+18) if front else (sy-22,sy+22)
  # Support is a distinct stamped plate, with holes through the plate,
  # not an exact factory reinforcement or chassis bore pattern.
  # Front surface offsets are on the rear side of the oblique pillar.
  for nm,d0,d1,mat in [('striker-support',lo,lo+1.8,press),('striker-shim',lo+2.1,lo+2.8,seal),('striker-plate',lo+3.05,lo+5.25,silver)]:
   p=layer('slide_closure.'+key+'.'+nm,s,sx,sy,plateW+(2 if nm=='striker-support' else 0),plateH+(3 if nm=='striker-support' else 0),4.4,body_z,sf*d0,sf*d1,mat)
   for syy in bys:cut(p,axial('_striker_mount_clearance',3.55,30,xyz(s,sx,syy,body_z(sx,syy)),steel))
   obs=[p]
   if not front and nm=='striker-support':
    # Formed leading-edge support reaches the existing quarter skin; the
    # shape is entirely illustrative and carries no strength assertion.
    def wing(u,v):
     yy=sy-19+38*v
     xx=mix(sx+(plateW+2)/2-.1,qwidth(yy,-2484,s)-3.1,u)
     return xyz(s,xx,yy,body_z(xx,yy)+.9-1.8*smooth(u))
    obs.append(sheet('slide_closure.'+key+'.quarter_return_tab',wing,26,14,(0,0,.8),press,True))
   own(nm+'-'+key,obs,side,'striker-'+end,ex(-.065 if nm=='striker-support' else -.04,.037 if nm=='striker-plate' else -.035,sf*(d0*.013+.04)))
  # Loop is a separate generic exterior visual. It deliberately does not
  # reproduce an actual latch's engagement and has no motion simulation.
  pz=body_z(sx,sy)+sf*(lo+5.25+2.8)
  rot=[0,0,0] if sf>0 else [0,pi,0]
  add(end+'-loop',end+'-loop',side,xyz(s,sx,sy,pz),'striker-'+end,ex(-.075,.065,sf*.09),rot)
  for j,yy in enumerate(bys):
   zz=body_z(sx,yy)+sf*(lo+5.25);D[end]['strikerMounts'].append(xyz(s,sx,yy,zz))
   # Washers on the visible return, adjusted along ordinary axis only.
   add('striker-washer','striker-washer-'+end+str(j),side,xyz(s,sx,yy,zz+sf*(1.95 if front else .8)),'striker-'+end,ex(-.07,-.045,sf*.11),rot)
   add('striker-screw','striker-bolt-'+end+str(j),side,xyz(s,sx,yy,zz+sf*(2.65 if front else 1.5)),'striker-'+end,ex(-.10,-.065,sf*.14),rot)
(P/'body_slide_latch_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('SLIDE_LATCH_ASSETS',len(pos),'INSTANCES',len(instances))
