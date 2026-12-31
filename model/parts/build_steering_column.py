"""Original educational steering column and wheel for 2000 EXZ10, not factory CAD.
Blender coordinates are native millimetres: X lateral, Y rearward, Z up.
Local hardware axis Blender Z, converted to glTF Y; approximate geometry.
"""
import bpy,bmesh,math,os,sys
from pathlib import Path
from mathutils import Vector
from math import sin,cos,pi,sqrt
P=Path(__file__).resolve().parent;OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
S=.001
bpy.ops.wm.read_factory_settings(use_empty=True)
def mm(v):return tuple(x*S for x in v)
def mat(n,c,m,r):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;return a
cast=mat('Cast aluminium steering gear',(.45,.48,.51),.76,.45)
mach=mat('Ground hardened rack steel',(.55,.59,.64),.91,.24)
steel=mat('Zinc phosphate hardware',(.39,.43,.46),.84,.38)
paint=mat('Black stamped steel bracket',(.08,.09,.104),.72,.43)
rub=mat('NBR pressure seal / bellows',(.027,.032,.038),.04,.72)
ptfe=mat('Filled PTFE guiding ring',(.69,.62,.41),.08,.46)
bronze=mat('Sintered bronze support',(.61,.37,.15),.76,.42)
springsteel=mat('Tempered dark spring steel',(.16,.18,.21),.84,.35)
def mesh(n,vs,fs,m,smooth=True):
 me=bpy.data.meshes.new(n);me.from_pydata([mm(v) for v in vs],[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=smooth
 return o
def cyl(n,r,h,p,m,axis='Z',N=64):
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r*S,depth=h*S,location=mm(p));o=bpy.context.object;o.name=n;o.data.materials.append(m)
 if axis=='X':o.rotation_euler.y=pi/2
 if axis=='Y':o.rotation_euler.x=pi/2
 return o
def box(n,p,s,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=mm(p));o=bpy.context.object;o.name=n;o.dimensions=mm(s);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Cast / pressed edge', 'BEVEL');b.width=bevel*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def boolean(o,c,oper='DIFFERENCE'):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Actual opening or casting union','BOOLEAN');b.operation=oper;b.object=c;b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def lathe(n,profile,m,axis='Z',centre=(0,0,0),N=96):
 vs=[];fs=[]
 for r,z in profile:
  for k in range(N):
   a=2*pi*k/N;x,y=r*cos(a),r*sin(a);v=(x,y,z) if axis=='Z' else (z,x,y) if axis=='X' else (x,z,y);vs.append(tuple(v[i]+centre[i] for i in range(3)))
 for i in range(len(profile)):
  j=(i+1)%len(profile)
  for k in range(N):l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(n,vs,fs,m)
def ring(n,inside,outside,width,m,axis='X',p=(0,0,0),N=96):
 return lathe(n,[(inside,-width/2),(outside,-width/2),(outside,width/2),(inside,width/2)],m,axis,p,N)
