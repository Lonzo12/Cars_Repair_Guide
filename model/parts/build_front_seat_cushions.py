"""Original separate-front-seat cushion frame, molded foam and fabric cover.
Toyota EPC 710577K and Toyota catalog 1999-2002 SEPA cabin imagery.
Illustrative dimensions and internal supports, not factory CAD or repair spec.
Local datum: X positive RH, Y up, Z forward, millimetres.
"""
from pathlib import Path
import json,math,random
from collections import Counter
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-seat-cushion-'+name+'.glb'"))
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
# Actual through-apertures and hollow pressed shapes. The complete frame
# is one welded OEM subassembly with its constituent stampings visible.
for side,sg in [('rh',1),('lh',-1)]:
 label='правого' if sg>0 else 'левого';cx=sg*385;cz=-1285
 obs=[]
 # Stamped cushion perimeter; open central window for suspension wires.
 # Eight small attachment apertures represent upholstery anchor locations.
 outline=rr(0,0,395,414,31);opening=rr(0,0,262,300,27)
 holes=[opening]
 for x in (-158,158):
  for z in (-153,-65,65,153):holes.append(circle(x,z,3.2,32))
 obs.append(pierced(side+'.pressed_perimeter_open_seat_pan',outline,holes,lambda x,z,d:(x,289.1+d,z),2.15,frame))
 # Two thin side cheek stampings, including large rounded lightening
 # aperture and two smaller openings. Rear profile rises slightly.
 for s in (-1,1):
  L=[(-191,267),(-182,251),(-152,243),(-59,246),(85,245),(159,249),(190,264),(196,288.75),(-196,288.75)]
  # The small asymmetry is a geometry reconstruction, not a VIN claim.
  if s==sg:L=[(z,y+2*math.exp(-((z+155)/35)**2)) for z,y in L[:-2]]+L[-2:]
  # Long rounded slot, front and rear circular pierced holes.
  H=[rr(0,266,124,20,9),circle(-127,268,5.6,40),circle(127,268,5.6,40)]
  # Separate illustrative inner-buckle visual mounting aperture, away
  # from the already occupied rear backrest hinge bolt.
  if s!=sg:H.append(circle(-90,268,5.6,56))
  obs.append(pierced(side+'.side_cheek_'+str(s),L,H,lambda z,y,d:(s*(187.8+d),y,z),2.2,frame))
 # Front and rear folded faces sit below the perimeter, real openings.
 for e in (-1,1):
  L=rr(0,275,361,26.5,8.0);H=[rr(x,274.4,57,11,4.5) for x in (-107,0,107)]
  obs.append(pierced(side+'.transverse_pressed_web_'+str(e),L,H,lambda x,y,d:(x,y,e*(194.2+d)),2.25,frame))
 # Four actual seat-track attachment pads at the previously modeled
 # upper slider hole coordinates. No fabricated duplicate rails.
 for s in (-1,1):
  for e in (-1,1):
   x=s*150;z=e*125
   pad=pierced(side+'.bolted_frame_pad_'+str(s)+'_'+str(e),rr(x,z,19.2,29,3.0),[circle(x,z,4.55,48)],lambda x,z,d:(x,234.55+d,z),2.85,frame)
   obs.append(pad)
   # Formed arm rising outwards from the pad to the side frame; both
   # original weld surfaces separated by a small visual seam.
   stations=sorted([(s*159.85,234.57,z),(s*162.6,236.8,z),(s*172,244.0,z),(s*183,249.0,z),(s*187.45,249.0,z)])
   obs.append(cross_sweep(side+'.formed_mount_arm_'+str(s)+'_'+str(e),stations,[(-12.6,0),(12.6,0),(12.6,2.3),(-12.6,2.3)],frame))
   mounts.append(dict(side=side,x=cx+x,z=cz+z,y=234.55))
 n='frame-'+side
 finish(n,obs,'Штампованный каркас подушки '+label+' переднего сиденья','Pressed front seat cushion frame '+side.upper(),'71011-10230' if side=='rh' else '71011-10220',(0,263,0))
 place(n,n,cx,cz,side,'frame',[0,-.13,0])
