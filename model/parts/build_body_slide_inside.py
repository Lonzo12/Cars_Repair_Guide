"""Original visual inside sliding-door lever, inspired by EXZ10 photos.
Curved solid exterior, underside molded ribs and circular escutcheon.
A plain display-only axis, no actual spline/lock mechanism or operation."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
grip=material('Dark gray satin molded cabin handle',(.086,.096,.107,1),.035,.48)
trim=material('Dark gray circular trim escutcheon',(.065,.073,.083,1),.025,.59)
seal=material('Soft dark anti-rattle ring',(.029,.033,.038,1),.005,.84)
nylon=material('Charcoal molded spacer',(.18,.19,.205,1),.025,.60)
metal=material('Passivated support steel',(.52,.57,.60,1),.76,.37)
bright=material('Bright illustrative shaft steel',(.69,.72,.74,1),.80,.31)
Y=548;Z=-1664
instances=[];datum={}
def at(s,w,y,z):return (CX+s*w,y,z)
def iw(s,y,z):
 u=cl((edge(y,0)-15-z)/(edge(y,0)-edge(y,1)-30))
 v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 return depth(y,z,s)-47+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)-1.8
def save_i(n,objs,origin=None):
 save(n,objs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-inside-'+n+'.glb'))
def axial(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N=N);o.rotation_euler.y=pi/2;return o
def turned(n,profile,p,mat,N=72):
 vs=[];fs=[]
 for a,r in profile:
  for k in range(N):
   t=2*pi*k/N;vs.append((p[0]+a,p[1]+r*cos(t),p[2]+r*sin(t)))
 K=len(profile)
 for i in range(K):
  j=(i+1)%K
  for k in range(N):
   l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(n,vs,fs,mat,True)
def own(n,obs,side,g,ex):
 save_i(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,side,p,g,ex,rot=None):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save_i(n,obs,(0,0,0))
# Circular plastic decorative plate. True open annulus with a gently
# sloped lip and a stepped back, based on photo of removed handle.
shared('escutcheon',[turned('slide_inside.escutcheon',[
 (-2.3,8.1),(-2.3,10.8),(-2.05,14.7),(-1.25,17.5),(-.1,18.1),
 (1.25,17.8),(2.25,16.8),(2.4,12.8),(2.4,8.3)],(0,0,0),trim)])
shared('anti-rattle',[turned('slide_inside.anti_rattle_ring',[(-.65,8.0),(-.65,16.3),(.65,16.3),(.65,8.0)],(0,0,0),seal)])
# Concealed cylindrical trim spacer and generic flange bushing; neither
# encodes a real splined coupling or a lock/release mechanism.
shared('trim-spacer',[turned('slide_inside.trim_spacer',[(-3.8,9.0),(-3.8,12.6),(-2.8,13.0),(2.8,13.0),(3.8,12.6),(3.8,9.0)],(0,0,0),nylon)])
shared('bushing',[turned('slide_inside.flanged_plain_bushing',[(-4.8,5.35),(-4.8,8.5),(-3.0,8.5),(-2.9,8.15),(3.8,8.15),(3.8,5.35)],(0,0,0),metal)])
shared('spindle',[axial('slide_inside.display_only_smooth_axis',4.9,30.0,(0,0,0),bright)])
shared('back-washer',[turned('slide_inside.plain_back_washer',[(-.65,5.3),(-.65,8.3),(.65,8.3),(.65,5.3)],(0,0,0),bright)])
# Generic opaque end cap, no actual retainer/securing geometry.
shared('end-cap',[axial('slide_inside.opaque_end_cap',7.4,2.4,(0,0,0),metal)])
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 # Shared models face into the cabin: negative common X for RH; rotate
 # other side to the same physical orientation before viewer reflection.
 rx=[0,0,0] if s>0 else [0,pi,0]
 w0=iw(s,Y,Z);lw=w0-5.2
 D=datum[side]={'mount':at(s,w0,Y,Z),'socket':at(s,lw-24,Y,Z),'pockets':[]}
 # Local curved annular reinforcement follows the inner stamping's shape.
 prof=[(-.85,9.45),(-.85,15.3),(-1.2,16.4),(-2.6,16.4),(-3.1,15.2),(-3.1,9.45)]
 N=80;vs=[];f=[]
 for x,r in prof:
  for k in range(N):
   t=2*pi*k/N;yy=Y+r*cos(t);zz=Z+r*sin(t);vs.append(at(s,iw(s,yy,zz)+x,yy,zz))
 for i in range(len(prof)):
  j=(i+1)%len(prof)
  for k in range(N):
   l=(k+1)%N;f.append((i*N+k,i*N+l,j*N+l,j*N+k))
 q=mesh('slide_inside.'+side+'.pressed_annular_mount',vs,f,metal,True)
 own('mount-'+side,[q],side,'mount',ex(.045,.035))
 # The actual photos show an arched lever with a swollen round heel,
 # slim shaft and rounded end, not a rectangular front-door bezel.
 # Smooth loft across the rearward axis; all dimensions are estimated.
 sections=[
  (-17,-26,0,1.3,1.5),(-16,-26,0,4.8,6.0),(-13,-26,0,8.9,11.7),
  (-8,-26,0,10.35,15.0),(0,-26,0,10.6,17.2),(9,-26.7,-.5,10.3,15.5),
  (19,-29.0,-1.5,9.3,13.4),(30,-32,-2.8,9.1,11.5),(45,-34,-3.8,9.5,10.9),
  (60,-35,-4.5,9.3,10.7),(74,-34.5,-4.2,8.9,10.6),
  (85,-33.5,-3.5,8.1,10.0),(94,-32,-2.8,6.3,7.0),(99,-31,-2,2.6,3.2),(100,-31,-2,1.0,1.2)]
 # Monotone cubic interpolation of each section parameter keeps the
 # sculpted handle smooth along its length without overshooting the measured
 # outline stations or moving the circular mounting datum.
 def fine_sections(st):
  xs=[q[0] for q in st]
  def slope(k,i):
   if i==0:return (st[1][k]-st[0][k])/(xs[1]-xs[0])
   if i==len(st)-1:return (st[-1][k]-st[-2][k])/(xs[-1]-xs[-2])
   d0=(st[i][k]-st[i-1][k])/(xs[i]-xs[i-1]);d1=(st[i+1][k]-st[i][k])/(xs[i+1]-xs[i])
   return 2*d0*d1/(d0+d1) if d0*d1>0 else 0
  out=[]
  for i,(a,b) in enumerate(zip(st,st[1:])):
   h=b[0]-a[0];steps=max(2,math.ceil(h/1.65))
   for j in range(steps):
    u=j/steps;u2=u*u;u3=u2*u
    out.append((a[0]+h*u,*[(2*u3-3*u2+1)*a[k]+(u3-2*u2+u)*h*slope(k,i)+(-2*u3+3*u2)*b[k]+(u3-u2)*h*slope(k,i+1) for k in range(1,5)]))
  out.append(st[-1]);return out
 sections=fine_sections(sections)
 N=64;v=[];f=[]
 for t,dx,dy,rx0,ry0 in sections:
  for k in range(N):
   th=2*pi*k/N;v.append(at(s,lw+dx+rx0*cos(th),Y+dy+ry0*sin(th),Z-t))
 f.extend((tuple(reversed(range(N))),tuple(range((len(sections)-1)*N,len(sections)*N))))
 for j in range(len(sections)-1):
  for k in range(N):
   l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 q=mesh('slide_inside.'+side+'.curved_ergonomic_lever',v,f,grip,True)
 # Blind smooth round socket is just an illustrative mechanical interface;
 # no real splines, lock link, retention/actuation mechanism, or motion.
 cut(q,axial('_plain_blind_display_socket',6.2,18,at(s,lw-20,Y,Z),grip))
 # Four shallow relief pockets around root, leaving the rounded central
 # land and reinforcing webs. No actual internal lock geometry.
 for dy,dz in [(10.6,0),(-10.6,0),(0,10.5),(0,-10.5)]:
  cut(q,box('_molded_root_relief',at(s,lw-17.5,Y+dy,Z+dz),(11.4,5.4 if dy else 10.4,10.4 if dy else 5.4),grip,1.8))
 # Underside recess compartments are modeled with real molded ribs left
 # between them, based on the used-part underside photo.
 for t,dx,dy,L in [(26,-26.5,-2.4,12),(41,-28.5,-3.5,13.5),(57,-29.2,-4.3,13.5),(73,-28.8,-4.3,13.5),(86,-27.7,-3.6,8.0)]:
  cut(q,box('_underside_recess',at(s,lw+dx,Y+dy,Z-t),(17,13.0,L),grip,2.0))
  D['pockets'].append(at(s,lw+dx,Y+dy,Z-t))
 # All recesses and webs are part of the one real molded lever.
 own('lever-'+side,[q],side,'trim',ex(-.078,.047,.015))
 # Stack lies around dedicated real aperture in old inner stamp. The
 # trim plane for the next door-card batch is between spacer and ring.
 add('bushing','bushing',side,at(s,w0+.10,Y,Z),'mount',ex(.035,.045,0),rx)
 add('trim-spacer','trim-spacer',side,at(s,w0-9.9,Y,Z),'mount',ex(-.035,-.035,.015),rx)
 add('anti-rattle','anti-rattle',side,at(s,w0-14.55,Y,Z),'trim',ex(-.05,-.038,-.016),rx)
 add('escutcheon','escutcheon',side,at(s,w0-17.9,Y,Z),'trim',ex(-.063,.035,-.02),rx)
 # Stem passes through the illustrated bushing and terminates within the
 # closed socket; no actual coupling/profile reproduced.
 add('spindle','spindle',side,at(s,w0-10.7,Y,Z),'mount',ex(.055,-.05,.028),rx)
 add('back-washer','back-washer',side,at(s,w0+4.75,Y,Z),'mount',ex(.065,.027,-.022),rx)
 add('end-cap','end-cap',side,at(s,w0+6.95,Y,Z),'mount',ex(.085,.045,-.04),rx)
 D['trimPlane']=at(s,w0-15.5,Y,Z)
(P/'body_slide_inside_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=datum),indent=2)+'\n')
print('SLIDE_INSIDE_ASSETS',len(pos),'INSTANCES',len(instances))
