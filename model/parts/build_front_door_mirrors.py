"""Photo-informed original first-generation EXZ10 external mirror housings.
Educational shapes only, not exact dimensions, reflecting optics or factory
adjuster/hinge construction. Prepared for separate internal adjuster later."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('doormirror-'+n,obs,origin)
 pos[n]=pos.pop('doormirror-'+n)
 (OUT/('body-side-doormirror-'+n+'.glb')).rename(OUT/('body-door-mirror-'+n+'.glb'))
silver=material('Silver metallic external mirror paint',(.51,.56,.59,1),.69,.33)
polymer=material('Black satin mirror base and trim',(.055,.063,.068,1),.08,.53)
innertrim=material('Dark graphite interior triangle garnish',(.12,.135,.145,1),.025,.67)
gasketmat=material('EPDM mirror mounting gasket',(.042,.046,.049,1),.015,.83)
steelmat=material('Stamped mirror support steel',(.39,.45,.48,1),.72,.43)
bright=material('Bright plated mirror mount hardware',(.68,.72,.75,1),.78,.32)
glassmat=material('Pale silver blue mirror surface',(.72,.80,.83,1),.66,.19)
backmat=material('Black molded glass carrier',(.09,.10,.11,1),.035,.65)
def ringy(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_through_bore',ri,h+5,p,mat,64));return q
def trim_sheet(n,s,off,thick,mat):
 # The existing front sloping aperture is preserved, now with a separate
 # triangular mounting area in front of the new vertical glass edge.
 def p(u,v):
  y=624+96*v;zf=front(y)-31.6;z=zf+(-659-zf)*u
  return windowpt(s,y,z,off)
 return sheet(n,p,16,28,(s*thick,0,0),mat,True)
MOUNTS=[(638,-604),(632,-637),(673,-637)]
WIRE=(649,-616)
def holes(q,s):
 for y,z in MOUNTS:cut(q,ax('_mirror_mount_through_bore',3.35,80,windowpt(s,y,z),steelmat,64))
 y,z=WIRE;cut(q,ax('_mirror_cable_passage',7.3,85,windowpt(s,y,z),steelmat,64))
def xloft(n,s,sections,mat,caps=(0,-1)):
 polys=[[at(s,x,yy,zz) for yy,zz in rounded(y,z,h,w,r)] for x,y,z,h,w,r in sections];N=len(polys[0]);fs=[]
 for j in range(len(polys)-1):
  for i in range(N):
   k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 for j in caps:
  j=j%len(polys);fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def pad(n,s,y,z,h,w,r,mat):
 poly=rounded(y,z,h,w,r);N=len(poly)
 vs=[windowpt(s,yy,zz,1.25) for yy,zz in poly]+[at(s,825,yy,zz) for yy,zz in poly]
 fs=[tuple(range(N)),tuple(range(N,2*N))]+[(i,(i+1)%N,N+(i+1)%N,N+i) for i in range(N)]
 return mesh(n,vs,fs,mat,True)
# Rounded capsule outline, asymmetric across the width with a gently tapered
# outboard end. z increases toward the vehicle nose. All dimensions estimates.
MX=933;MY=678;MZ=-690;PIV=(876,637,-660)
def spow(a,e):return copysign(abs(a)**e,a)
from math import copysign
def outline(s,dep,rx,ry,N=96):
 out=[]
 for j in range(N):
  t=2*pi*j/N;hx=spow(cos(t),.68);hy=spow(sin(t),.75)
  x=MX+rx*hx;y=MY+ry*hy*(1-.055*hx)-.045*(x-MX)
  z=MZ+dep+.105*(x-MX)
  out.append(at(s,x,y,z))
 return out
def zloft(n,s,sections,mat,closed=False,caps=(),skip=()):
 polys=[outline(s,*p) for p in sections];N=len(polys[0]);fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  if j in skip:continue
  k=(j+1)%len(polys)
  for i in range(N):l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def curved_glass(n,s,mat):
 # Real 2.5 mm thick curved elliptical mirror surface, not a transparent plane.
 N=96;R=12;vs=[]
 for layer in (0,1):
  for k in range(R+1):
   f=max(.001,k/R)
   for j in range(N):
    p=outline(s,-2.35+1.25*f*f+layer*2.5,77.8*f,45.5*f,N)[j];vs.append(p)
 L=(R+1)*N;fs=[]
 for k in range(R):
  for j in range(N):
   l=(j+1)%N;a=k*N+j;b=k*N+l;c=(k+1)*N+l;d=(k+1)*N+j
   fs.extend(((a,b,c,d),(L+a,L+d,L+c,L+b)))
 for k in (R,):
  for j in range(N):
   l=(j+1)%N;a=k*N+j;b=k*N+l;fs.append((a,L+a,L+b,b))
 fs.extend([tuple(range(N)),tuple(range(L,L+N))])
 return mesh(n,vs,fs,mat,True)
# Shared fasteners/generic clips: true holes and through studs, approximate.
shared('stud',[ax('mirror.mounting_stud',2.75,18.4,(0,0,0),bright,48)])
shared('washer',[ringx('mirror.flat_washer',3.12,6.3,1.15,(0,0,0),bright)])
q=ax('mirror.hex_mount_nut',5.55,4.0,(0,0,0),bright,6);cut(q,ax('_nut_bore',3.05,9,(0,0,0),bright,48));shared('nut',[q])
shared('carrier-clip',[box('mirror.carrier_retaining_tab',(0,0,0),(9,4.0,3.1),backmat,.45)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rot=[0,0,0] if s==1 else [0,pi,0]
 q=trim_sheet('mirror.'+side+'.pierced_window_sail_plate',s,-8.6,2.2,steelmat);holes(q,s);own('sail-'+side,[q],side,'mount',ex(.045,.045,-.015))
 q=trim_sheet('mirror.'+side+'.weather_seal_triangle',s,-6.15,3.25,gasketmat);holes(q,s);own('gasket-'+side,[q],side,'mount',ex(.08,.055,-.025))
 q=trim_sheet('mirror.'+side+'.black_outer_triangle',s,-2.7,3.65,polymer);holes(q,s)
 p=pad('mirror.'+side+'.curved_stalk_mounting_pad',s,646,-618,25,35,6,polymer)
 holes(p,s)
 own('base-triangle-'+side,[q,p],side,'mount',ex(.12,.055,-.03))
 # Inner cabin-facing garnish conceals mount nuts and cable entry; removed
 # to inspect the actual holes. No actual clip design or strength claimed.
 q=trim_sheet('mirror.'+side+'.inner_sail_garnish',s,-24.2,2.6,innertrim);own('inner-garnish-'+side,[q],side,'mount',ex(-.12,.08,-.02))
 # Independent front divider strip fits the real vertical glass channel.
 q=sheet('mirror.'+side+'.vertical_glass_divider',lambda u,v:windowpt(s,621+106*v,-661.4-2.1*u,-13.9+8.6*u),4,26,(s*1.3,0,0),polymer)
 own('divider-'+side,[q],side,'mount',ex(-.06,.11,.04))
 for j,(y,z) in enumerate(MOUNTS):
  add('stud','stud'+str(j),s,side,windowpt(s,y,z,-8.35),'mount',ex(.08,.1,.03),rot)
  add('washer','washer'+str(j),s,side,windowpt(s,y,z,-10.6),'mount',ex(-.08,.10,.02),rot)
  add('nut','nut'+str(j),s,side,windowpt(s,y,z,-13.3),'mount',ex(-.14,.10,.02),rot)
 # Original tapering hollow stalk and pivot seat. Cable pass is a curved
 # cylindrical lumen, not a painted line.
 stalk=xloft('mirror.'+side+'.hollow_stalk',s,[
  (825.3,646,-618,24.4,34.4,6),(834,643,-623,24,35,7),
  (849,624,-641,26,37,9),(867,611,-657,21,36,10),(882,610,-660,18,31,8)
 ],polymer)
 cable=[at(s,818,649,-616),at(s,832,645,-623),at(s,851,624,-641),at(s,868,610,-658),at(s,876,625,-660)]
 cut(stalk,tube('_stalk_cable_lumen',cable,5.4,polymer,N=40))
 cut(stalk,cyl('_pivot_stalk_bore',10.0,70,at(s,876,620,-660),steelmat,64))
 cut(stalk,cyl('_pivot_seat_counterbore',16.75,20,at(s,876,632.3,-660),steelmat,80))
 own('stalk-'+side,[stalk],side,'pivot',ex(.16,-.055,.01))
 # Real annular pivot components around a common vertical axis, central
 # cable bore; actual folding/drive mechanism is future separate geometry.
 q=ringy('mirror.pivot_lower_seat',10.2,16.5,3.1,at(s,876,624.0,-660),steelmat)
 own('pivot-seat-'+side,[q],side,'pivot',ex(.18,-.06,.02))
 q=ringy('mirror.hollow_pivot_sleeve',6.5,9.6,37.0,at(s,876,642.8,-660),steelmat)
 own('pivot-sleeve-'+side,[q],side,'pivot',ex(.18,-.09,.025))
 q=ringy('mirror.pivot_retaining_washer',9.8,12.2,1.5,at(s,876,662.4,-660),bright)
 own('pivot-washer-'+side,[q],side,'pivot',ex(.22,-.09,.025))
 # Hollow painted shell, rounded forward dome, real rear opening and
 # pierced lower mount. Glass, bezel and backplate are independent.
 q=zloft('mirror.'+side+'.hollow_painted_shell',s,[
  (0,84.8,51.8),(8,87,54),(31,84.5,52.5),(52,70,46),(69,43,31),(77,10,7),
  (74,10,7),(66.5,40,28.5),(49.5,67.2,43.0),(28.5,81.7,49.5),(7.5,84.0,51.0),(0,81.8,48.9)
 ],silver,closed=True,caps=(5,6),skip=(5,))
 # remove bridge between the very small front sections to avoid internal
 # doubled surfaces by using a sealed forward dome and real lower bore.
 cut(q,cyl('_mirror_lower_pivot_passage',10.05,50,at(s,876,640,-660),steelmat,64))
 own('shell-'+side,[q],side,'shell',ex(.20,.08,.11))
 q=zloft('mirror.'+side+'.rear_black_bezel',s,[
  (-3.35,84.5,51.6),(-.35,84.5,51.6),(-.35,78.7,46.3),(-3.35,78.7,46.3)
 ],polymer,closed=True)
 own('bezel-'+side,[q],side,'glass',ex(.13,.04,-.105))
 q=curved_glass('mirror.'+side+'.curved_thick_reflecting_glass',s,glassmat)
 own('glass-'+side,[q],side,'glass',ex(.10,.015,-.17))
 q=zloft('mirror.'+side+'.molded_glass_backplate',s,[(2.9,75.2,43.9),(5.4,75.2,43.9)],backmat,caps=(0,1))
 own('backplate-'+side,[q],side,'glass',ex(.055,.035,-.07))
 for j,(x,y) in enumerate(((905,710),(961,710),(905,646),(961,646))):
  add('carrier-clip','carrier-clip'+str(j),s,side,at(s,x,y,MZ+7.9+.105*(x-MX)),'glass',ex(.09,.12,-.03),rot)
(P/'front_door_mirror_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(mounts=MOUNTS,wire=WIRE,pivot=PIV,glassCenter=[MX,MY,MZ],sailRear=-659)),indent=2)+'\n')
print('FRONT_DOOR_MIRRORS',len(pos),len(instances))
