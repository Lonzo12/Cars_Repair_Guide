"""Original EXZ10 rear swing-door inner garnish and moisture cover.
EPC 670681-B, manual page 142. Common body datum, no factory fit claim."""
from pathlib import Path
from math import pi,sin,cos,sqrt,exp
import json,math,bpy,bmesh
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0].replace("'body-roof-'+n+'.glb'","'body-back-trim-'+n+'.glb'"))
src=(P/'build_body_back_door.py').read_text()
exec('from math import exp,sqrt\n'+src.split('from math import exp,sqrt',1)[1].split('instances=[]')[0])
exec(src[src.index('def inner_z('):src.index('def i_face(')])
grey=material('Textured dark grey rear interior trim',(.245,.265,.283,1),.015,.78)
uppermat=material('Grey blue rear window garnish',(.345,.365,.384,1),.012,.75)
polymer=material('Hidden moulded charcoal rib',(.16,.175,.19,1),.01,.76)
clipmat=material('Pale nylon interior fastener',(.76,.73,.65,1),.015,.68)
spring=material('Spring steel rectangular clip',(.49,.51,.53,1),.68,.44)
film=material('Semi-translucent polyethylene service-hole membrane',(.69,.77,.83,.32),0,.47)
seal=material('Dark butyl adhesive bead',(.036,.039,.044,1),0,.86)
rub=material('EPDM anti-rattle cushion',(.04,.046,.051,1),0,.79)
assets={};instances=[];sites=[]
def finish(n,obs,ru,en,ref,origin=None):
 save(n,obs,origin);assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(id,n,p,g,ex=(0,.06,.12),vis=True,rot=(0,0,0)):
 instances.append(dict(id=id,asset=n,p=[round(v,9) for v in p],r=list(rot),ex=list(ex),group=g,visible=vis))
def part(n,obs,ru,en,ref,g,ex=(0,.06,.12),vis=True):
 finish(n,obs,ru,en,ref);put(n,n,pos[n],g,ex,vis)
def mm(q):return [v/1000 for v in q]
def ringZ(n,prof,mat,origin=(0,0,0),N=48,smooth=True):
 V=[];F=[];x,y,z=origin
 for r,d in prof:
  V.extend((x+r*cos(2*pi*i/N),y+r*sin(2*pi*i/N),z+d) for i in range(N))
 for j in range(len(prof)):
  k=(j+1)%len(prof)
  for i in range(N):l=(i+1)%N;F.append((j*N+i,j*N+l,k*N+l,k*N+i))
 return mesh(n,V,F,mat,smooth)
