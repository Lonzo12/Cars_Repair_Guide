"""Original EXZ10 centre slide rail and roller detail. Static educational
reconstruction based on catalogue aggregate references and photo silhouette.
Dimensions and fit are explicitly approximate; no operational door motion."""
from pathlib import Path
P=Path(__file__).resolve().parent
# Reuse original door-side coordinate functions; no previous exports run.
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
railmat=material('Roll formed zinc-coated rail',(.52,.56,.59,1),.77,.32)
hingemat=material('Painted forged hinge steel',(.25,.29,.32,1),.67,.37)
poly=material('Dark nylon roller tread',(.085,.095,.105,1),.1,.42)
rub=material('EPDM rail protector',(.035,.042,.049,1),.03,.71)
zinc=material('Zinc coated fastener',(.64,.68,.71,1),.8,.3)
def save_rail(n,os,origin=None):
 save(n,os,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-rail-'+n+'.glb'))
def q(s,y,z,dx=0):return (CX+s*(qwidth(580,z,s)+dx),y,z)
def xdist(s,p):return s*(p[0]-CX)
def swept(n,s,zs,prof,mat):
 vs=[q(s,580+y,z,x) for z in zs for x,y in prof];N=len(prof);fs=[]
 for k in range(len(zs)-1):
  for j in range(N):
   l=(j+1)%N;fs.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(zs)-1)*N,len(zs)*N))]);return mesh(n,vs,fs,mat,True)
def rx(n,r,h,p,mat,N=48):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
def ring(n,r,ri,h,p,mat,axis='X'):
 m=(rx(n,r,h,p,mat,64) if axis=='X' else cyl(n,r,h,p,mat,64))
 cut(m,(rx('_bore',ri,h+5,p,mat,64) if axis=='X' else cyl('_bore',ri,h+5,p,mat,64)))
 return m
def sweep_arm(n,s,pts,h=11,t=1.2):
 pts=[Vector(a) for a in pts];vs=[];fs=[]
 for j,p in enumerate(pts):
  d=pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]
  b=Vector((-d.z,0,d.x)).normalized()*t
  for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(tuple(p+a*b+Vector((0,h/2*c,0))))
 for j in range(len(pts)-1):
  for k in range(4):l=(k+1)%4;fs.append((j*4+k,j*4+l,(j+1)*4+l,(j+1)*4+k))
 fs.extend([tuple(reversed(range(4))),tuple(range((len(pts)-1)*4,len(pts)*4))]);return mesh(n,vs,fs,hingemat,True)
def inner_surface(s,y,z):
 u=cl((z-(edge(y,0)-15))/((edge(y,1)+15)-(edge(y,0)-15)))
 v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 raised=6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)
 return depth(y,z,s)-47+raised
