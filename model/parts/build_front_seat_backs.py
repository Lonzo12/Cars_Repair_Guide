"""Toyota Raum SEPA type F shared front seatback reconstruction.
Original frame/foam/fabric cover and representative lower pivot hardware.
Vehicle datum X positive RH, Y up, Z forward; dimensions educational.
"""
from pathlib import Path
from mathutils.geometry import convex_hull_2d
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-seat-back-'"))
TH=math.radians(12);CS=cos(TH);SN=sin(TH);BY=346;BZ=-1505
def T(x,s,d):return (x,BY+s*CS+d*SN,-s*SN+d*CS)
def local(y,z):return ((y-BY)*CS-z*SN,(y-BY)*SN+z*CS)
def cap_hull(a,b,r1,r2):
 pts=[(p[0]+r*cos(2*pi*j/64),p[1]+r*sin(2*pi*j/64)) for p,r in [(a,r1),(b,r2)] for j in range(64)]
 return [pts[i] for i in convex_hull_2d([Vector(x) for x in pts])]
def hollow_tube(n,pts,ro,ri,material,normal=(0,SN,CS),N=32):
 V=[];F=[];p=[Vector(v) for v in pts]
 for R in (ro,ri):
  for j,q in enumerate(p):
   t=(p[min(j+1,len(p)-1)]-p[max(0,j-1)]).normalized()
   v=t.cross(Vector(normal))
   if v.length<.01:v=t.cross(Vector((1,0,0)))
   v.normalize();w=t.cross(v).normalized()
   V.extend(tuple(q+R*(cos(2*pi*k/N)*v+sin(2*pi*k/N)*w)) for k in range(N))
 K=len(p)*N
 for lay in (0,K):
  for j in range(len(p)-1):
   for k in range(N):
    l=(k+1)%N;F.append((lay+j*N+k,lay+j*N+l,lay+(j+1)*N+l,lay+(j+1)*N+k))
 for j in (0,len(p)-1):
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,K+j*N+l,K+j*N+k))
 return mesh(n,V,F,material,True)
# Common U-shaped frame, curved top shoulder and visible lower arms.
pts=[T(-156,65,-15),T(-156,440,-15)]
pts += [T(-116+40*cos(a),440+40*sin(a),-15) for a in [pi-pi/2*j/24 for j in range(1,25)]]
pts.append(T(116,480,-15))
pts += [T(116+40*cos(a),440+40*sin(a),-15) for a in [pi/2-pi/2*j/24 for j in range(1,25)]]
pts.append(T(156,65,-15))
obs=[hollow_tube('seatback.integral_open_tubular_U_frame',pts,7.25,5.35,frame)]
# A pierced transverse lower brace with two actual lightening windows.
L=rr(0,88,295,30,6);H=[rr(x,88,91,14,5) for x in (-72,72)]
obs.append(pierced('seatback.integral_pierced_lower_crossbrace',L,H,lambda x,s,d:T(x,s,-18.2+d),2.4,frame))
# Lower side arms are mathematical stamped plates with true pivot bores.
# These represent the aggregate support only, not recliner function.
PS,PD=local(278,3)
for sg in (-1,1):
 L=cap_hull((PS,PD),(-12,-44),10.4,9.3);H=[circle(PS,PD,6.65,64)]
 obs.append(pierced('seatback.integral_lower_pivot_ear_'+str(sg),L,H,lambda s,d,z:T(sg*(193.85+z),s,d),2.85,frame))
 # Bent strap from the outer ear toward the inside tubular frame.
 points=[T(sg*196,-12,-44),T(sg*179,0,-53),T(sg*166,30,-47),T(sg*165,55,-18),T(sg*167,65,-15)]
 obs.append(tube('seatback.integral_offset_side_support_'+str(sg),points,3.1,frame,False,24))
