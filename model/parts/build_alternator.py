"""Original educational EXZ10 5E-FE alternator geometry with visual estimates."""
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
# Toyota/DENSO 27060-11281, 101211-5970 label on EXZ10 removed unit.
# EPC 190359-B, early 2000 reference. Geometry and every unverified
# dimension, winding/slot and pulley groove count are visual estimates.
# Local Z (glTF Y) points to pulley. Front half rear face Z=-42,
# rear case local Z=0 mates to that face. All dimensions in approximate mm.
cast=mat('Satin cast aluminium',(.47,.48,.49),.7,.44)
mach=mat('Machined aluminium',(.63,.65,.66),.86,.24)
steel=mat('Dark steel pulley',(.15,.16,.18),.85,.29)
iron=mat('Laminated stator and rotor iron',(.23,.25,.27),.75,.39)
copper=mat('Varnished copper winding',(.76,.31,.09),.65,.32)
copperlight=mat('Copper slip ring',(.78,.45,.2),.86,.21)
plastic=mat('Dark glass-filled polymer',(.043,.047,.05),0,.55)
insulator=mat('Amber phenolic insulator',(.38,.17,.055),0,.48)
zinc=mat('Zinc plated fastener',(.58,.59,.58),.82,.32)
seal=mat('Black rubber dust seal',(.024,.027,.03),0,.67)
graphite=mat('Carbon brush graphite',(.085,.083,.08),.1,.7)
blue=mat('Blue DENSO-reference identification stripe',(.054,.16,.43),0,.48)
white=mat('White identification letters',(.82,.84,.84),0,.62)

# Open radial strip joining two rings: create actual through vents
# without subtracting arbitrary closed decorative slots from solid discs.
def radial_strip(name,profile,angle,width,m,segments=5):
 vs=[];fs=[]
 for r,z,thick in profile:
  for side in (-1,1):
   a=angle+side*width/2
   for dz in (-thick/2,thick/2):vs.append((r*cos(a),r*sin(a),z+dz))
 N=len(profile)
 for i in range(N-1):
  k=4*i; j=k+4
  fs.extend([(k,k+1,j+1,j),(k+2,j+2,j+3,k+3),(k,j,j+2,k+2),(k+1,k+3,j+3,j+1)])
 fs.extend([(0,2,3,1),(4*N-4,4*N-3,4*N-1,4*N-2)])
 return mesh(name,vs,fs,m,False)
def arc_band(name,ri,ro,za,zb,a0,a1,m,n=90):
 vs=[];fs=[]
 for r,z in [(ri,za),(ro,za),(ro,zb),(ri,zb)]:
  for j in range(n+1):
   a=a0+(a1-a0)*j/n;vs.append((r*cos(a),r*sin(a),z))
 q=n+1
 for k in range(4):
  for j in range(n):fs.append((k*q+j,k*q+j+1,((k+1)%4)*q+j+1,((k+1)%4)*q+j))
 fs.extend([(0,q,2*q,3*q),(n,3*q+n,2*q+n,q+n)])
 return mesh(name,vs,fs,m,True)
def radial_boss(name,angle,r,z,diam,height,material=cast,bore=4):
 x,y=r*cos(angle),r*sin(angle)
 o=cylinder(name,diam/2,height,(x,y,z),material,verts=64)
 if bore:cut(o,cylinder('_bore',bore,height+8,(x,y,z),material,verts=64))
 return o
# Front housing: outer band, ventilated cylindrical ribs, sloping
# face spokes and open bearing seat. Openings are actual voids.
front=[lathe('alternator.drive_frame.outer_seam_band',[(53,-42),(57.2,-42),(59,-39),(59,-28),(54,-28),(53,-31)],cast,n=112),
lathe('alternator.drive_frame.front_outer_ring',[(46,-1),(55,-1),(57,-4),(57,-12),(52,-13),(49,-7)],cast,n=112),
lathe('alternator.drive_frame.bearing_tower',[(17,-4),(23,-4),(23,11),(20,16),(17,16)],cast,n=96),
lathe('alternator.drive_frame.bearing_machined_seat',[(17,-2),(19,-2),(19,14),(17,14)],mach,n=96)]
for i in range(22):
 a=2*pi*i/22
 # open window between seam band and front ring.
 rib=block('alternator.drive_frame.side_vent_rib',(54.5*cos(a),54.5*sin(a),-20),(5.5,8.8,23),cast,1.5);rib.rotation_euler.z=a;front.append(rib)
