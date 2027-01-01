"""Original rear 1999+ EXZ10 bumper assembly based on EPC 520549B and
811188-A and rear photographs. Common vehicle datum; no impact CAD."""
from pathlib import Path
from math import pi,sin,cos,sqrt,exp
import json,math,bpy,bmesh
from mathutils import Vector
P=Path(__file__).resolve().parent
exec((P/'build_body_fascia.py').read_text().split('from math import exp,sqrt')[0].replace("'body-fascia-'+n+'.glb'","'body-rear-bumper-'+n+'.glb'"))
CX=-103.45
stripe=material('Satin graphite upper bumper cover',(.19,.215,.235,1),.08,.56)
paint=material('Silver metallic lower painted bumper polymer',(.51,.58,.63,1),.38,.38)
plast=material('Moulded black bumper guide polymer',(.033,.038,.044,1),.02,.63)
steel=material('Zinc plated stamped mounting strip',(.43,.47,.51,1),.72,.37)
red=material('Red moulded reflex reflector, unlit',(.66,.018,.026,.91),.13,.23)
rub=material('Elastomer bumper seal',(.022,.026,.030,1),0,.78)
def mix(a,b,t):return a+(b-a)*t
def sm(t):t=max(0,min(1,t));return t*t*(3-2*t)
def rearz(x):return -3520+25*(abs(x)/650)**4
profile=[(650,rearz(650)),(724,-3477),(774,-3430),(804,-3335),(823,-3223),(828,-3139)]
def half(t):
 if t<=.70:
  x=650*t/.70;return Vector((x,rearz(x)))
 k=(t-.70)/.30*(len(profile)-1);j=min(len(profile)-2,int(k));u=k-j
 a,b,c,d=(Vector(profile[i]) for i in (max(0,j-1),j,j+1,min(len(profile)-1,j+2)))
 return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def arc(u):
 sg=-1 if u<.5 else 1;x,z=half(abs(2*u-1));return Vector((CX+sg*x,z))
def norm(u):
 d=(arc(min(1,u+.0001))-arc(max(0,u-.0001))).normalized()
 return Vector((d.y,-d.x))
def side_t(u):return abs(2*u-1)
def seam(u):return 298+15*sm((side_t(u)-.69)/.31)
def top(u):return 422+3*sm((side_t(u)-.72)/.28)
def low(u):return -105+170*sm((side_t(u)-.70)/.30)
def oc(u,kind,v):
 t=side_t(u)
 if kind=='upper':
  return mix(seam(u)+1.3,top(u),v),3.4*sin(pi*v)-8*v*v
 return mix(low(u),seam(u)-1.3,v),-26*(1-v)**2*(1-.93*sm((t-.70)/.30))+3*sin(pi*v)
def point(u,kind,v,depth=0):
 a=arc(u);n=norm(u);y,o=oc(u,kind,v);return (a.x+n.x*(o+depth),y,a.y+n.y*(o+depth))
def thick_surface(name,fn,nu,nv,mat):
 v=[fn(i/nu,j/nv,l) for l in (0,1) for j in range(nv+1) for i in range(nu+1)]
 N=(nu+1)*(nv+1);f=[]
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;b=a+nu+1;f.extend([(a,a+1,b+1),(a,b+1,b),(N+a,N+b+1,N+a+1),(N+a,N+b,N+b+1)])
 e=list(range(nu+1))+[(j+1)*(nu+1)+nu for j in range(nv)]+[nv*(nu+1)+i for i in range(nu-1,-1,-1)]+[j*(nu+1) for j in range(nv-1,0,-1)]
 for i,a in enumerate(e):b=e[(i+1)%len(e)];f.append((a,b,N+b,N+a))
 return mesh(name,v,f,mat,True)