finish('frame',obs,'Каркас спинки переднего сиденья без подлокотника','Front seatback tubular frame, separate seat','71013-46010',(0,600,0))
# Two empty, hollow metal headrest receiver tubes per seat. Plastic guide
# inserts and headrests are the subsequent package.
obs=[hollow_tube('seatback_headrest_receiver.open_tube',[T(0,460,-31.5),T(0,523,-31.5)],7.8,5.85,frame,normal=(1,0,0),N=48)]
finish('receiver',obs,'Полая трубка опоры подголовника (деталь каркаса)','Headrest receiver tube, frame subcomponent','71013-46010 (элемент каркаса; размеры условные)',(0,600,0))
# Separate transverse spring wire; exact shape/count is not verified.
points=[T(-145.3+290.6*j/180,8*sin(2*pi*j/31)*min(1,j/12,(180-j)/12),-15) for j in range(181)]
finish('spring',[tube('seatback.transverse_sinuous_wire',points,1.8,support,False,16)],'Поперечная упругая проволока спинки (схема)','Representative sinuous seatback support wire','Внутренняя деталь каркаса; тип и число условные',(0,BY,0))
# Mounting bracket and symmetric pivot pin use the common body Y/Z
# datum so all four connect to existing rear side-cheek apertures.
L=cap_hull((93,268),(3,278),11.3,10.45)
H=[circle(93,268,4.6,48),circle(3,278,6.65,64)]
finish('hinge-bracket',[pierced('lower_hinge_support.pierced_offset_plate',L,H,lambda z,y,d:(-1.30+d,y,z),2.6,frame)],'Опорная пластина нижнего шарнира спинки (схема)','Illustrative lower seatback hinge support bracket','72011/72012/72021/72022 — часть узла; геометрия условная',(0,0,0))
# One pin with integral end collars; no asserted locking mechanism.
def axis_pin(levels):
 V=[];F=[];N=64
 for x,r in levels:
  V.extend((x,r*cos(2*pi*j/N),r*sin(2*pi*j/N)) for j in range(N))
 for k in range(len(levels)-1):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 V.extend([(levels[0][0],0,0),(levels[-1][0],0,0)]);K=len(levels)*N
 for j in range(N):l=(j+1)%N;F.extend([(K,l,j),(K+1,(len(levels)-1)*N+j,(len(levels)-1)*N+l)])
 return mesh('lower_hinge_pin.integral_collars',V,F,zinc)
finish('hinge-pin',[axis_pin([(-3.8,7.8),(-3.58,7.8),(-3.55,6.15),(3.55,6.15),(3.58,7.8),(3.8,7.8)])],'Палец нижнего шарнира спинки (условный)','Representative seatback pivot pin with collars','Внутренняя деталь механизма; точные размеры не подтверждены',(0,0,0))
# Fine contoured pad, rounded shoulders, open aft cavity for the frame.
N=64
uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
grid=[]
for j in range(N):
 for i in range(N):
  a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def edge_factor(u,v):return (abs(u)**8+abs(v)**8-abs(u)**8*abs(v)**8)**.125
def footprint(u,v):
 # Tapered shoulders, generously rounded top and base.
 w=214-19*max(0,v)**2-8*max(0,-v)**4
 return (w*u*(1-.105*abs(v)**6),270+270*v*(1-.105*abs(u)**6))
def front_d(u,v):
 a=abs(u);r=edge_factor(u,v)
 bol=22*exp(-((a-.78)/.19)**2)*(1-.35*abs(v)**6)
 lumbar=13*exp(-((v+.35)/.39)**2)*(1-.45*a*a)
 groove=.7*exp(-((a-.55)/.045)**2)
 return 40+lumbar+bol-17*r**14-groove
def cavity_d(u,v):return 14-38*edge_factor(u,v)**14
def front_point(u,v):
 x,s=footprint(u,v);return T(x,s,front_d(u,v))
