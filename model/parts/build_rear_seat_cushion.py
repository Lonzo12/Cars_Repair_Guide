"""Original continuous rear bench cushion, individual components and receivers.
Toyota EPC 710579P, EXZ10 SEPA Type F (1999-2002).
Illustrative dimensions and internal supports, not factory CAD or repair spec.
Local datum: X positive RH, Y up, Z forward, millimetres.
"""
from pathlib import Path
import json,math,random
from collections import Counter
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-rear-seat-cushion-'+name+'.glb'"))
h=(P/'build_body_quarter.py').read_text()
exec(h[h.index('def tube('):h.index('pos={}')])
h=(P/'build_standard_jack.py').read_text()
exec(h[h.index('def circle('):h.index('def cap_outline(')])
frame=mat('Black phosphate pressed seat frame',(.10,.12,.13),.69,.42)
support=mat('Galvanized spring steel',(.28,.31,.32),.84,.34)
foam=mat('Molded warm light polyurethane foam',(.70,.53,.28),0,.94)
cloth=mat('Seat cloth medium grey woven center',(.35,.37,.38),0,.95)
bolster=mat('Seat cloth graphite grey bolsters',(.22,.245,.25),0,.92)
seam=mat('Recessed dark stitched piping',(.15,.17,.175),0,.92)
inside=mat('Grey fabric underside and backing',(.15,.16,.17),0,.98)
# An original seamless tiny woven repeat, no photograph or downloaded
# texture. Only the central seat cover surface uses this fabric image.
img=bpy.data.images.new('Original medium grey woven textile repeat',128,128,alpha=True)
rng=random.Random(20270102);px=[]
for j in range(128):
 for i in range(128):
  warp=(i%4 in (0,1));weft=(j%4 in (0,1));p=(.026 if warp==weft else -.022)+rng.uniform(-.012,.012)+.008*cos(2*pi*(i+j)/16)
  px.extend((.595+p,.616+p,.625+p,1.0))
img.pixels.foreach_set(px);img.pack()
nodes=cloth.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=img;tex.interpolation='Linear';tex.extension='REPEAT'
cloth.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
assets={};instances=[];mounts=[]
def finish(n,objs,ru,en,ref,origin):
 save(n,objs,origin=origin);assets[n]=dict(ru=ru,en=en,ref=ref,origin=origin)
def place(n,asset,x,z,side,group,ex,dy=0):
 y=assets[asset]['origin'][1]
 instances.append(dict(id=n,asset=asset,p=[round((x+CX)*.001,8),round((y+dy)*.001,8),round(z*.001,8)],r=[0,0,0],side=side,group=group,ex=ex))
def rounded_rect(x,z,w,d,r,N=12):
 # Four genuine circular corners with straight side spans.
 out=[]
 for cx,cz,ang in [(x+w/2-r,z+d/2-r,0),(x-w/2+r,z+d/2-r,pi/2),(x-w/2+r,z-d/2+r,pi),(x+w/2-r,z-d/2+r,3*pi/2)]:
  for i in range(N+1):
   a=ang+pi/2*i/N;out.append((cx+r*cos(a),cz+r*sin(a)))
 return out
def rr(x,z,w,d,r):return rounded_rect(x,z,w,d,r)
# One original welded wire frame, separate sinuous support wires and
# two welded loop elements. Design is educational, not factory CAD.
CZ=-2128
outline=rounded_rect(0,0,944,386,42,24)
finish('frame',[tube('bench.perimeter_round_wire',[(x,238,z) for x,z in outline],4.15,frame,True,20)],
 'Проволочный каркас сплошной подушки заднего сиденья (реконструкция)',
 'Continuous rear cushion welded perimeter frame','Внутренняя часть 71460-46140-B0; форма и материал оценочные',(0,238,0))
place('frame','frame',0,CZ,'center','frame',[0,-.18,0])
pts=[]
for j in range(181):
 z=-188.4+376.8*j/180;fade=min(1,(z+188.4)/16,(188.4-z)/16)
 pts.append((10.5*sin(2*pi*(z+188.4)/46.5)*fade,0,z))
