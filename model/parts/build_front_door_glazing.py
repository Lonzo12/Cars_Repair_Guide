"""EXZ10 front door glass, run channels, belt mouldings and weatherstrips.
Original reconstructed forms aligned to existing aperture, not measured CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_front_doors.py').read_text().split("for side,s in")[0])
from mathutils import Vector
from math import sin,cos,pi
glass=material('Tempered green-blue side glass, illustrative 4 mm',(.40,.67,.70,.28),.04,.16)
fleece=material('Flocked rubber glass run',(.042,.047,.049,1),.03,.88)
mould=material('Black satin belt moulding',(.035,.043,.046,1),.15,.36)
padmat=material('Glass setting rubber pad',(.075,.083,.086,1),.01,.79)
zinc=material('Zinc plated glass mounting shoe',(.63,.67,.70,1),.72,.40)
def glazing_save(n,obs,origin=None):
 save(n,obs,origin)
 (OUT/('body-side-'+n+'.glb')).rename(OUT/('body-door-glass-'+n+'.glb'))
def sweep(n,pts,prof,s,mat,closed=False):
 # Cross-section measured in X relative to local common surface and the
 # side-plane inward normal. Preserve a genuine open U-channel.
 N=len(prof);vs=[];fs=[]
 for j,(y,z) in enumerate(pts):
  a=Vector(pts[(j-1)%len(pts)] if closed or j>0 else pts[j])
  b=Vector(pts[(j+1)%len(pts)] if closed or j<len(pts)-1 else pts[j])
  d=(b-a).normalized();q=Vector((-d.y,d.x))
  # Front-up, roof-rearward, rear-down path; inner side points toward centre.
  q=-q
  for dep,dist in prof:
   yy,zz=Vector((y,z))+q*dist;vs.append(windowpt(s,yy,zz,dep))
 for j in range(len(pts) if closed else len(pts)-1):
  k=(j+1)%len(pts)
  for i in range(N):l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 if not closed:fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 return mesh(n,vs,fs,mat,True)
def extrude_x_y(n,prof,zlo,zhi,s,mat,N=24):
 # Long profile, tapered to match side curvature. Profile x coordinate is
 # absolute distance from vehicle center in mm; z is common datum.
 vs=[];fs=[];M=len(prof)
 for j in range(N+1):
  z=zlo+(zhi-zlo)*j/N
  for dx,y in prof:
   shift=1.1*sin(pi*j/N);vs.append((CX+s*(dx+shift),y,z))
 for j in range(N):
  for k in range(M):l=(k+1)%M;fs.append((j*M+k,j*M+l,(j+1)*M+l,(j+1)*M+k))
 fs.extend([tuple(reversed(range(M))),tuple(range(N*M,(N+1)*M))]);return mesh(n,vs,fs,mat,True)
def hollow_seal(n,points,r,ri,mat):
 # Swept hollow bulb; closed cavity and little wall thickness, rather than a
 # solid fake line. Rings are connected with an actual inner lumen.
 pts=[Vector(p) for p in points];N=24;vs=[];fs=[]
 for j,p in enumerate(pts):
  d=(pts[(j+1)%len(pts)]-pts[j-1]).normalized()
  v=d.cross(Vector((1,0,0))).normalized();w=d.cross(v).normalized()
  for rad in (r,ri):
   vs.extend([tuple(p+rad*(cos(2*pi*k/N)*v+sin(2*pi*k/N)*w)) for k in range(N)])
 for j in range(len(pts)):
  k=(j+1)%len(pts)
  for layer in (0,1):
   for i in range(N):
    l=(i+1)%N;a=j*2*N+layer*N;b=k*2*N+layer*N
    fs.append((a+i,a+l,b+l,b+i) if layer==0 else (a+i,b+i,b+l,a+l))
 return mesh(n,vs,fs,mat,True)
def glass_edge(y,key):
 if key==0:
  old=interp(y,[(566,-598),(590,-559),(619,front(619)-32)]) if y<619 else front(y)-32
  # Front lower corner now has a real separate mirror sail and vertical run.
  return min(old,interp(y,[(566,-663),(590,-674),(1090,-674)]))
 return interp(y,[(566,-1400),(590,-1420),(619,rear(619)+32)]) if y<619 else rear(y)+32
pinstances=[]
def add_shared(name,id,side,p,ex):
 pinstances.append(dict(name=name,id=id,side=side,p=[x*.001 for x in p],ex=ex,rot=[0,0,0] if side=='rh' else [0,pi,0]))
# Two same-reference glass shoes per door. The slot is open at the top.
# The lower lug has an actual mounting bore for the future regulator rail.
def shoe_profile(n,profile,length,mat):
 vs=[(x,y,z) for z in (-length/2,length/2) for x,y in profile];N=len(profile)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
q=shoe_profile('glass_shoe.open_channel',[(-5.4,-8),(5.4,-8),(5.4,4),(3.45,4),(3.45,-6),(-3.45,-6),(-3.45,4),(-5.4,4)],40,zinc)
lug=box('glass_shoe.regulator_mounting_lug',(0,-15,0),(3.4,14,28),zinc,1.8);cut(lug,cyl_x('_regulator_fastener_bore',4.4,22,(0,-15,0)))
glazing_save('shoe',[q,lug],(0,0,0))
q=shoe_profile('glass_shoe.rubber_setting_pad',[(-3.25,-5.7),(3.25,-5.7),(3.25,3.7),(2.2,3.7),(2.2,-1.1),(-2.2,-1.1),(-2.2,3.7),(-3.25,3.7)],38,padmat)
glazing_save('shoe-pad',[q],(0,0,0))
GLAZING_ORIGINS={'pane-rh': [652.7000069999999, 817.499995, -1001.100838], 'run-rh': [649.775803, 849.2770790000001, -1009.724051], 'pane-lh': [-859.600008, 817.499995, -1001.100838], 'run-lh': [-856.675804, 849.2770790000001, -1009.724051]}
for side,s in [('rh',1),('lh',-1)]:
 # A continuous side pane, with a true 4 mm thickness, reaching into the door.
 def pane(u,v):
  y=566+503*v;zf=glass_edge(y,0);zr=glass_edge(y,1);z=zf+(zr-zf)*u
  return windowpt(s,y,z,-7.5)
 q=sheet('door.glazing.'+side+'.tempered_side_pane',pane,65,48,(-s*4,0,0),glass)
 glazing_save('pane-'+side,[q],GLAZING_ORIGINS['pane-'+side])
 # Continuous rubber channel along the two posts and roof, open inward to glass.
 pts=[]
 for j in range(41):
  y=632+441*j/40;pts.append((y,min(front(y)-26,-666)))
 for j in range(1,21):
  t=j/20;pts.append((1073,(front(1073)-26)*(1-t)+(rear(1073)+26)*t))
 for j in range(1,41):
  y=1073-441*j/40;pts.append((y,rear(y)+26))
 prof=[(-14,.65),(-5,.65),(-5,7.4),(-6.5,7.4),(-6.5,2.1),(-12.5,2.1),(-12.5,7.4),(-14,7.4)]
 q=sweep('door.glazing.'+side+'.open_U_glass_run',pts,prof,s,fleece)
 glazing_save('run-'+side,[q],GLAZING_ORIGINS['run-'+side])
 # Outer and inner belt profiles flank the real slot; the lip ends near glass.
 q=extrude_x_y('door.glazing.'+side+'.outer_belt_moulding',[(824,591.1),(824,594.5),(814.5,594.5),(812.1,592.8),(809.4,592.1),(809.4,590.7),(812.2,590.7),(815.2,591.8),(820.2,590.7)],-500,-1430,s,mould)
 glazing_save('outer-belt-'+side,[q])
 q=extrude_x_y('door.glazing.'+side+'.inner_belt_weatherstrip',[(790.5,589.5),(790.5,594.0),(798.1,594.0),(801.2,592.7),(802.6,592.0),(802.6,590.8),(799.8,590.5),(797.5,591.0),(792.5,589.5)],-500,-1430,s,fleece)
 glazing_save('inner-belt-'+side,[q])
 # Primary door seal follows the perimeter just inboard; the bulb is hollow.
 # Corners follow the existing pressings and have clearance from hinges.
 points=[]
 for j in range(21):
  y=234+(590-234)*j/20;z=edge(y,0)-18-35*exp(-((y-570)/55)**2)
  points.append(pt(s,y,z,-24-18*exp(-((y-590)/12)**2)))
 for j in range(1,41):
  y=590+507*j/40;points.append(windowpt(s,y,front(y)-12-35*exp(-((y-570)/55)**2),-23-18*exp(-((y-590)/12)**2)))
 for j in range(1,21):
  t=j/20;y=1097;z=(front(y)-12)*(1-t)+(rear(y)+12)*t
  points.append(windowpt(s,y,z,-23))
 for j in range(1,41):
  y=1097-507*j/40;points.append(windowpt(s,y,rear(y)+12,-23))
 for j in range(1,21):
  y=590-(590-234)*j/20;points.append(pt(s,y,edge(y,1)+18,-24))
 for j in range(1,40):
  t=j/40;y=234;z=(edge(y,1)+18)*(1-t)+(edge(y,0)-18)*t;points.append(pt(s,y,z,-24))
 q=hollow_seal('door.glazing.'+side+'.continuous_hollow_weatherstrip',points,4.1,2.5,rubber)
 glazing_save('door-seal-'+side,[q])
 for j,z in enumerate((-790,-1240),1):
  for name,ex in [('shoe',(s*.045,-.06,0)),('shoe-pad',(-s*.04,-.03,.02))]:
   add_shared(name,name+'-'+side+'-'+str(j),side,(CX+s*806.5,566,z),ex)
(P/'front_door_glazing_positions.json').write_text(json.dumps(dict(assets=pos,shared=pinstances),indent=2)+'\n')
print('FRONT_DOOR_GLAZING_ASSETS',len(pos),'SHARED',len(pinstances))