def cavity_point(u,v):
 x,s=footprint(u,v);return T(x*.986,270+(s-270)*.986,cavity_d(u,v))
def rear_point(u,v):
 x,s=footprint(u,v);return T(x*.976,270+(s-270)*.975,-42.5-3.5*exp(-((u/.75)**4+(v/.75)**4)))
def pad_side(u,v,t):
 x,s=footprint(u,v);f=1-.014*t+.022*sin(pi*t)
 return T(x*f,270+(s-270)*f,front_d(u,v)*(1-t)+cavity_d(u,v)*t)
def rear_side(u,v,t):
 x,s=footprint(u,v);f=.986-.010*t
 return T(x*f,270+(s-270)*(.986-.011*t),cavity_d(u,v)*(1-t)+(-42.5-3.5*exp(-((u/.75)**4+(v/.75)**4)))*t)
def bridge(F,r,s):
 for i,a in enumerate(r):
  j=(i+1)%len(r);F.append((a,r[j],s[j],s[i]))
def tri(F,M):
 FF=[];MM=[]
 for f,m in zip(F,M):
  for j in range(1,len(f)-1):FF.append((f[0],f[j],f[j+1]));MM.append(m)
 return FF,MM
def surface(cover=False):
 V=[front_point(u,v) for u,v in uv];F=list(grid);M=[]
 for f in F:
  u=sum(uv[i][0] for i in f)/4;v=sum(uv[i][1] for i in f)/4
  M.append(2 if (.535<abs(u)<.585 and abs(v)<.94) or (abs(v-.22)<.018 and abs(u)<.55) else 0 if abs(u)<.535 and abs(v)<.95 else 1)
 last=edge[:]
 for t in (.12,.28,.46,.64,.82,1.0):
  ring=list(range(len(V),len(V)+len(edge)));V.extend(pad_side(*uv[k],t) for k in edge);bridge(F,last,ring);M.extend([1]*len(edge));last=ring
 if cover:
  for t in (.35,.70,1.0):
   ring=list(range(len(V),len(V)+len(edge)));V.extend(rear_side(*uv[k],t) for k in edge);bridge(F,last,ring);M.extend([1]*len(edge));last=ring
 mp={k:last[i] for i,k in enumerate(edge)}
 # Rear shell opens at the lower end, allowing the cover to slip off over
 # the frame; the foam pad itself has a continuous concave backside.
 for i,(u,v) in enumerate(uv):
  if i not in mp:
   if cover and v<-.75:continue
   mp[i]=len(V);V.append(rear_point(u,v) if cover else cavity_point(u,v))
 for f in grid:
  if cover and min(uv[i][1] for i in f)<-.75:continue
  F.append(tuple(mp[k] for k in reversed(f)));M.append(1 if cover else 0)
 # Remove unused bottom boundary vertices only if any remain.
 used=sorted(set(k for f in F for k in f));remap={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(remap[k] for k in f) for f in F]
 F,M=tri(F,M);return V,F,M
