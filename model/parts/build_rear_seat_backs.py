"""Toyota Raum EXZ10 SEPA Type F 60:40 rear seatback reconstruction.
Original handed frames, contoured foam and woven covers; no exact adjuster mechanism.
Vehicle datum X positive RH, Y up, Z forward; dimensions educational.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from rear_seat_retainer_stations import stations
from mathutils.geometry import convex_hull_2d
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-rear-seat-back-'"))
TH=math.radians(12);CS=cos(TH);SN=sin(TH);BY=350;BZ=-2377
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
# Fine contoured pad, rounded shoulders, open aft cavity for the frame.
def make_grid(res):
 global N,uv,edge,grid
 N=res
 uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
 edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
 grid=[]
 for j in range(N):
  for i in range(N):
   a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def edge_factor(u,v):return (abs(u)**8+abs(v)**8-abs(u)**8*abs(v)**8)**.125
def footprint(u,v):
 # Tapered shoulders, generously rounded top and base.
 w=W-12*max(0,v)**2-8*max(0,-v)**4
 # Rounded corners and a deliberately flatter top across the guide stations.
 return (w*u*(1-.075*abs(v)**6),270+270*v*(1-.070*abs(u)**8))
def front_d(u,v):
 a=abs(u);r=edge_factor(u,v)
 bol=11*exp(-((a-.84)/.18)**2)*(1-.35*abs(v)**6)
 lumbar=7.4*exp(-((v+.35)/.39)**2)*(1-.45*a*a)
 groove=.7*exp(-((a-.55)/.045)**2)
 return 37+lumbar+bol-14*r**14-groove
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
  outerseam=.73<abs(u)<.77 and abs(v)<.94
  middleseam=SIDE=='lh' and .11<u<.145 and abs(v)<.92
  M.append(2 if outerseam or middleseam else 0 if abs(u)<=.73 and abs(v)<.94 else 1)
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
def adjuster_openings(q,fw):
 # Shape true lower reliefs for the four adjusters and three moulded
 # hinge covers. The right connecting tube also has a genuine channel.
 if SIDE=='rh':
  c=box('_open_lower_reclining_pipe_channel',T(0,-7.7,-35.2),(2*fw+18.7,44.8,57.8),foam,0)
  c.rotation_euler.x=-TH;cut(q,c)
 for sg in (-1,1):
  # LH inner has no catalogue cover for this selected vehicle.
  has_cover=(SIDE=='rh' or sg<0)
  cx=sg*(fw+.75) if has_cover else sg*(fw-14)
  width=61.3 if has_cover else 31.3
  c=box('_recliner_lower_edge_relief',T(cx,39,-24),(width,132.7,75.3),foam,0)
  c.rotation_euler.x=-TH;cut(q,c)
  # The shared handle points forward from both outer pivot stations.
  if (SIDE=='rh' and sg>0) or (SIDE=='lh' and sg<0):
   c=box('_outer_recliner_lever_clearance',T(sg*(fw+31.4),6,3),(25.7,39.3,91.7),foam,0)
   c.rotation_euler.x=-TH;cut(q,c)
 # Collapse sub-micrometre Boolean microedges before final triangulation.
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.5e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 # Boolean may leave an exactly collinear triangle on a flat relief
 # seam. Collapse its shortest straight edge (never the rest of the
 # rendered surface); validate the resulting closed shell independently.
 for j in range(100):
  bad=next((f for f in bm.faces if f.calc_area()<1e-14),None)
  if bad is None:break
  ed=min(bad.edges,key=lambda e:e.calc_length())
  assert ed.calc_length()<.008,('unexpected large collinear face',ed.calc_length())
  bmesh.ops.collapse(bm,edges=[ed],uvs=True)
 bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
def guide_openings(q,r):
 # Real apertures for future plastic guide inserts; a chamfer/collar is
 # not added until its own model is created. Through bore in the cover
 # and any foam lip that would stand in the guide tube path.
 for x in GUIDE_X:
  c=cyl('_headrest_guide_opening',r,57,T(x,529,-31.5),foam,N=96)
  c.rotation_euler.x=-TH
  cut(q,c)
 # Stable post-cut triangulation.
 bpy.context.view_layer.objects.active=q;tr=q.modifiers.new('Triangulated receiver opening','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
# Shared approximate headrest receiver; dimensions intentionally allow
# the catalog-shared plastic guides to be reused in the next package.
obs=[hollow_tube('rear_backrest.open_headrest_receiver',[T(0,461,-31.5),T(0,523,-31.5)],7.8,5.85,frame,normal=(1,0,0),N=48)]
finish('receiver',obs,'Полая трубка направляющей подголовника задней спинки (часть каркаса)','Rear seatback open headrest receiver tube','Внутренняя часть каркаса; размеры условные',(0,600,0))
# 60:40 width distinction, continuous cushion underneath. The left
# headrest is over the left passenger rather than centered over two seats.
sides=[('rh','правой',333,210,(-70,70),'71651-46010','71077-46090-B1'),
       ('lh','левой',-219,326,(-186,-46),'71652-46020','71078-46100-B1')]
datum=[]
for SIDE,LABEL,CXSEAT,W,GUIDE_X,PADREF,COVREF in sides:
 make_grid(64 if SIDE=='rh' else 72)
 fw=W-56
 # Original thin-walled U-shaped perimeter, rounded upper transitions.
 # Lower transverse webs are integral to the frame. Do not infer
 # the actual rear recliner or mounting link from unmeasured dimensions.
 pts=[T(-fw,58,-15),T(-fw,441,-15)]
 pts += [T(-fw+42+42*cos(a),441+42*sin(a),-15) for a in [pi-pi/2*j/24 for j in range(1,25)]]
 pts.append(T(fw-42,483,-15))
 pts += [T(fw-42+42*cos(a),441+42*sin(a),-15) for a in [pi/2-pi/2*j/24 for j in range(1,25)]]
 pts.append(T(fw,58,-15))
 obs=[hollow_tube(SIDE+'.rear_backrest.integral_open_tubular_U_frame',pts,7.25,5.35,frame)]
 # Integral pierced mounting ears for the catalogue's separate reclining
 # adjusters. Two bolt bores per ear; original educational geometry.
 for sg in (-1,1):
  inward=-sg
  LUG=cap_hull((30,-15),(80,-15),10.5,10.5)
  obs.append(pierced(SIDE+'.integral_adjuster_mount_ear_'+str(sg),LUG,[circle(s,-15,5.35,64) for s in (30,80)],lambda s,d,h:T(sg*fw+inward*(7.50+h),s,d),3.0,frame))
 L=rr(0,115,2*fw-15,29,6)
 H=[rr(x,115,(2*fw-53)/3,12,4.5) for x in (-fw*.58,0,fw*.58)]
 obs.append(pierced(SIDE+'.rear_backrest.integral_pierced_lower_crossbrace',L,H,lambda x,s,d:T(x,s,-18.0+d),2.4,frame))
 if SIDE=='lh':
  # Additional thin center rear stiffener on the wide frame, behind
  # the seatback transverse springs (not a separate part in the EPC).
  obs.append(hollow_tube('lh.rear_backrest.integral_center_stiffener',[T(0,101,-30.0),T(0,472,-30.0)],4.7,3.1,frame,normal=(1,0,0),N=32))
 # Illustrative folded tab supports for the catalogued separate rear trim
 # clips. Real circular holes, no solid placeholders in the stem path.
 for station,x,s,kind,r in stations(SIDE,W):
  obs.append(pierced(SIDE+'.trim_clip_pierced_tab_'+station,rr(x,s,18,17,3),[circle(x,s,r,48)],lambda x,s,h:T(x,s,-33.8+h),2.0,frame))
  dx=8.95 if x>=0 else -8.95
  if station=='top':
   q=box(SIDE+'.trim_clip_fold_'+station,T(x,s+8.55,-23.7),(14,1.5,19.6),frame,0)
  else:
   q=box(SIDE+'.trim_clip_fold_'+station,T(x+dx,s,-23.7),(1.5,14,19.6),frame,0)
  q.rotation_euler.x=-TH;obs.append(q)
 finish('frame-'+SIDE,obs,'Каркас '+LABEL+' спинки заднего сиденья (учебная реконструкция)','Original rear seatback frame '+SIDE.upper(),'71017-46010' if SIDE=='rh' else '71018-46020',(0,600,0))
 place('frame-'+SIDE,'frame-'+SIDE,CXSEAT,BZ,SIDE,'frame',[0,0,-.20])
 points=[T(-fw+8.2+(2*fw-16.4)*j/180,7.2*sin(2*pi*j/(21 if SIDE=='lh' else 30))*min(1,j/12,(180-j)/12),-15) for j in range(181)]
 finish('spring-'+SIDE,[tube(SIDE+'.rear_backrest.transverse_sinuous_wire',points,1.8,support,False,16)],'Упругая проволока '+LABEL+' задней спинки (схема)','Illustrative rear seatback support wire '+SIDE.upper(),'Внутренняя часть каркаса; число и форма условные',(0,BY,0))
 for j,h in enumerate((145,277,405)):
  place('spring-'+SIDE+'-'+str(j),'spring-'+SIDE,CXSEAT,BZ-h*SN,SIDE,'support',[0,.035,.12],dy=h*CS)
 for j,x in enumerate(GUIDE_X):
  place('receiver-'+SIDE+'-'+str(j),'receiver',CXSEAT+x,BZ,SIDE,'receivers',[(-1 if j==0 else 1)*.06,.17,-.04])
 datum.append(dict(side=SIDE,cx=CXSEAT,width=W*2,guideX=GUIDE_X))
 V,F,_=surface(False);q=mesh('backrest.closed_molded_foam_pad_with_rear_cavity',V,F,foam,True)
 guide_openings(q,9.15)
 adjuster_openings(q,fw)
 finish('pad-'+SIDE,[q],'Формованная подушка '+LABEL+' спинки заднего сиденья','Molded rear seatback foam pad '+SIDE.upper(),PADREF,(0,600,0))
 place('pad-'+SIDE,'pad-'+SIDE,CXSEAT,BZ,SIDE,'pad',[0,.04,.14])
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
 guide_openings(q,9.15)
 adjuster_openings(q,fw)
 # Record the actual rear surface depth around each cap and pierce the
 # textile. No implication that the unmeasured clip stations are OEM CAD.
 for station,x,ss,kind,r in stations(SIDE,W):
  bpy.context.view_layer.update()
  inv=q.matrix_world.inverted()
  direction=inv.to_3x3()@Vector(B((0,SN,CS)))
  depths=[]
  for j in range(24):
   a=2*pi*j/24;xx=x+7.7*cos(a);s0=ss+7.7*sin(a)
   origin=inv@Vector(B(T(xx,s0,-65)))
   hit,loc,normal,index=q.ray_cast(origin,direction, distance=.045)
   assert hit,(SIDE,station,j)
   v=q.matrix_world@loc
   d=local(v.z*1000,-v.y*1000)[1];depths.append(d)
  baseD=min(depths)-.25
  datum[-1].setdefault('retainers',[]).append(dict(name=station,x=x,s=ss,d=baseD,kind=kind,radius=r))
  # Cylinder with axis along the backrest normal, through both cloth skins.
  c=cyl('_rear_cover_retainer_hole',r,35,T(x,ss,-46),foam,axis='Z',N=64)
  c.rotation_euler.x=pi/2-TH
  cut(q,c)
 # Remove residual numerical slivers after the additional cloth booleans.
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.5e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 for j in range(100):
  bad=next((f for f in bm.faces if f.calc_area()<1e-14),None)
  if bad is None:break
  ed=min(bad.edges,key=lambda e:e.calc_length());assert ed.calc_length()<.008
  bmesh.ops.collapse(bm,edges=[ed],uvs=True)
 bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
 finish('cover-'+SIDE,[q],'Тканевый чехол '+LABEL+' спинки заднего сиденья (серый тип F)','Rear seatback medium grey Type F cover '+SIDE.upper(),COVREF,(0,600,0))
 place('cover-'+SIDE,'cover-'+SIDE,CXSEAT,BZ,SIDE,'cover',[0,.17,.33])
(P/'rear_seat_backs_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'backs':datum,'baseY':BY,'baseZ':BZ,'reclineDegrees':12,'receiverD':-31.5,'receiverTopS':523}),ensure_ascii=False,indent=2)+'\n')
print('REAR_SEAT_BACKS',len(assets),len(instances))