# The two distinct cover pieces each have a thick, curved wrap.
upper=thick_surface('rear_bumper.upper_curved_wrap',lambda u,v,l:point(u,'upper',v,-3*l),160,32,stripe)
lower=thick_surface('rear_bumper.lower_curved_wrap',lambda u,v,l:point(u,'lower',v,-3*l),170,42,paint)
# Upper step return towards hatch threshold, tapering at the side so it
# does not cross the already-present rear-quarter sheet metal.
def deck(u,v,l):
 a=Vector(point(u,'upper',1,-.15));n=norm(u);t=side_t(u)
 d=(55*(1-sm((t-.58)/.38))+3.2)*v
 return (a.x-n.x*d,a.y-1.1*v-2.4*l,a.z-n.y*d)
step=thick_surface('rear_bumper.upper_threshold_return',deck,160,18,stripe)
def under(u,v,l):
 a=Vector(point(u,'lower',0,-.15));n=norm(u);t=side_t(u)
 d=(34*(1-sm((t-.65)/.35))+5)*v
 return (a.x-n.x*d,a.y+1.8*v+2.4*l,a.z-n.y*d)
lip=thick_surface('rear_bumper.lower_underfold',under,170,14,paint)
def solve_u(x,kind,y):
 lo,hi=0.,1.
 for _ in range(42):
  u=(lo+hi)/2
  y0,_=oc(u,kind,0);y1,_=oc(u,kind,1)
  v=max(0,min(1,(y-y0)/(y1-y0)));p=point(u,kind,v)
  if p[0]<x:lo=u
  else:hi=u
 u=(lo+hi)/2;y0,_=oc(u,kind,0);y1,_=oc(u,kind,1)
 return u,max(0,min(1,(y-y0)/(y1-y0)))
def face(x,y,kind='lower'):
 u,v=solve_u(x,kind,y);return point(u,kind,v)[2]
def drillY(o,x,y,z,r,depth=32):cut(o,cyl('_mounting_through_bore',r,depth,(x,y,z),metal,N=48,axis='Y'))
def drillZ(o,x,y,z,r,depth=32):cut(o,cyl('_mounting_through_bore',r,depth,(x,y,z),metal,N=48,axis='Z'))
# Four molded joining tabs retained under the cover seam. Real through
# bores accept the four bolt instances specified in EPC.
joint_sites=[];up_tabs=[];lo_tabs=[]
for j,x in enumerate([CX-510,CX-180,CX+180,CX+510],1):
 u,_=solve_u(x,'lower',297);y=seam(u);z=face(x,y-1.4,'lower')+14
 a=box('rear_bumper.upper_join_tab_'+str(j),(x,y+2.7,z),(32,2.4,24),stripe,1.0)
 b=box('rear_bumper.lower_join_tab_'+str(j),(x,y-2.6,z),(32,2.4,24),paint,1.0)
 drillY(a,x,y+2.7,z,3.3);drillY(b,x,y-2.6,z,3.3)
 up_tabs.append(a);lo_tabs.append(b);joint_sites.append((x,y,z))
def rounded(poly,dist=7,steps=12):
 out=[]
 for j,p in enumerate(poly):
  p=Vector(p);a=Vector(poly[j-1])-p;b=Vector(poly[(j+1)%len(poly)])-p
  a=p+a.normalized()*min(dist,a.length*.42);b=p+b.normalized()*min(dist,b.length*.42)
  for i in range(steps):
   t=i/(steps-1);out.append(tuple((1-t)**2*a+2*(1-t)*t*p+t*t*b))
 return out
def prismZ(name,poly,z0,z1,m):
 K=len(poly);v=[(x,y,z) for z in (z0,z1) for x,y in poly]
 f=[tuple(reversed(range(K))),tuple(range(K,2*K))]+[(k,(k+1)%K,(k+1)%K+K,k+K) for k in range(K)]
 return mesh(name,v,f,m)
def shrink(poly,scale):
 x=sum(p[0] for p in poly)/len(poly);y=sum(p[1] for p in poly)/len(poly)
 return [(x+(u-x)*scale,y+(v-y)*scale) for u,v in poly]