def guide_openings(q,r):
 # Real apertures for future plastic guide inserts; a chamfer/collar is
 # not added until its own model is created. Through bore in the cover
 # and any foam lip that would stand in the guide tube path.
 for x in (-70,70):
  c=cyl('_headrest_guide_opening',r,57,T(x,529,-31.5),foam,N=64)
  c.rotation_euler.x=-TH
  cut(q,c)
 # Stable post-cut triangulation.
 bpy.context.view_layer.objects.active=q;tr=q.modifiers.new('Triangulated receiver opening','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
V,F,_=surface(False);q=mesh('backrest.closed_molded_foam_pad_with_rear_cavity',V,F,foam,True)
guide_openings(q,8.8)
finish('pad',[q],'Формованная спинка из пеноматериала с выемкой под каркас','Molded separate seatback foam pad','71551-46010',(0,600,0))
V,F,M=surface(True)
# Offset the same sampled surface outward by two amounts; a fixed
# triangulation and actual geometric normal avoid intersections. Bridge
# each boundary edge along the open lower rear seam.
temp=mesh('_backrest_normal_datum',V,F,inside,True);temp.data.update()
center=(N//2)*(N+1)+N//2
raw=[Vector((v.normal.x,v.normal.z,-v.normal.y)) for v in temp.data.vertices]
sign=1 if raw[center].dot(Vector((0,SN,CS)))>0 else -1
norm=[v.normalized()*sign for v in raw];bpy.data.objects.remove(temp,do_unlink=True)
K=len(V);V2=[tuple(Vector(p)+n*e) for e in (2.25,.90) for p,n in zip(V,norm)]
F2=F+[tuple(K+i for i in reversed(f)) for f in F];M2=M+[3]*len(F)
edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
for (a,b),n in edges.items():
 if n==1:F2.append((a,b,K+b,K+a));M2.append(3)
F2,M2=tri(F2,M2);q=mesh('backrest.hollow_woven_cover_open_lower_rear_seam',V2,F2,cloth,True)
q.data.materials.append(bolster);q.data.materials.append(seam);q.data.materials.append(inside)
for j,p in enumerate(q.data.polygons):p.material_index=M2[j]
uvl=q.data.uv_layers.new(name='Original woven textile UV')
for loop in q.data.loops:
 c=q.data.vertices[loop.vertex_index].co;uvl.data[loop.index].uv=(c.x/.052,c.z/.052)
guide_openings(q,8.8)
finish('cover',[q],'Полый тканевый чехол спинки переднего сиденья (серый тип F)','Separate seatback medium grey type F cover','71073-46120-B1',(0,600,0))
# All catalog-shared models are reused on both seats, not regenerated or
# counted as unique when the same actual part is listed for both sides.
for side,sg in [('rh',1),('lh',-1)]:
 cx=sg*385
 place('frame-'+side,'frame',cx,BZ,side,'frame',[0,0,-.17])
 place('pad-'+side,'pad',cx,BZ,side,'pad',[0,.035,.14])
 place('cover-'+side,'cover',cx,BZ,side,'cover',[0,.16,.30])
 for s in (-1,1):
  place('receiver-'+side+'-'+str(s),'receiver',cx+s*70,BZ,side,'receivers',[s*.045,.14,-.03])
 for j,s in enumerate((145,270,390)):
  place('spring-'+side+'-'+str(j),'spring',cx,BZ-s*SN,side,'support',[0,.025,.11],dy=s*CS)
 for s in (-1,1):
  # plate center x=191.85 relative; 190.55..193.15. Ear begins 193.85.
  place('hinge-bracket-'+side+'-'+str(s),'hinge-bracket',cx+s*191.85,BZ,side,'hinges',[s*.105,-.12,0])
  place('hinge-pin-'+side+'-'+str(s),'hinge-pin',cx+s*193.95,-1502,side,'hinges',[s*.17,-.10,0],dy=278)
  # Reuse the already existing illustrative frame bolt and nut asset,
  # rotated with head facing the seat's outward side.
  for n,x in [('frame-bolt',193.42),('frame-nut',187.43)]:
   instances.append(dict(id='hinge-'+n+'-'+side+'-'+str(s),existing='body.structure.front_seat_cushion_'+n.replace('-','_'),p=[round((cx+s*x+CX)*.001,8),.268,-1.412],r=[0,0,-s*pi/2],side=side,group='hardware',ex=[s*.18,-.10,0]))
(P/'front_seat_backs_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'seatCentersX':[-385,385],'baseY':BY,'baseZ':BZ,'reclineDegrees':12,'headrestReceiverX':[-70,70],'receiverD':-31.5,'receiverTopS':523,'pivotY':278,'pivotZ':-1502}),ensure_ascii=False,indent=2)+'\n')
print('FRONT_SEAT_BACKS',len(assets),len(instances))
