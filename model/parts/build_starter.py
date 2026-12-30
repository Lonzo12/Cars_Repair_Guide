"""Original educational EXZ10 5E-FE starter geometry with visual estimates."""
import bpy, math, bmesh
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=P.parent.parent/'public'/'parts'/'raum-5efe'; R=P.parent.parent/'docs'/'parts'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
S=.001

def mm(v):return tuple(x*S for x in v)
def mat(name,c,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
def mesh(name,vs,fs,m,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata([mm(v) for v in vs],[],fs);me.update()
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=smooth
 return o

def cut(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Open cavity / through bore','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)

def cylinder(name,rad,dep,pos,m,axis='Z',verts=64):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=rad*S,depth=dep*S,location=mm(pos));o=bpy.context.object;o.name=name;o.data.materials.append(m)
 if axis=='Y':o.rotation_euler.x=pi/2
 if axis=='X':o.rotation_euler.y=pi/2
 return o

def block(name,centre,size,m,rounding=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=mm(centre));o=bpy.context.object;o.name=name;o.dimensions=mm(size);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if rounding:
  b=o.modifiers.new('Moulded edge radius','BEVEL');b.width=rounding*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o

def lathe(name,profile,m,n=96,centre=(0,0,0),axis='Z'):
 vs=[];fs=[]
 for r,z in profile:
  for j in range(n):
   a=2*pi*j/n;x,y=r*cos(a),r*sin(a);v=(x,y,z) if axis=='Z' else (z,x,y) if axis=='X' else (x,z,y);vs.append(tuple(v[k]+centre[k] for k in range(3)))
 for i in range(len(profile)):
  k=(i+1)%len(profile)
  for j in range(n):fs.append((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
 return mesh(name,vs,fs,m)

def path(name,pts,r,m,cyclic=False):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=r*S;c.bevel_resolution=3;c.use_fill_caps=True
 s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*mm(v),1)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object

def group(name,objs,file):
 e=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(e)
 for o in objs:o.parent=e
 bpy.ops.object.select_all(action='DESELECT');e.select_set(True)
 for o in e.children_recursive:o.select_set(True)
 bpy.context.view_layer.objects.active=e;bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True);return e

def helix(name,r0,r1,start,end,pitch,m):
 vs=[];fs=[];n=math.ceil((end-start)/pitch*72)
 for j in range(n+1):
  t=j/n;a=2*pi*(end-start)/pitch*t;z=start+(end-start)*t;k=min(1,j/20,(n-j)/20)
  for r,dz in [(r0,-.42*pitch),(r0+(r1-r0)*k,-.13*pitch),(r0+(r1-r0)*k,.13*pitch),(r0,.42*pitch)]:vs.append((r*cos(a),r*sin(a),z+dz))
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 fs.extend([(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)])
 return mesh(name,vs,fs,m,True)
def label(name,body,pos,size,m):
 c=bpy.data.curves.new(name,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size*S;c.extrude=.12*S;c.bevel_depth=.04*S
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=mm(pos);o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object
# EXZ10 0.8 kW 28100-11150 reference variant, EPC 190369 and actual
# 1999-12 EXZ10 photos. Every dimension below is an explicit visual estimate.
# Datum: local Z (glTF Y) along shaft toward drive pinion. Independent origins
# intentionally allow later assembly instances; no verified mounting fit.
cast=mat('Sand cast aluminium',(.43,.45,.47),.72,.45)
turned=mat('Machined aluminium seal faces',(.62,.65,.67),.86,.25)
steel=mat('Machined shaft steel',(.49,.51,.55),.86,.25)
black=mat('Black enamel steel field housing',(.035,.040,.047),.6,.3)
iron=mat('Laminated magnetic steel',(.20,.22,.24),.75,.4)
copper=mat('Copper winding and commutator',(.72,.31,.10),.7,.26)
enamel=mat('Amber winding varnish',(.51,.18,.045),.25,.34)
plastic=mat('Black moulded solenoid terminal cap',(.035,.041,.047),0,.5)
seal=mat('Oil resistant O-ring',(.025,.029,.032),0,.69)
zinc=mat('Zinc plated steel',(.53,.55,.53),.82,.32)
# Drive housing has opening in the cast nose, open internal chamber, recessed
# flange seat, and real mounting holes. The shape is drawn from photos, not fit.
front=lathe('starter.drive_housing.hollow_cast_shell',[(33,-46),(37,-46),(39,-43),(39,-7),(43,-4),(43,3),(31,6),(28,9),(22,25),(13,37),(10,41),(7,41),(7,35),(9,31),(16,20),(23,8),(27,1),(33,-4)],cast,n=112)
# side mouth exposes pinion while retaining two ribs and bearing cap.
mouth=block('_pinion_access_window',(24,0,20),(38,39,37),cast,6);cut(front,mouth)
objs=[front]
flange=lathe('starter.drive_housing.machined_flange',[(29,-3),(45,-3),(47,-1),(47,3),(31,3),(29,1)],turned,n=112)
objs.append(flange)
for y in [-47,47]:
 ear=block('starter.drive_housing.flange_mount_ear',(0,y,0),(37,30,9),cast,7)
 cut(ear,cylinder('_mount_bolt_bore',5.7,19,(0,y+(-6 if y<0 else 6),0),cast,verts=64));objs.append(ear)
 objs.append(lathe('starter.mount_face',[(5.7,4.5),(10,4.5),(10,5.4),(5.7,5.4)],turned,centre=(0,y+(-6 if y<0 else 6),0),n=64))
# radial reinforcing longitudinal ribs on cast body.
for a in [0,pi/2,pi,3*pi/2]:
 rib=block('starter.drive_housing.stiffening_rib',(38*cos(a),38*sin(a),-23),(5,7,34),cast,1.4);rib.rotation_euler.z=a;objs.append(rib)
# side solenoid support with a true bore and open semicircular connection.
boss=block('starter.drive_housing.solenoid_flange',(61,0,-31),(44,54,7),cast,6)
cut(boss,cylinder('_solenoid_pilot',19,16,(61,0,-31),cast));objs.append(boss)
for y in [-22,22]:
 cut(boss,cylinder('_solenoid_bolt',3.5,16,(61,y,-31),cast,verts=48))
for y in [-41,41]:
 boss_tie=block('starter.drive_housing.tie_bolt_boss',(0,y,-18),(14,14,16),cast,2)
 cut(boss_tie,cylinder('_front_tie_bolt_bore',3.5,24,(0,y,-18),cast,verts=48));objs.append(boss_tie)
objs.append(lathe('starter.drive_housing.front_bearing_seat',[(6.8,36),(12.5,36),(12.5,41.5),(6.8,41.5)],turned,n=64))
group('starter_drive_housing_28110_11020',objs,'starter-drive-housing.glb')

# Yoke's black outer can is genuinely hollow; four visual pole shoes inside.
# The number and profile of the internal stator segments are illustrative.
field=lathe('starter.yoke.painted_steel_can',[(34.8,0),(37.4,0),(37.4,-75),(34.8,-75)],black,n=112)
objs=[field]
for end in [0,-75]:objs.append(lathe('starter.yoke.machined_end_lip',[(34.6,end-1.1),(37.4,end-1.1),(37.4,end+1.1),(34.6,end+1.1)],steel,n=96))
for n in range(4):
 a=n*pi/2
 pole=block('starter.yoke.internal_pole_shoe',(30*cos(a),30*sin(a),-37.5),(9,23,57),iron,2);pole.rotation_euler.z=a;objs.append(pole)
 # Raised insulated field coil loop around the pole shoe, two end windings.
 def rotate(x,y,z):return (x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z)
 for k in range(5):
  points=[rotate(29+(k-2)*.48,yy,zz) for yy,zz in [(-11,-63),(-13,-56),(-13,-19),(-11,-12),(11,-12),(13,-19),(13,-56),(11,-63)]]
  objs.append(path('starter.yoke.visual_field_coil_end',points,.5,enamel,True))
group('starter_yoke_0_8kW_28120_70020',objs,'starter-yoke.glb')

# Commutator flange and cover, rear side datum Z=0 faces the yoke.
rear=lathe('starter.rear_end_frame.hollow_cast_cap',[(34.8,0),(37,0),(38,-3),(38,-12),(34,-22),(13,-25),(10,-29),(6,-29),(6,-21),(10,-18),(29,-15),(34,-8)],cast,n=96)
objs=[rear]
for y in [-41,41]:
 mount=block('starter.rear_frame.through_bolt_ear',(0,y,-5),(17,18,8),cast,3)
 cut(mount,cylinder('_tie_bolt_bore',3.6,18,(0,y,-5),cast,verts=48));objs.append(mount)
objs.append(lathe('starter.rear_end_frame.bearing_socket',[(6, -28),(12,-28),(13,-26),(12,-21),(6,-21)],turned,n=64))
group('starter_commutator_frame_28130_11010',objs,'starter-rear-frame.glb')

# Magnetic switch can, contact cover, hollow connector recess, two terminal
# studs and a movable plunger. No active electrical model or pinout.
sol=[lathe('starter.solenoid.plated_metal_body',[(1,-49),(20,-49),(23,-46),(23,-6),(21,0),(11,0),(11,-5),(1,-5)],zinc,n=96)]
sol.append(lathe('starter.solenoid.plunger_guide',[(6,0),(13,0),(14,3),(13,8),(6,8)],turned,n=72))
sol.append(lathe('starter.solenoid.plunger_rod',[(.1,-7),(6,-7),(6,14),(4.3,19),(4.3,24),(.1,24)],steel,n=64))
for a in [0,pi]:
 yy=22*cos(a);ear=block('starter.solenoid.mount_ear',(0,yy,0),(16,16,5),zinc,3)
 cut(ear,cylinder('_solenoid_mount_hole',3.4,12,(0,yy,0),zinc,verts=48));sol.append(ear)
sol.append(cylinder('starter.solenoid.black_contact_cap',21,12,(0,0,-54),plastic,verts=80))
for x,y in [(-8,-5),(8,-5)]:
 sol.append(cylinder('starter.solenoid.terminal_boss',6,4,(x,y,-61),plastic,verts=48))
 sol.append(cylinder('starter.solenoid.plated_contact_stud',3.1,13,(x,y,-65),copper,verts=48))
 th=helix('starter.solenoid.visual_terminal_thread',2.6,3.4,-70,-61,1.0,zinc);th.location=mm((x,y,0));sol.append(th)
connector=block('starter.solenoid.connector_shell',(0,12,-61),(15,12,13),plastic,2)
cut(connector,block('_terminal_connector_cavity',(0,12,-66),(10,8,12),plastic,1));sol.append(connector)
group('starter_magnetic_switch_28150_16160',sol,'starter-solenoid.glb')
print('STARTER_EXTERNAL_COMPONENTS_GENERATED')

# Original extruded tooth profiles with true valleys. Geometry deliberately
# visual, no computed involute, module, measured tooth counts or ratio.
def gear(name,teeth,r0,r1,length,m,bore=0,center=(0,0,0)):
 v=[];f=[];ring=teeth*6
 radii=[r0,r0,r1,r1,r0,r0]
 for z in [-length/2,length/2]:
  for k in range(ring):
   a=2*pi*k/ring;r=radii[k%6];v.append((r*cos(a)+center[0],r*sin(a)+center[1],z+center[2]))
 for k in range(ring):f.append((k,(k+1)%ring,(k+1)%ring+ring,k+ring))
 f.extend([tuple(range(ring-1,-1,-1)),tuple(range(ring,ring*2))])
 o=mesh(name,v,f,m,False)
 if bore:cut(o,cylinder('_gear_bore',bore,length+4,center,m,verts=64))
 return o
# Armature local centre at Z=0 with slotted core, longitudinal copper windings,
# segmented commutator, shaft journals and visual sun-gear teeth.
arm=[lathe('starter.armature.turned_steel_shaft',[(.1,-57),(5,-57),(5,-49),(8,-46),(8,47),(5.3,50),(5.3,65),(.1,65)],steel,n=96)]
arm.append(gear('starter.armature.slotted_lamination_core',16,21,26,54,iron))
for z in range(-25,27,4):
 arm.append(lathe('starter.armature.lamination_band',[(20.8,z),(21.1,z),(21.1,z+.28),(20.8,z+.28)],steel,n=96))
for i in range(16):
 a=2*pi*i/16
 def pol(r,b,z):return (r*cos(b),r*sin(b),z)
 for k in range(3):
  r=22.4+k*.55
  pts=[pol(r,a+.13,-23),pol(r,a+.13,24),pol(21,a+.10,31),pol(18,a+.02,36),pol(15,a-.11,37)]
  arm.append(path('starter.armature.varnished_copper_slot',pts,.65,enamel))
  pts=[pol(r,a+.13,-23),pol(21,a+.06,-31),pol(17,a-.16,-36),pol(13,a-.22,-39)]
  arm.append(path('starter.armature.winding_back_turn',pts,.65,enamel))
arm.append(lathe('starter.armature.commutator_insulator',[(5.4,-48),(14.3,-48),(14.3,-30),(5.4,-30)],plastic,n=96))
for i in range(24):
 a=2*pi*i/24
 seg=block('starter.armature.segmented_commutator',(14.3*cos(a),14.3*sin(a),-39),(2.5,3.45,18),copper,.2);seg.rotation_euler.z=a;arm.append(seg)
arm.append(gear('starter.armature.visual_sun_gear',12,6,8,11,steel,center=(0,0,51)))
group('starter_armature_0_8kW_28160_70021',arm,'starter-armature.glb')
# Overrunning clutch has stepped drum, front gear and actual open shaft bore.
cl=[lathe('starter.clutch.overrunning_shell',[(6,-22),(17,-22),(20,-17),(20,0),(15,7),(9,7),(6,2)],steel,n=96)]
cl.append(lathe('starter.clutch.fork_groove',[(6.3,-3),(14,-3),(14,0),(12,0),(12,5),(14,5),(14,8),(6.3,8)],turned,n=80))
cl.append(gear('starter.clutch.visual_pinion',9,8.1,13,14,steel,bore=5.8,center=(0,0,16)))
cl.append(lathe('starter.clutch.hollow_pinions_shoulder',[(5.8,9),(8.1,9),(8.1,24),(5.8,24)],steel,n=80))
group('starter_overrunning_clutch_28011_70020',cl,'starter-clutch.glb')
print('STARTER_ARMATURE_AND_CLUTCH_GENERATED')

# Planetary carrier and gear set. Tooth profiles are manually constructed
# visual landmarks, not production gear proportions and not a working ratio.
carrier=[cylinder('starter.carrier.round_spider_plate',21,5,(0,0,0),steel,verts=96)]
# Three independent pins fixed to the spider carrier and a splined shaft.
for i in range(3):
 a=2*pi*i/3;x=14*cos(a);y=14*sin(a)
 carrier.append(cylinder('starter.carrier.planet_pin',3.5,13,(x,y,8),turned,verts=48))
carrier.append(lathe('starter.carrier.output_shaft',[(.1,-44),(6,-44),(6,-18),(8,-15),(8,-2),(.1,-2)],steel,n=80))
carrier.append(gear('starter.carrier.visual_splines',10,6.2,8,13,steel,center=(0,0,-26)))
group('starter_planet_carrier_28014_70020',carrier,'starter-planet-carrier.glb')
planet=gear('starter.planet_gear.through_bore',15,7,9.3,10,steel,bore=3.55)
group('starter_planet_gear_28255_70020',[planet],'starter-planet-gear.glb')
# Internal toothed geometry is an actual inward profile on a hollow ring.
def ring_gear(name,n,ri_min,ri_max,ro,length,m):
 vs=[];faces=[];K=n*6
 for z in [-length/2,length/2]:
  for outside in [False,True]:
   for k in range(K):
    a=2*pi*k/K
    r=ro if outside else [ri_max,ri_max,ri_min,ri_min,ri_max,ri_max][k%6]
    vs.append((r*cos(a),r*sin(a),z))
 for k in range(K):
  j=(k+1)%K
  for a,b in [(0,1),(1,3),(3,2),(2,0)]:faces.append((a*K+k,a*K+j,b*K+j,b*K+k))
 return mesh(name,vs,faces,m,False)
ring=[ring_gear('starter.planet_ring.actual_inner_teeth',42,20.5,23.1,29,15,iron)]
ring.append(lathe('starter.planet_ring.outer_support_lip',[(27,-9),(30,-9),(30,9),(27,9)],black,n=96))
group('starter_internal_gear_28256_70020',ring,'starter-ring-gear.glb')
# Center support / shock absorber, front and rear bearing sleeves. Visible
# cylindrical passages and flange are deliberately open; fit is estimated.
support=[lathe('starter.center_support.flanged_hollow_cup',[(7.9,-5),(13,-5),(13,4),(26,4),(30,7),(30,16),(27,16),(27,8),(7.9,8)],turned,n=96)]
support.append(lathe('starter.center_support.elastic_cushion',[(26,6),(29,6),(29,12),(26,12)],seal,n=96))
group('starter_center_support_28013_70020',support,'starter-center-support.glb')
bronze=mat('Sintered bronze bearing sleeve',(.63,.44,.19),.68,.42)
def bush(name,file,ri,ro,length,flange=False,m=bronze):
 prof=[(ri,-length/2),(ro,-length/2),(ro,length/2),(ri,length/2)]
 if flange:prof=[(ri,-length/2),(ro+2,-length/2),(ro+2,-length/2+1.4),(ro,-length/2+1.4),(ro,length/2),(ri,length/2)]
 group(name,[lathe(name+'.open_sleeve',prof,m,n=80)],file)
bush('starter_center_support_bearing_90099_10181','starter-center-bush.glb',6,8.8,11,True)
bush('starter_carrier_bushing_90099_10180','starter-carrier-bush.glb',3.5,5.4,9)
bush('starter_drive_housing_bearing_90099_10171','starter-drive-bush.glb',5.3,7.2,10)
bush('starter_flange_bearing_90099_10183','starter-rear-bush.glb',5,6.3,9,True)
# Fork lever with fork tips and actual pivot through hole, not an electrical model.
lever=block('starter.lever.fork_yoke',(0,0,-1),(28,21,7),cast,2.3)
cut(lever,cylinder('_clutch_collar_opening',10.3,16,(0,-4,-1),cast))
cut(lever,block('_open_fork_mouth',(0,-13,-1),(17,18,16),cast,1))
spine=block('starter.lever.link_arms',(0,25,2),(14,37,6),cast,2)
pivot=block('starter.lever.pivot_boss',(0,12,2),(24,14,15),cast,3.1)
cut(pivot,cylinder('_lever_pivot_bore',3.4,32,(0,12,2),cast,axis='X',verts=64))
tip=block('starter.lever.solenoid_link',(0,44,4),(15,12,9),cast,3)
cut(tip,cylinder('_lever_eye',2.8,18,(0,44,4),cast,axis='X',verts=48))
group('starter_pinion_lever_28113_16070',[lever,spine,pivot,tip],'starter-shift-lever.glb')
# Brush carrier: open disc, four guides with openings and insulating pads.
holder=[lathe('starter.brush_holder.open_stamped_plate',[(14.5,-2),(32,-2),(33,0),(33,2),(14.5,2)],steel,n=96)]
for i in range(4):
 a=i*pi/2;x=24*cos(a);y=24*sin(a)
 guide=block('starter.brush_holder.open_guide',(x,y,6),(16,13,12),iron,.8)
 cut(guide,block('_brush_channel',(x,y,6),(20,8.8,7.7),iron,.25))
 guide.rotation_euler.z=a;holder.append(guide)
 pad=block('starter.brush_holder.insulating_pad',(x,y,0.8),(20,18,2.8),plastic,1);pad.rotation_euler.z=a;holder.append(pad)
group('starter_brush_holder_28140_70020',holder,'starter-brush-holder.glb')
# Brush and braided conductor as a separate replaceable item; not a wiring pinout.
graphite=mat('Carbon graphite brush',(.115,.11,.10),.07,.67)
brush=[block('starter.brush.carbon_block',(0,0,0),(13.5,8,7),graphite,.35)]
for strand in range(6):
 a=2*pi*strand/6
 pts=[]
 for j in range(41):
  t=j/40;q=a+t*4*pi
  pts.append((6+t*17,.9*cos(q),1+8*sin(pi*t)+.9*sin(q)))
 brush.append(path('starter.brush.braided_copper_pigtail',pts,.42,copper))
terminal=lathe('starter.brush.terminal_lug',[(2.1,-.7),(4,-.7),(4,.7),(2.1,.7)],copper,n=48,centre=(23,0,1))
brush.append(terminal)
group('starter_replacement_brush_28142_70020',brush,'starter-brush.glb')
# Compression spring visual, four used in the sample carried assembly.
springpts=[]
for j in range(290):
 t=j/289;a=2*pi*6.3*t;springpts.append((3.6*cos(a),3.6*sin(a),-7+14*t))
group('starter_brush_spring_28143_70020',[path('starter.brush_spring.open_coil',springpts,.63,steel)],'starter-brush-spring.glb')

# Retainers, bearing shield, rear cover, seals and fasteners.
group('starter_pinion_stop_collar_28163_70020',[lathe('starter.pinion_stop.open_collar',[(5.65,-3),(9,-3),(10,-2),(10,2),(8.8,3),(5.65,3)],steel,n=80)],'starter-pinion-collar.glb')
# Split ring with real discontinuity.
group('starter_clutch_snap_ring_90096_90030',[path('starter.clutch.snap_ring' ,[(7*cos(.2+5.88*j/100),7*sin(.2+5.88*j/100),0) for j in range(101)],.8,steel)],'starter-snap-ring.glb')
group('starter_armature_plate_28177_70020',[lathe('starter.armature_plate.open_deep_dished_plate',[(6,-1.5),(11,-1.5),(19,-.3),(30,-.3),(31,1),(19,1.2),(11,2),(6,2)],turned,n=96)],'starter-armature-plate.glb')
group('starter_end_frame_cover_28199_46080',[lathe('starter.end_cover.hollow_press_cap',[(.12,-2),(9,-2),(11,-.6),(12,3),(12,12),(11,13),(9.5,12),(9.5,3),(8,1.5),(.12,1.5)],cast,n=80)],'starter-rear-cover.glb')
group('starter_yoke_oring_90099_14092',[path('starter.yoke.continuous_o_ring',[(35.7*cos(j*2*pi/160),35.7*sin(j*2*pi/160),0) for j in range(160)],1.15,seal,True)],'starter-yoke-oring.glb')
def bolt(name,file,r,len_,head_r,thr_len):
 objs=[cylinder(name+'.head',head_r,4,(0,0,2),zinc,verts=6),cylinder(name+'.shank',r,len_,(0,0,-len_/2),steel,verts=48)]
 objs.append(helix(name+'.visual_threads',r,r+.4,-len_+.8,-len_+thr_len,1.05,steel))
 group(name,objs,file)
bolt('starter_through_bolt_90099_04373','starter-through-bolt.glb',2.9,112,5.4,17)
bolt('starter_mount_bolt_91612_61045','starter-mount-bolt.glb',4.5,45,8.4,30)
bolt('starter_screw_90099_00270','starter-screw.glb',2.2,13,4.4,10)
nut=cylinder('starter.terminal_nut.open_hex',6.9,5.5,(0,0,0),zinc,verts=6)
cut(nut,cylinder('_terminal_nut_bore',3.6,12,(0,0,0),zinc,verts=64))
group('starter_terminal_nut_90179_08146',[nut],'starter-terminal-nut.glb')
print('STARTER_INTERNAL_COMPONENTS_GENERATED')