def reflector_outline(s):
 x=CX+s*535;y=270
 return rounded([(x-78,y-10),(x+77,y-10),(x+80,y+10),(x-76,y+10)],5.5)
def reflector_surface(name,poly,depth0,depth1,mat,crown=0,prism=False):
 # Thick, independently inspectable reflector shell/lens, follows actual
 # curved bumper surface. No optical calculation or claim of reflectivity.
 K=len(poly);R=10;cx=sum(x for x,y in poly)/K;cy=sum(y for x,y in poly)/K;v=[];f=[]
 for layer in (0,1):
  for j in range(1,R+1):
   t=j/R
   for k,(x,y) in enumerate(poly):
    xx=mix(cx,x,t);yy=mix(cy,y,t)
    d=(depth0 if layer==0 else depth1)-crown*(1-t*t)
    if prism and layer:d+=.28*cos(k*2*pi/6)*sin(j*pi*.6)*t
    v.append((xx,yy,face(xx,yy)+d))
  v.append((cx,cy,face(cx,cy)+(depth0 if layer==0 else depth1)-crown))
 M=R*K+1
 for b in (0,M):
  for i in range(K):f.append((b+R*K,b+i,b+(i+1)%K))
  for j in range(R-1):
   for i in range(K):a=b+j*K;k=(i+1)%K;f.append((a+i,a+k,a+K+k,a+K+i))
 for k in range(K):
  a=(R-1)*K+k;b=(R-1)*K+(k+1)%K;f.append((a,b,b+M,a+M))
 return mesh(name,v,f,mat,True)
# Direct manifold aperture topology. Avoid Boolean sliver triangles on
# the straight edges of long, narrow reflector holes. Every hole ring
# shares the existing structured wrap's outer-grid boundary vertices.
def lower_open_panel():
 holes=[]
 for sg in (-1,1):
  cx=CX+sg*535;cy=270;poly=[(cx+(x-cx)*1.018,cy+(y-cy)*1.18) for x,y in reflector_outline(sg)]
  u0,_=solve_u(cx-92,'lower',cy);u1,_=solve_u(cx+92,'lower',cy)
  vc0=(243-low(.5))/(seam(.5)-1.3-low(.5));vc1=(293-low(.5))/(seam(.5)-1.3-low(.5))
  holes.append((u0,u1,vc0,vc1,cx,cy,poly))
 us=sorted(set([i/170 for i in range(171)]+[h[k] for h in holes for k in (0,1)]+[mix(h[0],h[1],k/52) for h in holes for k in range(1,52)]))
 vs=sorted(set([j/42 for j in range(43)]+[h[k] for h in holes for k in (2,3)]+[mix(holes[0][2],holes[0][3],k/28) for k in range(1,28)]))
 nu=len(us);nv=len(vs);M=nu*nv
 V=[point(u,'lower',v,-3*l) for l in (0,1) for v in vs for u in us];F=[]
 regions=[(us.index(a),us.index(b),vs.index(c),vs.index(d),x,y,poly) for a,b,c,d,x,y,poly in holes]
 def idx(i,j):return j*nu+i
 def quad(a,b,c,d):F.extend([(a,b,c),(a,c,d)])
 for j in range(nv-1):
  for i in range(nu-1):
   if any(i0<=i<i1 and j0<=j<j1 for i0,i1,j0,j1,*_ in regions):continue
   a,b,c,d=idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
   quad(a,b,c,d);quad(M+a,M+d,M+c,M+b)
 outer=[idx(i,0) for i in range(nu-1)]+[idx(nu-1,j) for j in range(nv-1)]+[idx(i,nv-1) for i in range(nu-1,0,-1)]+[idx(0,j) for j in range(nv-1,0,-1)]
 for i,a in enumerate(outer):b=outer[(i+1)%len(outer)];quad(a,M+a,M+b,b)
 for i0,i1,j0,j1,cx,cy,poly in regions:
  edge=[idx(i,j0) for i in range(i0,i1)]+[idx(i1,j) for j in range(j0,j1)]+[idx(i,j1) for i in range(i1,i0,-1)]+[idx(i0,j) for j in range(j1,j0,-1)]
  inn=[]
  for k in edge:
   x,y,_=V[k];dx=x-cx;dy=y-cy;hs=[]
   for j,(a,b) in enumerate(poly):
    c,d=poly[(j+1)%len(poly)];ex,ey=c-a,d-b
    det=dx*ey-dy*ex
    if abs(det)<1e-12:continue
    t=((a-cx)*ey-(b-cy)*ex)/det;q=((a-cx)*dy-(b-cy)*dx)/det
    if t>0 and -1e-8<=q<=1+1e-8:hs.append(t)
   assert hs,(x,y);t=min(hs);xx=cx+dx*t;yy=cy+dy*t;u,v=solve_u(xx,'lower',yy)
   i=len(V);V.append(point(u,'lower',v));V.append(point(u,'lower',v,-3));inn.append(i)
  for k,a in enumerate(edge):
   p=(k+1)%len(edge);b=edge[p];c=inn[p];d=inn[k]
   quad(a,b,c,d);quad(M+a,d+1,c+1,M+b);quad(d,c,c+1,d+1)
 o=mesh('rear_bumper.lower_curved_wrap_two_open_reflector_apertures',V,F,paint,True)
 bm=bmesh.new();bm.from_mesh(o.data)
 bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges)
 bm.to_mesh(o.data);bm.free();return o