def path(n,pts,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r*S;c.bevel_resolution=3;c.use_fill_caps=True;s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*mm(v),1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object
def torus(n,r,t,m,axis='X',centre=(0,0,0)):
 return lathe(n,[(r+t*cos(a*2*pi/24),t*sin(a*2*pi/24)) for a in range(24)],m,axis,centre)
def save(n,objs):
 root=bpy.data.objects.new('steering_column.'+n,None);bpy.context.collection.objects.link(root);bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 if not os.environ.get('COLUMN_ONLY') or n in os.environ['COLUMN_ONLY'].split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('steering-column-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def nut(n,r,R,h,m=steel):
 o=cyl(n+'.hex_body',R,h,(0,0,0),m,'Z',6);boolean(o,cyl('_thread_bore',r,h+3,(0,0,0),mach,'Z'));return [o]
def bolt(n,r,L,R=None):
 R=R or 1.8*r
 return [cyl(n+'.shank',r,L,(0,0,-L/2),steel),cyl(n+'.hex_head',R,r*1.25,(0,0,r*.625),steel,'Z',6),cyl(n+'.integral_washer',R*1.12,1.3,(0,0,-.65),steel)]
def spring(n,R,wire,L,turns):
 return path(n,[(R*cos(2*pi*turns*j/400),R*sin(2*pi*turns*j/400),-L/2+L*j/400) for j in range(401)],wire,springsteel)
def ball(n,r,p=(0,0,0)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*S,location=mm(p));o=bpy.context.object;o.name=n;o.data.materials.append(mach)
 for f in o.data.polygons:f.use_smooth=True
 return o
# Local main-column axis is native Z, from lower end (z=0) toward driver.
plastic=mat('Dark graphite moulded interior plastic',(.048,.054,.063),.02,.69)
grain=mat('Anthracite moulded wheel grip',(.045,.049,.055),.03,.81)
padmat=mat('Soft steering wheel centre trim',(.085,.09,.103),.02,.68)
beige=mat('Pale zinc breakaway capsule',(.64,.65,.61),.72,.4)
def openbox(n,p,s,m,wall=2.5,bevel=2):
 o=box(n,p,s,m,bevel)
 q=box('_opening',p,(s[0]-2*wall,s[1]-2*wall,s[2]+4),mach,max(.1,bevel-1))
 boolean(o,q);return o
def hexsocket(n,r,R,h,p=(0,0,0)):
 o=cyl(n,R,h,p,steel,'Z',6);boolean(o,cyl('_hex_socket',r,h*.65,(p[0],p[1],p[2]+h*.25),mach,'Z',6));return o
def spline(n,r,outer,z0,z1,teeth=24):
 objs=[]
 for j in range(teeth):
  a=2*pi*j/teeth;q=box(n+'.tooth_%02d'%j,((r+outer)*.5*cos(a),(r+outer)*.5*sin(a),(z0+z1)/2),(outer-r+.15,1.15,z1-z0),mach,.2);q.rotation_euler.z=a;objs.append(q)
 return objs
def split_ring(n,inner,outer,w,m=springsteel,p=(0,0,0)):
 o=ring(n,inner,outer,w,m,'Z',p);boolean(o,box('_ring_gap',(p[0],p[1]+outer,p[2]),(3.2,outer-inner+7,w+4),mach));return o
def sleeve(n,inner,outer,z0,z1,m=steel):
 return ring(n,inner,outer,z1-z0,m,'Z',(0,0,(z0+z1)*.5))
# Main shaft with stepped bearing journals and two externally visible spline zones.
shaft=lathe('main_shaft.stepped_steel_shaft',[(.05,-25),(8.0,-25),(8.0,-5),(9.0,0),(9.0,16),(10,22),(10,338),(10.8,342),(10.8,360),(9.8,366),(9.8,400),(8.7,405),(8.7,431),(7.7,431),(7.7,454),(.05,454)],mach,'Z')
# Lower spline and steering wheel spline. The upper threaded end is visual,
# not a thread specification or operation instruction.
thread=[ring('main_shaft.visual_thread_%02d'%j,7.7,8.1,.55,steel,'Z',(0,0,434+j*1.45),48) for j in range(13)]
save('main-shaft',[shaft,*spline('main_shaft.lower_spline',8,9.1,-25,-5,20),*spline('main_shaft.wheel_spline',8.7,9.6,407,430,24),*thread])
tube=lathe('column.open_stepped_steel_tube',[(13.1,-3),(19,-3),(19,18),(21,24),(21,280),(24,295),(24,348),(20,360),(15.15,360),(15.15,344),(15.2,342),(15.2,20),(13.1,18)],paint,'Z')
# Tube has actual mounting attachment ears, not solid closed cylinders.
ears=[]
for x in (-25,25):
 q=box('column.integral_mounting_tab',(x,-25,194),(6,28,32),paint,3)
 boolean(q,cyl('_column_tab_pivot_hole',5.6,20,(x,-30,194),mach,'X',48));ears.append(q)
save('column-tube',[tube,*ears])
save('lower-bush',[lathe('column.lower_polymer_bush',[(9.15,-6),(12.85,-6),(12.85,5),(13.0,5),(13.0,6),(9.15,6)],ptfe,'Z')])
save('upper-bush',[lathe('column.upper_bronze_bush',[(10.95,-7),(14.7,-7),(14.7,7),(10.95,7)],bronze,'Z')])
save('tube-spring',[spring('column.return_or_preload_coil',12.2,1.2,21,6)])
save('shaft-ring-upper',[split_ring('column.upper_shaft_retaining_ring',9.9,13.2,1.65)])
save('shaft-ring-lower',[split_ring('column.lower_shaft_retaining_ring',8.9,12.4,1.5)])
# Stamped tilt support, actual bolt holes and elongated tilt slots.
def slot(o,p,r,axis='X',span=15):
 for z in (-span/2,span/2):boolean(o,cyl('_slot_end',r,24,(p[0],p[1],p[2]+z),mach,axis,48))
 boolean(o,box('_slot_centre',p,(24,2*r,span),mach))
walls=[]
for x in (-39,39):
 q=box('tilt_support.stamped_side_wall',(x,-8,0),(5,82,70),paint,3)
 slot(q,(x,-30,0),5.5,'X',25);walls.append(q)
base=box('tilt_support.integral_upper_bridge',(0,27,-21),(83,6,40),paint,2)
boolean(base,cyl('_bridge_attachment_bore',5.1,18,(0,27,-21),mach,'Y',48))
save('tilt-support',[base,*walls])
# Upper column support and dashboard cross-bracket, separate service items.
sides=[]
for x in (-45,45):
 q=box('upper_bracket.stamped_flank',(x,0,0),(5,62,58),steel,3)
 boolean(q,cyl('_lower_fastener_opening',5.6,15,(x,0,-10),mach,'X',48))
 sides.append(q)
cross=box('upper_bracket.integral_cross_plate',(0,29,-8),(96,6,45),steel,2)
for x in (-32,32):boolean(cross,cyl('_cross_plate_opening',6,15,(x,29,-8),mach,'Y',48))
save('column-upper-bracket',[cross,*sides])
cross=box('dash_mount.stamped_bridge',(0,0,0),(156,6,68),paint,4)
boolean(cross,box('_column_clearance',(0,0,0),(52,14,42),mach,4))
for x in (-60,60):
 for z in (-20,20):boolean(cross,cyl('_mounting_hole',5.4,18,(x,0,z),mach,'Y',48))
save('dash-upper-support',[cross])
# Energy absorption plate and its guide, explicitly illustrative shapes.
a=box('energy_plate.formable_steel_strip',(0,0,0),(40,4,80),steel,1)
for z in (-32,32):boolean(a,cyl('_plate_bolt_hole',5.5,12,(0,0,z),mach,'Y',48))
for side in (-1,1):
 for z in (-23,0,23):boolean(a,box('_energy_plate_slot',(side*13,0,z),(4,12,13),mach,1))
save('energy-plate',[a])
guide=box('energy_plate.guide_body',(0,0,0),(48,11,38),bronze,3)
boolean(guide,box('_guide_strip_channel',(0,0,0),(41,5.2,44),mach,1))
save('energy-guide',[guide])
# Separate clip/capsules and linkage reinforcement, repeat where OEM repeats.
q=box('breakaway_capsule.shaped_body',(0,0,0),(28,7,31),beige,2.5)
boolean(q,cyl('_capsule_central_bore',5.6,15,(0,0,0),mach,'Y',48))
boolean(q,box('_capsule_open_ended_slot',(0,0,-12),(11.2,15,12),mach))
save('breakaway-capsule',[q])
q=box('tilt_reinforcement.press_plate',(0,0,0),(53,4.2,51),steel,3)
for x in (-17,17):boolean(q,cyl('_reinforcement_fastener',5.5,15,(x,0,0),mach,'Y',48))
save('tilt-reinforcement',[q])
save('tilt-collar',[ring('tilt_support.distance_collar',5.15,9.2,5.5,steel,'Z')])
save('tilt-washer',[ring('tilt_support.flat_washer',5.35,11.2,1.8,steel,'Z')])
save('tilt-pivot-bolt',bolt('tilt_support.long_pivot_bolt',4.8,114,9))
save('tilt-pivot-nut',nut('tilt_support.locknut',5.15,9,7))
save('tilt-lever-bolt',bolt('tilt.lever_pivot_screw',4,14,7))
save('support-bolt',bolt('column.support_attachment_bolt',4.4,24,9))
save('lock-bolt',bolt('column.lock_housing_shear_head_bolt',4,16,7.0))
save('cover-screw',bolt('column.cover_trim_screw',2.2,14,4))
# Tilt adjustment lever and sub-lever; mechanical shapes only, no force or adjustment guidance.
lever=box('tilt_lever.forged_arm',(0,0,24),(12,14,63),steel,3)
boolean(lever,cyl('_lever_axis_bore',4.3,18,(0,0,0),mach,'X',48))
grip=box('tilt_lever.integral_moulded_grip',(0,0,56),(25,20,40),plastic,6)
save('tilt-lever',[lever,grip])
small=box('tilt_sublever.stamped_arm',(0,0,0),(5,19,48),steel,2)
for z in (-16,16):boolean(small,cyl('_sublever_pivot',5.1,14,(0,0,z),mach,'X',48))
save('tilt-sublever',[small])
# Slotted upper clamp and floor mounting ring/inner dust cover.
clamp=ring('column.upper_split_clamp',24.5,28.5,22,steel,'Z')
boolean(clamp,box('_clamp_split',(0,28.5,0),(5,11,30),mach))
clamp_tabs=[]
for x in (-8,8):
 o=box('upper_clamp.integral_lug',(x,36,0),(10,15,19),steel,2);boolean(o,cyl('_clamp_bolt_opening',4.8,16,(x,36,0),mach,'X',48));clamp_tabs.append(o)
save('column-upper-clamp',[clamp,*clamp_tabs])
for n,outer,inner,w,m in [('floor-cover-one',35,16.5,5,paint),('floor-cover-two',32,13.5,13,rub)]:
 q=ring(n+'.open_column_passage',inner,outer,w,m,'Z')
 if n=='floor-cover-one':
  for a in (0,pi/2,pi,3*pi/2):boolean(q,cyl('_floor_attachment_hole',4.5,12,(26*cos(a),26*sin(a),0),mach,'Z',48))
 save(n,[q])
# Optional steering lock collar is an inert exterior illustration; no functional
# lock, key mechanism, or ignition internals are reconstructed.
q=ring('column.inert_lock_mount_collar',24.3,31,32,cast,'Z')
ear=box('column.inert_lock_mount_boss',(34,0,0),(28,38,27),cast,4)
boolean(ear,cyl('_tube_clearance',24.8,44,(0,0,0),mach,'Z',72))
for z in (-9,9):
 boolean(ear,cyl('_lock_mount_bolt_opening',4.3,44,(34,0,z),mach,'Y',48))
 boolean(q,cyl('_lock_mount_collar_opening',4.3,44,(34,0,z),mach,'Y',48))
save('lock-mount',[q,ear])
# Two actual open trim shells with seam lips and representative stalk apertures.
def shell_half(name,sg):
 # profiles are z, half width, vertical height, circumferential top/bottom
 rows=[(0,45,41),(14,55,45),(42,59,47),(79,56,45),(100,44,36)]
 vs=[];fs=[];N=64
 # Upper/lower halves across native Y, not two intersecting filled boxes.
 for z,w,h in rows:
  for wall in (0,2.3):
   for i in range(N+1):
    a=pi*.004+pi*.992*i/N;vs.append(((w-wall)*cos(a),sg*(h-wall)*sin(a),z))
 stride=2*(N+1)
 for k in range(len(rows)-1):
  for l in (0,N+1):
   for j in range(N):
    a=k*stride+l+j;b=a+1;c=a+stride;d=c+1;fs.append((a,b,d,c))
 for k in (0,len(rows)-1):
  for j in range(N):
   a=k*stride+j;fs.append((a,a+1,a+N+2,a+N+1))
 for k in range(len(rows)-1):
  for j in (0,N):
   a=k*stride+j;fs.append((a,a+stride,a+stride+N+1,a+N+1))
 o=mesh(name,vs,fs,plastic)
 # switch stalk aperture through each outer side; open lower seam notch
 for x in (-53,53):boolean(o,box('_stalk_clearance',(x,sg*13,64),(25,22,27),mach,2))
 if sg<0:
  for x in (-36,36):
   for z in (20,80):boolean(o,cyl('_cover_screw_opening',2.8,30,(x,-33,z),mach,'Y',48))
 return o
save('upper-cover',[shell_half('column.upper_open_trim_shell',1)])
save('lower-cover',[shell_half('column.lower_open_trim_shell',-1)])
# Intermediate telescoping shaft and universal-joint fork assemblies. All
# dimensions approximate visual geometry, not a real steering safety model.
def yoke(n,inner,outer):
 a=lathe(n+'.open_clamp_sleeve',[(inner,-46),(outer,-46),(outer,-24),(inner,-24)],steel,'Z')
 boolean(a,box('_pinch_slot',(outer,0,-33),(10,3,26),mach));boolean(a,cyl('_sleeve_pinch_bolt_clearance',4.8,35,(outer+4.5,0,-33),mach,'Y',48))
 forks=[]
 for x in (-17,17):
  q=box(n+'.integral_fork_ear',(x,0,-9),(6,19,32),steel,2)
  boolean(q,cyl('_cross_bearing_bore',6.8,16,(x,0,0),mach,'X',48));forks.append(q)
 lugs=[]
 for y in (-7,7):
  q=box(n+'.integral_pinch_lug',(outer+4.5,y,-33),(13,8,17),steel,2)
  boolean(q,cyl('_pinch_bolt_opening',4.8,13,(outer+4.5,y,-33),mach,'Y',48));lugs.append(q)
 return [a,*forks,*lugs]
save('pinion-yoke',yoke('lower_input_yoke',9.9,14.8))
save('intermediate-yoke',yoke('intermediate_fork_yoke',8.9,14.2))
save('sliding-yoke',yoke('upper_sliding_yoke',9.4,15.0))
# Cross centre and four distinct trunnion journals in one physical part.
cross=cyl('universal_cross.horizontal_trunnions',5.8,40,(0,0,0),mach,'X')
vert=cyl('universal_cross.vertical_trunnions',5.8,40,(0,0,0),mach,'Y')
centre=box('universal_cross.central_forging',(0,0,0),(13,13,13),mach,2)
save('u-joint-cross',[cross,vert,centre])
save('u-joint-bearing-cap',[lathe('universal_joint.open_bearing_cap',[(6.0,-5),(6.7,-5),(6.7,5),(0.05,5),(0.05,4),(6.0,4)],steel,'Z')])
save('u-joint-cap-ring',[split_ring('u_joint_cap_retaining_ring',6.75,8.3,1.15)])
save('yoke-bolt',bolt('steering_yoke.pinch_bolt',4.5,27,6.2))
save('yoke-nut',nut('steering_yoke.flange_nut',4.7,8.1,6.5))
shaft=lathe('intermediate.stepped_telescoping_inner_shaft',[(.05,0),(8.2,0),(8.2,16),(8.6,19),(8.6,235),(8.2,240),(8.2,278),(.05,278)],mach,'Z')
save('intermediate-shaft',[shaft,*spline('intermediate.upper_sliding_spline',8.2,8.9,235,278,20)])
save('intermediate-sleeve',[lathe('intermediate.outer_telescoping_sleeve',[(9.2,0),(13.3,0),(13.3,237),(11.8,244),(9.2,244)],steel,'Z')])
save('sleeve-dust-seal',[ring('intermediate.sleeve_dust_seal',9.1,13.5,6,rub,'Z')])
# Steering wheel 3-spoke service assembly, separate central pad, screw pair,
# nut, contact ring and inert exterior trim. No airbag internals.
rim=torus('steering_wheel.integral_moulded_grip',174,14,grain,'Z')
hub=lathe('steering_wheel.integral_central_hub',[(9.85,-15),(29,-15),(36,-10),(36,6),(29,13),(9.85,13)],steel,'Z')
spokes=[]
# Three sculpted tapered spokes below the centre-pad face: approximate EPC shape.
for a in (0,pi,1.5*pi):
 # variable width from wide central root to narrower rim attachment
 vs=[];outline=[(20,-25),(60,-30),(115,-17),(163,-14),(170,-10),(170,10),(163,14),(115,17),(60,30),(20,25)]
 for z in (-7,7):
  for x,y in outline:vs.append((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z))
 N=len(outline);fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 q=mesh('steering_wheel.integral_spoke',vs,fs,grain,False)
 bpy.context.view_layer.objects.active=q;b=q.modifiers.new('Rounded moulded spoke','BEVEL');b.width=3*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name);
 for sx in (-47,47):boolean(q,cyl('_pad_screw_through_spoke',3.3,22,(sx,0,0),mach,'Z',48))
 spokes.append(q)
# Separate front horn pad screw bosses on the wheel frame, away from hub aperture.
tabs=[]
for x in (-47,47):
 q=box('steering_wheel.integral_pad_mount',(x,0,2),(18,18,12),steel,3);boolean(q,cyl('_pad_screw_bore',3.1,18,(x,0,2),mach,'Z',48));tabs.append(q)
save('wheel-frame',[rim,hub,*spokes,*tabs])
# Soft centre with broad horizontal flanks and third lower lobe, not a live module.
outline=[(-90,23),(-89,-7),(-66,-32),(-44,-39),(-28,-75),(0,-83),(28,-75),(44,-39),(66,-32),(89,-7),(90,23),(59,48),(0,54),(-59,48)]
vs=[];N=len(outline)
for z,sc in [(0,.91),(15,1),(29,.86)]:
 for x,y in outline:vs.append((x*sc,y*sc,z))
fs=[tuple(reversed(range(N))),tuple(range(2*N,3*N))]+[(k*N+i,k*N+(i+1)%N,(k+1)*N+(i+1)%N,(k+1)*N+i) for k in range(2) for i in range(N)]
pad=mesh('steering_wheel.inert_soft_horn_pad',vs,fs,padmat,False)
bpy.context.view_layer.objects.active=pad;be=pad.modifiers.new('Moulded soft edges','BEVEL');be.width=5*S;be.segments=4;bpy.ops.object.modifier_apply(modifier=be.name)
# Recess the central rear face so it does not intersect the wheel nut.
boolean(pad,cyl('_pad_centre_clearance',25,36,(0,0,8),mach,'Z'))
for x in (-47,47):boolean(pad,cyl('_pad_screw_recess',6.6,18,(x,0,3),mach,'Z',48))
save('wheel-pad',[pad])
save('wheel-nut',nut('steering_wheel.retaining_nut',8.2,14.8,10))
save('wheel-pad-screw',bolt('steering_wheel.pad_attaching_screw',2.9,13,5.3))
save('wheel-contact-ring',[ring('steering_wheel.inert_horn_contact_ring',16,34,3.0,bronze,'Z')])
print('STEERING_COLUMN_ORIGINAL_GLBS_GENERATED')
