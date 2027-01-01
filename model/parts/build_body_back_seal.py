"""Original rear opening seal and handed pressed rainwater troughs, EXZ10.
Measured against the existing reconstruction only; not factory CAD."""
from pathlib import Path
import math,json,bpy,bmesh
from math import sin,cos,pi,sqrt,exp
from mathutils import Vector
P=Path(__file__).resolve().parent
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0].replace("'body-roof-'+n+'.glb'","'body-back-seal-'+n+'.glb'"))
src=(P/'build_body_back_door.py').read_text()
exec('from math import exp,sqrt\n'+src.split('from math import exp,sqrt',1)[1].split('instances=[]')[0])
exec(src[src.index('def inner_z('):src.index('def i_face(')])
soft=material('Soft hollow EPDM rear opening bulb',(.021,.026,.029,1),.01,.78)
grip=material('Textured EPDM reinforced flange grip',(.039,.043,.046,1),.01,.84)
steel=material('Pressed zinc steel rainwater trough',(.43,.47,.5,1),.64,.43)
assets={};instances=[]
def finish(n,obs,ru,en,ref,group,ex,visible=True):
 save(n,obs);assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n]);instances.append(dict(id=n,asset=n,p=pos[n],r=[0,0,0],ex=ex,group=group,visible=visible))
# One continuous rounded loop in the actual door contour, displaced
# forward of the inner door panel. The local setbacks clear hinge/latch
# bores and side trim fixings rather than following the outside skin.
xy=[(-480,430),(-290,433),(0,433),(290,433),(480,430),(587,441),(647,515),(633,610),(619,745),(581,885),(552,1000),(527,1048),(485,1067),(300,1074),(0,1076),(-300,1074),(-485,1067),(-527,1048),(-552,1000),(-581,885),(-619,745),(-633,610),(-647,515),(-587,441)]
def path_points(c):
 pts=[];vs=[Vector(v) for v in c]
 for j,b in enumerate(vs):
  a=vs[j-1];d=vs[(j+1)%len(vs)];e=vs[(j+2)%len(vs)]
  n=max(4,int((d-b).length/3.2))
  for k in range(n):
   t=k/n;p=.5*(2*b+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t)
   dx,y=p;x=CX+dx
   # keep the continuous opening on the body side of the door, with
   # local axial relief where existing hinge or striker hardware sits.
   z=inner_z(x,y)+76.0-45*exp(-((y-434)/76)**4)+92*exp(-((y-475)/75)**4-((abs(dx)-590)/110)**4)
   z+=10*exp(-((y-505)/58)**4-((dx-625)/55)**4)+18*exp(-((y-775)/85)**4-((dx-610)/65)**4)
   z+=12*exp(-((y-550)/70)**4-((dx+620)/70)**4)+10*exp(-((y-490)/45)**4-((dx+550)/55)**4)
   pts.append(Vector((x,y,z)))
 return pts
points=path_points(xy)
# Smooth the axial datum across joins in the earlier piecewise pressing,
# preserving the actual two-dimensional aperture outline.
for _ in range(3):
 zz=[q.z for q in points]
 for i,p in enumerate(points):p.z=sum((6-abs(j))*zz[(i+j)%len(zz)] for j in range(-5,6))/36
def frames(points):
 out=[]
 for j,p in enumerate(points):
  t=(points[(j+1)%len(points)]-points[j-1]).normalized()
  e=Vector((t.y,-t.x,0)).normalized();q=e.cross(t).normalized()
  if q.z<0:q=-q
  out.append((e,q))
 return out
axes=frames(points)
def sweep(n,indices,profile,mat,closed=False,inner=None,taper=False):
 N=len(profile);L=2 if inner else 1;V=[];F=[]
 for j in indices:
  p=points[j];e,q=axes[j]
  for ring in ([profile,inner] if inner else [profile]):
   V.extend([tuple(p+(a if a<8 or not taper else 8+(a-8)*(1-.62*sm((p.y-980)/80)-.38*sm((495-p.y)/55)-.56*exp(-((p.y-560)/42)**4)))*e+b*q) for a,b in ring])
 M=len(indices);stride=N*L
 for j in range(M if closed else M-1):
  k=(j+1)%M
  for l in range(L):
   for i in range(N):
    m=(i+1)%N;a=j*stride+l*N;b=k*stride+l*N
    F.append((a+i,a+m,b+m,b+i) if l==0 else (a+i,b+i,b+m,a+m))
 if not closed:
  for j in [0,M-1]:
   a=j*stride
   if inner:
    for i in range(N):
     m=(i+1)%N;F.append((a+i,a+N+i,a+N+m,a+m))
   else:F.append(tuple(a+i for i in range(N)))
 return mesh(n,V,F,mat,True)
# True hollow seal, not a solid cord: U-shaped flange grip with
# opposed lips and a thin-walled oval compression cavity. Both are
# inseparable sections of the one catalog part 67881-46010.
u=[(-4.8,-1.4),(4.8,-1.4),(4.8,8.0),(3.3,8.0),(3.3,2.0),(2.6,2.0),(2.6,6.0),(1.15,6.0),(1.15,1.0),(-1.15,1.0),(-1.15,6.0),(-2.6,6.0),(-2.6,2.0),(-3.3,2.0),(-3.3,8.0),(-4.8,8.0)]
def oval(rx,rz):
 return [(-1.2+rx*cos(2*pi*i/32),-7.0+rz*sin(2*pi*i/32)) for i in range(32)]
a=sweep('rear_seal.open_U_flange_grip',list(range(len(points))),u,grip,True)
b=sweep('rear_seal.hollow_compression_bulb',list(range(len(points))),oval(6.0,6.6),soft,True,oval(4.6,5.2))
finish('weatherstrip',[a,b],'Уплотнитель проёма задней двери багажника','Back door aperture weatherstrip with hollow EPDM bulb','67881-46010','seal',[0,.05,-.16])
# Two open sheet troughs, separate left/right EPC components. The thin
# flange passes inside the seal's open grip. Outer lip has a turned
# edge and genuine open gutter and continues around each lower/upper
# corner, neither side is a solid-filled bar.
profile=[(-.7,4),(.7,4),(.7,10),(10,10),(13,6),(27,6),(33,17),(42,20),(47,20),(47,21.4),(41.2,21.4),(32.1,18.4),(26,7.4),(14,7.4),(10.5,11.4),(-.7,11.4)]
for side,s,ref,ru in [('rh',1,'61621-46010','Правый'),('lh',-1,'61622-46010','Левый')]:
 idx=[j for j,p in enumerate(points) if s*(p.x-CX)>482]
 assert len(idx)>10
 # contiguous segment may cross zero index on LH; save in actual order.
 if idx[-1]-idx[0]+1!=len(idx):
  gap=next(i for i in range(1,len(idx)) if idx[i]!=idx[i-1]+1);idx=idx[gap:]+idx[:gap]
 q=sweep('back_opening.'+side+'.pressed_open_drain_trough',idx,profile,steel,taper=True)
 finish('trough-'+side,[q],ru+' водосточный желоб проёма задней двери',side.upper()+' back door opening stamped rainwater trough',ref,'troughs',[s*.10,.02,.09])
(P/'body_back_seal_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,path=[list(p) for p in points],gripProfile=u,bulbOuter=oval(6,6.6),bulbInner=oval(4.6,5.2)),indent=2)+'\n')
print('BACK_SEAL_ASSETS',len(assets),'PATH',len(points),flush=True)