bpy.data.objects.remove(lower,do_unlink=True);lower=lower_open_panel()
assets={};instances=[]
def finish(n,obs,ru,en,ref,origin=None):
 save(n,obs,origin)
 assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(n,asset,p,group,ex=(0,.04,-.14),visible=True,rot=(0,0,0)):
 instances.append(dict(id=n,asset=asset,p=[round(v,9) for v in p],r=list(rot),ex=list(ex),group=group,visible=visible))
def part(n,obs,ru,en,ref,g,ex=(0,.04,-.14),visible=True):
 finish(n,obs,ru,en,ref);put(n,n,pos[n],g,ex,visible)
def mm(p):return [v/1000 for v in p]
reflect_sites=[]
for s,side,label in [(1,'rh','Правый'),(-1,'lh','Левый')]:
 poly=reflector_outline(s)
 # The reflector is one OEM unit comprising a red optical face and
 # differently colored backing, disassembled into two educational parts.
 outline=shrink(poly,.966)
 lens=reflector_surface('rear_reflector.red_lens_'+side,outline,-1.7,.85,red,1.1,True)
 shell=reflector_surface('rear_reflector.backing_'+side,shrink(poly,.93),1.00,7.1,plast,.15)
 # Genuine lower fastening lug and through bore, one screw each in EPC.
 x=CX+s*535+s*51;y=252;z=face(x,y)+8
 ear=box('rear_reflector.integral_mount_lug_'+side,(x,y+4,z),(19,20,2.4),plast,.8)
 drillZ(ear,x,y,z,2.3)
 # Small integral cover-side receiving tab behind the opening.
 tab=box('rear_bumper.reflector_receiving_tab_'+side,(x,y-2.5,z-3),(23,18,2.3),paint,.65)
 drillZ(tab,x,y,z-3,2.6)
 lo_tabs.append(tab);reflect_sites.append((side,x,y,z))
 part('reflector-lens-'+side,[lens],label+' красный рассеиватель заднего катафота',side.upper()+' rear reflex reflector red lens','81910-48010' if s>0 else '81920-48010','reflectors',(s*.08,0,-.15))
 part('reflector-case-'+side,[shell,ear],label+' корпус заднего катафота с крепёжной лапкой',side.upper()+' rear reflex reflector backing','81910-48010 (в составе)' if s>0 else '81920-48010 (в составе)','reflectors',(s*.07,.02,-.09))