# Load the actual existing door-inner pressing before making clips.
# Ray probes select real holes in metal; no clip at an unmapped cutout.
root=P.parent.parent
reg={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
old={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
i=old['body-back-door/inner-panel'];bpy.ops.import_scene.gltf(filepath=str(root/reg[i['partId']]['asset']))
M=C@Matrix.Translation(Vector(i['position']))@C.inverted()
from mathutils.bvhtree import BVHTree
meshes=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH' and 'inner_stamped_sheet' in o.name:
  W=M@o.matrix_world
  meshes.append(BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
assert meshes
def ray(x,y):
 p=Vector(B((x,y,-2900)));dr=Vector((0,1,0));hits=[]
 for t in meshes:
  loc,no,index,dist=t.ray_cast(p,dr,.70)
  if loc is not None:hits.append(-1000*loc.y)
 return max(hits) if hits else None
def authentic_bore(x,y,r):
 if ray(x,y) is not None:return False
 return sum(ray(x+(r+2.1)*cos(k*pi/2),y+(r+2.1)*sin(k*pi/2)) is not None for k in range(4))>=3
# Drop the imported reference so it is never exported into new assets.
bpy.ops.wm.read_factory_settings(use_empty=True)
# Materials were cleared by read_factory_settings, recreate.
grey=material('Textured dark grey rear interior trim',(.245,.265,.283,1),.015,.78)
uppermat=material('Grey blue rear window garnish',(.345,.365,.384,1),.012,.75)
polymer=material('Hidden moulded charcoal rib',(.16,.175,.19,1),.01,.76)
clipmat=material('Pale nylon interior fastener',(.76,.73,.65,1),.015,.68)
spring=material('Spring steel rectangular clip',(.49,.51,.53,1),.68,.44)
film=material('Semi-translucent polyethylene service-hole membrane',(.69,.77,.83,.32),0,.47)
seal=material('Dark butyl adhesive bead',(.036,.039,.044,1),0,.86)
rub=material('EPDM anti-rattle cushion',(.04,.046,.051,1),0,.79)
# Model the actual molded central board (not a planar patch): asymmetric
# edge clearances leave the reconstructed RH check and LH latch jambs open.
def width_board(y,s):
 w=min(wide(y)-30,647)
 d=92 if s<0 else 84
 return w-d*exp(-((y-(551 if s<0 else 583))/58)**4)
def boardz(x,y):
 dx=x-CX
 depression=7.3*sm((1-((abs(dx)/350)**5+abs((y-550)/67)**5)**.2)/.14)
 # Broad relief around the already-existing wiper mount and washer line.
 relief=8.5*exp(-((dx-52)/165)**4-((y-610)/44)**4)
 washerClear=35*exp(-((y-486)/56)**4)+31*exp(-((dx-505)/155)**4-((y-532)/91)**4)+14*exp(-((dx+505)/106)**4-((y-555)/83)**4)
 return inner_z(x,y)+25.5+relief+washerClear-depression+16*exp(-((dx+440)/48)**4-((y-563)/32)**4)+15*exp(-((dx+550)/75)**4-((y-554)/38)**4)
def boardp(u,v):
 t=2*u-1;s=1 if t>=0 else -1
 y=blend(446+22*abs(t)**12,647-8*t*t,v)
 x=CX+t*width_board(y,s)
 return x,y,boardz(x,y)
board=sheet('rear_trim.main_moulded_board_with_central_recess',boardp,160,78,(0,0,-2.4),grey)
# Actual molded low horizontal anti-scuff ribs as depicted in manual,
# integral to the board, not painted texture.
ribs=[]
for s in (-1,1):
 for j in range(4):
  y=467+j*3.6
  pts=[(CX+s*(415+108*k/30),y,boardz(CX+s*(415+108*k/30),y)+.18) for k in range(31)]
  ribs.append(tube('rear_trim.integral_lower_rib',pts,.9,polymer,N=12))
# Reverse perimeter return flange follows the board edge and adds depth.
def return_strip(n,edge,mat,depth=6):
 V=[];F=[];N=len(edge)
 for inset,d in [(0,0),(0,depth),(1.8,depth),(1.8,.7)]:
  for x,y,z in edge:
   x=CX+(x-CX)*(1-inset/640);y=548+(y-548)*(1-inset/101)
   V.append((x,y,z-d))
 for j in range(4):
  k=(j+1)%4
  for i in range(N):l=(i+1)%N;F.append((j*N+i,j*N+l,k*N+l,k*N+i))
 return mesh(n,V,F,mat,True)
edge=[boardp(k/90,0) for k in range(90)]+[boardp(1,k/48) for k in range(48)]+[boardp(1-k/90,1) for k in range(90)]+[boardp(0,1-k/48) for k in range(48)]
ret=return_strip('rear_trim.main_perimeter_turned_lip',edge,polymer,5)
# Board mounting clips; alternate two catalogue-confirmed shared types
# only at authentic holes and two new types at other actual bores.
candidates=[(-600,480),(600,480),(-322,640),(322,640),(-280,485),(280,485),(-176,548),(176,548),(-90,554),(90,554),(0,549)]
clip_names=['reuse:front','reuse:slide','board-clip-no1','board-clip-no4']
towers=[]
for j,(dx,y) in enumerate(candidates,1):
 x=CX+dx;s=1 if dx>=0 else -1
 if abs(dx)>width_board(y,s)-5 or not authentic_bore(x,y,3.8):continue
 # sample adjacent actual sheet near the hole; the front face is +Z.
 metalz=max(v for v in (ray(x+5,y),ray(x-5,y),ray(x,y+5),ray(x,y-5)) if v is not None)
 z=metalz+1.3;end=boardz(x,y)-2.15
 if end-z<7:continue
 t=ringZ('rear_trim.integral_clip_carrier_'+str(j),[(7.3,z+5.7),(7.3,end),(5.92,end),(5.92,z+5.7)],grey,origin=(x,y,0))
 towers.append(t)
 name=clip_names[(j-1)%len(clip_names)]
 # Existing shared clip +X stem faces rear (−Z) after +90° Y rotation.
 rot=(0,pi/2,0) if name.startswith('reuse:') else (0,0,0)
 put('board-clip-'+str(j),name,mm((x,y,z)),'clips',(0,.065,.15),False,rot)
 sites.append(dict(id='board-clip-'+str(j),kind='board',p=[x,y,z],asset=name,metalz=metalz))
part('lower-board',[board,ret,*ribs,*towers],'Нижняя внутренняя формованная панель задней двери','Rear swing door moulded lower interior trim board','67751-46010-B1','trim',(0,-.06,.27))
# Separate plastic retainers of the other EPC types. These are true hollow
# snap stems with individual flexible fingers and a molded head.
def snap(n,ro,mat,head=5.4,length=6.8):
 obs=[ringZ(n+'.hollow_tapered_stem',[(2.45,3.2),(2.45,-length+1.2),(1.8,-length),(1.0,-length),(1.0,3.2)],mat),
      ringZ(n+'.retaining_head',[(head,2.1),(head,3.7),(2.6,3.7),(2.6,2.1)],mat)]
 for k in range(4):
  a=2*pi*k/4
  V=[(r*cos(a)-w*sin(a),r*sin(a)+w*cos(a),z) for r,z,w in [(2.4,0,-.46),(ro,-1.0,-.46),(2.9,-3.8,-.46),(1.9,-5.3,-.46),(2.4,0,.46),(ro,-1,.46),(2.9,-3.8,.46),(1.9,-5.3,.46)]]
  obs.append(mesh(n+'.elastic_snap_finger',V,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],mat,True))
 return obs
finish('board-clip-no1',snap('rear_trim.board_clip_no1',3.55,clipmat),'Фиксатор №1 панели задней двери','Back door board retainer no.1','67771-12030',(0,0,0))
finish('board-clip-no4',snap('rear_trim.board_clip_no4',3.6,clipmat,head=5.1),'Клипса №4 панели задней двери','Back door board retainer no.4','67771-33020',(0,0,0))
# U-form lower window belt molding, ends rise up into the separate side
# trims. Lower board seam remains visible; both are independent shells.
def belt(u,v):
 t=2*u-1;s=1 if t>=0 else -1
 y0=650+63*abs(t)**13;y1=y0+23+4*abs(t)**4;y=blend(y0,y1,v)
 x=CX+t*(min(wide(y)-29,645)-18*abs(t)**10)
 z=inner_z(x,y)+18+11*exp(-((x-CX-62)/160)**4-((y-655)/25)**4)
 return x,y,z
belt_shell=sheet('back_trim.U_shaped_lower_window_belt',belt,140,22,(0,0,-2.1),uppermat)
# Reversed return and carrier tabs, formed along the lower lip.
def belt_return(u,v):
 x,y,z=belt(u,0);return x,y+.7*v,z-5.4*v
beltlip=sheet('back_trim.lower_window_return',belt_return,140,8,(0,.9,0),polymer)
part('window-lower-cover',[belt_shell,beltlip],'Нижняя U-образная отделка окна задней двери','U-shaped lower inside rear window cover','67765-46010 / 67765-46020','window',(0,.07,.21))
# Side garnishes: independently inspectable curved window surrounds
# with two corresponding EPC side retainers each.
def sideface(s,u,v):
 y=730+388*v
 inner=interp(y,[(670,638),(1110,525)])+6.2
 outer=wide(y)-14
 x=CX+s*blend(inner,outer,u)
 # Broad localized relief for the actual upper hinge and hose behind
 # the side garnish, leaving the glass opening itself untouched.
 z=inner_z(x,y)+14.0
 if s>0:z+=31*exp(-((y-782)/52)**4-((abs(x-CX)-638)/55)**4)
 else:z+=13*exp(-((y-784)/130)**4)
 return x,y,z
def sidez(s,x,y):
 v=(y-730)/388;inner=interp(y,[(670,638),(1110,525)])+6.2;outer=wide(y)-14
 u=clamp((abs(x-CX)-inner)/(outer-inner));return sideface(s,u,v)[2]
finish('side-clip',snap('rear_trim.side_garnish_retainer',2.95,clipmat,head=5.0,length=5.8),'Фиксатор боковой отделки задней двери','Back door side garnish retainer','67921-95501',(0,0,0))
for side,s,label in [('rh',1,'Правая'),('lh',-1,'Левая')]:
 q=sheet('back_trim.curved_side_window_garnish_'+side,lambda u,v:sideface(s,u,v),24,94,(0,0,-2.25),uppermat)
 objs=[q]
 for j,y in enumerate((809,1067),1):
  x=CX+s*(interp(y,[(670,644),(1110,541)])+18)
  if not authentic_bore(x,y,3.1):continue
  z=max(v for v in (ray(x+5,y),ray(x-5,y),ray(x,y+5),ray(x,y-5)) if v is not None)+1.7
  end=sidez(s,x,y)-2.0
  if end>z+5.5:
   objs.append(ringZ('back_trim.side_garnish_clip_tower_'+side+str(j),[(6.5,z+4.0),(6.5,end),(5.4,end),(5.4,z+4.0)],polymer,origin=(x,y,0)))
   put('side-clip-'+side+'-'+str(j),'side-clip',mm((x,y,z)),'clips',(s*.035,.04,.13),False)
   sites.append(dict(id='side-clip-'+side+'-'+str(j),kind='side',p=[x,y,z],asset='side-clip'))
 part('window-side-'+side,objs,label+' боковая отделка окна задней двери',side.upper()+' inside back door side garnish','67937-46010-B2' if s>0 else '67938-46010-B2','window',(s*.085,.06,.16))
# Upper molded strip and four actual rectangular slot spring clips.
def topface(u,v):
 t=2*u-1;y=blend(1118+2*t*t,1130-2*t*t,v);x=CX+t*(wide(y)-23)
 z=inner_z(x,y)+11.5+5*exp(-((x-CX+75)/140)**4)
 return x,y,z
q=sheet('back_trim.upper_window_garnish',topface,120,20,(0,0,-2.1),uppermat)
objs=[q]
# Bent open spring-clip profile and two separate hook flanks; intended
# static clearance within the genuine rectangular 24 x 7 aperture.
def clipbar():
 profile=[(-2.3,-6.4),(-2.8,-1.7),(-2.65,1.1),(-3.4,3.4),(3.4,3.4),(2.65,1.1),(2.8,-1.7),(2.3,-6.4),(1.65,-6.4),(2.15,-1.7),(2.0,1.6),(2.35,2.7),(-2.35,2.7),(-2.0,1.6),(-2.15,-1.7),(-1.65,-6.4)]
 V=[(x,y,z) for x in (-8.6,8.6) for y,z in profile];K=len(profile);F=[tuple(reversed(range(K))),tuple(range(K,2*K))]+[(i,(i+1)%K,K+(i+1)%K,K+i) for i in range(K)]
 return mesh('back_trim.open_bent_rectangular_spring_clip',V,F,spring,False)
finish('upper-clip',[clipbar()],'Пружинная клипса верхней отделки задней двери','Back door upper garnish rectangular spring clip','90468-05084',(0,0,0))
for j,dx in enumerate((-408,-135,135,408),1):
 x=CX+dx;y=1134
 # Verify slot center open and metal above and below.
 if ray(x,y) is not None or ray(x,y+5) is None or ray(x,y-5) is None:continue
 z=max(ray(x,y+5),ray(x,y-5))+1.65
 # Molded close carrier bridges the spring clip to visible garnish.
 end=inner_z(x,1128)+11.5-2.0
 # Bent locating carrier bridges the actual slot to the upper trim edge.
 yc=1128.0;zc=end
 p0=Vector((x,y,z+3.7));p1=Vector((x,yc,zc));d=p1-p0
 if d.length>1.5:
  Q=box('back_trim.upper_garnish_clip_carrier',tuple((p0+p1)/2),(17,2.2,d.length),polymer,.3)
  # Part local Z in common frame follows the short vector to the trim.
  direction=Vector((d.x,-d.z,d.y));Q.rotation_euler=direction.to_track_quat('Y','Z').to_euler()
  objs.append(Q)
 put('upper-clip-'+str(j),'upper-clip',mm((x,y,z)),'clips',(0,.08,.135),False)
 sites.append(dict(id='upper-clip-'+str(j),kind='upper',p=[x,y,z],asset='upper-clip'))
part('window-upper',objs,'Верхняя внутренняя отделка окна задней двери','Upper back window inside garnish','67935-46010-B2','window',(0,.12,.14))
# Moisture cover over the four service openings. Form a flexible sheet
# with a broad local drape above motor, latch and line, tucked inside board.
def membrane_bounds(u,v):
 t=2*u-1
 y0=461+12*abs(t)**10+5*sin(3*pi*t)**2
 y1=638-9*t*t
 x=CX+t*(571-17*abs(2*v-1)**8)
 # Trim back the edge at the outer lock and RH hose opening.
 if t<0:x+=35*abs(t)**10*exp(-((blend(y0,y1,v)-550)/68)**4)
 else:x-=42*abs(t)**10*exp(-((blend(y0,y1,v)-583)/68)**4)
 y=blend(y0,y1,v);return x,y
washer_route=json.loads((P/'body_back_washer_positions.json').read_text())['datum']['lower']
# Smooth local drape from the actual hose path, not an arbitrarily
# positioned lump. Bounding buckets keep the deterministic export fast.
buckets={}
for px,py,pz in washer_route:
 for ix in range(math.floor((px-45)/30),math.floor((px+45)/30)+1):
  for iy in range(math.floor((py-45)/30),math.floor((py+45)/30)+1):
   buckets.setdefault((ix,iy),[]).append((px,py,pz))
def membranez(x,y):
 dx=x-CX
 bump=12.5*exp(-((dx-38)/175)**4-((y-613)/49)**4)
 base=inner_z(x,y)+3.0+bump+11.0*exp(-((dx-228)/38)**4-((y-566)/27)**4)
 out=base
 for px,py,pz in buckets.get((math.floor(x/30),math.floor(y/30)),[]):
  d=sqrt((x-px)**2+(y-py)**2)
  if d<45:
   t=sm((45-d)/24)
   out=max(out,blend(base,pz+10.5,t))
 return out
def membrane(u,v):
 x,y=membrane_bounds(u,v);return x,y,membranez(x,y)
# Direct mesh topology with real circular clip carrier clearances;
# borings in a very thin membrane must not create Boolean slivers.
def inverse_membrane(x,y):
 lo,hi=0.,1.
 for k in range(36):
  u=(lo+hi)/2;t=2*u-1
  y0=461+12*abs(t)**10+5*sin(3*pi*t)**2;y1=638-9*t*t
  v=clamp((y-y0)/(y1-y0));xx,_=membrane_bounds(u,v)
  if xx<x:lo=u
  else:hi=u
 u=(lo+hi)/2;t=2*u-1;y0=461+12*abs(t)**10+5*sin(3*pi*t)**2;y1=638-9*t*t
 return u,clamp((y-y0)/(y1-y0))
def film_mesh():
 holes=[]
 for site in sites:
  if site['kind']!='board':continue
  x,y,z=site['p']
  if abs(x-CX)<550 and 478<y<630:
   u,v=inverse_membrane(x,y)
   if .025<u<.975 and .09<v<.91:holes.append((u-.019,u+.019,v-.085,v+.085,x,y))
 us=sorted(set([i/132 for i in range(133)]+[h[k] for h in holes for k in (0,1)]+[mix(h[0],h[1],k/8) for h in holes for k in range(1,8)]))
 vs=sorted(set([j/64 for j in range(65)]+[h[k] for h in holes for k in (2,3)]+[mix(h[2],h[3],k/8) for h in holes for k in range(1,8)]))
 nu=len(us);nv=len(vs);M=nu*nv;V=[];F=[]
 for l in (0,1):
  for v in vs:
   for u in us:x,y,z=membrane(u,v);V.append((x,y,z+l*.24))
 regions=[(us.index(a),us.index(b),vs.index(c),vs.index(d),x,y) for a,b,c,d,x,y in holes]
 def idx(i,j):return j*nu+i
 def quad(a,b,c,d):F.extend([(a,b,c),(a,c,d)])
 for j in range(nv-1):
  for i in range(nu-1):
   if any(i0<=i<i1 and j0<=j<j1 for i0,i1,j0,j1,*_ in regions):continue
   a,b,c,d=idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
   quad(a,b,c,d);quad(M+a,M+d,M+c,M+b)
 outer=[idx(i,0) for i in range(nu-1)]+[idx(nu-1,j) for j in range(nv-1)]+[idx(i,nv-1) for i in range(nu-1,0,-1)]+[idx(0,j) for j in range(nv-1,0,-1)]
 for i,a in enumerate(outer):b=outer[(i+1)%len(outer)];quad(a,M+a,M+b,b)
 for i0,i1,j0,j1,cx,cy in regions:
  edge=[idx(i,j0) for i in range(i0,i1)]+[idx(i1,j) for j in range(j0,j1)]+[idx(i,j1) for i in range(i1,i0,-1)]+[idx(i0,j) for j in range(j1,j0,-1)]
  inner=[]
  for k in edge:
   x,y,_=V[k];dx=x-cx;dy=y-cy;r=sqrt(dx*dx+dy*dy);assert r>8.6,(cx,cy,r)
   xx=cx+8.5*dx/r;yy=cy+8.5*dy/r;zz=membranez(xx,yy);i=len(V);V.extend([(xx,yy,zz),(xx,yy,zz+.24)]);inner.append(i)
  for k,a in enumerate(edge):
   p=(k+1)%len(edge);b=edge[p];c=inner[p];d=inner[k];quad(a,b,c,d);quad(M+a,d+1,c+1,M+b);quad(d,c,c+1,d+1)
 q=mesh('rear_door.service_hole_membrane_with_open_clip_clearances',V,F,film,True)
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_edges],context='VERTS')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));assert all(e.is_manifold for e in bm.edges);bm.to_mesh(q.data);bm.free();return q
q=film_mesh()
part('service-cover',[q],'Гибкая крышка технологических отверстий задней двери','Back door service-hole polyethylene membrane','67847-46010','screen',(0,.06,.18),False)
outline=[membrane(k/85,0) for k in range(85)]+[membrane(1,k/40) for k in range(40)]+[membrane(1-k/85,1) for k in range(85)]+[membrane(0,1-k/40) for k in range(40)]
bead=tube('rear_door.continuous_butyl_bead',[(x,y,inner_z(x,y)+1.9) for x,y,z in outline],.7,seal,closed=True,N=12)
part('service-adhesive',[bead],'Контур клея герметизации крышки технологических отверстий','Back door service membrane continuous butyl bead','в составе установки 67847-46010','screen',(0,.03,.13),False)
(P/'body_back_trim_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,sites=sites),indent=2)+'\n')
print('BACK_TRIM_ASSETS',len(assets),'PHYSICAL',len(instances),'CLIP_SITES',len(sites),flush=True)