finish('spring',[tube('bench.sinuous_suspension_wire',pts,1.8,support,False,16)],
 'Опорная зигзагообразная проволока задней подушки (схема)',
 'Illustrative rear cushion suspension wire','Внутренняя часть 71460-46140-B0; число и форма не подтверждены',(0,0,0))
for j,x in enumerate(range(-400,401,100)):
 place('spring-'+str(j),'spring',x,CZ,'center','support',[x*.0005,.09,0],dy=238)
# U-shaped welded loops with genuine open space; static reconstructed fit.
# Endpoints stop just below the frame, the curved bottom fits the receiver.
pts=[(-6,233.4,0),(-6,205,0),(-6,202.5,0),(-6,201.5,0)]
for j in range(1,33):
 a=pi+pi*j/32;pts.append((6*cos(a),201.5+6*sin(a),0))
pts.extend([(6,202.5,0),(6,205,0),(6,233.4,0)])
# Fixed binormal on a planar bend avoids a twisting cross-section
# at the nearly vertical tangent of the U.
lv=[];lf=[];K=24
for i,p0 in enumerate(pts):
 p0=Vector(p0);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
 b=Vector((0,0,1));n=t.cross(b).normalized()
 lv.extend(tuple(p0+2.45*(cos(2*pi*j/K)*b+sin(2*pi*j/K)*n)) for j in range(K))
for i in range(len(pts)-1):
 for j in range(K):
  k=(j+1)%K;lf.append((i*K+j,i*K+k,(i+1)*K+k,(i+1)*K+j))
lf.extend([tuple(reversed(range(K))),tuple(range((len(pts)-1)*K,len(pts)*K))])
finish('frame-loop',[mesh('bench.frame_u_retaining_loop',lv,lf,support,True)],
 'П-образная скоба каркаса задней подушки (реконструкция)',
 'Rear bench frame retaining loop','Внутренняя часть 71460-46140-B0; условная геометрия',(0,209,0))
# One black molded hook with stem and blind receiving slot; genuine
# hollow recess, rounded flanged top and reduced cylindrical foot.
# Adapt the approximate visual reconstruction to the existing crossmember
# bore, not to an asserted real mounting dimension.
nylon=mat('Black molded rear cushion lock hook',(.045,.052,.058),.02,.64)
K=64
def profile(w,d,n=4):
 def fn(a,b):return math.copysign(abs(a)**(2/n),a)*b
 return [(fn(cos(2*pi*j/K),w/2),fn(sin(2*pi*j/K),d/2)) for j in range(K)]
V=[];F=[]
def ring_at(y,w,d,n):
 ix=list(range(len(V),len(V)+K));V.extend((x,y,z) for x,z in profile(w,d,n));return ix
first=ring_at(169.5,9.0,9.0,2);F.append(tuple(reversed(first)));prev=first
def connect(q):
 global prev
 for j in range(K):k=(j+1)%K;F.append((prev[j],prev[k],q[k],q[j]))
 prev=q
for q in [(171,11.4,11.4,2),(183.2,11.4,11.4,2),(183.55,25,18,4),(184.8,29,20,5),(187.0,29,20,5),(188.6,25.5,17,5),(206.7,24.2,16.2,5),(208.0,22.8,15,5),(208.0,19.3,8.8,4),(206.6,18.8,8.4,4),(191.0,18.8,8.4,4),(189.5,17.7,7.4,4)]:connect(ring_at(*q))
F.append(tuple(prev))
finish('lock-hook',[mesh('bench.molded_hook_recess_and_tapered_stem',V,F,nylon,True)],
 'Фиксатор подушки заднего сиденья','Rear seat cushion lock hook','72693-20040',(0,190,0))
for s,x in [('lh',-320),('rh',320)]:
 place('frame-loop-'+s,'frame-loop',x,-1935,s,'loops',[x*.00028,-.15,0])
 place('lock-hook-'+s,'lock-hook',x,-1935,s,'hooks',[x*.00033,-.25,0])