for i in range(12):
 a=2*pi*i/12
 front.append(radial_strip('alternator.drive_frame.radial_face_spoke',[(19,12,4),(28,9,4),(40,4,4),(51,-3,5)],a,.27,cast))
# two opposed mounting ears and four tie bosses.
for angle,r in [(pi/2,63),(3*pi/2,65)]:
 x,y=r*cos(angle),r*sin(angle)
 ear=block('alternator.drive_frame.open_mounting_ear',(x,y,-20),(30,25,25),cast,6)
 cut(ear,cylinder('_mount_hole',5.3,34,(x,y,-20),cast,verts=64))
 front.append(ear)
 front.append(radial_strip('alternator.drive_frame.mounting_web',[(51,-20,22),(r-5,-20,22)],angle,.23,cast))
for i in range(4):
 a=pi/4+i*pi/2
 front.append(radial_boss('alternator.drive_frame.tie_bolt_socket',a,55,-28,13,24,bore=3.2))
group('alternator_drive_end_frame_27310_16270',front,'alternator-front-frame.glb')

# Rear frame with similar open side vents, more compact radial webs.
rear=[lathe('alternator.rear_frame.outer_seam_band',[(53,0),(59,0),(59,-12),(54,-12),(53,-7)],cast,n=112),
lathe('alternator.rear_frame.outer_back_ring',[(46,-37),(57,-37),(57,-31),(53,-26),(48,-28)],cast,n=112),
lathe('alternator.rear_frame.central_bearing_support',[(12,-39),(19,-39),(19,-30),(12,-30)],cast,n=96)]
for i in range(22):
 a=2*pi*i/22
 rib=block('alternator.rear_frame.open_side_rib',(54.5*cos(a),54.5*sin(a),-22),(5.5,8.8,25),cast,1.5);rib.rotation_euler.z=a;rear.append(rib)
for i in range(11):
 a=2*pi*i/11
 rear.append(radial_strip('alternator.rear_frame.radial_back_spoke',[(16,-35,5),(26,-34,5),(39,-34,4),(51,-34,5)],a,.30,cast))
for i in range(4):
 a=pi/4+i*pi/2
 rear.append(radial_boss('alternator.rear_frame.tie_bolt_socket',a,55,-5,13,13,bore=3.2))
group('alternator_rectifier_end_frame_27359_16270',rear,'alternator-rear-frame.glb')

# Pressed rear cover: rounded cup lip with perforated end sheet for cooling.
cover=lathe('alternator.rear_cover.stamped_outer_cup',[(54,0),(57,0),(57,-14),(54,-20),(50,-22),(48,-20),(53,-14),(54,-2)],cast,n=112)
disc=cylinder('alternator.rear_cover.vented_end_sheet',51,1.8,(0,0,-21),cast,verts=112)
for i in range(19):
 a=2*pi*i/19;x,y=40*cos(a),40*sin(a)
 hole=block('_cooling_slot',(x,y,-21),(15,5,8),cast,2.2);hole.rotation_euler.z=a;cut(disc,hole)
# Recess/opening for the oval plug, terminal post and small screw holes.
hole=block('_oval_connector_access',(-27,-13,-21),(25,17,10),cast,7);cut(disc,hole)
cut(disc,cylinder('_terminal_access',9,10,(34,-22,-21),cast,verts=72))
for a in [pi/4,pi*3/4,pi*5/4]:
 x,y=22*cos(a),22*sin(a);cut(disc,cylinder('_mounting_aperture',2.8,7,(x,y,-21),cast,verts=48))
