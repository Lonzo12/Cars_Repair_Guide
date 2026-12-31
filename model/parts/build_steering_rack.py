"""Original educational hydraulic rack for 2000 EXZ10, not factory CAD.
Blender coordinates are native millimetres: X lateral, Y rearward, Z up.
Common rack centre world glTF (0,-.026,-.400); estimated internal geometry.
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
 root=bpy.data.objects.new('steering_rack.'+n,None);bpy.context.collection.objects.link(root);bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 if not os.environ.get('RACK_ONLY') or n in os.environ['RACK_ONLY'].split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('steering-rack-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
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
# Integral central rack cylinder and steering gear casting. Actual axial
# bore and perpendicular pinion/guide openings through the material.
h=lathe('housing.stepped_longitudinal_cylinder',[(17.8,-455),(22,-455),(22,-430),(24,-425),(23,-390),(21,-350),(22,-100),(24,85),(27,112),(27,175),(24,182),(23,198),(22,230),(22,255),(18.8,255),(18.8,212),(17.8,210)],cast,'X')
bosses=[]
for n,p,r,dep,axis in [('pinion_boss',(140,18,-1),23,60,'Z'),('rack_guide_boss',(140,-19,0),23,40,'Y')]:
 o=cyl('housing.integral_'+n,r,dep,p,cast,axis)
 boolean(o,cyl('_rack_cylinder_bore',17.85,735,(-100,0,0),mach,'X',96))
 boolean(o,cyl('_pinion_cavity',16.5,84,(140,18,8),mach,'Z',72))
 boolean(o,cyl('_rack_guide_bore',15.8,65,(140,-25,0),mach,'Y',72));bosses.append(o)
boolean(h,cyl('_pinion_cavity',16.5,84,(140,18,8),mach,'Z',72))
boolean(h,cyl('_rack_guide_bore',15.8,65,(140,-25,0),mach,'Y',72))
# Separate valve top cover mounting flange, bolt holes, and pressure ports.
flange=box('housing.integral_valve_mount_flange',(140,18,27.85),(70,60,4.7),cast,5)
for x in (114,166):
 for y in (-1,37):
  boolean(flange,cyl('_valve_mount_hole',4.5,13,(x,y,28),mach,'Z',48))
  for o in [h,*bosses]:boolean(o,cyl('_valve_mount_bore',4.5,25,(x,y,25),mach,'Z',48))
boolean(flange,cyl('_valve_bore',16,15,(140,18,28),mach,'Z'))
# Pressure-line end bosses have real central aperture, not solid dots.
ports=[]
for x,y in [(-368,20),(90,-20)]:
 o=cyl('housing.integral_pressure_port',7,15,(x,y,5),cast,'Y')
 boolean(o,cyl('_pressure_port_opening',3.2,19,(x,y,5),mach,'Y'));boolean(h,cyl('_pressure_transfer_opening',3.2,20,(x,y,5),mach,'Y'));ports.append(o)
save('housing',[h,flange,*bosses,*ports])
# Rack rod unit; broad flat and separately meshed teeth integral to one service part.
rod=lathe('rack.ground_cylindrical_rod',[(.05,-480),(8.5,-480),(8.5,-470),(11,-465),(11,265),(8.5,270),(8.5,280),(.05,280)],mach,'X')
boolean(rod,box('_machined_teeth_flat',(140,10.5,0),(188,8,31),mach))
teeth=[]
for i in range(31):
 x=55+i*5
 # Trapezoidal teeth on milled rack surface, approximated helix across the face.
 vs=[(x+a,y,z) for z in (-8,8) for a,y in [(-1.9,6.2),(-.95,8.85),(.95,8.85),(1.9,6.2)]]
 teeth.append(mesh('rack.integral_tooth_%02d'%i,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mach,False))
piston=lathe('rack.integral_hydraulic_piston',[(11,-10),(16.4,-10),(16.4,-4),(13.1,-4),(13.1,4),(16.4,4),(16.4,10),(11,10)],mach,'X',(-120,0,0))
save('rack-rod',[rod,piston,*teeth])
save('piston-seal',[ring('rack.piston_ptfe_seal',15.15,17.25,6,ptfe)])
save('piston-o-ring',[torus('rack.piston_underseal',14.2,.85,rub)])
save('cylinder-oil-seal',[lathe('rack.cylinder_pressure_lip',[(11.12,-4),(17.5,-4),(17.5,4),(12.5,4),(11.4,1),(11.12,0)],rub,'X')])
save('rack-bush',[lathe('rack.bronze_end_bush',[(11.15,-14),(17.4,-14),(17.4,-8),(18.15,-8),(18.15,-2.6),(16.9,-2.6),(16.9,2.6),(18.15,2.6),(18.15,8),(17.4,8),(17.4,14),(11.15,14)],bronze,'X')])
save('bush-o-ring',[torus('rack.bush_outer_o_ring',17.45,.53,rub)])
save('bush-oil-seal',[lathe('rack.bush_inner_pressure_lip',[(11.12,-3),(16.4,-3),(16.4,3),(12.8,3),(11.15,0)],rub,'X')])
save('cylinder-stopper',[lathe('rack.cylinder_end_retainer',[(11.7,-5),(16.8,-5),(17.55,-2),(17.55,2),(16.8,5),(11.7,5)],steel,'X')])
clip=torus('rack.cylinder_end_retaining_wire',18.2,.45,springsteel);boolean(clip,box('_wire_open_ends',(0,17.5,0),(5,5,8),mach));save('stopper-wire',[clip])
# Open spherical rack guide shoe and separate preload hardware.
guide=lathe('rack_guide.sintered_cylindrical_shoe',[(0.05,-8),(15,-8),(15,7),(12.2,9),(.05,9)],bronze,'Z')
boolean(guide,cyl('_rack_conformal_saddle',11.15,36,(0,0,12),mach,'X',96));save('guide-shoe',[guide])
save('guide-seat',[ring('rack_guide.spring_seat',5.0,13.0,3.5,steel,'Z')])
save('guide-spring',[spring('rack_guide.preload_coil',11,1.7,16,5)])
save('guide-spacer',[ring('rack_guide.preload_spacer',5.2,14.0,3,ptfe,'Z')])
cap=cyl('rack_guide.threaded_cap',15.1,11,(0,0,0),steel);head=cyl('rack_guide.hex_cap_head',19,5,(0,0,7),steel,'Z',6)
boolean(cap,cyl('_spring_pocket',13.2,13,(0,0,-3.5),mach));boolean(head,cyl('_spring_pocket_head',13.2,8,(0,0,4.5),mach));save('guide-cap',[cap,head])
save('guide-locknut',nut('rack_guide.large_locknut',15.25,21,5))
# Separate removable valve housing, genuine central bore / four mounting holes.
val=lathe('control_valve.cast_stepped_column',[(16.5,-20),(23,-20),(25,-17),(24,5),(22,15),(18,34),(16,40),(10.2,40),(10.2,37),(16.5,34)],cast,'Z')
plate=box('control_valve.integral_mounting_flange',(0,0,-20),(70,60,5),cast,5)
boolean(plate,cyl('_valve_opening',16.5,13,(0,0,-20),mach))
for x in (-26,26):
 for y in (-19,19):
  boolean(plate,cyl('_mount_through_hole',4.5,13,(x,y,-20),mach,'Z',48))
  boolean(val,cyl('_mount_bore',4.5,23,(x,y,-18),mach,'Z',48))
port=[]
for y,z in [(19,-3),(-19,9)]:
 q=cyl('control_valve.integral_hose_port',9,18,(0,y,z),cast,'Y');boolean(q,cyl('_union_seat_bore',5.25,22,(0,y,z),mach,'Y'));boolean(q,cyl('_central_spool_clearance',16.5,80,(0,0,0),mach,'Z'));boolean(val,cyl('_port_opening',5.3,25,(0,y,z),mach,'Y'));port.append(q)
save('valve-housing',[val,plate,*port])
gasket=box('control_valve.face_gasket',(0,0,0),(70,60,1),rub,4)
boolean(gasket,cyl('_main_seal_opening',16.6,5,(0,0,0),mach))
for x in (-26,26):
 for y in (-19,19):boolean(gasket,cyl('_gasket_bolt_opening',4.6,5,(x,y,0),mach,'Z',48))
save('valve-gasket',[gasket])
# Ground pinion and steering valve rotor as separate illustrative subparts.
shaft=lathe('pinion.stepped_shaft',[(.05,-37),(6,-37),(6,-20),(8,-17),(8,8),(7.5,12),(7.5,38),(8.6,40),(9.0,64),(9.0,72),(8.6,76),(8.6,94),(.05,94)],mach,'Z')
gear=[]
for i in range(12):
 a=2*pi*i/12
 # Individual bevel-like gear tooth forms integrated on pinion bore.
 vs=[]
 for z,twist in [(-19,0),(-3,.15)]:
  for r,b in [(7.6,-.20),(8.95,-.11),(8.95,.11),(7.6,.20)]:vs.append((r*cos(a+b+twist),r*sin(a+b+twist),z))
 gear.append(mesh('pinion.integral_helical_tooth_%02d'%i,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mach,False))
for i in range(20):
 a=2*pi*i/20;q=box('pinion.upper_spline_%02d'%i,(8.6*cos(a),8.6*sin(a),86),(2.0,1.8,15),mach,.2);q.rotation_euler.z=a;gear.append(q)
save('pinion-shaft',[shaft,*gear])
rotor=lathe('rotary_valve.open_annular_spool',[(9.2,-15),(13.8,-15),(13.8,-12),(12.2,-12),(12.2,-8),(13.8,-8),(13.8,-6),(11.8,-6),(11.8,-4),(13.8,-4),(13.8,-2),(12.2,-2),(12.2,2),(13.8,2),(13.8,4),(11.8,4),(11.8,6),(13.8,6),(13.8,8),(12.2,8),(12.2,12),(13.8,12),(13.8,15),(9.2,15)],mach,'Z')
for a in (0,pi/2,pi,3*pi/2):
 q=box('_rotary_spool_axial_slot',(13.6*cos(a),13.6*sin(a),0),(4.2,2,22),mach,.4);q.rotation_euler.z=a;boolean(rotor,q)
save('valve-spool',[rotor])
save('valve-ptfe-ring',[ring('rotary_valve.ptfe_ring',12.35,14.45,3.1,ptfe,'Z')])
save('valve-o-ring',[torus('rotary_valve.o_ring',12.5,.65,rub,'Z')])
save('valve-upper-seal',[lathe('rotary_valve.upper_oil_seal',[(9.18,-3),(15.8,-3),(15.8,3),(10.6,3),(9.18,0)],rub,'Z')])
save('valve-lower-seal',[lathe('rotary_valve.lower_oil_seal',[(8.1,-3),(15.2,-3),(15.2,3),(10.3,3),(8.1,0)],rub,'Z')])
save('valve-spacer',[ring('rotary_valve.spacer',9.2,15,3.0,steel,'Z')])
save('valve-locknut',nut('pinion.shaft_locknut',6.1,11.5,6))
save('pinion-bottom-cap',[lathe('pinion.lower_housing_cap',[(.05,-4),(15.2,-4),(16,-2),(16,2),(15,4),(0.05,4)],steel,'Z')])
# Bearing service assemblies with open, distinct raceways and rollers/balls.
for n,inner,outer,w,balls in [('valve-upper-bearing',9.5,16,7,10),('valve-center-bearing',8,15,7,10),('valve-lower-bearing',6.1,12.5,8,9)]:
 pitch=(inner+outer)/2;rb=(outer-inner)*.23
 inner_race=ring(n+'.inner_race',inner,pitch-rb*.83,w,mach,'Z')
 outer_race=ring(n+'.outer_race',pitch+rb*.83,outer,w,mach,'Z')
 cage=ring(n+'.retainer_cage',pitch-rb*.45,pitch+rb*.45,1.2,bronze,'Z')
 bb=[ball(n+'.rolling_ball_%02d'%i,rb,(pitch*cos(i*2*pi/balls),pitch*sin(i*2*pi/balls),0)) for i in range(balls)]
 save(n,[inner_race,outer_race,cage,*bb])
save('valve-union-seat',[lathe('rotary_valve.union_conical_seat',[(2.1,-4),(5.0,-4),(5.0,3),(3.2,3),(2.1,0)],bronze,'Z')])
save('valve-bolt',bolt('rotary_valve.mounting_bolt',4,18,6.3))
# Rack bellows, inner ball/socket and outer tie rod. The joints are visual
# subassemblies; outer end handedness is represented by assembly transforms.
socket=lathe('inner_joint.threaded_socket_body',[(4.8,0),(10,0),(11,4),(11,12),(17,16),(18,24),(15,34),(8.4,34),(8.4,24),(4.8,12)],steel,'X')
boolean(socket,ball('_inner_joint_spherical_socket',11.3,(24,0,0)));save('inner-joint-socket',[socket])
shaft=lathe('inner_joint.ground_tie_rod',[(.05,24),(7.0,24),(7.0,40),(7.3,45),(7.3,183),(6.2,187),(6.2,225),(.05,225)],mach,'X')
ballend=ball('inner_joint.integral_spherical_ball',11,(24,0,0))
threads=[]
for j in range(31):
 x=188+j*1.15;threads.append(ring('inner_joint.visual_thread_turn_%02d'%j,6.2,7.0,.46,steel,'X',(x,0,0),48))
save('inner-joint-rod',[shaft,ballend,*threads])
washer=ring('inner_joint.tab_lock_washer',9.6,16.2,1.6,steel)
save('claw-washer',[washer,*[box('inner_joint.integral_tab',(0,16*cos(a),16*sin(a)),(1.6,4,4),steel,.35) for a in (0,pi)]])
# Full annular rubber bellows, with a varying corrugation radius and open bore.
profile=[(22.4,-25),(25,-25),(25,-12),(22,-9)]
for i in range(9):
 x=-8+i*12.5;rad=26-i*1.6+(4.6 if i<=3 else 2.0 if i==4 else 0)
 profile.extend([(rad-4,x),(rad,x+4),(rad,x+6),(rad-4,x+10)])
profile += [(10.5,116),(10.5,132),(8.5,132),(8.5,116)]
# Inner surface follows outer folds with a uniform approximate 1.6 mm skin.
inner=[(max(8.5,r-1.6),x) for r,x in reversed(profile[4:-4])]
profile+=inner+[(22.4,-9)]
def bent_boot(n,prof,theta=math.radians(32.7),N=120):
 vs=[];fs=[]
 for radius,s in prof:
  a=theta*max(0,min(1,(s+8)/16))
  if s<0:cx,cy=s,0
  else:cx,cy=s*cos(theta),s*sin(theta)
  for k in range(N):
   b=2*pi*k/N;vs.append((cx-radius*sin(a)*cos(b),cy+radius*cos(a)*cos(b),radius*sin(b)))
 for i in range(len(prof)):
  j=(i+1)%len(prof)
  for k in range(N):l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(n,vs,fs,rub)
save('bellows',[bent_boot('rack.flexible_open_corrugated_boot',profile)])
for n,r in [('boot-large-clamp',25.15),('boot-small-clamp',10.7)]:
 band=ring(n+'.stainless_band',r,r+.75,7,steel,'X')
 buckle=box(n+'.integral_clamp_buckle',(0,0,r+2),(7,6,3),steel,.8);boolean(buckle,cyl('_boot_clamp_screw_opening',1.65,10,(0,0,r+2),mach,'Z',48))
 save(n,[band,buckle])
save('boot-clamp-screw',bolt('boot.clamp_screw',1.5,4,3))
# Outer joint housing (one service part) with actual threaded-end cavity,
# spherical joint cavity and independent ball stud, insert and boot.
housing=lathe('outer_joint.forged_tie_rod_end',[(5.9,-90),(11.5,-90),(12.5,-75),(13,-35),(17,-15),(19,-6),(18,7),(8.5,7),(8.5,-12),(5.9,-65)],steel,'X')
# Cast-on joint head as a separate mesh within same physical part.
joint=cyl('outer_joint.integral_spherical_head',18,16,(0,0,0),steel,'Z')
boolean(joint,ball('_outer_joint_spherical_socket',14.4,(0,0,2)))
boolean(joint,cyl('_outer_joint_stud_opening',11.2,28,(0,0,11),mach,'Z'))
boolean(housing,ball('_outer_housing_sphere_clearance',14.4,(0,0,2)))
boolean(housing,cyl('_outer_female_thread_bore',7.2,85,(-68,0,0),mach,'X'))
boolean(housing,cyl('_outer_stud_clearance',11.2,32,(0,0,11),mach,'Z'));boolean(housing,box('_boot_lip_clearance',(0,0,17),(62,50,18),mach,2));save('outer-joint-housing',[housing,joint])
zs=[-7,-5,-3,-1,1,3,5,7];prof=[(sqrt(12.9**2-(z-1)**2),z) for z in zs]+[(sqrt(10.85**2-(z-1)**2),z) for z in reversed(zs)];save('outer-joint-liner',[lathe('outer_joint.polymer_spherical_liner',prof,ptfe,'Z')])
stud=lathe('outer_joint.ball_stud_tapered_pin',[(.05,-2),(5.5,-2),(6.5,5),(5.3,20),(4.7,25),(4.7,57),(.05,57)],mach,'Z')
boolean(stud,cyl('_cotter_pin_bore',1.45,15,(0,0,51),mach,'X',48))
save('outer-joint-stud',[stud,ball('outer_joint.integral_ball',10.6,(0,0,1))])
save('outer-joint-boot',[lathe('outer_joint.rubber_dust_boot',[(16.5,13),(17.7,13),(17.8,15),(15.5,20),(8.1,25),(5.8,25),(6.1,23),(14,18),(16.0,15)],rub,'Z')])
save('outer-joint-retainer',[torus('outer_joint.dust_boot_wire',18.4,.5,springsteel,'Z',(0,0,14))])
castle=cyl('tie_rod.castellated_nut',10,10,(0,0,0),steel,'Z',6)
boolean(castle,cyl('_nut_open_thread',4.75,15,(0,0,0),mach,'Z'))
for j in range(6):
 a=j*2*pi/6;q=box('_castellation_slot',(8*cos(a),8*sin(a),3.7),(7,3,5),mach);q.rotation_euler.z=a;boolean(castle,q)
save('outer-joint-castle-nut',[castle])
save('outer-joint-cotter-pin',[path('tie_rod.split_cotter_pin',[(-9,-.57,0),(6,-.57,0),(8,0,0),(6,.57,0),(-9,.57,0)],.48,steel)])
save('rack-end-locknut',nut('tie_rod.thread_locknut',7.15,11.7,7))
# Open grommet rings / pressed saddles. Mount feet are estimated two-point
# representations until the lower support's geometry is refined.
for n,ri,ro in [('rack-grommet-one',22.3,27.1),('rack-grommet-two',24.6,27.1)]:
 q=lathe(n+'.moulded_annular_mount',[(ri,-17),(ro,-17),(ro-1,-12),(ro-1,12),(ro,17),(ri,17)],rub,'X');boolean(q,box('_grommet_split',(0,0,-27),(38,2,12),mach));save(n,[q])
vs=[];fs=[];N=80
for i in range(N+1):
 a=math.radians(-30+240*i/N)
 for x,r in [(-14,27.35),(-14,30),(14,30),(14,27.35)]:vs.append((x,r*cos(a),r*sin(a)))
for i in range(N):
 for j in range(4):fs.append((4*i+j,4*i+(j+1)%4,4*(i+1)+(j+1)%4,4*(i+1)+j))
fs.extend([(3,2,1,0),(N*4,N*4+1,N*4+2,N*4+3)])
br=mesh('rack_mount.pressed_open_arched_clamp',vs,fs,paint)
feet=[]
for y in (-36,36):
 q=box('rack_mount.integral_foot',(0,y,-23),(30,23,4),paint,2);boolean(q,cyl('_mounting_foot_hole',5.3,14,(0,y,-23),mach,'Z'));feet.append(q)
save('rack-mount-bracket',[br,*feet])
save('rack-mount-bolt',bolt('rack_mount.bolt',4.5,25,7.3))
# Two original estimated external steel transfer tubes, with open ends.
def hollow_tube(n,pts,R,r,m):
 pts=[Vector(p) for p in pts];vs=[];fs=[];N=28;u=None
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  u=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized() if u is None else (u-u.dot(t)*t).normalized()
  v=t.cross(u).normalized()
  for rr in (R,r):
   for j in range(N):vs.append(tuple(p+rr*(u*cos(j*2*pi/N)+v*sin(j*2*pi/N))))
 for i in range(len(pts)-1):
  for k in range(N):
   a=2*N*i;b=a+2*N;j=(k+1)%N;fs.extend([(a+k,a+j,b+j,b+k),(a+N+k,b+N+k,b+N+j,a+N+j)])
 for i in (0,len(pts)-1):
  a=2*N*i
  for k in range(N):j=(k+1)%N;fs.append((a+k,a+N+k,a+N+j,a+j))
 return mesh(n,vs,fs,m)
def curve(pts):
 p=[Vector(v) for v in pts];o=[]
 for i in range(len(p)-1):
  a=p[max(0,i-1)];b=p[i];c=p[i+1];d=p[min(len(p)-1,i+2)]
  for j in range(16):
   t=j/16;o.append(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return o+[p[-1]]
for n,pts in [('pressure-tube-one',[(140,50.8,51),(140,55,51),(140,60,51),(140,64,51),(110,65,46),(50,46,28),(-150,38,22),(-310,38,20),(-368,45,5),(-368,40,5),(-368,35,5),(-368,29,5)]),('pressure-tube-two',[(140,-14.8,63),(140,-19,63),(140,-24,63),(140,-28,63),(175,-38,50),(185,-49,28),(110,-48,20),(90,-45,5),(90,-40,5),(90,-35,5),(90,-29,5)])]:
 save(n,[hollow_tube('steering.'+n+'.open_steel_line',curve(pts),3,1.8,steel)])
save('tube-o-ring',[torus('steering.pressure_tube_o_ring',3.55,.45,rub,'Z')])
save('tube-union-nut',nut('steering.pressure_tube_union_nut',5.2,7.5,8))
