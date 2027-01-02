"""Original educational EXZ10 instrument-panel frame, EPC 550637-D.
No exact measurements or proven factory attachment. Hollow stepped beam,
welded tabs, two open channel brace assemblies, clip nut and lock nuts.
"""
from pathlib import Path
from mathutils import Vector
import bpy,bmesh,math,json
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-instrument-reinforcement-'+name+'.glb'"))
gray=mat('Dark zinc e-coated reinforcement steel',(.27,.31,.33),.72,.40)
plate=mat('Pressed galvanized steel brackets',(.48,.52,.55),.76,.44)
spring=mat('Dark spring steel captive nut',(.22,.25,.28),.75,.39)
assets={};instances=[]
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
def roundrect(w,h,r):
 out=[]
 for cx,cy,start in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)]:
  for k in range(9):
   a=math.radians(start+90*k/8);out.append((cx+r*math.cos(a),cy+r*math.sin(a)))
 return out
def circle(x,y,r,N=48):return [(x+r*math.cos(2*math.pi*k/N),y+r*math.sin(2*math.pi*k/N)) for k in range(N)]
def plate2(n,p,axes,w,h,r,t,holes,mat0=plate):
 loops=[roundrect(w,h,r)]+[circle(*a) for a in holes];pts=[];edges=[];faces=[]
 for l in loops:
  j=len(pts);pts.extend(l);edges.extend((j+k,j+(k+1)%len(l)) for k in range(len(l)));faces.append(list(range(j,j+len(l))))
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(q) for q in pts],edges,faces,1,.00001,True)
 fs=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1]
 used=sorted(set(k for f in fs for k in f));mp={k:i for i,k in enumerate(used)};V=[V[k] for k in used];fs=[tuple(mp[k] for k in f) for f in fs];N=len(V)
 a,b=map(Vector,axes);c=a.cross(b).normalized();p=Vector(p)
 vs=[tuple(p+a*q.x+b*q.y+c*z) for z in (-t/2,t/2) for q in V]
 bd=Counter(tuple(sorted((a,b))) for f in fs for a,b in zip(f,f[1:]+f[:1]))
 return mesh(n,vs,fs+[tuple(N+k for k in reversed(f)) for f in fs]+[(a,b,b+N,a+N) for (a,b),count in bd.items() if count==1],mat0)
YZ=[(0,1,0),(0,0,1)];XY=[(1,0,0),(0,1,0)];XZ=[(1,0,0),(0,0,1)]
def add(n,objs,ref,ru,en,origin,grp,ex,placements=None):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 if placements is None:instances.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=grp,ex=ex))
 else:
  for id,p,r,e in placements:instances.append(dict(id=id,asset=n,p=[(p[0]+CX)/1000,p[1]/1000,p[2]/1000],r=r,group=grp,ex=e))
def put(id,asset,p,r,grp='fasteners',ex=(0,.08,-.10)):
 instances.append(dict(id=id,asset=asset,p=[(p[0]+CX)/1000,p[1]/1000,p[2]/1000],r=list(r),group=grp,ex=list(ex)))
# Step drawn on EPC to the left of center, smaller LH tube, larger RH.
# This model uses a smoothly tapered stepped circular tube with a slight
# longitudinal offset. Outer and inner skin share a closed end annulus.
EY=704;EZ=-748;LX=-624;RX=624
rings=[(LX+2,697,-748,17.5),(LX+4,697,-748,18.8),(-280,697,-748,18.8),(-257,697,-748,18.8),(-236,704,-754,23.7),(-214,704,-754,24.1),(RX-5,704,-754,24.1),(RX-2,704,-754,23.0)]
N=64;v=[];f=[]
for inner in (False,True):
 for x,y,z,r in rings:
  r-=2.1 if inner else 0
  v.extend((x,y+r*math.cos(2*math.pi*k/N),z+r*math.sin(2*math.pi*k/N)) for k in range(N))
M=N*len(rings)
for j in range(len(rings)-1):
 for k in range(N):
  q=(k+1)%N;a=j*N+k;b=j*N+q;c=(j+1)*N+q;d=(j+1)*N+k
  f.extend([(a,b,c,d),(M+a,M+d,M+c,M+b)])
for j in (0,len(rings)-1):
 for k in range(N):
  a=j*N+k;b=j*N+(k+1)%N;f.append((a,b,M+b,M+a))
tube=mesh('instrument_reinforcement.stepped_thin_wall_tube',v,f,gray,True);objs=[tube]
# Welded-on end flanges with two real bolt holes each and an access
# opening continuing the hollow beam. Keep slight model separation.
endholes=[]
for side,x,y,z,r,offset,ht in [('lh',LX-0.1,697,-748,17.5,30,78),('rh',RX+0.1,704,-754,23.0,34,90)]:
 q=plate2('beam.'+side+'.formed_end_plate',(x,y,z),YZ,ht,58,4,3.2,[(0,0,r-2.1),(-offset,0,5.4),(offset,0,5.4)])
 for sy in (-1,1):
  yy=y+sy*offset
  endholes.append((side,sy,x,yy,z))
 objs.append(q)