def ip(s,y,z,dx):return (CX+s*(inner_surface(s,y,z)+dx),y,z)
info={}
for side,s in [('rh',1),('lh',-1)]:
 # C-shaped open rail, following quarter crown. Both walls and rolled lips
 # are explicit solid faces, not a black painted stripe.
 zs=[-2472-j*(775/80) for j in range(81)]
 prof=[(-.3,-10),(-.3,-16.7),(-25,-16.7),(-25,16.7),(-.3,16.7),(-.3,10),(-2.5,10),(-2.5,14.5),(-22.8,14.5),(-22.8,-14.5),(-2.5,-14.5),(-2.5,-10)]
 r=swept('centre_rail.'+side+'.open_rolled_channel',s,zs,prof,railmat)
 save_rail('channel-'+side,[r])
 # Thin separate trim/protector lying on the actual quarter contour, above
 # channel mouth; clearance from panel and genuine attachment bores.
 def cover(u,v):
  z=-2478-762*u;y=599+9*v;return (CX+s*(qwidth(y,z,s)+.8),y,z)
 c=sheet('centre_rail.'+side+'.upper_weather_protector',cover,96,10,(s*2.3,0,0),rub)
 for z in (-2530,-2730,-2930,-3130,-3230):
  cut(c,rx('_cover_bore',2.6,100,q(s,603,z),zinc))
 save_rail('protector-'+side,[c])
 # Mount plate sits just inboard of the corresponding existing door inner
 # panel; two actual bolt clearance bores line up with its canonical bores.
 def mp(u,v):return ip(s,468+64*v,-2421+32*u,-3.3)
 b=sheet('centre_hinge.'+side+'.pierced_door_mount',mp,14,20,(-s*3,0,0),hingemat)
 for y in (476,524):cut(b,rx('_hinge_mount_bore',4.3,60,ip(s,y,-2405,0),zinc))
 save_rail('mount-'+side,[b])
 # Thin formed arm routes around the trailing door hem and into open rail.
 # Static only: not a door-motion or load calculation.
 arm=[ip(s,510,-2419,-10.5),ip(s,528,-2439,-11),ip(s,554,-2453,-13),
      ip(s,578,-2466.5,-13),q(s,580,-2466.5,7),q(s,580,-2480,7),q(s,580,-2495,7)]
 b=sweep_arm('centre_hinge.'+side+'.formed_offset_arm',s,arm,11,1.2)
 save_rail('arm-'+side,[b])
 # Carrier with two pierced bosses; optical joint to arm, unobstructed
 # roller axes run through actual bored wheels and washers.
 ca=q(s,580,-2522,7)
 p=box('centre_hinge.'+side+'.carrier_web',ca,(4.6,15,52),hingemat,1.6)
 for z in (-2505,-2537):cut(p,rx('_axis_bore',3.4,44,q(s,580,z,7),zinc))
 save_rail('carrier-'+side,[p])
 # Outer load wheel runs within C rail; separate hub ring and polymer tread.
 z=-2537;pc=q(s,580,z,-13.5)
 save_rail('load-wheel-'+side,[ring('load_roller.'+side+'.tread',11.9,5.7,8,pc,poly)])
 save_rail('load-hub-'+side,[ring('load_roller.'+side+'.bored_metal_hub',5.5,3.3,8.3,pc,zinc)])
 # Axis ends in the carrier boss. Bored ring and shaft have clearance.
 save_rail('load-pin-'+side,[rx('load_roller.'+side+'.shaft',3.1,28,q(s,580,z,-5.3),zinc)])
 save_rail('load-washer-'+side,[ring('load_roller.'+side+'.thrust_washer',5.5,3.3,1.4,q(s,580,z,-8.3),zinc)])
 # The stabilising roller has a vertical axis, separated from main wheel.
 z=-2505;pc=q(s,580,z,-13.5)
 save_rail('guide-wheel-'+side,[ring('guide_roller.'+side+'.nylon_tread',7.1,3.3,8,pc,poly,axis='Y')])
 save_rail('guide-pin-'+side,[cyl('guide_roller.'+side+'.vertical_shaft',3.1,17,pc,zinc,48)])
 # Separate L-shaped support for guide roller (under mouth opening).
 plate=box('guide_roller.'+side+'.lower_support',q(s,573.9,z,-5.8),(20,2.6,13),hingemat,.7)
 cut(plate,cyl('_vertical_support_bore',3.35,20,q(s,573.9,z,-13.5),zinc,48))
 save_rail('guide-support-'+side,[plate])
 # Separate end buffer, seated inside rail beyond roller travel.
 p=box('centre_rail.'+side+'.rear_rubber_buffer',q(s,580,-3237,-12.4),(17,25,12),rub,2.5)
 save_rail('buffer-'+side,[p])
 info[side]={'railRange':[-2472,-3247],'railY':580,'wheel':q(s,580,-2537,-13.5),'guide':q(s,580,-2505,-13.5),'arm':arm,'holeSamples':[(CX+s*(qwidth(603,z,s)+(3.1 if s<0 and z==-2530 else 1.8)),603,z) for z in (-2530,-2730,-2930,-3130,-3230)],'boltSamples':[ip(s,y,-2405,-3.1) for y in (476,524)]}
# Reusable separate screws. Mounted from outside in protector and inboard
# through canonical door holes. Dimensions educational, not torque data.
save_rail('protector-screw',[rx('protector_screw.shank',2.1,9,(-2,0,0),zinc),rx('protector_screw.head',4.1,2.3,(3.9,0,0),zinc)],(0,0,0))
save_rail('hinge-bolt',[rx('hinge_bolt.shank',3.8,10,(0,0,0),zinc),rx('hinge_bolt.hex_head',6.4,4,(-7.25,0,0),zinc,6)],(0,0,0))
(P/'body_slide_rail_positions.json').write_text(json.dumps({'assets':pos,'datum':info},indent=2)+'\n')
print('BODY_SLIDE_RAIL_ASSETS',len(pos))
