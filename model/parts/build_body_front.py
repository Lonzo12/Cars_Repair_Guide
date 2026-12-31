"""Original EXZ10 front structure stampings and members; illustrative geometry.
Common body-local datum: X positive RH; Y up; Z forward; mm. Blender X,-Z,Y.
Geometry is original, from EPC silhouettes and existing approximate scene.
"""
import bpy,bmesh,math,json,os
from math import sin,cos,pi,exp,sqrt
from mathutils import Matrix,Vector
from pathlib import Path
P=Path(__file__).resolve().parent;OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
S=.001;CX=0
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
 root=bpy.data.objects.new('body_front.'+name,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 shift=Vector(B(origin))
 for o in objs:
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 positions[name]=[round((origin[0]+CX)/1000,8),round(origin[1]/1000,8),round(origin[2]/1000,8)]
 only=os.environ.get('FRONT_BODY_ONLY')
 assert any(o.type=='MESH' and len(o.data.polygons)>0 for o in objs),('empty part',name)
 if not only or name in only.split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('body-front-'+name+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def rect(w):return lambda z:(-w,w)
# Front frame uses legacy common world coordinates, preserving prior asymmetric
# engine / steering geometry; approximate body structures, not crash CAD.
def channel_profile(W,H,sg,t=2.2):
 w=W/2;h=H/2
 return [(sg*x,y) for x,y in [(-w,-h),(w,-h),(w,-h+t),(-w+t,-h+t),(-w+t,h-t),(w,h-t),(w,h),(-w,h)]]
def plate_profile(W,H,sg,t=2):
 return [(sg*x,y) for x,y in [(W/2+.4,-H/2),(W/2+.4+t,-H/2),(W/2+.4+t,H/2),(W/2+.4,H/2)]]
def channel_z(n,stations,W,H,sg,holes=()):
 q=sweep(n,stations,channel_profile(W,H,sg),e_coat)
 for p,r,axis in holes:cut(q,cyl('_member_opening',r,130,p,steel,axis,48))
 return q
def yz_panel(n,z0,z1,shape,m=steel,nz=60,ny=32,t=1.6):
 # Each z station has an upper/lower boundary and curved transverse shape.
 v=[]
 for layer in (0,1):
  for j in range(nz+1):
   z=z0+(z1-z0)*j/nz
   for k in range(ny+1):
    u=k/ny;x,y,sg=shape(z,u);v.append((x+sg*t*layer,y,z))
 N=(nz+1)*(ny+1);f=[]
 for j in range(nz):
  for k in range(ny):
   a=j*(ny+1)+k;b=a+ny+1;f.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
 edge=list(range(ny+1))+[(j+1)*(ny+1)+ny for j in range(nz)]+[nz*(ny+1)+k for k in range(ny-1,-1,-1)]+[j*(ny+1) for j in range(nz-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];f.append((a,b,b+N,a+N))
 return mesh(n,v,f,m,True)
def front_panel(n,x0,x1,y0,y1,field,m=steel,nx=48,ny=28,t=1.7):
 v=[]
 for layer in (0,1):
  for j in range(ny+1):
   y=y0+(y1-y0)*j/ny
   for k in range(nx+1):
    x=x0+(x1-x0)*k/nx;v.append((x,y,field(x,y)+layer*t))
 N=(ny+1)*(nx+1);f=[]
 for j in range(ny):
  for k in range(nx):
   a=j*(nx+1)+k;b=a+nx+1;f.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
 edge=list(range(nx+1))+[(j+1)*(nx+1)+nx for j in range(ny)]+[ny*(nx+1)+k for k in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(ny-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];f.append((a,b,b+N,a+N))
 return mesh(n,v,f,m,True)
# Two front side members with the separate OEM outer closure plates,
# longitudinal stamped bend and extension to the front bumper mounting.
for side,sg in [('lh',-1),('rh',1)]:
 if sg<0:
  st=[(-590,137,-620),(-615,168,-520),(-625,172,-440),(-615,175,-365),(-570,182,-285),(-530,182,-230),(-530,182,0),(-520,153,180),(-510,66,285),(-490,-18,440)]
 else:
  st=[(557,130,-620),(422,130,-475),(343,98,-357),(350,108,-300),(360,118,-220),(365,125,0),(380,142,160),(410,145,325),(430,63,390),(443,-18,440)]
 rail=channel_z('front_member.'+side+'.open_formed_main_channel',st,70,58,sg)
 # Lower and lateral drain and access holes.
 for x,y,z in st[1:-1:2]:cut(rail,cyl('_side_access',8,120,(x,y,z),steel,'X',48))
 # Separate cap follows the same stamping; pierced bolt/service bore.
 outer=sweep('front_member.'+side+'.pierced_outer_closure',st,plate_profile(70,58,sg),steel)
 for x,y,z in st[1:-1:2]:cut(outer,cyl('_outer_access',8,120,(x,y,z),steel,'X',48))
 save('rail-'+side,[rail]);save('rail-outer-'+side,[outer])
 x,y,z=st[-1]
 ext=channel_z('front_member.'+side+'.open_bumper_extension',[(x,y,441),(x,y,479),(x+sg*12,y+8,545)],66,55,sg)
 # Separate closing face is integral to extension (one component).
 cap=sweep('front_member.'+side+'.extension_integral_closure',[(x,y,441),(x,y,479),(x+sg*12,y+8,545)],plate_profile(66,55,sg),e_coat)
 save('rail-extension-'+side,[ext,cap])
 face=front_panel('bumper_mount.'+side+'.pressed_end_plate',x-52,x+52,y-43,y+52,lambda x1,y1:550+3*cos((y1-y)/45),nx=18,ny=15)
 for xx in (x-27,x+27):
  for yy in (y-22,y+31):cut(face,cyl('_bumper_mount_bore',6.5,32,(xx,yy,553),steel,'Z',48))
 save('bumper-mount-'+side,[face])
 # Gusset flange near lower front support, split from rail.
 a=box('front_side_gusset.'+side+'.formed_base',(x,-52,460),(58,4,72),rein,2)
 for zz in (438,482):cut(a,cyl('_gusset_bore',6.5,50,(x,-52,zz)))
 h=front_panel('front_side_gusset.'+side+'.upright_flange',x-27,x+27,-52,-47,lambda xx,yy:487,nx=10,ny=12)
 save('front-member-gusset-'+side,[a,h])
 # Rear support bracket follows the existing support member attachment.
 bx=-538 if sg<0 else 460;yy=145 if sg<0 else 132
 q=box('front_member.'+side+'.rear_support_mount_bracket',(bx,yy,-594),(26,3,31),rein,2)
 cut(q,cyl('_support_bolt_passage',7.1,60,(bx,yy,-594)))
 save('rail-support-bracket-'+side,[q])
# Radiator support frame ring, a solid open aperture independent of radiator.
# The existing radiator upper and lower support tabs are at x≈±295.
def cross_member(n,x0,x1,z,y,W,H,holes=()):
 d=min(55,(x1-x0)*.25)
 q=cross_sweep(n,[(x0,y+8,z),(x0+d,y,z),(x1-d,y,z),(x1,y+8,z)],hat(W,H,2.4,12,True),e_coat)
 for x in holes:cut(q,cyl('_crossmember_mount_hole',6.8,110,(x,y+H/2,z),steel,'Y',48))
 return q
save('front-cross-member',[cross_member('front_crossmember.open_pressed_section',-530,485,493,-142,65,63,(-470,-300,300,430))])
# Lower reinforcement hats and separate radiator support lower saddle brackets.
for side,sg in [('lh',-1),('rh',1)]:
 x= -295 if sg<0 else 295
 # Mounting saddle just beneath radiator rubber supports, and offset support arm.
 pad=box('radiator_lower_support.'+side+'.pressed_saddle',(x,-112,390),(55,4,55),rein,3);cut(pad,cyl('_radiator_support_bore',10,30,(x,-112,390)))
 arm=channel_z('radiator_lower_support.'+side+'.connecting_arm',[(x,-128,416),(x,-128,445)],42,15,sg)
 save('radiator-lower-bracket-'+side,[pad,arm])
 x= -470 if sg<0 else 430
 q=cross_member('front_crossmember.'+side+'.lower_reinforcement',x-43,x+43,493,-156,50,12,(x,))
 save('front-cross-reinf-'+side,[q],(-470,-145.527,493) if sg<0 else (430,-146,493))
# Side supports with actual larger headlamp/access opening and mounting bores.
for side,sg in [('lh',-1),('rh',1)]:
 x0,x1=(-415,-341) if sg<0 else (341,405)
 def field(x,y):return 460+8*sin(pi*(y+102)/482)+4*cos((x-(x0+x1)/2)/32)
 q=front_panel('radiator_support.'+side+'.pressed_vertical_side',x0,x1,-75,364,field,nx=22,ny=56)
 for yy in (-55,35,180,300):cut(q,cyl('_support_service_bore',8.5,65,((x0+x1)/2,yy,465),steel,'Z',48))
 if sg>0:cut(q,cyl('_headlamp_bracket_mount_bore',3.2,60,(364.55,231,470),steel,'Z',48))
 # Rounded rectangular aperture in side support.
 cut(q,box('_side_support_window',((x0+x1)/2,110,464),(34,88,70),steel,7))
 save('radiator-side-'+side,[q])
 # Connecting extension toward the wing/apron.
 x=437 if sg>0 else -451
 q=front_panel('radiator_side_extension.'+side+'.flanged_mount',x-31,x+31,190,355,lambda xx,yy:454+8*(yy-190)/165,nx=12,ny=24)
 for yy in (230,320):cut(q,cyl('_apron_mount_bore',6,55,(x,yy,461),steel,'Z',48))
 if sg<0:cut(q,cyl('_headlamp_bracket_mount_bore',3.2,55,(-451.45,254,456),steel,'Z',48))
 save('radiator-side-extension-'+side,[q])
# Upper tie beam shaped to go over the tank, not a plate through radiator.
q=cross_member('radiator_upper_support.open_pressed_tie',-415,415,470,367,66,33,(-330,-250,250,330));save('radiator-upper-support',[q])
# Hood lock pillar/front tie. Narrow pressed hat with center openings.
q=front_panel('hood_lock_support.stamped_vertical_pillar',-33,33,-73,360,lambda x,y:481+5*cos(x/33),nx=16,ny=48)
for y in (-35,90,215,325):cut(q,cyl('_hood_lock_pillar_opening',10,65,(0,y,486),steel,'Z',56))
save('hood-lock-support',[q])
# Separate upper hood lock mount plate.
q=box('hood_lock_mount.stamped_plate',(0,405,470),(116,4,75),rein,4)
for x in (-40,40):cut(q,cyl('_hood_lock_bolt_passage',6,30,(x,405,470)))
cut(q,cyl('_third_latch_attachment_bore',4.6,30,(0,405,500)))
cut(q,box('_hood_lock_opening',(0,405,470),(42,40,26),steel,4))
save('hood-lock-mount',[q])
# Approximate apron main tower uses existing suspension top mount as axis.
# local section of actual visual mount at y=+8...+10 mm, with three real holes.
def rot(v,r):
 x,y,z=r;a,b,c=v;a,b=cos(z)*a-sin(z)*b,sin(z)*a+cos(z)*b;a,c=cos(y)*a+sin(y)*c,-sin(y)*a+cos(y)*c;b,c=cos(x)*b-sin(x)*c,sin(x)*b+cos(x)*c;return(a,b,c)
def add(v,w):return tuple(a+b for a,b in zip(v,w))
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
by={i['id']:i for g in car['groups'] for i in g['instances']}
def transform_obj(o,origin,R):
 # native Blender matrix = C glTF transform C^-1
 C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
 x,y,z=R;T=Matrix.Translation(Vector(tuple(v*S for v in origin)))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z')
 o.matrix_world=C@T@C.inverted()@o.matrix_world
 return o
def tower(side):
 i=by['frontstruts/'+side+'/top-mount-shell'];p=tuple(x*1000 for x in i['position']);R=i['rotation']
 # Open center dome; continuous profile from flat stud flange to flared skirt.
 # RH/LH local axes already match the previous actual suspension mounting.
 profile=[(44,14),(65,14),(73,7),(81,-10),(91,-27),(100,-40),(104,-48),(104,-50),(98,-44),(89,-30),(79,-13),(71,5),(64,12),(44,12)]
 N=128;v=[];f=[]
 for r,y in profile:
  for j in range(N):
   a=2*pi*j/N;v.append((r*cos(a),y,r*sin(a)))
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for l in range(N):m=(l+1)%N;f.append((j*N+l,j*N+m,k*N+m,k*N+l))
 q=mesh('apron.'+side+'.integral_open_strut_tower',v,f,steel,True)
 for j in range(3):
  a=2*pi*j/3;cut(q,cyl('_strut_support_stud_hole',5.0,35,(50*cos(a),13,-50*sin(a)),steel,'Y',56))
 return transform_obj(q,p,R)
# Main inner apron upper skirt follows the tyre's upper envelope; separate
# front apron panel wraps forward to the radiator-support side.
for side,sg in [('lh',-1),('rh',1)]:
 def main_shape(z,u):
  d=abs(z+190)
  low=250-105*min(1,d/420)**2
  hi=420+10*cos((z+190)/430*pi/2)
  # outer side of existing systems. Widen RH apron in front of tower.
  if sg<0:x=-690-120*exp(-((z+190)/215)**4)
  else:x=620+88*exp(-((z+190)/330)**4)
  x+=sg*16*u
  # broad pressed beads, not separate added parts.
  x+=sg*5*sin(pi*u)*sum(exp(-((z-k)/22)**4) for k in (-515,-365,-75,95))
  return (x,low+(hi-low)*u,sg)
 main=yz_panel('apron.'+side+'.integral_curved_inner_upper_panel',-610,180,main_shape,nz=70,ny=28)
 # true access holes in broad stamping; tower itself separate region of same sub-assembly.
 for zz in (-520,75):
  xx,yy,_=main_shape(zz,.55);cut(main,cyl('_apron_service_aperture',13,70,(xx,yy,zz),steel,'X',56))
 objs=[main,tower(side)]
 # Continuous formed upper flank from the tower stud flange to the
 # curved wheelhouse skirt; not a detached decorative dome.
 inner=-752 if sg<0 else 518
 def bridge_range(z):
  out,_,_=main_shape(z,1);return (out,inner) if sg<0 else (inner,out)
 def bridge_height(x,z):
  out,yy,_=main_shape(z,1);frac=(x-inner)/(out-inner)
  yy0=443 if sg<0 else 438
  return yy0*(1-frac)+yy*frac+2*sin(pi*frac)*cos((z+190)*pi/126)
 bridge=panel('apron.'+side+'.integral_tower_upper_flange',-246,-130,bridge_range,bridge_height,nx=32,nz=30)
 objs.append(bridge)
 # Integral upper hinge mounting land, formed from the rear upper apron.
 # This connects the separately modelled lower hinge bracket to the existing
 # apron, rather than leaving it suspended above the strut tower.
 hx=-103.45+sg*630
 def hinge_range(z):
  out,_,_=main_shape(z,1);return (out,hx+34) if sg<0 else (hx-34,out)
 def hinge_height(x,z):
  out,yy,_=main_shape(z,1);edge=hx+sg*34
  frac=max(0,min(1,(x-edge)/(out-edge)))
  return (447.3*(1-frac)+yy*frac)-4*sin(pi*frac)*cos((z+305)*pi/70)
 hland=panel('apron.'+side+'.integral_hinge_mount_land',-338,-272,hinge_range,hinge_height,nx=34,nz=24,t=1.5)
 for dx in (-22,22):cut(hland,cyl('_hinge_attachment_bore',4.8,30,(hx+dx,447,-305)))
 objs.append(hland)
 # Retain the established pre-hinge origin so all existing transform values
 # remain byte-identical in the registry.
 origin=(-700.412,295.27,-215) if sg<0 else (537.847,294.15,-215)
 save('apron-main-'+side,objs,origin)
 def front_shape(z,u):
  t=(z-181)/266
  x0=-690 if sg<0 else 655;x1=-448 if sg<0 else 447
  x=x0+(x1-x0)*t+sg*18*u
  lo=175-125*t;hi=420-45*t
  return (x,lo+(hi-lo)*u,sg)
 q=yz_panel('apron.'+side+'.front_formed_panel',181,447,front_shape,nz=42,ny=24)
 for zz in (260,380):
  xx,yy,_=front_shape(zz,.55);cut(q,cyl('_front_apron_opening',13,100,(xx,yy,zz),steel,'X',56))
 save('apron-front-'+side,[q])
# Body-side support brackets for battery tray/engine mounting. Existing engine
# mount assemblies will later be attached; exact points presently unmeasured.
q=box('battery_body_support.integral_tray_plate',(-500,206,234),(146,4,142),rein,5)
for x in (-552,-448):
 for z in (188,280):cut(q,cyl('_battery_support_mount_bore',6,30,(x,206,z)))
save('battery-body-support',[q])
q=box('engine_body_mount.RH.stamped_support_plate',(360,164,36),(60,5,72),rein,3)
for z in (10,62):cut(q,cyl('_engine_mount_bolt_bore',7.1,40,(360,164,z)))
save('engine-body-mount-rh',[q])
# Small representative mounting hardware, only when not reused from steering support.
def annular(n,r0,r1,h,m=zinc,N=64):
 v=[];f=[]
 for r,y in [(r0,-h/2),(r1,-h/2),(r1,h/2),(r0,h/2)]:
  for j in range(N):
   a=2*pi*j/N;v.append((r*cos(a),y,r*sin(a)))
 for j in range(4):
  k=(j+1)%4
  for l in range(N):m0=(l+1)%N;f.append((j*N+l,j*N+m0,k*N+m0,k*N+l))
 return mesh(n,v,f,m,True)
save('small-bolt-washer',[cyl('body_front_fastener.integral_shank',4,18,(0,-9,0),zinc),cyl('body_front_fastener.integral_hex',7.4,6,(0,3,0),zinc,N=6),cyl('body_front_fastener.integral_washer',9,1.7,(0,-.85,0),zinc)],(0,0,0))
save('small-plug-26',[cyl('body_front_plug.integral_flange',16,3,(0,1.5,0),rub),annular('body_front_plug.moulded_retention_lip',10.5,12.8,5,rub)],(0,0,0))
save('hood-lock-plug-20',[cyl('body_front_plug.integral_flange',12.5,3,(0,1.5,0),rub),annular('body_front_plug.moulded_retention_lip',8,9.8,5,rub)],(0,0,0))
(P/'body_front_positions.json').write_text(json.dumps(positions,ensure_ascii=False,indent=2)+'\n')
print('BODY_FRONT_ASSETS',len(positions))
