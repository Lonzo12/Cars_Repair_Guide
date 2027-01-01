"""Rear deck side trim, separately removable covers, original educational reconstruction.
EXZ10 2000 dark-grey photographed removed panels and EPC 640245-B."""
from pathlib import Path
from mathutils.geometry import delaunay_2d_cdt
import json,math
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('import os\nrail_only')[0].replace("'body-quarter-'+n+'.glb'","'body-deck-side-'+n+'.glb'"))
trim=material('Dark gray fine-grained molded luggage trim',(.16,.178,.19,1),.02,.77)
back=material('Dark reverse molded webs',(.105,.116,.126,1),.01,.85)
# y-z topology: curved rear pillar margin, forward seat-side taper, relief at
# the lower deck and genuine service panel apertures. Wheelhouse and damper
# crowns are distinct broad forms, matching the EXZ10 removed-panel photos.
def bounds(u,v):
 z=mix(-2520-65*v**5,-3305+8*v,u)
 # Sill-side ends are swept back; lower edge follows the floor and arch relief.
 bottom=282+72*exp(-((z+3190)/32)**4)+21*exp(-((z+3250)/65)**4)+22*exp(-((z+2680)/90)**4)+13*exp(-((z+2590)/65)**4)
 top=622-16*exp(-((z+2540)/70)**2)
 return mix(bottom,top,v),z
hose=json.loads((P/'body_washer_rear_line_positions.json').read_text())['datum']['segments']['left-quarter'][::3]
def width(y,z,s):
 # Thick arch / absorber tower enclosure projects inward; at the top
 # it blends back to the quarter-window garnish. A shallower second hump
 # follows the wheelhouse forward of the tower.
 arch=325*exp(-((z+2875)/172)**4)*exp(-((y-352)/167)**6)
 wing=123*exp(-((z+2735)/128)**4)*exp(-((y-338)/126)**4)
 extra=19*exp(-((z+3050)/130)**4)*exp(-((y-354)/120)**4)
 edge=12*exp(-((z+3285)/32)**2)+12*exp(-((z+2540)/45)**2)
 w=min(704,lower_width(y,z,s)-55)-arch-wing-extra-edge
 # LH washer line follows the arch behind the trim. Its actual registered
 # path defines the hidden relief rather than routing through the panel.
 if s<0:
  for xx,yy,zz in hose:
   d2=((z-zz)/35)**2+((y-yy)/35)**2
   if d2<9:
    w=min(w,w-max(0,w-(abs(xx-X0)-15))*exp(-d2*.45))
  # Straight union at the rearward turn is larger than the hose and
  # extends inward along X; reserve its whole connector envelope.
  d2=((y-330)/34)**2+((z+3190)/38)**2
  w-=max(0,w-535)*exp(-d2*.48)
 return w
def x(y,z,s):return X0+s*width(y,z,s)
def rect(y,z,h,w,f=.2):
 return rounded_polygon([(y-h/2,z-w/2),(y-h/2,z+w/2),(y+h/2,z+w/2),(y+h/2,z-w/2)],f,8)
# Recess face returns in true solid cover rather than a decal. Cover sits
# within the aperture with a narrow visible seam and no interpenetration.
def plug(n,outline,s,depth=5):
 cy=sum(t[0] for t in outline)/len(outline);cz=sum(t[1] for t in outline)/len(outline)
 N=len(outline);vs=[];fs=[]
 for scale,off in [(.07,-.7),(.77,-.7),(.94,-.6),(1,.35),(.98,2.8),(.86,depth),(.08,depth)]:
  for y0,z0 in outline:
   y=mix(cy,y0,scale);z=mix(cz,z0,scale)
   vs.append((x(y,z,s)+s*off,y,z))
 for j in range(6):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range(6*N,7*N))])
 return mesh(n,vs,fs,trim,True)
assets={};instances=[];datum={}
def finish(n,obs,ru,en,ref):
 save(n,obs);assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(n,side,kind):
 s=1 if side=='rh' else -1
 instances.append(dict(id=n,asset=n,p=pos[n],r=[0,0,0],group=kind,ex=[-s*.16,.035,.02],visible=True))

# Constrained planar triangulation with explicit boundary loops. Map both
# faces into the 3D molded surface, then sew each edge to the reverse face.
# Avoid sequential 3D booleans and their sliver triangles.
def inside(p,poly):
 y,z=p;hit=False
 for (a,b),(c,d) in zip(poly,poly[1:]+poly[:1]):
  if (b>z)!=(d>z) and y<(c-a)*(z-b)/(d-b)+a:hit=not hit
 return hit