# A representative sinuous seat support wire with actual cylindrical
# section and smooth curved centerline; count and shape are educational.
points=[]
for j in range(181):
 z=-146.8+293.6*j/180
 fade=min(1,(z+146.8)/17,(146.8-z)/17)
 points.append((12.6*math.sin(2*pi*(z+146.8)/44.6)*fade,0,z))
finish('spring',[tube('sinuous_support_wire',points,1.85,support,False,16)],'Зигзагообразная опорная пружина подушки (схема)','Illustrative sinuous cushion support wire','Внутренняя часть каркаса 71011; точный тип и число не подтверждены',(0,0,0))
for side,sg in [('rh',1),('lh',-1)]:
 for j,x in enumerate((-90,-30,30,90)):
  place('spring-'+side+'-'+str(j),'spring',sg*385+x,-1285,side,'support',[x*.0006,.075,0],dy=288.9)
# Parametric cushion pad and its separate hollow textile envelope. A
# smooth rounded-rectangle parameterization allows distinctly contoured
# bolsters, gently recessed seating area and a rolled front edge.
N=64
uv=[(-1+2*i/N,-1+2*j/N) for j in range(N+1) for i in range(N+1)]
edge=list(range(N+1))+[(j+1)*(N+1)+N for j in range(N)]+[N*(N+1)+k for k in range(N-1,-1,-1)]+[j*(N+1) for j in range(N-1,0,-1)]
grid=[]
for j in range(N):
 for i in range(N):
  a=j*(N+1)+i;b=a+N+1;grid.append((a,a+1,b+1,b))
def footprint(u,v,sg):
 # Smooth one-to-one square-to-rounded-rectangle map with positive
 # Jacobian even at the corners. No max-norm diagonal creases.
 x=226*u*(1-.105*abs(v)**6);z=224*v*(1-.105*abs(u)**6)
 return (x*(1+.007*sg*u),z*(1-.018*max(0,-v)))
def top_y(u,v,sg):
 a=abs(u);r=(a**8+abs(v)**8-a**8*abs(v)**8)**.125
 # Side bolsters blend into a gently sculpted central seating area;
 # rolled edge is independent of the longitudinal front/rear slope.
 bolster_y=(18.6+2.3*max(0,sg*u))*exp(-((a-.78)/.19)**2)*(1-.36*abs(v)**6)
 groove=.80*exp(-((a-.5625)/.043)**2)*(1-abs(v)**10)
 return 352+11*v-4.5*exp(-((u/.42)**4+(v/.67)**4))+bolster_y-19.0*r**14-groove
def bottom_y(u,v):return 292.45+3.5*abs(u)**4+3.8*abs(v)**4
def top_pt(u,v,sg,e):
 x,z=footprint(u,v,sg);r=max(abs(u),abs(v));k=e*.90*r**8
 return (x*(1+k/226),top_y(u,v,sg)+e,z*(1+k/224))
def bottom_pt(u,v,sg):
 x,z=footprint(u,v,sg);return (x*.875,bottom_y(u,v),z*.875)
def side_pt(u,v,sg,t,e=0):
 x,z=footprint(u,v,sg);f=1-.125*t+.040*sin(pi*t)
 y=top_y(u,v,sg)*(1-t)+bottom_y(u,v)*t
 q=.90*e
 return (x*(f+q/226),y+e*(1-2*t),z*(f+q/224))
def underside_pt(u,v,sg,t,e):
 q=1-.115*t;uu=u*q;vv=v*q
 x,y,z=bottom_pt(uu,vv,sg);rx,rz=footprint(u,v,sg)
 # The return follows the true pad underside, leaving the middle open.
 return (x+rx/226*.90*e*(1-t),y-e,z+rz/224*.90*e*(1-t))
def bridge(F,ring0,ring1):
 for j,a in enumerate(ring0):
  k=(j+1)%len(ring0);F.append((a,ring0[k],ring1[k],ring1[j]))