# Folded mount tabs read as separate weldments in the aggregate.
# Two vertical brace mounting tabs extend below the beam with Z bores.
brace_tops=[(-75,650,-780),(155,650,-780)]
for j,(x,y,z) in enumerate(brace_tops,1):
 # upper flange attaches near underside of round tube at its rear edge.
 q=plate2('beam.integral_brace_tab_'+str(j),(x,656,z),XY,36,46,4,3.2,[(0,y-656,5.4)]);objs.append(q)
 # curved triangular top gusset leaves the hole and tube cavity clear
 q=box('beam.integral_brace_return_'+str(j),(x,678,-770.1),(27,3.0,16),plate,2);objs.append(q)
# One upper clip carrier at mid-span; hole is perpendicular to the plate.
clipx=-70;clipy=734;clipz=-754
q=plate2('beam.upper_captive_nut_carrier',(clipx,clipy,clipz),XZ,24,21,2,2.2,[(0,0,3.2)]);objs.append(q)
for dx in (-12.8,12.8):
 q=box('beam.captive_carrier_folded_riser',(clipx+dx,730.5,clipz),(1.4,4.6,12),plate,.15);objs.append(q)
# Asymmetric upper tabs and two broad RH attachment shelves, as on drawing.
for j,(x,y,z,w,h) in enumerate([(-480,724,-748,24,27),(-335,724,-748,22,23),(85,735,-754,24,37),(370,741,-754,43,37)]):
 # narrow tangential attachment above the tube, with through opening
 start=717 if x<-257 else 729;top=start+h
 q=plate2('beam.upper_tab_'+str(j),(x,(start+top)/2,z-8),XY,w,h,3,2.8,[(0,h/2-10,3.8)]);objs.append(q)
for j,x in enumerate((420,535),1):
 # horizontal stamped shelf rearward of the RH beam; does not assert
 # measured connection to the previous steering support.
 q=plate2('beam.rh_welded_support_shelf_'+str(j),(x,691,-800),XZ,46,48,5,3.2,[(0,-9,5.4)]);objs.append(q)
 # short folded end
 q=box('beam.rh_shelf_return_'+str(j),(x,700,-825.8),(42,15,3),plate,2);objs.append(q)
add('beam',objs,'55330-46010','Поперечина торпедо: полая труба с приварными лапками','Instrument panel reinforcement assembly',(0,EY,-754),'beam',[0,.22,.15])
# Form an open C channel along the kinked vertical centerline. Each station
# in common coordinates, profile in X/Z with open side toward cabin.
# The same part includes lower foot and upper bent pierced flange.
def open_channel(n,stations,w=30,d=18,t=2.2):
 P=[(-w/2,-d/2),(-w/2,d/2),(w/2,d/2),(w/2,-d/2),(w/2-t,-d/2),(w/2-t,d/2-t),(-w/2+t,d/2-t),(-w/2+t,-d/2)]
 v=[];N=len(P)
 for x,y,z in stations:v.extend((x+a,y,z+b) for a,b in P)
 f=[tuple(reversed(range(N))),tuple(range((len(stations)-1)*N,len(stations)*N))]
 for j in range(len(stations)-1):
  for k in range(N):
   l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 return mesh(n,v,f,gray)
for index,(tx,fy,fz,way,ref) in enumerate([(-75,215,-713.5,-1,'55307-46010'),(155,215,-686.5,1,'55306-46010')],1):
 # Lower feet fit the two holes in the prior illustrative floor bracket.
 # Separate vertical supports diverge around the centre HVAC space.
 bx=35;topz=-774
 stations=[(bx,fy+3.2,fz+5),(bx+way*5,244,fz+3),(bx+way*37,318,fz-6),(tx+way*13,516,topz+22),(tx+way*8,563,topz+8),(tx,612,topz),(tx,629,topz)]
 q=open_channel('brace.'+ref+'.open_stamped_section',stations,28 if way<0 else 33,16,2.1)
 foot=plate2('brace.'+ref+'.lower_pierced_foot',(bx,fy,fz),XZ,36,22,3,3,[(0,0,5.4)])
 upper=plate2('brace.'+ref+'.upper_bent_mounting_plate',(tx,648,-776.2),XY,32,36,3,3,[(0,2,5.4)])
 ears=[]
 # Two small tabs for the finish panel/duct mount as drawn; genuine holes.
 for jj,(x,y,z) in enumerate((stations[2],stations[4])):
  z0=z-18
  e=plate2('brace.'+ref+'.integral_lateral_tab_'+str(jj),(x+way*((14 if way<0 else 16.5)+12.3),y,z0),XZ,24,20,2,3,[(0,0,3.4)])
  ears.append(e)
 add('brace-'+('two' if way<0 else 'one'),[q,foot,upper,*ears],ref,'Стойка каркаса торпедо №'+('2' if way<0 else '1'),'Instrument panel brace No.'+('2' if way<0 else '1'),(tx,438,-730),'braces',[way*.12,-.18,0])
