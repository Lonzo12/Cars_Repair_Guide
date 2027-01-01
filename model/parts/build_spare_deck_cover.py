"""Temporary-spare variant 64770-46011 / 64778-16030, original
educational reconstruction from EPC 640238-A and current common datum.
Cover contours and clearances not OEM dimensions."""
import json,math
from collections import Counter
from pathlib import Path
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('import os\nrail_only')[0].replace("'body-quarter-'+n+'.glb'","'body-spare-deck-'+n+'.glb'"))
board=material('Charcoal fibreboard / carpeted load floor',(0.125,.133,.14,1),.0,.95)
edge=material('Dark compressed board edge',(.072,.065,.056,1),0,.88)
rub=material('Dark resilient anti-rattle protector',(.055,.061,.063,1),0,.86)
CX=-103.45;CZ=-3075
# Rounded trapezoid with a small rear access relief and genuine finger hole.
outline=rounded_polygon([(-328,-3360),( -33,-3360),(-18,-3351),(19,-3351),(34,-3360),(328,-3360),(337,-2790),(294,-2752),(-294,-2752),(-337,-2790)],.12,10)
hole=[(16*cos(2*pi*j/64),16*sin(2*pi*j/64)+CZ) for j in range(64)]
def inside(p,poly):
 x,z=p;hit=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>z)!=(d>z) and x<(c-a)*(z-b)/(d-b)+a:hit=not hit
 return hit
def near(p,loop):
 for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]):
  dx=c-a;dz=d-b;t=max(0,min(1,((p[0]-a)*dx+(p[1]-b)*dz)/(dx*dx+dz*dz)))
  if (p[0]-a-t*dx)**2+(p[1]-b-t*dz)**2<3.24:return True
 return False
loops=[outline,hole];pts=[];edges=[];faces=[]
for L in loops:
 k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)))
 f=list(range(k,k+len(L)))
 if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))<0:f.reverse()
 faces.append(f)
for x in range(-337,338,7):
 for z in range(-3360,-2750,7):
  p=(x+.37,z+.81)
  if inside(p,outline) and not inside(p,hole) and not any(near(p,L) for L in loops):pts.append(p)
V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
F=[tuple(f) for f,o in zip(F,of) if len(f)==3 and 0 in o and len(o)==1]
used=sorted(set(k for f in F for k in f));mapping={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(mapping[k] for k in f) for f in F];N=len(V)
# Fitted board sits above the existing rear crossmember. Two integrated
# underside bearing ribs follow the outside edge of the well down to
# the actual load-floor level. A single closed mesh, not floating blocks.
def bottom(x,z):
 t=smooth((abs(x)-298)/10)*smooth((328-abs(x))/8)*smooth((z+3230)/28)*smooth((-2890-z)/28)
 return 275.25-38.60*t
vs=[(CX+x,bottom(x,z),z) for x,z in V]+[(CX+x,281.2-2.25*smooth((-z-3280)/25),z) for x,z in V]
fs=F+[tuple(N+k for k in reversed(f)) for f in F]
cnt=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
walls=[(a,b,b+N,a+N) for (a,b),n in cnt.items() if n==1];fs.extend(walls)
q=mesh('spare_cover.contoured_board_with_open_finger_hole',vs,fs,board,False)
q.data.materials.append(edge)
for f in q.data.polygons:
 if f.index>=2*len(F):f.material_index=1
save('cover',[q])
# Four same protector pads below the lower sidewall, rotated around the
# well. Closed rounded slab follows the shallow stamped radial contour.
# The original rubber material/compressed height is not specified by EPC.
def pan(r):return 72+3*cos(r*pi/34)*min(1,r/20)
def shape(x,z):return pan(math.hypot(218+x,z))+1.1
# tangentially rounded rectangle, two finite-volume curved surfaces and
# matched wall topology; no disconnected overlays.
outline=rounded_polygon([(-14,-27),(14,-27),(14,27),(-14,27)],.22,8)
# Build concentric loops to sample the lower contour in the interior.
M=len(outline);scales=(.04,.35,.65,1)
vv=[];ff=[]
for d in (0,1):
 for s in scales:
  for x,z in outline:
   x*=s;z*=s;vv.append((x,103.4 if d else shape(x,z),z))
L=M*len(scales)
for d in (0,1):
 k=d*L
 ff.append(tuple(k+i for i in range(M)))
 for j in range(len(scales)-1):
  for i in range(M):
   a=k+j*M+i;b=k+j*M+(i+1)%M;ff.append((a,b,b+M,a+M))
for i in range(M):a=L-M+i;b=L-M+(i+1)%M;ff.append((a,b,L+b,L+a))
p=mesh('spare_protector.contoured_elastomer_pad',vv,ff,rub,True)
# pad local origin in plan, base datum zero. Translation and rotation
# give each of the four real installations a distinct physical instance.
save('protector',[p],origin=(0,0,0))
instances=[dict(id='cover',asset='cover',p=pos['cover'],r=[0,0,0],g='cover',ex=[0,.95,0],visible=True)]
for k,angle in enumerate((0,pi/2,pi,3*pi/2),1):
 x=CX+218*cos(angle);z=CZ-218*sin(angle)
 instances.append(dict(id='protector-'+str(k),asset='protector',p=[round(x/1000,9),0,round(z/1000,9)],r=[0,angle,0],g='protectors',ex=[.12*cos(angle),.25,-.12*sin(angle)],visible=False))
(P/'spare_deck_cover_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(center=[CX,CZ],fingerRadius=16,coverTop=281.2,coverBase=275.25,padRadius=218)),indent=2)+'\n')
print('SPARE_DECK_ASSETS',len(pos))