# Concealed receiving bosses for the two bracket bolts.
for sx in (-1,1):
 x=CX+sx*550;y=345;z=face(x,y,'upper')+6.8
 boss=box('rear_bumper.concealed_mount_boss',(x,y,z),(17,19,6.0),stripe,1)
 drillZ(boss,x,y,z,3.4,20);up_tabs.append(boss)
part('upper-cover',[upper,step,*up_tabs],'Верхняя тёмная облицовка заднего бампера','Upper rear bumper wrap and threshold return','52159-46030 / 52159-46040','covers',(0,.08,-.23))
part('lower-cover',[lower,lip,*lo_tabs],'Нижняя окрашенная облицовка бампера с отверстиями катафотов','Lower painted rear bumper wrap','52169-46030 / 52169-46040','covers',(0,-.14,-.23))
def ring(name,profile,mat,axis='Y',n=64):
 v=[];f=[]
 for r,z in profile:
  for i in range(n):
   a=2*pi*i/n;x,y=r*cos(a),r*sin(a);v.append((x,z,y) if axis=='Y' else (x,y,z))
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(n):l=(i+1)%n;f.append((j*n+i,j*n+l,k*n+l,k*n+i))
 return mesh(name,v,f,mat,n!=6)
def solid(name,r,lo,hi,mat,axis='Y',n=40):
 return cyl(name,r,hi-lo,(0,(lo+hi)/2,0) if axis=='Y' else (0,0,(lo+hi)/2),mat,N=n,axis=axis)
def threaded(name,r,lo,hi,mat,axis='Y',pitch=1.0):
 K=48;N=max(8,round((hi-lo)/pitch*16));V=[];F=[]
 for j in range(N+1):
  z=mix(lo,hi,j/N);edge=min(1,(z-lo)/(.7*pitch),(hi-z)/(.7*pitch))
  for i in range(K):
   ang=2*pi*i/K;phase=((z-lo)/pitch-i/K)%1
   ridge=max(0,1-abs(phase-.5)/.28)
   rad=r-.29*edge*(1-ridge)
   x,y=rad*cos(ang),rad*sin(ang);V.append((x,z,y) if axis=='Y' else (x,y,z))
 for j in range(N):
  for i in range(K):l=(i+1)%K;F.append((j*K+i,j*K+l,(j+1)*K+l,(j+1)*K+i))
 F.extend([tuple(reversed(range(K))),tuple(range(N*K,(N+1)*K))])
 return mesh(name,V,F,mat,True)
# Fastener geometries are reusable physical objects, not duplicates of
# each position. Thread surfaces and bores are educational, not thread gauges.
finish('moulding-bolt',[threaded('moulding.threaded_shank',2.65,-6,12.4,zinc),solid('moulding.hex_head',5.6,-9.5,-6,zinc,n=6)],'Болт соединения облицовок заднего бампера','Rear bumper moulding bolt','52791-46010',(0,0,0))
finish('moulding-nut',[ring('moulding.open_hex_nut',[(5.7,0),(5.7,4.5),(5.2,5),(3.25,5),(3.25,0)],zinc,n=6)],'Гайка болта облицовки заднего бампера','Rear bumper moulding nut','90179-06009',(0,0,0))
finish('moulding-washer',[ring('moulding.open_washer',[(5.8,0),(5.8,1.2),(3.1,1.2),(3.1,0)],zinc)],'Шайба крепления облицовки бампера','Rear bumper moulding washer','90430-10016',(0,0,0))
for j,(x,y,z) in enumerate(joint_sites,1):
 put('moulding-bolt-'+str(j),'moulding-bolt',mm((x,y,z)),'hardware',(0,-.09,.03),False)
 put('moulding-washer-'+str(j),'moulding-washer',mm((x,y+4.2,z)),'hardware',(0,.09,.03),False)
 put('moulding-nut-'+str(j),'moulding-nut',mm((x,y+5.6,z)),'hardware',(0,.13,.04),False)
