"""Original SEPA type-F rear headrest (shared guide assets reused).
Toyota EPC 71940-46010-B2; 71930-46010-B1 / 71931-12040-P6.
Geometry educational, not a safety or adjustment mechanism specification.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-rear-headrest-'"))
TH=math.radians(12);CS=cos(TH);SN=sin(TH);BY=350;BZ=-2377;D=-31.5
def T(x,s,d):return (x,BY+s*CS+d*SN,-s*SN+d*CS)
guide=mat('Blue-grey moulded head restraint guide',(.20,.243,.270),.02,.73)
buttonmat=mat('Blue-grey release button textured face',(.28,.33,.36),.01,.69)
chrome=mat('Polished plated headrest support rod',(.62,.66,.68),.89,.26)
def triangulate_obj(o):
 bpy.context.view_layer.objects.active=o;tr=o.modifiers.new('Triangulate actual openings','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
# A true connected U-shaped metal stay. One stem bears representative
# shallow notches; no claim of actual locking pitch or load performance.
def rod_path():
 p=[]
 # Dense, straight samples around the visually represented notch locations.
 for s in range(480,629,2):p.append((-70,float(s)))
 if p[-1][1]!=628:p.append((-70,628))
 for i in range(1,21):
  a=pi-pi/2*i/20;p.append((-55+15*cos(a),628+15*sin(a)))
 p.append((55,643))
 for i in range(1,21):
  a=pi/2-pi/2*i/20;p.append((55+15*cos(a),628+15*sin(a)))
 for s in range(626,479,-2):p.append((70,float(s)))
 return p
def stay(n,R,material,notches=False,N=48):
 path=rod_path()
 if not notches:
  # Cutter needs only the two long straight legs and curved crown.
  # Avoid dense coplanar rings colliding with the foam entry surface.
  path=[p for p in path if p[1]>=628 or p[1]==480]
 V=[];F=[]
 for j,(x,s) in enumerate(path):
  a=Vector(path[max(0,j-1)]);b=Vector(path[min(len(path)-1,j+1)]);t=(b-a).normalized();v=Vector((t.y,-t.x))
  for k in range(N):
   ang=2*pi*k/N;r=R
   if notches and x<-69.9 and s<555:
    g=max(exp(-((s-u)/2.8)**4) for u in (506,522,538))
    # Local one-sided recess on the visible notched post.
    r-=.55*g*max(0,cos(ang))**6
   V.append(T(x+v.x*r*cos(ang),s+v.y*r*cos(ang),D+r*sin(ang)))
 for j in range(len(path)-1):
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 K=len(path)*N;V.extend([T(*path[0],D),T(*path[-1],D)])
 for k in range(N):
  l=(k+1)%N;F.extend([(K,l,k),(K+1,(len(path)-1)*N+k,(len(path)-1)*N+l)])
 return mesh(n,V,F,material,True)
q=stay('rear_headrest.integral_U_shaped_two_post_support',4.35,chrome,True)
finish('stay',[q],'П-образная металлическая опора заднего подголовника со стержнями','Rear headrest U-shaped support stay and two posts','71940-46010-B2 (внутренняя часть; насечки условные)',(0,604,0))
# Rounded, softly crowned headrest pillow with its independent foam
# and woven fabric shell. Both rear seating positions use the same catalog assy.
N=48;SC=607
uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
grid=[]
for j in range(N):
 for i in range(N):a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def ef(u,v):return (abs(u)**6+abs(v)**6-abs(u)**6*abs(v)**6)**(1/6)
def footprint(u,v):
 # Well-rounded rectangle, not a cuboid or a replica of photographed pixels.
 return (119*u*(1-.115*abs(v)**4),SC+54*v*(1-.145*abs(u)**4))
def front_d(u,v):return 12+16*(1-ef(u,v)**4)+2.5*v
def rear_d(u,v):return -58-9*(1-ef(u,v)**4)+1.2*v
def face_pt(u,v,back=False):
 x,s=footprint(u,v)
 if back:x*=.95;s=SC+(s-SC)*.95
 return T(x,s,rear_d(u,v) if back else front_d(u,v))
def side_pt(u,v,t):
 x,s=footprint(u,v);f=1-.05*t+.045*sin(pi*t)
 return T(x*f,SC+(s-SC)*f,front_d(u,v)*(1-t)+rear_d(u,v)*t)
def bridge(F,r,s):
 for i,a in enumerate(r):
  j=(i+1)%len(r);F.append((a,r[j],s[j],s[i]))
def tri(F,M):
 FF=[];MM=[]
 for f,m in zip(F,M):
  for j in range(1,len(f)-1):FF.append((f[0],f[j],f[j+1]));MM.append(m)
 return FF,MM
def surface(cover=False):
 V=[face_pt(u,v) for u,v in uv];F=list(grid);M=[]
 for f in F:
  u=sum(uv[i][0] for i in f)/4;v=sum(uv[i][1] for i in f)/4
  M.append(0 if abs(u)<.78 and abs(v)<.90 else 1)
 last=edge[:]
 for t in (.12,.28,.46,.64,.82,1.0):
  q=list(range(len(V),len(V)+len(edge)));V.extend(side_pt(*uv[k],t) for k in edge);bridge(F,last,q);M.extend([1]*len(edge));last=q
 mp={k:last[i] for i,k in enumerate(edge)}
 for i,(u,v) in enumerate(uv):
  if i not in mp:
   if cover and v<-.83:continue
   mp[i]=len(V);V.append(face_pt(u,v,True))
 for f in grid:
  if cover and min(uv[i][1] for i in f)<-.83:continue
  F.append(tuple(mp[k] for k in reversed(f)));M.append(1 if cover else 0)
 used=sorted(set(k for f in F for k in f));remap={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(remap[k] for k in f) for f in F]
 F,M=tri(F,M);return V,F,M
V,F,M=surface(False);q=mesh('rear_headrest.molded_foam_with_real_U_support_cavity',V,F,foam,True)
c=stay('_actual_U_stay_cavity',5.48,foam,False,80);triangulate_obj(c);cut(q,c);triangulate_obj(q)
finish('pad',[q],'Формованный пеноматериал заднего подголовника с каналом опоры','Molded rear headrest foam with actual stay channel','71940-46010-B2 (пеноматериал узла; схема)',(0,604,0))
V,F,M=surface(True)
temp=mesh('_headrest_cover_surface_normal_datum',V,F,inside,True);temp.data.update();center=(N//2)*(N+1)+N//2
raw=[Vector((v.normal.x,v.normal.z,-v.normal.y)) for v in temp.data.vertices]
sign=1 if raw[center].dot(Vector((0,SN,CS)))>0 else -1
norm=[v.normalized()*sign for v in raw];bpy.data.objects.remove(temp,do_unlink=True)
K=len(V);VV=[tuple(Vector(p)+n*e) for e in (2.0,.85) for p,n in zip(V,norm)]
FF=F+[tuple(K+i for i in reversed(f)) for f in F];MM=M+[3]*len(F)
edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
for (a,b),n in edges.items():
 if n==1:FF.append((a,b,K+b,K+a));MM.append(3)
FF,MM=tri(FF,MM);q=mesh('rear_headrest.hollow_grey_woven_cover_open_bottom_seam',VV,FF,cloth,True)
q.data.materials.append(bolster);q.data.materials.append(seam);q.data.materials.append(inside)
for j,p in enumerate(q.data.polygons):p.material_index=MM[j]
uvl=q.data.uv_layers.new(name='Original woven textile UV')
for loop in q.data.loops:
 c=q.data.vertices[loop.vertex_index].co;uvl.data[loop.index].uv=(c.x/.052,c.z/.052)
# Two genuine apertures for the two legs in the cloth.
for x in (-70,70):
 c=cyl('_headrest_stay_opening',5.25,64,T(x,558,D),foam,N=64);c.rotation_euler.x=-TH;cut(q,c)
triangulate_obj(q)
finish('cover',[q],'Полый тканевый чехол заднего подголовника (серый тип F)','Hollow medium-grey type-F rear headrest cover','71940-46010-B2 (чехол узла; схема)',(0,604,0))
# Exact catalog-shared front guide assets have the same part numbers
# and were probed in these rear guide apertures; do not duplicate them.
rear_centers={'rh':333,'lh':-335}
for side,cx in rear_centers.items():
 for n,x,g,e in [('guide-lock',-70,'guides',[-.085,.05,0]),('guide-plain',70,'guides',[.085,.05,0]),('button',-70,'control',[-.15,.065,0])]:
  instances.append(dict(id=n+'-'+side,existing='body.structure.front_headrest_'+n.replace('-','_'),p=[round((cx+x+CX)*.001,8),.604,-2.377],r=[0,0,0],side=side,group=g,ex=e))
 for n,g,e in [('stay','stay',[0,.10,-.16]),('pad','pad',[0,.12,.10]),('cover','cover',[0,.24,.15])]:
  place(n+'-'+side,n,cx,BZ,side,g,e)
(P/'rear_headrests_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'seatCentersX':rear_centers,'baseY':BY,'baseZ':BZ,'reclineDegrees':12,'rodCentersX':[-70,70],'rodPlaneD':D,'guideTopS':544.25,'rodBottomS':480,'headrestCenterS':SC,'stayCrownS':643}),ensure_ascii=False,indent=2)+'\n')
print('REAR_HEADRESTS',len(assets),len(instances))