N=64
uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
grid=[]
for j in range(N):
 for i in range(N):
  a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def footprint(u,v,sg):
 # Continuous cushion: gently tapered rear and rounded front corners.
 x=555*u*(1-.075*abs(v)**6)*(1-.035*max(0,-v))
 z=246*v*(1-.085*abs(u)**6)
 return x,z
def top_y(u,v,sg):
 a=abs(u);r=(a**8+abs(v)**8-a**8*abs(v)**8)**.125
 # Three shallow seating contours; outer bolsters, middle hump and
 # two shallow stitched channels. Continuous lower cushion, not 3 pads.
 outer=14*exp(-((a-.86)/.14)**2)*(1-.3*abs(v)**6)
 middle=5.3*exp(-(u/.23)**4)*(1-.48*abs(v)**6)
 seat=5.5*sum(exp(-((u-c)/.21)**4-(v/.66)**4) for c in (-.57,.57))
 grooves=1.15*sum(exp(-((u-c)/.028)**2) for c in (-.32,.32))*(1-abs(v)**10)
 return 351+14*v+outer+middle-seat-20*r**14-grooves
def bottom_y(u,v):return 245.8+4.0*abs(u)**4+3.2*abs(v)**4
def top_pt(u,v,sg,e):
 x,z=footprint(u,v,sg);r=max(abs(u),abs(v));k=e*.90*r**8
 return (x*(1+k/555),top_y(u,v,sg)+e,z*(1+k/246))
def bottom_pt(u,v,sg):
 x,z=footprint(u,v,sg);return (x*.875,bottom_y(u,v),z*.875)
def side_pt(u,v,sg,t,e=0):
 x,z=footprint(u,v,sg);f=1-.125*t+.040*sin(pi*t)
 y=top_y(u,v,sg)*(1-t)+bottom_y(u,v)*t
 q=.90*e
 return (x*(f+q/555),y+e*(1-2*t),z*(f+q/246))
def underside_pt(u,v,sg,t,e):
 q=1-.115*t;uu=u*q;vv=v*q
 x,y,z=bottom_pt(uu,vv,sg);rx,rz=footprint(u,v,sg)
 # The return follows the true pad underside, leaving the middle open.
 return (x+rx/555*.90*e*(1-t),y-e,z+rz/246*.90*e*(1-t))
def bridge(F,ring0,ring1):
 for j,a in enumerate(ring0):
  k=(j+1)%len(ring0);F.append((a,ring0[k],ring1[k],ring1[j]))
def surface(sg,e=0,open_cover=False):
 V=[top_pt(u,v,sg,e) for u,v in uv];F=list(grid);M=[]
 for f in F:
  u=sum(uv[i][0] for i in f)/4;v=sum(uv[i][1] for i in f)/4
  # Central woven insert, dark sewn seam, outer bolster and piping.
  M.append(2 if .30<abs(u)<.345 and abs(v)<.91 else 0 if abs(u)<=.79 and abs(v)<.93 else 1)
 last=edge[:]
 for t in (.12,.27,.43,.59,.75,.88,1.0):
  ring=list(range(len(V),len(V)+len(edge)));V.extend(side_pt(*uv[i],sg,t,e) for i in edge);bridge(F,last,ring);M.extend([1]*len(edge));last=ring
 if open_cover:
  for t in (.25,.50,.75,1.0):
   ring=list(range(len(V),len(V)+len(edge)));V.extend(underside_pt(*uv[i],sg,t,e) for i in edge);bridge(F,last,ring);M.extend([3]*len(edge));last=ring
 else:
  # Reuse the side's final boundary vertices exactly with the bottom
  # grid, rather than overlaying a second duplicate perimeter.
  mp={k:last[j] for j,k in enumerate(edge)}
  for i,(u,v) in enumerate(uv):
   if i not in mp:mp[i]=len(V);V.append(bottom_pt(u,v,sg))
  F.extend(tuple(mp[k] for k in reversed(f)) for f in grid);M.extend([0]*len(grid))
 return V,F,M,last
