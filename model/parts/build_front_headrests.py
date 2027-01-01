"""Original SEPA type-F front headrest, receiver inserts and button.
Toyota EPC 71910-46010-B4; 71930-46010-B1 / 71931-12040-P6.
Geometry educational, not a safety or adjustment mechanism specification.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-headrest-'"))
TH=math.radians(12);CS=cos(TH);SN=sin(TH);BY=346;BZ=-1505;D=-31.5
def T(x,s,d):return (x,BY+s*CS+d*SN,-s*SN+d*CS)
guide=mat('Blue-grey moulded head restraint guide',(.20,.243,.270),.02,.73)
buttonmat=mat('Blue-grey release button textured face',(.28,.33,.36),.01,.69)
chrome=mat('Polished plated headrest support rod',(.62,.66,.68),.89,.26)
# Guided post sleeves have actual continuous bores, and a sloped flange
# underside referencing the already reconstructed contoured seat top.
def sleeve(with_lock):
 N=128;V=[];F=[]
 # A non-circular lobe belongs only to the outer lock housing.
 # Flange underside slopes across the transverse seat top (d axis),
 # leaving a positive illustrative gap to the actual fabric mesh.
 levels=[(466.5,5.23,0,False),(468.2,5.55,0,False),(472,5.62,0,False),
         (519.8,5.62,0,False),(523.3,5.62,0,False),(524.5,7.22,0,False),
         (535,7.22,0,False),(538.6,7.22,0,True),(538.6,11.75,1,True),
         (542.8,11.75,1,False),(544.0,10.92,.91,False),(544.25,9.95,.80,False)]
 for s,R,L,slope in levels:
  for j in range(N):
   a=2*pi*j/N;diff=(a-pi+pi)%(2*pi)-pi
   r=R+(7.0*L*exp(-((diff/.52)**4)) if with_lock else 0)
   x=r*cos(a);d=D+r*sin(a);ss=s+(.285*(d-D) if slope else 0)
   V.append(T(x,ss,d))
 # Bore is independent of the release pod; true open sleeve.
 inner=[(544.25,4.88),(543.3,4.66),(469.0,4.66),(466.5,4.88)]
 for s,R in inner:
  V.extend(T(R*cos(2*pi*j/N),s,D+R*sin(2*pi*j/N)) for j in range(N))
 K=len(levels)+len(inner)
 for k in range(K):
  q=(k+1)%K
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,q*N+l,q*N+j))
 ob=mesh('headrest.guide_lock_integral_hollow_sleeve' if with_lock else 'headrest.guide_plain_integral_hollow_sleeve',V,F,guide,True)
 return ob
def box_local(n,x,s,d,dx,ds,dd,m,bev=0):
 V=[T(x+a*dx/2,s+b*ds/2,d+c*dd/2) for a,b,c in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 q=mesh(n,V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
 if bev:
  mod=q.modifiers.new('Rounded molded edge','BEVEL');mod.width=bev*S;mod.segments=3;bpy.context.view_layer.objects.active=q;bpy.ops.object.modifier_apply(modifier=mod.name)
 return q
def triangulate_obj(o):
 bpy.context.view_layer.objects.active=o;tr=o.modifiers.new('Triangulate actual openings','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
# Representative release pocket and independently inspectable push button;
# the hidden lock mechanism is explicitly not a working reconstruction.
q=sleeve(True);triangulate_obj(q)
cut(q,box_local('_release_button_recess',-18.0,541.45,D,10.7,3.45,8.2,guide,.32));triangulate_obj(q)
finish('guide-lock',[q],'Направляющая подголовника с фиксатором (сине-серая)','Locking headrest support guide, blue gray','71930-46010-B1',(0,600,0))
finish('guide-plain',[sleeve(False)],'Направляющая подголовника без фиксатора (сине-серая)','Non-locking headrest support guide, blue gray','71931-12040-P6',(0,600,0))
q=box_local('headrest.release_pushbutton',-18.8,541.45,D,7.0,2.85,7.35,buttonmat,.36)
finish('button',[q],'Кнопка освобождения подголовника (часть направляющей)','Headrest release button, illustrative guide subcomponent','71930-46010-B1 (часть направляющей; внутреннее устройство условное)',(0,600,0))
# A true connected U-shaped metal stay. One stem bears representative
# shallow notches; no claim of actual locking pitch or load performance.
def rod_path():
 p=[]
 # Dense, straight samples around the visually represented notch locations.
 for s in range(480,669,2):p.append((-70,float(s)))
 if p[-1][1]!=668:p.append((-70,668))
 for i in range(1,21):
  a=pi-pi/2*i/20;p.append((-55+15*cos(a),668+15*sin(a)))
 p.append((55,683))
 for i in range(1,21):
  a=pi/2-pi/2*i/20;p.append((55+15*cos(a),668+15*sin(a)))
 for s in range(666,479,-2):p.append((70,float(s)))
 return p
def stay(n,R,material,notches=False,N=48):
 path=rod_path()
 if not notches:
  # Cutter needs only the two long straight legs and curved crown.
  # Avoid dense coplanar rings colliding with the foam entry surface.
  path=[p for p in path if p[1]>=668 or p[1]==480]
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
q=stay('headrest.integral_U_shaped_two_post_support',4.35,chrome,True)
finish('stay',[q],'П-образная металлическая опора подголовника со стержнями','Headrest U-shaped support stay and two posts','71910-46010-B4 (внутренняя часть; насечки условные)',(0,600,0))
# Rounded, softly crowned headrest pillow with its independent foam
# and woven fabric shell. Both front seats use the same catalog assy.
N=48;SC=632
uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
grid=[]
for j in range(N):
 for i in range(N):a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def ef(u,v):return (abs(u)**6+abs(v)**6-abs(u)**6*abs(v)**6)**(1/6)
def footprint(u,v):
 # Well-rounded rectangle, not a cuboid or a replica of photographed pixels.
 return (126*u*(1-.145*abs(v)**4),SC+76*v*(1-.145*abs(u)**4))
def front_d(u,v):return 20+17*(1-ef(u,v)**4)+2*v
def rear_d(u,v):return -57-12*(1-ef(u,v)**4)+1.5*v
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
V,F,M=surface(False);q=mesh('headrest.molded_foam_with_real_U_support_cavity',V,F,foam,True)
c=stay('_actual_U_stay_cavity',5.35,foam,False,64);triangulate_obj(c);cut(q,c);triangulate_obj(q)
finish('pad',[q],'Формованный пеноматериал подголовника с каналом опоры','Molded headrest foam with actual stay channel','71910-46010-B4 (пеноматериал узла; схема)',(0,600,0))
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
FF,MM=tri(FF,MM);q=mesh('headrest.hollow_grey_woven_cover_open_bottom_seam',VV,FF,cloth,True)
q.data.materials.append(bolster);q.data.materials.append(seam);q.data.materials.append(inside)
for j,p in enumerate(q.data.polygons):p.material_index=MM[j]
uvl=q.data.uv_layers.new(name='Original woven textile UV')
for loop in q.data.loops:
 c=q.data.vertices[loop.vertex_index].co;uvl.data[loop.index].uv=(c.x/.052,c.z/.052)
# Two genuine apertures for the two legs in the cloth.
for x in (-70,70):
 c=cyl('_headrest_stay_opening',5.25,64,T(x,558,D),foam,N=64);c.rotation_euler.x=-TH;cut(q,c)
triangulate_obj(q)
finish('cover',[q],'Полый тканевый чехол подголовника (серый тип F)','Hollow medium-grey type-F headrest cover','71910-46010-B4 (чехол узла; схема)',(0,600,0))
for side,sg in [('rh',1),('lh',-1)]:
 cx=sg*385
 for n,x,g,e in [('guide-lock',-70,'guides',[-.085,.05,0]),('guide-plain',70,'guides',[.085,.05,0]),('button',-70,'control',[-.15,.065,0]),('stay',0,'stay',[0,.10,-.16]),('pad',0,'pad',[0,.12,.10]),('cover',0,'cover',[0,.24,.15])]:
  place(n+'-'+side,n,cx+x,BZ,side,g,e)
(P/'front_headrests_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'seatCentersX':[-385,385],'baseY':BY,'baseZ':BZ,'reclineDegrees':12,'rodCentersX':[-70,70],'rodPlaneD':D,'guideTopS':544.25,'rodBottomS':480,'headrestCenterS':SC}),ensure_ascii=False,indent=2)+'\n')
print('FRONT_HEADRESTS',len(assets),len(instances))