cap=[cover,disc,block('alternator.rear_cover.raised_central_end_shield',(0,-6,-22),(22,34,3),cast,3)]
group('alternator_rear_end_cover_27039_55080',cap,'alternator-rear-cover.glb')

# Poly-V pulley approximation from the exact exterior photo; open axial bore.
profile=[(8,-11),(25,-11),(29,-10),(29,-7.12)]
for i in range(4):
 z=-7.12+i*3.56
 profile.extend([(29,z+.35),(26,z+1.05),(26,z+2.51),(29,z+3.21),(29,z+3.56)])
profile.extend([(29,10),(27.6,11),(8,11)])
pulley=[lathe('alternator.pulley.visual_poly_v_grooves',profile,steel,n=128),
lathe('alternator.pulley.machined_bore',[(8,-11),(12,-11),(12,11),(8,11)],mach,n=96)]
group('alternator_pulley_27411_11060',pulley,'alternator-pulley.glb')

# Rotor with interleaved tapered claw poles, field coil, shaft and two slip rings.
rot=[lathe('alternator.rotor.stepped_shaft',[(.1,-58),(6,-58),(6,-36),(8,-34),(8,37),(7.5,38),(7.5,76),(.1,76)],steel,n=96),
lathe('alternator.rotor.field_coil_copper',[(11,-18),(23,-18),(24,-15),(24,15),(23,18),(11,18)],copper,n=104)]
for j in range(12):
 z=-17+j*3;rot.append(lathe('alternator.rotor.coil_layer',[(23.7,z),(24.1,z+.4),(23.7,z+.8)],copperlight,n=96))
for side in [-1,1]:
 rot.append(lathe('alternator.rotor.claw_pole_end_disc',[(8,side*20),(33,side*20),(35,side*24),(34,side*27),(8,side*27)],iron,n=108))
 for i in range(6):
  a=2*pi*i/6+(pi/6 if side>0 else 0)
  # tapered pole tooth lies outside coil and alternates direction.
  vs=[]
  for z,r0,r1,w in [(side*25,24,34.6,.38),(-side*14,28,34,.12)]:
   for r in [r0,r1]:
    for sg in [-1,1]:
     q=a+sg*w/2;vs.append((r*cos(q),r*sin(q),z))
  fs=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(1,5,7,3),(3,7,6,2),(2,6,4,0)]
  rot.append(mesh('alternator.rotor.interleaved_claw',vs,fs,iron,False))
 # internal cooling fan on each rotor end (visual blades integral with rotor).
 rot.append(lathe('alternator.rotor.fan_disc',[(8,side*28),(33,side*28),(33,side*29.5),(8,side*29.5)],steel,n=96))
 for i in range(8):
  a=2*pi*i/8
  rot.append(radial_strip('alternator.rotor.angled_fan_blade',[(20,side*30,4),(33,side*34,6),(35,side*33,4)],a,.12,steel))
# two copper rings not a segmented DC commutator.
rot.append(lathe('alternator.rotor.slip_ring_insulator',[(6,-49),(10,-49),(10,-36),(6,-36)],insulator,n=80))
for z in [-47,-40]:
 rot.append(lathe('alternator.rotor.continuous_slip_ring',[(9.8,z-2),(11,z-2),(11,z+2),(9.8,z+2)],copperlight,n=96))
group('alternator_rotor_27330_76030',rot,'alternator-rotor.glb')

# Stator physically modeled separately despite not separately itemized in EPC.
# Annular core, genuine inward radial teeth and multiple winding bundles.
stator=[lathe('alternator.stator.open_laminated_core',[(45,-22),(53,-22),(53,22),(45,22)],iron,n=144)]
for z in range(-20,22,2):
 stator.append(lathe('alternator.stator.lamination_seam',[(51.8,z),(53.05,z),(53.05,z+.25),(51.8,z+.25)],steel,n=96))