def triangulate(F,M):
 out=[];mt=[]
 for f,m in zip(F,M):
  for k in range(1,len(f)-1):out.append((f[0],f[k],f[k+1]));mt.append(m)
 return out,mt
def cover_layers(sg):
 # Compute a normal offset from the very same sampled surface as the
 # foam pad. Fixed triangulation keeps both offsets locally parallel,
 # rather than intersecting at steep bolsters or corner transitions.
 V,F,M,last=surface(sg,0,True);F,M=triangulate(F,M)
 temp=mesh('_cover_surface_normal_datum',V,F,inside,True)
 temp.data.update()
 raw=[Vector((v.normal.x,v.normal.z,-v.normal.y)) for v in temp.data.vertices]
 center=(N//2)*(N+1)+N//2;sign=1 if raw[center].y>0 else -1
 normals=[v.normalized()*sign for v in raw]
 bpy.data.objects.remove(temp,do_unlink=True)
 def layer(e):return [tuple(Vector(p)+n*e) for p,n in zip(V,normals)]
 K=len(V);VV=layer(2.25)+layer(.90)
 FF=F+[tuple(K+i for i in reversed(f)) for f in F];MM=M+[3]*len(F)
 bridge(FF,last,[K+i for i in last]);MM.extend([3]*len(last));FF,MM=triangulate(FF,MM)
 return VV,FF,MM
# Static educational visual passages for two rear inner straps. Positive and
# negative X share the same cut geometry. No actual seat or restraint repair spec.
def buckle_passages(q):
 for x in (-176,176):
  cut(q,box('_rear_inner_buckle_visual_passage',(x,300,-206),(33,220,17),inside,3.0))
 for x,w in [(-115,52.3),(115,33.3)]:
  cut(q,box('_center_lap_visual_passage',(x,300,-206),(w,220,17.3),inside,3.0))
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.5e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 # Remove only microscopic Boolean slivers before glTF float quantization.
 for _ in range(12):
  bad=[f for f in bm.faces if f.calc_area()<1e-13]
  if not bad:break
  f=bad[0];e=min(f.edges,key=lambda e:e.calc_length())
  if e.calc_length()>=.00012:break
  bmesh.ops.collapse(bm,edges=[e]);bmesh.ops.triangulate(bm,faces=list(bm.faces))
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
# Separate continuous foam and full fabric cover with underside open.
V,F,M,last=surface(0);F,M=triangulate(F,M)
q=mesh('bench.closed_contoured_foam_pad',V,F,foam,True)
buckle_passages(q)
finish('pad',[q],'Сплошная формованная подушка заднего сиденья SEPA','Continuous rear seat cushion foam pad SEPA','71503-46011',(0,313,0))
place('pad','pad',0,-2128,'center','pad',[0,.18,0])
V,F,M=cover_layers(0)
q=mesh('bench.hollow_woven_cover_open_underside',V,F,cloth,True)
q.data.materials.append(bolster);q.data.materials.append(seam);q.data.materials.append(inside)
for j,p in enumerate(q.data.polygons):p.material_index=M[j]
buckle_passages(q)
uvl=q.data.uv_layers.new(name='Original woven textile UV')
for loop in q.data.loops:
 c=q.data.vertices[loop.vertex_index].co;uvl.data[loop.index].uv=(c.x/.052,-c.y/.052)
finish('cover',[q],'Тканевый чехол сплошной задней подушки (серый тип F)','Continuous Type F rear cushion fabric cover','71075-46140-B0',(0,313,0))
place('cover','cover',0,-2128,'center','cover',[0,.36,0])
(P/'rear_seat_cushion_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'cushionCenterZ':CZ,'hookCentersX':[-320,320],'hookZ':-1935,'frameY':238,'innerBucklePassages':[[x,-2334] for x in (-176,176)],'centerLapPassages':[[-115,-2334],[115,-2334]]}),ensure_ascii=False,indent=2)+'\n')
print('REAR_SEAT_CUSHION',len(assets),len(instances))
