"""Original educational EXZ10 5E-FE oil pump geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('OILPUMP_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Visual oil pump for Toyota Raum 5E-FE, based on EPC 15100 and manual
# pp. 49-50. Gerotor lobes, passages, diameters, bolt holes, materials and
# mounting are approximate, NOT functional or factory geometry.
cast=mat('Grey cast aluminium oil pump',(.45,.47,.49),.7,.39)
mach=mat('Machined aluminium surfaces',(.61,.64,.66),.84,.27)
steel=mat('Hardened pump steel',(.39,.42,.45),.86,.31)
polished=mat('Polished steel pump surfaces',(.65,.67,.69),.88,.2)
dark=mat('Sintered dark steel',(.22,.24,.26),.78,.39)
rubber=mat('Oil resistant sealing ring',(.025,.034,.031),.07,.62)
zinc=mat('Plated fastener',(.58,.61,.63),.8,.33)
poly=mat('Sensor polymer',(.045,.052,.06),.02,.58)
copper=mat('Sensor connector terminal brass',(.65,.48,.19),.72,.3)
# Datum is the crank axis at X=0; rotor shaft centre is the separate oil
# drive wheel of the timing assembly at glTF Y=.035, Z=.087669.
H=87.66876813167855; Y=-H; Z=35.0
def join(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Union casting','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def prism(name,outline,x0,x1,m):
 # outline uses front-view (glTF horizontal, vertical) mm.
 n=len(outline);v=[(x,-h,z) for x in [x0,x1] for h,z in outline]
 f=[tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
 o=mesh(name,v,f,m,False);bpy.context.view_layer.objects.active=o
 b=o.modifiers.new('Foundry edge fillet','BEVEL');b.width=.0015;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name);return o
outline=[(-44,-38),(-54,-8),(-42,25),(-33,59),(-18,91),(4,99),(26,74),(45,69),(73,83),(105,81),(127,60),(133,35),(121,5),(98,-18),(72,-27),(45,-22),(19,-43)]
body=prism('oilpump.casting.hollow_irregular_body',outline,-43,-22,cast)
# Rotor pocket opens on the rear side, actual crank-through and shaft bores.
cut(body,cylinder('_crankshaft_passage',26.2,55,(-33,0,0),cast,axis='X',verts=112))
cut(body,cylinder('_outer_gerotor_cavity',31.7,17,(-42,Y-1.4,Z),cast,axis='X',verts=112))
cut(body,cylinder('_drive_shaft_passage',8.3,50,(-33,Y,Z),cast,axis='X',verts=80))
# Two oil galleries visible from the rear as linked slots without functional
# oil flow claim. Round drilled paths and a real relief valve passage.
for h,v in [(48,25),(58,-5),(32,-10)]:
 cut(body,cylinder('_oil_transfer_opening',5.8,30,(-37,-h,v),cast,axis='X',verts=64))
cut(body,cylinder('_relief_valve_bore',5.8,40,(-32,-115,-2),cast,axis='Z',verts=64))
mounts=[(-42,-12),(-23,76),(8,86),(44,61),(110,67),(122,19),(68,-19),(9,-35)]
for h,z in mounts:cut(body,cylinder('_body_mount_hole',3.6,40,(-32,-h,z),cast,axis='X',verts=56))
objs=[body]
# Machined nose bosses with openings; seal ring is a separate existing model.
objs.append(lathe('oilpump.casting.crank_seal_machined_boss',[(26.2,-22),(33,-22),(33,-17),(26.2,-17)],mach,n=112,axis='X'))
objs.append(lathe('oilpump.casting.pump_shaft_open_boss',[(8.3,-22),(18,-22),(18,-16),(8.3,-16)],mach,n=96,centre=(0,Y,Z),axis='X'))
for h,z in mounts:
 objs.append(lathe('oilpump.casting.open_bolt_boss',[(3.6,-23),(8,-23),(8,-18),(3.6,-18)],mach,n=64,centre=(0,-h,z),axis='X'))
# Ribs on cast support arms, kept clear of the through openings.
for h,z,angle in [(-28,35,.25),(-20,58,-.2),(40,54,.9),(48,-10,-.6),(87,66,0)]:
 o=block('oilpump.casting.external_rib',(-19,-h,z),(5,7,28),cast,2);o.rotation_euler.x=angle;objs.append(o)
# Relief-valve bore cylinder surrounds the through drilled opening.
boss=lathe('oilpump.casting.relief_bore_open_boss',[(5.8,-36),(9.3,-36),(9.3,12),(5.8,12)],cast,n=72,centre=(-32,-115,0))
objs.append(boss)
group('oil_pump_15100_11110_casting',[*objs],'oilpump-housing.glb')
# Actual closed-ring outer rotor with five inward lobes and independent
# four-lobed inner rotor, illustrative gerotor shape and eccentric centre.
def lobed_disc(name,nlobes,base,amp,width,m,hole_square=False):
 n=180;v=[];f=[]
 for x in [-width/2,width/2]:
  for j in range(n):
   a=math.tau*j/n;r=base+amp*cos(nlobes*a);v.append((x,r*cos(a),r*sin(a)))
 for j in range(n):f.append((j,(j+1)%n,(j+1)%n+n,j+n))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]);o=mesh(name,v,f,m)
 if hole_square:cut(o,block('_square_drive_bore',(0,0,0),(width+6,11.5,11.5),m,.7))
 return o
inner=lobed_disc('oilpump.inner_rotor.four_rounded_lobes',4,17.6,3.6,10,polished,True)
group('inner_gerotor_physical_component_15102_11080',[inner],'oilpump-rotor-inner.glb')
n=200;v=[];f=[]
for bank in range(4):
 x=-5 if bank<2 else 5
 for j in range(n):
  a=j*math.tau/n;r=(25.0+2.25*cos(5*a)) if bank in [0,3] else 31.0
  v.append((x,r*cos(a),r*sin(a)))
for i in range(4):
 for j in range(n):f.append((i*n+j,i*n+(j+1)%n,((i+1)%4)*n+(j+1)%n,((i+1)%4)*n+j))
outer=mesh('oilpump.outer_rotor.five_lobed_open_bore',v,f,steel)
group('outer_gerotor_physical_component_15102_11080',[outer],'oilpump-rotor-outer.glb')
# Rear cover of the gerotor chamber; no additional part number asserted.
plate=cylinder('oilpump.rear_cover.machined_plate',36,4,(0,0,0),mach,axis='X',verts=128)
for a in [pi/6,pi*5/6,pi*1.5]:
 cut(plate,cylinder('_rear_cover_screw_bore',2.7,10,(0,32.5*cos(a),32.5*sin(a)),mach,axis='X',verts=48))
group('oilpump_rear_cover_physical_component',[plate],'oilpump-rear-cover.glb')
# Shaft is a stepped journal and keyed/square rotor drive. Axis X.
shaft=[lathe('oilpump.drive_shaft.polished_journal',[(.1,-14),(7.9,-14),(7.9,15),(8.1,18),(8.1,35),(6.1,35),(6.1,47),(.1,47)],polished,n=96,axis='X')]
shaft.append(block('oilpump.drive_shaft.square_rotor_drive',(-15,0,0),(12,10.8,10.8),steel,.5))
shaft.append(block('oilpump.drive_shaft.key_flat_visual',(29,0,6.8),(20,8,3),steel,.4))
group('oilpump_drive_shaft_physical_component',[*shaft],'oilpump-shaft.glb')
def ring(root,file,r,wire,axis='X'):
 pts=[]
 for j in range(144):
  a=j*math.tau/144;u,v=r*cos(a),r*sin(a);pts.append((0,u,v) if axis=='X' else (u,v,0))
 o=path(root+'.closed_ring',pts,wire,rubber,True);group(root,[o],file)
ring('oilpump_cover_o_ring_90301_62006','oilpump-cover-oring.glb',32.2,1.6)
ring('oil_strainer_o_ring_96721_24015','oilpump-strainer-oring.glb',12.0,1.5,'Z')
drive_seal=lathe('oilpump.drive_seal_90029_21020.open_double_lip',[(8.0,-3),(14,-3),(15,-2),(15,2),(14,3),(8.1,3),(9.1,0),(8.0,-1)],rubber,n=104,axis='X')
group('oilpump_shaft_seal_90029_21020',[drive_seal],'oilpump-shaft-seal.glb')
pin=lathe('oilpump.ring_dowel_90253_09001.open_bore',[(3.2,-6),(4.5,-6),(4.5,6),(3.2,6)],zinc,n=80,axis='X')
group('oilpump_ring_dowel_90253_09001',[pin],'oilpump-ring-dowel.glb')
# Pressure relief regulator: cup plunger, open coil, seat and retaining ring.
plunger=lathe('oilpump.relief_valve.hollow_stepped_plunger',[(.1,0),(5.3,0),(5.3,3),(4.5,4),(4.5,14),(5.5,15),(5.5,19),(3.3,19),(3.3,6),(.1,6)],polished,n=96)
group('oilpump_relief_plunger_15310_10010_subcomponent',[plunger],'oilpump-relief-plunger.glb')
pts=[(3.9*cos(t*math.tau*8),3.9*sin(t*math.tau*8),.9+24*t) for t in [j/350 for j in range(351)]]
spring=path('oilpump.relief_spring.open_helix',pts,.85,steel)
group('oilpump_relief_spring_15310_10010_subcomponent',[spring],'oilpump-relief-spring.glb')
ret=lathe('oilpump.relief_spring_seat.open_stepped_cup',[(2.3,0),(5.4,0),(5.4,2.5),(4.4,3.7),(2.3,3.7)],steel,n=80)
group('oilpump_relief_spring_seat_15310_10010_subcomponent',[ret],'oilpump-relief-seat.glb')
pts=[(5.1*cos(.22+(math.tau-.44)*j/112),5.1*sin(.22+(math.tau-.44)*j/112),0) for j in range(113)]
clip=path('oilpump.relief_circlip.open_c_ring',pts,.65,steel)
group('oilpump_relief_circlip_15310_10010_subcomponent',[clip],'oilpump-relief-clip.glb')
# Pickup strainer is one welded service part. Detailed tube, bowl and screen
# are separable educational physical subcomponents, identical EPC reference.
def elliptical_tube(name,points,ro,ri,n=72,m=steel):
 v=[];f=[]
 for j,p in enumerate(points):
  p=Vector(p);t=(Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)])).normalized()
  a=Vector((0,1,0));a=(a-t*a.dot(t)).normalized()
  if a.length<.1:a=Vector((1,0,0));a=(a-t*a.dot(t)).normalized()
  b=t.cross(a)
  for r in [ro,ri]:
   for k in range(n):
    angle=k*math.tau/n;v.append(tuple(p+r*(cos(angle)*a+sin(angle)*b)))
 for j in range(len(points)-1):
  for bank in range(2):
   for k in range(n):
    a=j*2*n+bank*n+k;b=j*2*n+bank*n+(k+1)%n;f.append((a,b,b+2*n,a+2*n))
 for j in [0,len(points)-1]:
  for k in range(n):
   a=j*2*n+k;b=j*2*n+(k+1)%n;f.append((a,b,b+n,a+n))
 return mesh(name,v,f,m)
# tube datum at flange (Z=0); enters sump toward negative X and Z.
pts=[(0,0,0),(0,0,-14),(-4,0,-25),(-17,0,-41),(-43,0,-55),(-68,0,-60),(-78,0,-70)]
tube=elliptical_tube('oilpump.pickup_tube.open_bent_pipe',pts,9,6.5,m=steel)
flange=block('oilpump.pickup_tube.two_bolt_flange',(0,0,0),(34,20,4),mach,3)
cut(flange,cylinder('_pickup_tube_bore',6.6,14,(0,0,0),mach,verts=64))
for x in [-12.5,12.5]:cut(flange,cylinder('_pickup_flange_bolt_bore',3.2,14,(x,0,0),mach,verts=48))
group('oil_strainer_15104_11180_tube_and_flange',[tube,flange],'oilpump-strainer-tube.glb')
# Pressed cup with hollow pocket and inlet neck, open bottom.
bowl=lathe('oilpump.pickup_cup.hollow_pressed_shell',[(31,0),(31,4),(28,10),(17,16),(9,18),(6.6,18),(6.6,14),(15,12),(25,6),(28,3),(28,0)],steel,n=128)
# Real oval/round perforated screen mesh: wires clipped at perimeter.
group('oil_strainer_15104_11180_cup_physical',[bowl],'oilpump-strainer-cup.glb')
rim=lathe('oilpump.pickup_screen.open_peripheral_rim',[(27.5,-.5),(31,-.5),(31,1),(27.5,1)],steel,n=120)
wires=[rim]
for i in range(-13,14):
 u=i*2;end=sqrt(max(0,27.5**2-u*u))
 wires.append(path('oilpump.pickup_screen.woven_wire_x',[(u,-end,0),(u,end,0)],.27,polished))
 wires.append(path('oilpump.pickup_screen.woven_wire_y',[(-end,u,.45),(end,u,.45)],.27,polished))
group('oil_strainer_15104_11180_screen_physical',wires,'oilpump-strainer-screen.glb')
# Crank position sensor: cylindrical probe, shoulder and ear, hollow
# electrical socket with terminals; no electrical/pinout representation.
sensor=[lathe('crank_sensor.probe_and_body',[(.05,-27),(5.8,-27),(6.3,-25),(6.3,-5),(7.6,-2),(10,-2),(10,7),(7.5,10),(.05,10)],poly,n=92)]
ear=block('crank_sensor.mounting_ear',(13,0,1),(22,15,5),poly,4);cut(ear,cylinder('_sensor_mount_bore',3.5,15,(18,0,1),poly,verts=56));sensor.append(ear)
socket=block('crank_sensor.hollow_connector',(0,0,13),(20,15,16),poly,2.5);cut(socket,block('_connector_socket_void',(0,0,18),(14,10,11),poly,1.4));sensor.append(socket)
for x in [-3,3]:sensor.append(block('crank_sensor.visual_connector_pin',(x,0,16),(1.7,2.4,9),copper,.3))
group('crank_position_sensor_90919_05018',[*sensor],'oilpump-crank-sensor.glb')
# Fasteners are separate individual objects. Nominal visual dimensions are
# not verified; no torque or actual repair instruction is asserted.
def bolt(root,file,r,L,head,w,thread):
 parts=[cylinder(root+'.hex_head',head,w,(0,0,w/2),zinc,verts=6),cylinder(root+'.shaft',r,L,(0,0,-L/2),steel,verts=64),helix(root+'.illustrative_thread',r,r+.35,-L+.4,-L+thread,1.0,steel)]
 group(root,parts,file)
bolt('oilpump_body_bolt_90119_06084_visual','oilpump-body-bolt.glb',2.8,30,5.8,4.2,17)
bolt('oilpump_cover_screw_physical','oilpump-cover-screw.glb',2.3,13,4.1,3.0,10)
bolt('oilpump_sensor_mount_bolt_90105_06011_visual','oilpump-sensor-bolt.glb',2.8,14,5.5,4,11)
bolt('oilpump_strainer_bolt_91511_60622_visual','oilpump-strainer-bolt.glb',2.8,20,5.6,4,15)
nut=cylinder('oilpump.drive_pulley_nut.hex_body',8,7,(0,0,3.5),zinc,verts=6);cut(nut,cylinder('_nut_bore',4.7,15,(0,0,3.5),zinc,verts=72))
group('oilpump_pulley_nut_90179_09004',[nut],'oilpump-pulley-nut.glb')
print('OILPUMP_ALL_COMPONENTS_GENERATED',flush=True)
