"""Original EXZ10 floor stampings and structural members; illustrative geometry.
Common body-local datum: X positive RH; Y up; Z forward; mm. Blender X,-Z,Y.
Geometry is original, from EPC silhouettes and existing approximate scene.
"""
import bpy,bmesh,math,json,os
from math import sin,cos,pi,exp,sqrt
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent;OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
S=.001;CX=-103.45
bpy.ops.wm.read_factory_settings(use_empty=True)
def B(p):return (p[0]*S,-p[2]*S,p[1]*S)
def mat(n,c,m,r):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;return a
steel=mat('Galvanised pressed floor steel',(.48,.53,.55),.68,.45)
e_coat=mat('Structural grey e-coated steel',(.29,.34,.37),.65,.48)
rein=mat('Dark pressed structural reinforcement',(.22,.26,.29),.74,.42)
rub=mat('Black resilient floor plug',(.035,.04,.045),.04,.75)
zinc=mat('Zinc coated mounting hardware',(.66,.69,.72),.83,.31)
def mesh(n,v,f,m,smooth=False):
 me=bpy.data.meshes.new(n);me.from_pydata([B(x) for x in v],[],f);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for q in me.polygons:q.use_smooth=smooth
 return o
def cyl(n,r,h,p,m=steel,axis='Y',N=64):
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r*S,depth=h*S,location=B(p));o=bpy.context.object;o.name=n;o.data.materials.append(m)
 if axis=='X':o.rotation_euler.y=pi/2
 if axis=='Z':o.rotation_euler.x=pi/2
 return o
def box(n,p,s,m=rein,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=B(p));o=bpy.context.object;o.name=n;o.dimensions=(s[0]*S,s[2]*S,s[1]*S);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Pressed rounded edge','BEVEL');b.width=bevel*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def cut(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Actual service aperture','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def ell_cutter(p,rx,rz,h=400):
 o=cyl('_opening',1,h,p,steel);o.scale=(rx,rz,1);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def sweep(n,stations,profile,m=steel):
 # Cross section in X,Y, swept along Z. Real thin-walled/open hat section.
 v=[(x+dx,y+dy,z) for x,y,z in stations for dx,dy in profile];N=len(profile);f=[tuple(reversed(range(N))),tuple(range((len(stations)-1)*N,len(stations)*N))]
 for j in range(len(stations)-1):
  for k in range(N):l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 return mesh(n,v,f,m)