def surface(sg,e=0,open_cover=False):
 V=[top_pt(u,v,sg,e) for u,v in uv];F=list(grid);M=[]
 for f in F:
  u=sum(uv[i][0] for i in f)/4;v=sum(uv[i][1] for i in f)/4
  # Central woven insert, dark sewn seam, outer bolster and piping.
  M.append(2 if .54<abs(u)<.585 and abs(v)<.9 else 0 if abs(u)<=.54 and abs(v)<.93 else 1)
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
for side,sg in [('rh',1),('lh',-1)]:
 label='правого' if sg>0 else 'левого';cx=sg*385
 V,F,M,last=surface(sg);F,M=triangulate(F,M)
 q=mesh(side+'.molded_closed_contoured_foam_pad',V,F,foam,True)
 n='pad-'+side;finish(n,[q],'Формованная подушка из пеноматериала '+label+' переднего сиденья','Contoured front seat cushion foam pad '+side.upper(),'71511-46010' if sg>0 else '71512-46010',(0,332,0));place(n,n,cx,-1285,side,'pad',[0,.13,0])
 # Inner surface and 1.45 mm outer textile shell, separated from foam
 # with small positive offset on every side. Open underside, joined rim.
 V,F,M=cover_layers(sg)
 q=mesh(side+'.hollow_full_fabric_cover_with_open_underside',V,F,cloth,True)
 q.data.materials.append(bolster);q.data.materials.append(seam);q.data.materials.append(inside)
 # mesh() uses bmesh normal recalculation, which preserves polygon order.
 for j,p in enumerate(q.data.polygons):p.material_index=M[j]
 uvl=q.data.uv_layers.new(name='Original woven textile UV')
 for loop in q.data.loops:
  c=q.data.vertices[loop.vertex_index].co
  uvl.data[loop.index].uv=(c.x/.052,-c.y/.052)
 n='cover-'+side;finish(n,[q],'Тканевый чехол подушки '+label+' переднего сиденья (серый тип F)','Separate medium-grey type-F cushion fabric cover '+side.upper(),'71071-46080-B0' if sg>0 else '71072-46080-B0',(0,332,0));place(n,n,cx,-1285,side,'cover',[0,.30,0])
# Representative small flange bolt and captive nut are kept distinct.
# Reuse the proven rotational construction, with smaller dimensions
# matching the already existing illustrative bore; no torque/grade claim.
h=(P/'build_front_seat_tracks.py').read_text()
exec(h[h.index('def radial('):h.index('lev=[(-17,4.4')].replace("return mesh(n,v,f,m,False)","return mesh(n,v,f,m,False)"))
lev=[(-13,3.55,'round')]
for j in range(8):
 y=-12.7+j*1.35;lev.extend([(y,3.55,'round'),(y+.34,3.83,'round'),(y+.80,3.55,'round')])
lev.extend([(-1.2,3.72,'round'),(-.05,3.72,'round'),(0,6.8,'round'),(1.25,6.8,'round'),(1.5,5.5,'hex'),(5.6,5.5,'hex'),(6,5.1,'hex')])
finish('frame-bolt',[radial('cushion_frame_flanged_bolt',lev,zinc)],'Фланцевый болт крепления каркаса к салазкам (условный размер)','Representative frame-to-slider flange bolt','Крепёж группы 7101; точный номер, класс, резьба по VIN',(0,0,0))
finish('frame-nut',[radial('cushion_frame_captive_nut_open_bore',[(-5.0,5.25,'hex'),(-.2,5.25,'hex'),(0,4.95,'hex')],zinc,4.04)],'Закладная гайка каркаса на салазках (схема)','Representative frame captive nut','Внутренний крепёж; точная конструкция и размер не подтверждены',(0,0,0))
for j,m in enumerate(mounts):
 # Upper slider outside top 234, inside top 230.5. Nut stays inside
 # the hollow channel and the bolt clears both matching bores.
 side=m['side'];place('frame-bolt-'+side+'-'+str(j),'frame-bolt',m['x'],m['z'],side,'fasteners',[0,.14,0],dy=237.7)
 place('frame-nut-'+side+'-'+str(j),'frame-nut',m['x'],m['z'],side,'fasteners',[0,-.14,0],dy=230.15)
(P/'front_seat_cushions_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,mounts=mounts,datum={'seatCentersX':[-385,385],'seatCenterZ':-1285,'upperRailTopY':234}),ensure_ascii=False,indent=2)+'\n')
print('FRONT_SEAT_CUSHIONS',len(assets),len(instances),len(mounts))