finish('reflector-screw',[threaded('reflector_screw.threaded_shank',1.85,-4.4,.1,zinc,axis='Z',pitch=.7),solid('reflector_screw.pan_head',3.8,.1,2.7,zinc,axis='Z',n=48)],'Винт с шайбой крепления катафота','Rear reflex reflector screw','90159-40246',(0,0,0))
for side,x,y,z in reflect_sites:put('reflector-screw-'+side,'reflector-screw',mm((x,y,z+2.0)),'hardware',(0,-.04,.12),False)
# Locate the two training mounts at the existing lower-back-panel service
# openings, without altering or duplicating the canonical body pressing.
# EPC includes guide, retainer and bracket, their exact locations and size
# not established by the drawing.
def guide(s):
 x=CX+s*550;y=345
 z=-3410+15*(550/670)**5+14*sum(exp(-((s*550-q)/35)**4) for q in (-500,-330,-160,0,160,330,500))*sin(pi*(y-238)/194)
 return x,y,z
finish('location-guide',[ring('guide.actual_open_bore',[(9.4,-3),(9.4,2.9),(12.8,2.9),(12.8,5.1),(5.1,5.1),(5.1,-3)],plast,axis='Z')],'Направляющая установки заднего бампера','Rear bumper location guide','52187-16070',(0,0,0))
finish('retainer',[ring('retainer.open_sleeve',[(5,-1),(5,2),(8.2,2),(8.2,4.8),(3.3,4.8),(3.3,-1)],plast,axis='Z')],'Фиксатор заднего бампера','Rear bumper retainer','52116-12310',(0,0,0))
side_hole_probes=[]
for s,side,label in [(1,'rh','Правый'),(-1,'lh','Левый')]:
 x,y,z=guide(s)
 # Guide is reversed: broad lip lies outside the body (towards -Z).
 put('location-guide-'+side,'location-guide',mm((x,y,z+1.0)),'supports',(s*.08,.08,.18),False,(0,math.pi,0))
 put('retainer-'+side,'retainer',mm((x,y,z-5.0)),'supports',(s*.08,.08,-.12),False,(0,math.pi,0))
 end=face(x,y,'upper')+11.2
 # A bent zinc mount, with two pierced end plates and an open central
 # tongue. It is a mounting plate, not a collision reinforcement beam.
 span=abs(end-(z-11.6));mid=(end+z-11.6)/2
 bar=box('rear_bumper.mounting_plate_web_'+side,(x,y+9,mid),(32,2.5,span),steel,1.0)
 front=box('rear_bumper.body_mount_ear_'+side,(x,y,z-11.6),(32,24,2.5),steel,.8)
 back=box('rear_bumper.cover_mount_ear_'+side,(x,y,end),(32,24,2.5),steel,.8)
 for obj,zz in [(front,z-11.6),(back,end)]:drillZ(obj,x,y,zz,3.5)
 part('bracket-'+side,[bar,front,back],label+' штампованный кронштейн заднего бампера',side.upper()+' rear bumper mounting plate','52137-12100','supports',(s*.07,.09,-.12),False)
 # Side support and protector follow the wrap datum, using thin separate
 # close-fitting curved plates behind the shell (do not alter quarter).
 u=.972 if s>0 else .028
 def local(n,lo,hi,y0,y1,depth,thickness,mat):
  def sample(a,b,l):
   uu=mix(lo,hi,a);aa=arc(uu);no=norm(uu);y=mix(y0,y1,b);vv=(y-seam(uu)-1.3)/(top(uu)-seam(uu)-1.3);_,off=oc(uu,'upper',vv)
   return (aa.x+no.x*(off-depth-thickness*l),y,aa.y+no.y*(off-depth-thickness*l))
  return thick_surface(n,sample,26,10,mat)
 lo,hi=u-.011,u+.011
 support=local('rear_bumper.side_support_'+side,lo,hi,335,374,4.2,4.8,plast)
 # Genuine two pierced mounting holes and raised molded snap tongues
 # on the curved side support; generic geometry based on EPC silhouette.
 for yy in (345,364):
  aa=arc(u);no=norm(u);vv=(yy-seam(u)-1.3)/(top(u)-seam(u)-1.3);_,off=oc(u,'upper',vv)
  cc=(aa.x+no.x*(off-6),yy,aa.y+no.y*(off-6));side_hole_probes.append(dict(side=side,p=list(cc),axis=[no.x,0,no.y]))
  cutter=cyl('_side_support_through_hole',3.0,26,cc,metal,N=48)
  # Local +Z cylinder in Blender mapped onto actual side normal.
  direction=Vector((no.x,-no.y,0));cutter.rotation_euler=direction.to_track_quat('Z','Y').to_euler()
  bpy.context.view_layer.update();cut(support,cutter)
 tabs=[]
 for k,f in enumerate((.20,.80),1):
  a=mix(lo,hi,f)-.002;b=mix(lo,hi,f)+.002
  tabs.append(local('rear_bumper.side_support_outer_catch_'+side+str(k),a,b,350,357,3.65,1.2,plast))
  tabs.append(local('rear_bumper.side_support_stiffening_rib_'+side+str(k),a,b,339,370,8.7,1.0,plast))
 protect=local('rear_bumper.side_protector_'+side,lo-.003,hi+.003,376,390,3.4,2.4,rub)
 seal=local('rear_bumper.side_seal_'+side,lo-.007,hi+.007,397,417,3.2,2.8,rub)
 part('side-support-'+side,[support,*tabs],label+' боковой держатель заднего бампера',side.upper()+' rear bumper side support','52155-46020','supports',(s*.16,.06,0),False)
 part('protector-'+side,[protect],label+' защитный профиль заднего бампера',side.upper()+' rear bumper protector','52581-46010','supports',(s*.19,.10,0),False)
 part('seal-'+side,[seal],label+' боковой уплотнитель заднего бампера',side.upper()+' rear bumper side seal','52591-46010' if s>0 else '52592-46010','supports',(s*.17,.12,0),False)