# Small angle bracket underneath the centre finish (different SKU from
# previous 55378 glovebox latch bracket).
q=cross_sweep('lower_finish_mount.bent_bracket',[(-20,0,0),(20,0,0)],[(-848,516),(-827,516),(-827,537),(-824,537),(-824,513),(-848,513)],plate)
cut(q,cyl('_horizontal_attachment_bore',3.3,15,(0,515,-837),plate,N=40))
cut(q,cyl('_upright_attachment_bore',3.3,14,(0,527,-825.5),plate,N=40,axis='Z'))
add('finish-bracket',[q],'55381-46010','Угловой кронштейн крепления нижней облицовки','Instrument finish panel mounting bracket No.1',(0,525,-838),'braces',[0,-.13,-.13])
# Flanged hex lock nut: one coherent turned through-bore body. Native Z
# axis follows the already existing 90105-08120 bolt model.
def hex_nut(n,r0=5.15,R=7.9,Rf=9.6,h=6.2):
 N=72;v=[];f=[]
 prof=[(Rf,-h/2,False),(Rf,-h/2+1.2,False),(R,-h/2+1.8,True),(R,h/2-1.0,True),(R*.90,h/2,True),(r0,h/2,False),(r0,-h/2,False)]
 for r,z,hexagonal in prof:
  for k in range(N):
   a=2*math.pi*k/N
   rad=r*math.cos(math.pi/6)/math.cos((a+math.pi/6)%(math.pi/3)-math.pi/6) if hexagonal else r
   v.append((rad*math.cos(a),rad*math.sin(a),z))
 for j in range(len(prof)):
  q=(j+1)%len(prof)
  for k in range(N):
   l=(k+1)%N;f.append((j*N+k,j*N+l,q*N+l,q*N+k))
 return mesh(n,v,f,zinc,True)
nut=hex_nut('instrument_reinforcement.flanged_through_nut')
# End fasteners along +/- X; bolt in the real flange holes, nut on inner face.
nutplaces=[]
for side,sy,x,y,z in endholes:
 sg=-1 if side=='lh' else 1
 name=side+('-upper' if sy>0 else '-lower')
 # The existing bolt has its washer face at local z=0, shank at negative z.
 put('end-bolt-'+name,'existing-bolt',(x+sg*2.0,y,z),(0,sg*math.pi/2,0),ex=(sg*.07,0,0))
 nutplaces.append(('end-nut-'+name,(x-sg*5.2,y,z),[0,sg*math.pi/2,0],[-sg*.07,0,0]))
for j,(x,y,z) in enumerate(brace_tops,1):
 # Washer outside upper brace tab. Shank extends through both tabs.
 put('brace-top-bolt-'+str(j),'existing-bolt',(x,y,-782.0),(0,math.pi,0))
 nutplaces.append(('brace-top-nut-'+str(j),(x,y,-770.9),[0,0,0],[0,.06,.12]))
# Lower flange bolts mate with existing two bores (model only).
for j,z in enumerate((-713.5,-686.5),1):
 put('brace-floor-bolt-'+str(j),'existing-bolt',(35,216.85,z),(-math.pi/2,0,0),ex=(0,.10,0))
add('nut',[nut],'90179-08040','Фланцевая гайка крепления усилителя панели','Instrument reinforcement mounting flange nut',(0,0,0),'fasteners',[0,.05,.12],nutplaces)
# Spring clip nut wraps the upper carrier. True U section and aligned bore
# in both jaws, not a solid rectangle.
q=cross_sweep('upper_carrier.spring_clip_nut',[(-11,0,0),(11,0,0)],[(-13,-4.0),(10,-4.0),(13,-2),(13,2),(10,4),(-13,4),(-13,2.4),(9,2.4),(11,1.0),(11,-1),(9,-2.4),(-13,-2.4)],spring)
cut(q,cyl('_upper_clamp_bore',3.0,16,(0,0,0),spring,N=48))
add('clip-nut',[q],'90183-05094','Пружинная закладная гайка облицовки','Instrument panel spring clip nut',(0,0,0),'fasteners',[0,.09,.10],[('clip-nut',(clipx,clipy,clipz),[0,0,0],[0,.09,.10])])
(P/'instrument_reinforcement_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,endHoles=endholes,braceTop=brace_tops),ensure_ascii=False,indent=2)+'\n')
print('INSTRUMENT_FRAME',len(assets),len(instances))