for i in range(36):
 a=2*pi*i/36
 stator.append(radial_strip('alternator.stator.internal_tooth',[(38,0,44),(45,0,44)],a,.088,iron))
 # Longitudinal conductors in slots with visible looped end turns.
 for j in range(3):
  rr=42.5+j*.85
  pts=[]
  for k in range(9):
   t=k/8;q=a-.04+t*.07;pts.append((rr*cos(q),rr*sin(q),-24-3.5*sin(pi*t)))
  pts.extend([(rr*cos(a+.03),rr*sin(a+.03),z) for z in [-18,0,18,24]])
  for k in range(9):
   t=k/8;q=a+.03-t*.07;pts.append((rr*cos(q),rr*sin(q),24+3.5*sin(pi*t)))
  pts.extend([(rr*cos(a-.04),rr*sin(a-.04),z) for z in [18,0,-18]])
  stator.append(path('alternator.stator.visual_copper_loop',pts,.57,copper,True))
group('alternator_stator_physical_subcomponent_unassigned',stator,'alternator-stator.glb')
print('ALTERNATOR_MAJOR_COMPONENTS_GENERATED')

# Conductive/insulating internal parts: recognizable construction only;
# diode count, circuit polarity, control connector pinout are not verified.
rect=[arc_band('alternator.rectifier.positive_plate',24,46,-4,-1,-1.25,1.25,mach),arc_band('alternator.rectifier.negative_plate',24,46,1,4,-1.25,1.25,cast),
arc_band('alternator.rectifier.insulating_separation',23,46,-1,1,-1.25,1.25,plastic)]
for i in range(6):
 a=-1.02+i*.408;r=34;x,y=r*cos(a),r*sin(a)
 rect.append(cylinder('alternator.rectifier.diode_visual_case',5.1,3.2,(x,y,5.5),steel,verts=48))
 rect.append(cylinder('alternator.rectifier.diode_visual_pin',1.4,7,(x,y,8.6),copperlight,verts=32))
for i in range(9):
 a=-1.2+i*.3;r=45;x,y=r*cos(a),r*sin(a)
 o=block('alternator.rectifier.cooling_fin',(x,y,7),(5,3,9),mach,.6);o.rotation_euler.z=a;rect.append(o)
rect.append(cylinder('alternator.rectifier.terminal_stud',3.2,23,(34,22,11),copperlight,verts=60))
rect.append(lathe('alternator.rectifier.terminal_stud_washer',[(3.2,3),(7,3),(7,5),(3.2,5)],zinc,n=80,centre=(34,22,0)))
group('alternator_rectifier_holder_27357_55080',rect,'alternator-rectifier.glb')
reg=[arc_band('alternator.regulator.curved_heatsink',21,43,-2,1,1.31,3.88,mach),arc_band('alternator.regulator.moulded_module',24,43,1,9,1.36,3.78,plastic)]
for a in [1.52,3.63]:
 x,y=37*cos(a),37*sin(a);reg.append(radial_boss('alternator.regulator.mounting_eye',a,37,0,10,4,bore=2.5))
for i in range(6):
 a=1.55+i*.34;r=42;x,y=r*cos(a),r*sin(a);o=block('alternator.regulator.heat_rib',(x,y,8),(4,3,7),cast,.65);o.rotation_euler.z=a;reg.append(o)
# Approximate oval electrical connector face has actual recessed cavity.
conn=block('alternator.regulator.oval_connector_shell',(-27,13,8),(26,18,17),plastic,6)
cut(conn,block('_oval_connector_recess',(-27,13,14),(18,11,13),plastic,4));reg.append(conn)
reg.append(block('alternator.regulator.connector_latch',(-27,22,10),(12,4,6),plastic,1))
group('alternator_voltage_regulator_27700_74030',reg,'alternator-regulator.glb')
# Brush holder contains open slip ring access and two actual brush channels.
holder=block('alternator.brush_holder.moulded_carrier',(0,13,0),(31,24,16),plastic,4)
cut(holder,cylinder('_slip_ring_access',11.4,24,(0,0,0),plastic,verts=80))
for z in [-4,4]:
 cut(holder,block('_brush_open_channel',(0,12,z),(6.1,25,7.2),plastic,.5))