# Two body mounting bolts and two concealed upper cover bolts; different
# thread lengths are representative only, not actual specified hardware.
finish('body-bolt',[threaded('body_mount.threaded_shank',2.65,0,15,zinc,axis='Z'),solid('body_mount.hex_head',5.3,-3.6,0,zinc,axis='Z',n=6)],'Болт крепления заднего бампера к кузову','Rear bumper body mounting bolt','90106-06001 / 90119-06352',(0,0,0))
finish('cover-bolt',[threaded('upper_cover_mount.threaded_shank',2.65,0,7.5,zinc,axis='Z'),solid('upper_cover_mount.hex_head',5.3,-3.5,0,zinc,axis='Z',n=6)],'Винт крепления верхней облицовки к кронштейну','Rear bumper cover mounting screw','90159-60393 / 90159-60476',(0,0,0))
for sg,side in [(1,'rh'),(-1,'lh')]:
 x,y,z=guide(sg)
 put('body-bolt-'+side,'body-bolt',mm((x,y,z-13.1)),'hardware',(sg*.08,0,-.13),False)
 put('cover-bolt-'+side,'cover-bolt',mm((x,y,face(x,y,'upper')+12.7)),'hardware',(sg*.08,0,.14),False,(0,math.pi,0))
(P/'body_rear_bumper_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,jointSites=joint_sites,reflectorSites=reflect_sites,sideHoleProbes=side_hole_probes),indent=2)+'\n')
print('REAR_BUMPER_ASSETS',len(assets),'PHYSICAL',len(instances))