def shell(n,outline,holes,s):
 loops=[outline,*holes];pts=[];edges=[];faces=[]
 for L in loops:
  k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)))
  face=list(range(k,k+len(L)))
  if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))<0:face.reverse()
  faces.append(face)
 # Uniform interior sample lattice, slightly staggered away from exact
 # boundary nodes. Boundaries are always explicit constrained edges.
 for y in range(280,624,8):
  for z in range(-3304,-2510,8):
   v=(y+.73,z+.39)
   if not inside(v,outline) or any(inside(v,L) for L in holes):continue
   # Eliminate lattice samples too close to prior curves (short edges).
   near=False
   for L in loops:
    if not(min(a for a,b in L)-2<=v[0]<=max(a for a,b in L)+2 and min(b for a,b in L)-2<=v[1]<=max(b for a,b in L)+2):continue
    for (a,b),(c,d) in zip(L,L[1:]+L[:1]):
     dx=c-a;dz=d-b;t=max(0,min(1,((v[0]-a)*dx+(v[1]-b)*dz)/(dx*dx+dz*dz)))
     if (v[0]-a-t*dx)**2+(v[1]-b-t*dz)**2<4:near=True;break
    if near:break
   if not near:pts.append(v)
 V,E,F,_,_,orig=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 F=[tuple(f) for f,o in zip(F,orig) if len(f)==3 and 0 in o and len(o)==1]
 used=sorted(set(k for f in F for k in f));mapping={i:j for j,i in enumerate(used)};V=[V[k] for k in used];F=[tuple(mapping[k] for k in f) for f in F]
 N=len(V);vs=[(x(y,z,s)+s*dep,y,z) for dep in (0,2.5) for y,z in V];fs=F+[tuple(N+k for k in reversed(f)) for f in F]
 from collections import Counter
 ct=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
 fs.extend((a,b,b+N,a+N) for (a,b),num in ct.items() if num==1)
 return mesh(n,vs,fs,trim,True)
for side,s,words,en,refs in [('rh',1,'Правая','Right',('64731','58731','64712','64714')),('lh',-1,'Левая','Left',('64732','58732','64713','64715'))]:
 outline=[bounds(i/100,0) for i in range(100)]+[bounds(1,i/44) for i in range(44)]+[bounds(1-i/100,1) for i in range(100)]+[bounds(0,1-i/44) for i in range(44)]
 slots=[];loops=[];gy,gz=548,-3190
 for j in range(-6,7):
  y=gy+j*8.4;w=2*sqrt(60**2-(y-gy)**2)-3
  loops.append(rect(y,gz,4.7,w,.46));slots.append([y,gz,w,4.7])
 holes=[('absorber-cap',478,-2875,43,86,.32),('rear-cover',400,-3180,49,65,.17),('front-cover',344,-3255,25,28,.40)]
 for k,y,z,h,w,f in holes:
  ring=rect(y,z,h,w,f);loops.append(ring);n=k+'-'+side
  label={'absorber-cap':('крышка доступа к заднему амортизатору','rear absorber access cap',refs[1]),'rear-cover':('съёмная задняя крышка боковой обшивки','rear deck trim access cover',refs[3]),'front-cover':('съёмная передняя крышка боковой обшивки','front deck trim access cover',refs[2])}[k]
  finish(n,[plug('deck_side.'+n+'.removable_contoured_cap',inset(ring,.94),s)],words+' '+label[0],en+' '+label[1],label[2]+'-46010-B1')
  put(n,side,'covers')
 q=shell('deck_side.'+side+'.molded_arched_shell',outline,loops,s)
 # Short reverse webs stop outside the access openings; component bodies
 # remain integrated with the moulded shell, not independent catalogue parts.
 obs=[q]
 for y,z in [(601,-2660),(601,-2780),(601,-2950),(600,-3095),(410,-2600),(325,-3030),(340,-3100),(372,-2720)]:
  # Follow the surface over the full rib; no floating flat prism on a curved face.
  def web(u,v):
   yy=y+(v-.5)*12;zz=z+(u-.5)*2.5
   return x(yy,zz,s)+s*2,yy,zz
  obs.append(sheet('deck_side.'+side+'.integral_reverse_web',web,2,5,(s*5,0,0),back,False))
 n='board-'+side;finish(n,obs,words+' боковая формованная панель багажника',en+' molded deck side trim board',refs[0]+'-46011-B1');put(n,side,'boards')
 datum[side]=dict(slots=slots,holes=holes,sign=s)
(P/'body_deck_side_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),indent=2)+'\n')
print('DECK_SIDE_ASSETS',len(assets),flush=True)