hold=[holder]
for x in [-14,14]:
 ear=block('alternator.brush_holder.mount_tab',(x,19,-4),(12,12,5),plastic,2)
 cut(ear,cylinder('_mounting_bore',2.4,13,(x,19,-4),plastic,verts=48));hold.append(ear)
group('alternator_brush_holder_27370_75060',hold,'alternator-brush-holder.glb')
brush=[block('alternator.brush.carbon_contact',(0,0,0),(5.8,13,6.5),graphite,.25)]
for i in range(5):
 a=i*2*pi/5;pts=[]
 for j in range(41):
  t=j/40;theta=a+t*6*pi;pts.append((.55*cos(theta),6+t*11,.55*sin(theta)+3*sin(pi*t)))
 brush.append(path('alternator.brush.flexible_copper_braid',pts,.25,copper))
group('alternator_brush_physical_subpart_unassigned',brush,'alternator-brush.glb')
pts=[]
for i in range(260):
 t=i/259;a=t*2*pi*6;pts.append((2.4*cos(a),2.4*sin(a),-5+10*t))
group('alternator_brush_spring_subpart_unassigned',[path('alternator.brush_spring.open_helix',pts,.40,steel)],'alternator-brush-spring.glb')
brcov=lathe('alternator.brush_cover.hollow_dust_rim',[(10,-2),(14,-2),(14,5),(12,7),(10,7)],plastic,n=80)
# Open U sector (not a closed cap over the shaft).
cut(brcov,block('_brush_carrier_clearance',(0,12,2),(18,18,15),plastic,2))
group('alternator_brush_cover_27388_42010',[brcov],'alternator-brush-cover.glb')

# Ball bearing geometry uses independent inner/outer rings and captured balls,
# dimensions intentionally selected for the educational axial model only.
def rolling_bearing(root,file,ri,bi,bo,ro,w,balls):
 objs=[lathe(root+'.inner_race',[(ri,-w/2),(bi,-w/2),(bi+.7,-2),(bi+.7,2),(bi,w/2),(ri,w/2)],steel,n=96),
 lathe(root+'.outer_race',[(bo,-w/2),(ro,-w/2),(ro,w/2),(bo,w/2),(bo-.7,2),(bo-.7,-2)],steel,n=96)]
 rr=(bi+bo)/2;ballr=(bo-bi)/2+.1
 for i in range(balls):
  a=2*pi*i/balls
  bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=ballr*S,location=mm((rr*cos(a),rr*sin(a),0)))
  o=bpy.context.object;o.name=root+'.bearing_ball';o.data.materials.append(mach)
  for p in o.data.polygons:p.use_smooth=True
  objs.append(o)
 for z in [-w*.41,w*.41]:
  objs.append(lathe(root+'.visual_ball_retainer',[(bi,z-.35),(bo,z-.35),(bo,z+.35),(bi,z+.35)],zinc,n=96))
 group(root,objs,file)
rolling_bearing('alternator_drive_end_bearing_90099_10192','alternator-front-bearing.glb',8,10.8,14.3,17,12,9)
rolling_bearing('alternator_rotor_rear_bearing_90099_10140','alternator-rear-bearing.glb',6,8,10,12,8,8)
ret=lathe('alternator.bearing_retainer.open_plate',[(8.5,-.8),(21,-.8),(22,0),(21,.8),(8.5,.8)],mach,n=96)
for a in [0,pi/2,pi,pi*1.5]:
 x,y=18.5*cos(a),18.5*sin(a);cut(ret,cylinder('_retainer_screw_hole',2.2,8,(x,y,0),steel,verts=48))
group('alternator_bearing_retainer_27312_42010',[ret],'alternator-bearing-retainer.glb')
group('alternator_bearing_cover_27443_63020',[lathe('alternator.bearing_cover.open_shield',[(6,-.7),(12,-.7),(12.6,0),(12,.7),(6,.7)],steel,n=80)],'alternator-bearing-cover.glb')