def cross_sweep(n,stations,profile,m=rein):
 # Cross section Z,Y, swept laterally; rotate native sweep around vertical.
 obj=sweep(n,[(z,y,x) for x,y,z in stations],profile,m)
 # mesh uses x as common z and z as common x; swap Blender X and -Y.
 for v in obj.data.vertices:
  a,b,c=v.co;v.co=(-b,-a,c)
 bm=bmesh.new();bm.from_mesh(obj.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(obj.data);bm.free()
 return obj
def hat(W,H,T=2,F=12,up=True):
 # Flanges and bent web continuous around open section. Not a solid block.
 w=W/2;h=H if up else -H;t=T if up else -T
 return [(-w-F,0),(-w,0),(-w+4,h), (w-4,h),(w,0),(w+F,0),(w+F,t),(w-2,t),(w-6,h-t),(-w+6,h-t),(-w+2,t),(-w-F,t)]
def panel(n,z0,z1,xrange,fun,m=steel,nx=48,nz=48,t=1.5,smooth=True):
 # A single connected stamped sheet: upper/lower skins and sealed edge.
 v=[]
 for layer in (0,1):
  for j in range(nz+1):
   z=z0+(z1-z0)*j/nz;lo,hi=xrange(z)
   for k in range(nx+1):
    x=lo+(hi-lo)*k/nx;v.append((x,fun(x,z)-t*layer,z))
 N=(nx+1)*(nz+1);f=[]
 for j in range(nz):
  for k in range(nx):
   a=j*(nx+1)+k;b=a+nx+1;f.append((a,a+1,b+1,b));f.append((N+a,N+b,N+b+1,N+a+1))
 edge=list(range(nx+1))+[(j+1)*(nx+1)+nx for j in range(nz)]+[nz*(nx+1)+k for k in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(nz-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];f.append((a,b,b+N,a+N))
 return mesh(n,v,f,m,smooth)
def rib(x,z,lanes,za,zb,amp=7):
 # rounded emboss ribs pressed into sheet, fade at both ends
 if not za<z<zb:return 0
 fade=min(1,(z-za)/45,(zb-z)/45)
 return amp*fade*sum(exp(-((x-k)/13)**4) for k in lanes)
positions={}
def save(name,objs,origin=None):
 if origin is None:
  vs=[o.matrix_world@Vector(v) for o in objs for v in o.bound_box]
  # round local origin to millimetres; no change to the assembled location.
  c=[round(1000*(max(x[k] for x in vs)+min(x[k] for x in vs))/2,3) for k in range(3)];origin=(c[0],c[2],-c[1])
 root=bpy.data.objects.new('body_floor.'+name,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 shift=Vector(B(origin))
 for o in objs:
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 positions[name]=[round((origin[0]+CX)/1000,8),round(origin[1]/1000,8),round(origin[2]/1000,8)]
 only=os.environ.get('FLOOR_ONLY')
 assert any(o.type=='MESH' and len(o.data.polygons)>0 for o in objs),('empty part',name)
 if not only or name in only.split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('body-floor-'+name+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def rect(w):return lambda z:(-w,w)
# Front passenger foot wells, raised toe, center raised tunnel and pressed ribs.
def front_base(x,z):
 toe=max(0,min(1,(z+970)/340))*66
 tunnel=38*exp(-(x/130)**8)
 return 108+toe+tunnel+rib(x,z,[-445,-355,-265,265,355,445],-1460,-1000,6)
front=panel('front_floor.integral_stamped_footwells',-1490,-620,rect(565),front_base,nx=90,nz=75)
# Access/plug holes; primary parking-brake cable enters floor near RH footwell.
for x,z,r in [(-400,-1210,15),(400,-1210,15),(-400,-1370,9),(400,-1370,9)]:
 cut(front,cyl('_floor_hole',r,350,(x,130,z)))
cut(front,ell_cutter((408,130,-845),19,28))
save('front-pan',[front])
# Separate side extension stampings following main floor edge; outer joggle.
for side,sg in [('lh',-1),('rh',1)]:
 def side_front(x,z):
  y=front_base(sg*565,z)+max(0,(abs(x)-625)/85)*25+rib(x,z,[sg*650],-1410,-750,5)
  # Low accelerator footwell toward the outer sill.
  if sg>0:y-=68*exp(-((x-662)/80)**4)*exp(-((z+780)/130)**4)
  return y
 q=panel('front_floor.'+side+'.stamped_outer_side',-1490,-620,lambda z:(-700,-565.8) if sg<0 else (565.8,700),side_front,nx=18,nz=50)
 cut(q,cyl('_side_drain_aperture',8,350,(sg*612,135,-1250)))
 save('front-side-'+side,[q])
# Separate rear front-floor stamping: cross-step to the flat center floor.
r=panel('front_floor.integral_rear_transition',-1575,-1490.8,rect(565),lambda x,z:108+32*((-z-1490)/85)+38*exp(-(x/130)**8),nx=48,nz=12)
save('front-rear-panel',[r])
for side,sg in [('lh',-1),('rh',1)]:
 q=panel('front_floor.'+side+'.rear_upper_extension',-1575,-1490.8,lambda z:(-700,-565.8) if sg<0 else (565.8,700),lambda x,z:133+25*((-z-1490)/85),nx=15,nz=12)
 save('front-rear-side-'+side,[q])
# Center floor, with actual recessed service-hatch opening aligned to previous fuel system.
def center_base(x,z):
 base=140+25*max(0,min(1,(-z-1900)/540))
 rr=max(abs(x-3.45)/105,abs(z+2320)/90)
 # depression at access hatch, existing hatch seal located at Y72–76 mm.
 d=(1-min(1,max(0,(rr-1.05)/.60)))**2
 return base*(1-d)+70*d+rib(x,z,[-400,-315,-220,220,315,400],-2180,-1670,6)*(1-d)
def center_width(z):return 565-55*max(0,min(1,(-z-2180)/100))
q=panel('center_floor.integral_stamped_panel',-2580,-1575.8,lambda z:(-center_width(z),center_width(z)),center_base,nx=92,nz=85)
cut(q,box('_hatch_rounded_opening',(3.45,130,-2320),(169,400,138),steel,10))
cut(q,ell_cutter((-512,150,-2280),25,22))
for x,z in [(-365,-1770),(365,-1770),(-365,-2045),(365,-2045),(-350,-2500),(350,-2500)]:
 cut(q,cyl('_center_floor_drain',12,400,(x,140,z)))
# SEPA rear seatback adjuster floor fastener apertures, educational positions.
# Triangulate the curved floor beforehand to avoid nonplanar Boolean faces.
bpy.context.view_layer.objects.active=q;tr=q.modifiers.new("Triangulate curved floor before adjuster bores","TRIANGULATE");bpy.ops.object.modifier_apply(modifier=tr.name)
for x in (197,469,-471,36.7):
 for z in (-2490,-2456):
  cut(q,cyl('_rear_seatback_adjuster_bore',4.45,90,(x,165,z),N=64))
# Two illustrative inner rear buckle floor openings; not measured anchorage points.
for x in (-176,176):cut(q,cyl('_rear_inner_buckle_visual_bore',6.,90,(x,159,-2304),N=64))
for x in (-115,115):cut(q,cyl('_center_lap_visual_bore',6.,90,(x,147,-2050),N=64))
# Collapse numerical microedges from the precise through-bore Boolean
# (sub-micrometre relative to the millimetre reconstruction).
bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.5e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
save('center-pan',[q])
for side,sg in [('lh',-1),('rh',1)]:
 def r(z):
  inner=center_width(z)+.8;outer=700-135*max(0,min(1,(-z-2140)/140))
  return (-outer,-inner) if sg<0 else (inner,outer)
 def f(x,z):return center_base(sg*center_width(z),z)+15+max(0,(abs(x)-620)/80)*12
 q=panel('center_floor.'+side+'.formed_side_plate',-2579,-1575.8,r,f,nx=16,nz=56)
 # left inlet/breather aperture sized to local illustrative routing.
 if sg<0:
  cut(q,ell_cutter((-559,150,-2217),55,65))
  cut(q,ell_cutter((-625,173,-2150),63,96))
 # Illustrative rear lower belt eye aperture; no real fit, strength or repair specification.
 cut(q,cyl('_rear_belt_visual_anchor_bore',6.0,100,(sg*548,180,-2555),N=64))
 # Clean sub-micrometre Boolean sliver edges, retaining all visible openings.
 bm=bmesh.new();bm.from_mesh(q.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1.5e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1.5e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free()
 save('center-side-'+side,[q])
# Rear load floor with a genuinely depressed circular spare-well, pressed beads.
def rear_base(x,z):
 rr=math.hypot(x,z+3075)
 # 280 mm well radius, floor 236 mm, bottom 70 mm.
 bounce=max(0,min(1,(rr-248)/43));blend=bounce*bounce*(3-2*bounce)
 if rr<291:return 72+164*blend+3*cos(rr*pi/34)*min(1,rr/20)*(1-blend)
 return 236+8*max(0,min(1,(-z-3350)/55))+rib(x,z,[-350,350],-2910,-2600,7)
rear=panel('rear_floor.integral_spare_wheel_well',-3390,-2580.8,rect(432),rear_base,nx=84,nz=90)
for x,z,r in [(-375,-3240,11),(375,-3240,11),(-375,-2720,11),(375,-2720,11),(0,-3075,6.5)]:cut(rear,cyl('_rear_floor_aperture',r,400,(x,180,z)))
save('rear-pan',[rear])
for side,sg in [('lh',-1),('rh',1)]:
 q=panel('rear_floor.'+side+'.stamped_side',-3390,-2580.8,lambda z:(-530 if z>-3020 else -690,-432.8) if sg<0 else (432.8,530 if z>-3020 else 690),lambda x,z:236+max(0,min(1,(abs(x)-433)/100))*28,nx=24,nz=52)
 cut(q,cyl('_rear_strut_tower_opening',83,350,(sg*515,235,-2875)))
 save('rear-side-'+side,[q])
 q=panel('rear_floor.'+side+'.rear_quarter_extension',-3390,-3150,lambda z:(-720,-691) if sg<0 else (691,720),lambda x,z:264+16*((-z-3150)/240),nx=8,nz=20)
 save('rear-extension-'+side,[q])
# Real open hat section side rails. Upper cabin-side inner frame and underfloor reinforced longitudinal members.
for side,sg in [('lh',-1),('rh',1)]:
 def rocker_top(z):
  def f(x):
   if z>=-1490:
    y=front_base(sg*565,z)+max(0,(x-625)/85)*25+rib(sg*x,z,[sg*650],-1410,-750,5)
    if sg>0:y-=68*exp(-((x-662)/80)**4)*exp(-((z+780)/130)**4)
    return y
   if z>=-1575:return 133+25*((-z-1490)/85)
   return center_base(sg*565,z)+15+max(0,(x-620)/80)*12
  return max(f(x) for x in (692,696,700))+4.5
 a=sweep('main_floor.'+side+'.open_inner_rocker_member',[(sg*735,rocker_top(z),z) for z in range(-660,-2051,-10)],hat(66,38,2.2,10,True),e_coat)
 for z in (-1000,-1600,-1950):cut(a,cyl('_rocker_drain',7,160,(sg*727,150,z)))
 # Educational visual bore for the reconstructed lower front belt anchor.
 # This is not a measured or approved restraint anchorage location.
 cut(a,cyl('_front_belt_visual_anchor_bore',6.0,160,(sg*735,150,-1470)))
 save('inner-side-member-'+side,[a])
 a=sweep('front_floor.'+side+'.underfloor_hat_reinforcement',[(sg*530,(front_base(sg*530,z) if z>=-1490 else 108+32*((-z-1490)/85)) -4.2,z) for z in range(-780,-1531,-15)],hat(53,29,2.2,9,False),rein)
 save('front-under-reinforcement-'+side,[a])
 a=sweep('center_floor.'+side+'.underfloor_longitudinal_reinforcement',[(sg*470,136,-1585),(sg*470,136,-1910),(sg*450,141,-2090)],hat(48,28,2,8,False),rein)
 save('center-under-reinforcement-'+side,[a])
 a=sweep('rear_floor.'+side+'.formed_stepped_longitudinal_rail',[(sg*438,153,-2295),(sg*430,157,-2560),(sg*426,155,-2580),(sg*420,224,-2605),(sg*398,225,-2700),(sg*398,229,-2990),(sg*398,229,-3330)],hat(48,34,2.3,9,False),e_coat)
 save('rear-side-member-'+side,[a])
 a=sweep('rear_floor.'+side+'.rear_rail_closing_plate',[(sg*398,188,-2750),(sg*398,188,-3000),(sg*398,188,-3330)],hat(35,8,1.5,6,False),rein)
 save('rear-member-rear-'+side,[a])
# Crossmembers, real open channel, apertures at representative mounting locations.
def cross(n,x0,x1,z,y,W,H,drill=(),seat_shelves=()):
 def top(x,zz):
  if zz>=-1490:return front_base(x,zz)
  if zz>=-1575:return 108+32*((-zz-1490)/85)+38*exp(-(x/130)**8)
  if zz>=-2580:return center_base(x,zz)
  return rear_base(x,zz)
 stations=[]
 xx=[x0+(x1-x0)*j/140 for j in range(141)]
 if seat_shelves:
  # Direct closed, pierced sweep. Keep a dedicated interval around
  # every bore so the top and inner faces share exact boundary vertices.
  # This avoids boolean artefacts on the warped variable-height sheet.
  half=8.8
  xx=sorted(set([x for x in xx if all(abs(x-u)>half for u in drill)]+[u+d for u in drill for d in (-half,half)]))
 for x in xx:
  yy=max(top(x+dx,z+t) for dx in (-4,0,4) for t in (-W/2-9,-W/2,-W/4,0,W/4,W/2,W/2+9))+1.2;stations.append((x,yy,z))
 if seat_shelves:
  from mathutils.geometry import delaunay_2d_cdt
  V=[];F=[]
  for x,yy,zz in stations:
   target=yy+H
   for sx,sy in seat_shelves:
    a=max(0,min(1,(40-abs(x-sx))/20));a=a*a*(3-2*a)
    target+=(sy-target)*a
   # Non-self-crossing folded profile: inner underside follows
   # lower flange into the wall, outer surface follows upper flange.
   w=W/2;h=target-yy;T=2;F0=9
   profile=[(-w-F0,0),(-w+2,0),(-w+6,h-T),(w-6,h-T),(w-2,0),(w+F0,0),(w+F0,T),(w,T),(w-4,h),(-w+4,h),(-w,T),(-w-F0,T)]
   V.extend((x,yy+dy,zz+dz) for dz,dy in profile)
  N=len(profile);F=[tuple(reversed(range(N))),tuple(range((len(stations)-1)*N,len(stations)*N))]
  for j in range(len(stations)-1):
   xa,ya,za=stations[j];xb,yb,zb=stations[j+1]
   u=next((u for u in drill if abs(xa-(u-half))<1e-6 and abs(xb-(u+half))<1e-6),None)
   for k in range(N):
    if u is not None and k in (2,8):continue
    l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
   if u is None:continue
   ring=[(u+6.6*cos(2*pi*i/64),z+6.6*sin(2*pi*i/64)) for i in range(64)]
   rings=[]
   for k in (2,8):
    l=k+1;ids=[j*N+k,(j+1)*N+k,(j+1)*N+l,j*N+l]
    rect=[(V[i][0],V[i][2]) for i in ids]
    pts=rect+ring;edges=[(i,(i+1)%4) for i in range(4)]+[(4+i,4+(i+1)%64) for i in range(64)]
    ff=[list(range(4)),list(range(4,68))]
    for f in ff:
     if sum(pts[a][0]*pts[b][1]-pts[b][0]*pts[a][1] for a,b in zip(f,f[1:]+f[:1]))<0:f.reverse()
    pv,pe,pf,_,_,orig=delaunay_2d_cdt([Vector(p) for p in pts],edges,ff,1,.00001,True)
    pf=[tuple(f) for f,o in zip(pf,orig) if len(f)==3 and 0 in o and len(o)==1]
    used=sorted(set(i for f in pf for i in f));mp={}
    for h in used:
     x,qz=map(float,pv[h])
     match=next((ids[i] for i,(a,b) in enumerate(rect) if (x-a)**2+(qz-b)**2<1e-6),None)
     if match is None:
      vv=V[ids[0]][1]+(V[ids[1]][1]-V[ids[0]][1])*(x-xa)/(xb-xa)
      match=len(V);V.append((x,vv,qz))
     mp[h]=match
    F.extend(tuple(mp[i] for i in f) for f in pf)
    rings.append([mp[min(used,key=lambda h:(pv[h].x-x)**2+(pv[h].y-qz)**2)] for x,qz in ring])
   for k in range(64):
    l=(k+1)%64;F.append((rings[0][k],rings[0][l],rings[1][l],rings[1][k]))
  ob=mesh(n+'.pressed_open_hat',V,F,e_coat)
  bpy.context.view_layer.objects.active=ob
  tr=ob.modifiers.new('Triangulated closed beam with real pierced holes','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tr.name)
 else:
  ob=cross_sweep(n+'.pressed_open_hat',stations,hat(W,H,2,9,True),e_coat)
  for x in drill:cut(ob,cyl('_crossmember_aperture',6.6,200,(x,y+H/2+28,z)))
 return ob
save('front-cross-one',[cross('front_floor_cross_no1',-550,550,-1130,115,85,35,(-510,-360,-235,235,360,510),((-235,151.8),(235,151.8)))],origin=(0.0, 145.7, -1130.0))
save('front-cross-two',[cross('front_floor_cross_no2',-550,550,-1435,115,77,42,(-380,-235,235,380),((-235,158.8),(235,158.8)))],origin=(0.0, 149.2, -1435.0))
save('front-cross-three',[cross('front_floor_cross_no3',-550,550,-1570,156,66,24,(-370,370))])
save('rear-cross-front',[cross('rear_floor_cross_front',-505,505,-2150,177,74,44,(-360,360))])
save('rear-cross-one',[cross('rear_floor_cross_no1',-425,425,-2630,242,79,34,(-310,310))])
save('rear-cross-two',[cross('rear_floor_cross_no2',-420,420,-3347,248,44,33,(-305,305))])
# Rear lower back panel, flanged top/bottom with real stamp reliefs.
def back_panel():
 v=[];f=[];NX=62;NY=18
 for layer in (0,1):
  for j in range(NY+1):
   y=238+194*j/NY
   for k in range(NX+1):
    x=-670+1340*k/NX;z=-3410+15*(abs(x)/670)**5+14*sum(exp(-((x-u)/35)**4) for u in (-500,-330,-160,0,160,330,500))*sin(pi*j/NY)
    v.append((x,y,z+2*layer))
 N=(NX+1)*(NY+1)
 for j in range(NY):
  for k in range(NX):
   a=j*(NX+1)+k;b=a+NX+1;f.extend([(a,a+1,b+1,b),(a+N,b+N,b+1+N,a+1+N)])
 edge=list(range(NX+1))+[(j+1)*(NX+1)+NX for j in range(NY)]+[NY*(NX+1)+k for k in range(NX-1,-1,-1)]+[j*(NX+1) for j in range(NY-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];f.append((a,b,b+N,a+N))
 q=mesh('lower_back.integral_pressed_panel',v,f,steel,True)
 for x in (-550,550):cut(q,cyl('_lower_back_service_hole',10,80,(x,345,-3380),axis='Z'))
 return q
# Rear deck cover attachment: the top inward return is part of the same
# stamped lower-back panel (not a new OEM part). Five true vertical
# 5.6 mm pierced bores for the EPC 64716E trim retainers.
def deck_lip_rear_z(x):
 return -3409+15*(abs(x)/670)**5+14*sum(exp(-((x-u)/35)**4) for u in (-500,-330,-160,0,160,330,500))*sin(pi*(415-238)/194)
def deck_lip():
 v=[];f=[];NX=100;NZ=18
 for layer in (0,1):
  for j in range(NZ+1):
   for k in range(NX+1):
    x=-620+1240*k/NX;extent=64-27*exp(-((abs(x)-485)/43)**4);z=deck_lip_rear_z(x)+extent*j/NZ
    v.append((x,415-1.6*layer,z))
 N=(NX+1)*(NZ+1)
 for j in range(NZ):
  for k in range(NX):
   a=j*(NX+1)+k;b=a+NX+1;f.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
 edge=list(range(NX+1))+[(j+1)*(NX+1)+NX for j in range(NZ)]+[NZ*(NX+1)+k for k in range(NX-1,-1,-1)]+[j*(NX+1) for j in range(NZ-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];f.append((a,b,b+N,a+N))
 q=mesh('lower_back.integral_inward_trim_mounting_return',v,f,steel,True)
 bpy.context.view_layer.objects.active=q;tri=q.modifiers.new('Triangulated mounting return','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
 for x in (-535,-250,0,250,535):
  cut(q,cyl('_deck_trim_retainer_bore',2.8,30,(x,415,deck_lip_rear_z(x)+43)))
 return q
save('lower-back-panel',[back_panel(),deck_lip()],origin=(0,335,-3400.314))
# Pressed brackets and reinforcements with genuine mounting holes.
def bracket(n,x,z,y,w,l,h,mat=rein):
 q=box(n+'.stamped_base',(x,y,z),(w,2.8,l),mat,1)
 # Flanged attachment ears distinct integral surfaces of one bracket.
 ears=[box(n+'.integral_flange',(x+sg*(w/2-2),y+h/2,z),(3,h,l*.76),mat,1) for sg in (-1,1)]
 for zz in (-l*.27,l*.27):cut(q,cyl('_attachment_bore',5,60,(x,y,z+zz)))
 return [q,*ears]
for side,sg in [('lh',-1),('rh',1)]:
 save('front-seat-outside-bracket-'+side,bracket('front_seat_outside.'+side,sg*590,-1395,143,48,76,22))
 save('center-floor-reinforcement-'+side,bracket('center_floor_reinforcement.'+side,sg*520,-1700,150,79,132,25))
 save('seat-belt-anchor-floor-'+side,bracket('belt_floor_anchor.'+side,sg*579,-2010,175,45,72,18))
 save('belt-anchor-no3-'+side,bracket('belt_anchor_no3.'+side,sg*446,-2530,178,64,58,20))
 save('rear-floor-upper-gusset-'+side,bracket('lower_back_gusset.'+side,sg*620,-3310,268,70,91,27))
save('rear-seat-mount-reinforcement',[cross('rear_seat_mount_reinforcement',-440,440,-1935,163,63,31,(-320,320))])
save('seat-belt-reinforcement',bracket('front_floor_belt_anchor',0,-1320,150,68,86,17))
save('parking-brake-mount-plate',bracket('parking_brake_mount_plate',360,-1020,151,75,105,12))
save('parking-brake-base-reinforcement',bracket('parking_brake_base',360,-1140,165,55,78,17))
save('instrument-brace-bracket',bracket('instrument_brace_mount',35,-700,211,70,50,30))
save('rear-seat-hinge-bracket-one',bracket('rear_seat_hinge_center_one',-130,-1855,152,65,68,28))
save('rear-seat-hinge-bracket-two',bracket('rear_seat_hinge_center_two',130,-1855,152,65,68,28))
# Shallow pressed cover and reversible resilient plugs.
def ring(n,r0,r1,h,p,m):
 # actual annulus mesh around vertical axis
 N=64;v=[];f=[]
 for r,y in [(r0,-h/2),(r1,-h/2),(r1,h/2),(r0,h/2)]:
  for j in range(N):
   a=2*pi*j/N;v.append((p[0]+r*cos(a),p[1]+y,p[2]+r*sin(a)))
 for j in range(4):
  k=(j+1)%4
  for l in range(N):q=(l+1)%N;f.append((j*N+l,j*N+q,k*N+q,k*N+l))
 return mesh(n,v,f,m,True)
def plug(n,r):
 return [cyl(n+'.integral_top_flange',r+3,3,(0,2,0),rub),ring(n+'.hollow_retaining_lip',r-2,r-.15,4,(0,-2,0),rub)]
save('drain-plug-30',plug('floor_drain_plug_30',15),(0,0,0))
save('drain-plug-24',plug('floor_drain_plug_24',12),(0,0,0))
save('hole-plug-18',plug('floor_hole_plug_18',9),(0,0,0))
save('hole-plug-16',plug('floor_hole_plug_16',8),(0,0,0))
# Separate spare-wheel clamp anchor and catalog-informed carrier;
# geometry not an OEM prescription or service instruction.
a=box('spare_wheel_anchor.integral_mount_plate',(0,80,-3075),(64,4,54),rein,4)
cut(a,cyl('_anchor_through_bore',6.4,20,(0,80,-3075)))
save('spare-clamp-anchor',[a,ring('spare_anchor.integral_threaded_boss',5.5,10,10,(0,87,-3075),rein)])
exec((P/'spare_carrier_geometry.py').read_text())
save('spare-clamp-screw',spare_carrier_objects(),origin=(0,161.25,-3075))
(P/'body_floor_positions.json').write_text(json.dumps(positions,ensure_ascii=False,indent=2)+'\n')
print('BODY_FLOOR_ASSETS',len(positions))