# Additional physical small components from reviewed diagram.
group('alternator_plate_seal_27064_42010',[lathe('alternator.plate_seal.open_insulating_ring',[(10,-2),(13,-2),(15,0),(13,2),(10,2)],seal,n=80)],'alternator-plate-seal.glb')
term=block('alternator.terminal_plate.stamped_clip',(0,0,0),(15,8,2),zinc,1)
cut(term,cylinder('_terminal_eye',3.3,8,(3,0,0),zinc,verts=48))
group('alternator_terminal_plate_27365_55080',[term],'alternator-terminal-plate.glb')
group('alternator_terminal_insulator_27387_42021',[lathe('alternator.terminal_insulator.open_stepped_body',[(3.4,-7),(7,-7),(7,-1),(12,-1),(12,2),(9,3),(9,7),(3.4,7)],plastic,n=80)],'alternator-terminal-insulator.glb')
group('alternator_terminal_insulator_27389_42010',[lathe('alternator.terminal_separation_sleeve',[(2,-3),(4.2,-3),(5.7,-1),(5.7,1),(4.2,3),(2,3)],insulator,n=64)],'alternator-terminal-sleeve.glb')
group('alternator_washer_27384_50030',[lathe('alternator.shaft_washer.open_ring',[(7,-1),(13,-1),(13,1),(7,1)],zinc,n=88)],'alternator-shaft-washer.glb')
# Hardware: appearance visual only; identities/roles from figure,
# never engineer dimensions or tighten to an assumed specification.
def bolt(root,file,r,length,head,thread,washer=False):
 objs=[cylinder(root+'.head',head,3.8,(0,0,1.9),zinc,verts=6),cylinder(root+'.shank',r,length,(0,0,-length/2),steel,verts=48)]
 objs.append(helix(root+'.visual_thread',r,r+.35,-length+.7,-length+thread,1.1,steel))
 if washer:objs.append(lathe(root+'.captive_washer',[(r+.35,-.6),(head+.6,-.6),(head+.6,.5),(r+.35,.5)],zinc,n=64))
 group(root,objs,file)
bolt('alternator_screw_90099_00195','alternator-bearing-screw.glb',1.85,10,3.6,7)
bolt('alternator_screw_90099_00197','alternator-regulator-screw.glb',1.9,12,3.8,9)
bolt('alternator_screw_90099_00243','alternator-terminal-screw.glb',2,12,4.4,9,True)
bolt('alternator_screw_90099_00246','alternator-cover-screw.glb',2,10,4.1,7,True)
bolt('alternator_bolt_90099_04966','alternator-through-bolt.glb',2.8,68,5.8,18)
bolt('alternator_mount_bolt_90105_10102','alternator-mount-bolt.glb',4.5,62,8.3,25,True)
bolt('alternator_screw_93319_14025','alternator-rectifier-screw.glb',2.1,13,4.3,10,True)
def nut(root,file,ri,hexr,w,flange=False):
 o=cylinder(root+'.open_hex',hexr,w,(0,0,0),zinc,verts=6)
 cut(o,cylinder('_nut_bore',ri,w+5,(0,0,0),zinc,verts=64))
 objs=[o]
 if flange:objs.append(lathe(root+'.flange',[(ri,-w/2),(hexr,-w/2),(hexr,-w/2+1.3),(ri,-w/2+1.3)],zinc,n=80))
 group(root,objs,file)
nut('alternator_pulley_nut_90099_05171','alternator-pulley-nut.glb',7.6,12,8)
nut('alternator_terminal_flange_nut_94150_80600','alternator-terminal-nut.glb',3.4,6.8,5.4,True)
nut('alternator_terminal_cover_nut_90099_05172','alternator-cover-nut.glb',2.3,5.1,4)
nut('alternator_terminal_post_nut_90099_05119','alternator-post-nut.glb',3.4,6.5,5)
nut('alternator_mount_nut_90179_10016','alternator-mount-nut.glb',4.5,8.3,6)
print('ALTERNATOR_ALL_COMPONENTS_GENERATED')
