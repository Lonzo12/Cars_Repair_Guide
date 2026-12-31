"""Original illustrative Toyota Raum EXZ10 ABS modulator components."""
import bpy, math, bmesh, os, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=Path(os.environ.get('ABS_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 bpy.context.view_layer.objects.active=e
 selected=os.environ.get('ABS_ONLY','').split(',')
 if selected==[''] or file in selected:bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
 return e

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




# Local X points from firewall to the front of the car; Blender Z up.
cast=mat('Die-cast aluminium master cylinder',(.49,.52,.54),.76,.38)
mach=mat('Machined steel internal piston',(.62,.66,.69),.9,.25)
steel=mat('Zinc-plated fastener steel',(.58,.62,.65),.78,.35)
paint=mat('Black textured e-coated booster steel',(.052,.062,.073),.69,.4)
rub=mat('Black brake-fluid-compatible elastomer illustration',(.027,.031,.035),.03,.72)
spring=mat('Dark spring steel',(.26,.27,.3),.85,.38)
paper=mat('Grey fibre gasket',(.35,.33,.29),0,.85)
nylon=mat('Ivory translucent reservoir polymer',(.78,.76,.6),.0,.3)
p=nylon.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.78
nylon.diffuse_color=(.78,.76,.6,.78)
strainer=mat('White reservoir strainer polymer',(.84,.85,.78),.02,.5)
black=mat('Black molded electrical connector and cap',(.034,.037,.044),.02,.6)
gold=mat('Brass electrical terminals',(.67,.48,.19),.75,.32)
def save(n,objs):return group('abs_modulator_'+n.replace('-','_')+'_physical',objs,'abs-modulator-'+n+'.glb')
def cyl(n,r,d,p,m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m,axis='X',centre=(0,0,0),N=96):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=N,axis=axis,centre=centre)
def plate_yz(n,x0,x1,pts,m):
 N=len(pts);vs=[(x,y,z) for x in (x0,x1) for y,z in pts];fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return mesh(n,vs,fs,m,False)
def rounded(n,c,d,m,b=2):return block(n,c,d,m,b)
def coil_x(n,start,end,R,wire,turns,m=spring):
 pts=[]
 for j in range(361):
  t=j/360;a=math.tau*turns*t;pts.append((start+(end-start)*t,R*cos(a),R*sin(a)))
 return path(n,pts,wire,m)
def fastener(n,r,L,m=steel,head=1.6):
 return [cyl(n+'.shank',r*.82,L,(0,0,-L/2),m),cyl(n+'.integral_flange',r*1.6,1.5,(0,0,.75),m),cyl(n+'.hex',r*head,4,(0,0,3),m,N=6),helix(n+'.visual_thread',r*.82,r,-L+.5,-2,1.25,m)]
def nut(n,r,R,h):
 o=cyl(n+'.hex_body',R,h,(0,0,0),steel,N=6);cut(o,cyl('_through_thread',r,h+4,(0,0,0),mach));return [o]
def radial_gasket(n,x0,x1,shape,inner,holes,m):
 o=plate_yz(n,x0,x1,shape,m)
 cut(o,cyl('_central_through_opening',inner,x1-x0+8,((x0+x1)/2,0,0),steel,'X'))
 for y,z,r in holes:cut(o,cyl('_fastener_through_hole',r,x1-x0+8,((x0+x1)/2,y,z),steel,'X',56))
 return o
# ABS actuator 44050-46040: manual p133 shows six upper tube connections,
# cylindrical motor on one side, two 6-pin sockets, separate mounting
# bracket. The internal configuration is representative, NOT factory CAD.
alu=mat('Cast machined aluminum ABS hydraulic block',(.48,.51,.55),.75,.37)
motor=mat('ABS motor press formed zinc steel',(.29,.32,.35),.76,.41)
cu=mat('Copper motor winding',(.68,.29,.10),.72,.34)
mag=mat('Dark ceramic permanent magnet',(.14,.15,.17),.35,.46)
pcb=mat('Dark green electronics substrate',(.035,.19,.105),.1,.52)
carbon=mat('Dark carbon brush',(.08,.085,.09),.1,.7)
# Central rectangular casting 2x3 top fittings and representative internal
# slots for solenoid cartridges. Blind bores are real, not drawn textures.
body=rounded('abs.integral_aluminum_hydraulic_block',(0,0,0),(80,72,78),alu,3)
for x in (-22,0,22):
 for y in (-21,21):
  cut(body,cyl('_top_flared_port_socket',4.7,15,(x,y,36),mach,'Z',64))
for y in (-20,20):
 for z in (-24,0,24):
  cut(body,cyl('_solenoid_axial_bore',6.5,30,(-33,y,z),mach,'X',64))
# Drive cavity and two representative radial pumping bores.
cut(body,cyl('_motor_eccentric_recess',12,25,(34,0,0),mach,'X',96))
for y in (-22,22):cut(body,cyl('_pump_cartridge_radial_bore',5.7,19,(28,y,0),mach,'Y'))
for y,z in [(-29,-28),(-29,28),(29,-28),(29,28)]:
 cut(body,cyl('_cover_attachment_bore',2.8,14,(-36,y,z),mach,'X'))
for x,y in [(-25,-23),(25,-23),(0,25)]:cut(body,cyl('_mounting_thread_blind_bore',3.1,13,(x,y,-37),mach,'Z'))
for y in (-34,34):cut(body,cyl('_motor_bolt_blind_bore',3.1,15,(38,y,0),mach,'X'))
cut(body,cyl('_bleeder_side_port',3.8,18,(0,-35,24),mach,'Y'))
save('block',[body])
# Sealed solenoid bank (six separate cartridges), not asserted to match a
# particular Denso internal hydraulic route; preserve ports and cavities.
sleeve=lathe('abs.solenoid.open_valve_sleeve',[(2.1,-12),(5,-12),(6,-9),(6,8),(6.3,11),(2.1,11)],mach,n=96,axis='X')
for a in (0,pi/2):
 q=cyl('_valve_radial_passage',1.3,16,(3,0,0),mach,'Y',48);q.rotation_euler.x+=a;cut(sleeve,q)
save('valve-sleeve',[sleeve])
bob=lathe('abs.solenoid.molded_coil_bobbin',[(6.2,-9),(9,-9),(9,-7),(7.2,-7),(7.2,7),(9,7),(9,9),(6.2,9)],black,n=80,axis='X')
wind=[]
for j in range(19):wind.append(ring('abs.solenoid.copper_winding_turn_'+str(j),7.2,8.7,-6.5+j*.70,-5.88+j*.70,cu,N=64))
for y in (-3,3):wind.append(rounded('abs.solenoid.integral_contact',(7,y,10),(2,1.8,8),gold,.35))
save('valve-coil',[bob,*wind])
save('valve-armature',[lathe('abs.solenoid.stepped_armature',[(.04,-10),(1.8,-10),(2,-6),(3.8,-5),(3.8,5),(2,7),(1,10),(.04,10)],mach,n=80,axis='X')])
save('valve-spring',[coil_x('abs.solenoid.return_spring',-4,5,2.2,.38,8)])
save('valve-seal',[lathe('abs.solenoid.annular_elastomer_seal',[(5.5,-1),(6.4,-1),(6.7,0),(6.4,1),(5.5,1)],rub,n=80,axis='X')])
# Solenoid cover with molded ribs and separate two connector housings.
cover=rounded('abs.integral_valve_bank_cover',(-14,0,0),(28,78,85),black,3)
cavity=rounded('_open_cover_cavity',(-10,0,0),(26,67,74),mach,2);cut(cover,cavity)
for y,z in [(-29,-28),(-29,28),(29,-28),(29,28)]:cut(cover,cyl('_mount_hole',2.9,38,(-14,y,z),mach,'X'))
ribs=[rounded('abs.cover.integral_reinforcing_rib',(-29,y,0),(3,2.6,72),black,.6) for y in (-25,-10,10,25)]
save('valve-cover',[cover,*ribs])
for name,kind in [('connector-a',0),('connector-b',1)]:
 shell=rounded('abs.'+name+'.molded_shell',(0,0,0),(19,26,22),black,2)
 cut(shell,rounded('_open_connector_socket',(-8,0,0),(13,21,17),mach,1))
 pins=[rounded('abs.'+name+'.integral_terminal_'+str(j),(-6,y,z),(7,1.5,2.0),gold,.25) for j,(y,z) in enumerate([(y,z) for y in (-6,0,6) for z in (-4,4)])]
 latch=rounded('abs.'+name+'.latch_tab',(-4,0,12),(10,10,3),black,.5)
 save(name,[shell,*pins,latch])
# Motor shell with hollow cup, two mounting ears and bearing seat.
cup=lathe('abs.motor.integral_closed_outer_shell',[(27,0),(31,0),(32,4),(32,49),(29,57),(9,57),(.04,57),(.04,54),(8,54),(27,49),(28,4),(27,0)],motor,n=112,axis='X')
cap=cyl('abs.motor.integral_small_closed_end',2.2,3,(55.5,0,0),motor,'X')
ears=[]
for y in (-34,34):
 o=rounded('abs.motor.integral_mounting_ear',(2,y,0),(5,15,18),motor,2);cut(o,cyl('_motor_mount_fastener_opening',3.4,10,(2,y,0),mach,'X',56));ears.append(o)
save('motor-shell',[cup,cap,*ears])
# Representative rotor/shaft, separate lamination stack, copper coils,
# brushes and commutator. Pairs of permanent magnets are individual arcs.
shaft=lathe('abs.motor.machined_armature_shaft',[(.03,-14),(4.5,-14),(4.5,-8),(6,-7),(6,42),(4.8,46),(4.8,54),(.03,54)],mach,n=80,axis='X')
save('motor-shaft',[shaft])
core=ring('abs.motor.laminated_iron_armature_core',6.1,17,0,28,motor,N=96)
for j in range(12):
 a=j*math.tau/12;cut(core,cyl('_armature_axial_slot',2.5,32,(14,16.5*cos(a),16.5*sin(a)),mach,'X',40))
save('motor-core',[core])
w=[]
for j in range(12):
 a=j*math.tau/12;b=(j+2)*math.tau/12
 w.append(path('abs.motor.armature_copper_bundle_'+str(j),[(-3,18*cos(a),18*sin(a)),(0,18*cos(a),18*sin(a)),(28,18*cos(a),18*sin(a)),(31,18*cos(b),18*sin(b)),(28,18*cos(b),18*sin(b)),(0,18*cos(b),18*sin(b)),(-3,18*cos(a),18*sin(a))],1.4,cu))
save('motor-windings',w)
comm=ring('abs.motor.commutator_insulator',4.9,10,0,8,black)
segments=[]
for j in range(16):
 a=j*math.tau/16;o=rounded('abs.motor.copper_commutator_segment_'+str(j),(4,10.4*cos(a),10.4*sin(a)),(8,3.3,1.6),cu,.3);o.rotation_euler.x=a;segments.append(o)
save('motor-commutator',[comm,*segments])
def sector(n,inner,outer,x0,x1,a0,a1,m):
 pts=[(outer*cos(a0+(a1-a0)*j/64),outer*sin(a0+(a1-a0)*j/64)) for j in range(65)]
 pts += [(inner*cos(a0+(a1-a0)*j/64),inner*sin(a0+(a1-a0)*j/64)) for j in range(64,-1,-1)]
 return plate_yz(n,x0,x1,pts,m)
save('motor-magnet',[sector('abs.motor.curved_permanent_magnet',21,27,0,38,.08,pi-.08,mag)])
save('motor-bearing',[ring('abs.motor.open_sintered_bearing_bush',4.8,9.5,-3,3,mach)])
bp=ring('abs.motor.brush_holder_plate',11,26,-2,2,black)
holders=[]
for y in (-17,17):
 o=rounded('abs.motor.integral_brush_housing',(0,y,0),(7,13,8),black,1);cut(o,rounded('_carbon_brush_slot',(0,y,0),(5,17,5),mach,.35));holders.append(o)
save('motor-brush-holder',[bp,*holders])
save('motor-brush',[rounded('abs.motor.rectangular_carbon_brush',(0,0,0),(4,9,4.8),carbon,.5)])
save('motor-brush-spring',[coil_x('abs.motor.brush_contact_spring',0,7,2.3,.42,6)])
# Pump mechanical elements: two representative radial plungers/caps and a
# motor eccentric cam. Internal mechanism distribution is illustrative.
save('pump-eccentric',[lathe('abs.pump.eccentric_bearing_cam',[(4.6,-3),(9,-3),(9,3),(4.6,3)],mach,n=96,axis='X',centre=(0,1.2,0))])
save('pump-piston',[lathe('abs.pump.stepped_radial_plunger',[(.04,-9),(3,-9),(5.3,-5),(5.3,6),(3.4,8),(.04,8)],mach,n=80,axis='Y')])
save('pump-spring',[coil_x('abs.pump.return_spring',0,12,3.5,.55,8)])
save('pump-cap',[lathe('abs.pump.threaded_closure_cap',[(.04,-3),(5.1,-3),(6,-1),(6,5),(7.4,6),(7.4,8),(.04,8)],steel,n=80,axis='Y')])
# Catalog mounting cushion, spacer, and bracket.
save('mount-cushion',[lathe('abs.mount.rubber_isolator',[(3,-8),(9,-8),(11,-5),(9,-2),(9,3),(11,5),(10,8),(3,8)],rub,n=96,axis='Z')])
save('mount-spacer',[lathe('abs.mount.flanged_metal_spacer',[(3.1,-9),(5,-9),(5,4),(8,4),(8,6),(3.1,6)],steel,n=96,axis='Z')])
br=rounded('abs.bracket.integral_central_stamped_plate',(0,0,0),(76,65,3),steel,4)
for x,y in [(-25,-23),(25,-23),(0,25)]:cut(br,cyl('_isolator_mounting_hole',9,8,(x,y,0),mach,'Z'))
legs=[]
for x,y,rot in [(0,60,0),(-64,-27,-pi/3),(64,-27,pi/3)]:
 a=Vector((x*.40,y*.40,-.8));b=Vector((x*.95,y*.95,-28));delta=b-a
 p=rounded('abs.bracket.integral_stamped_bent_leg',tuple((a+b)/2),(delta.length+5,26 if x==0 else 14,3.5),steel,1.4);p.rotation_mode='QUATERNION';p.rotation_quaternion=delta.to_track_quat('X','Z')
 toe=rounded('abs.bracket.integral_mounting_toe',(x,y,-29),(23,25,3.5),steel,3)
 cut(toe,cyl('_body_mounting_bolt_hole',4.5,10,(x,y,-29),mach))
 cut(p,cyl('_toe_access',4.5,45,(x,y,-22),mach))
 for hx,hy in [(-25,-23),(25,-23),(0,25)]:cut(p,cyl('_isolator_access',9,55,(hx,hy,-25),mach))
 legs +=[p,toe]
save('mount-bracket',[br,*legs])
save('mount-bolt',fastener('abs.mount.cushion_bolt',3,21))
save('body-bolt',fastener('abs.bracket.body_bolt',4,19))
save('body-nut',nut('abs.bracket.body_mount_nut',4.1,7.3,7))
save('cover-bolt',fastener('abs.cover.fastening_screw',2.5,33))
save('motor-bolt',fastener('abs.motor.fastening_screw',3,17))
# Variant-specific bleed screw, separate from wheel-cylinder type; reuse cap.
bleed=lathe('abs.service_bleeder.open_axial_lumen',[(1.2,-11),(3,-11),(3.6,-6),(3.6,0),(4.6,2),(3.2,5),(2.5,9),(1.2,9)],steel,n=80,axis='Y')
cut(bleed,cyl('_bleeder_radial_hole',1,10,(0,-7,0),mach,'X',40))
hexn=cyl('abs.service_bleeder.integral_hex',5.7,5,(0,0,0),steel,'Y',6);cut(hexn,cyl('_bleeder_hex_open_bore',1.2,10,(0,0,0),mach,'Y'))
save('bleeder',[bleed,hexn])
# Front speed sensors: original handed visual assembly and press-on
# reluctor ring. Tooth count, profile, air gap and harness route estimated.
teeth=[ring('front_abs.reluctor_annulus',43.1,45.2,-5,5,mach,N=144)]
for j in range(48):
 a=j*math.tau/48;o=rounded('front_abs.integral_reluctor_tooth_'+str(j),(0,46.1*cos(a),46.1*sin(a)),(10,2.8,3.1),mach,.22);o.rotation_euler.x=a;teeth.append(o)
save('front-reluctor',teeth)
for side,sg in [('rh',1),('lh',-1)]:
 # Fitted using the local outer CV joint datum, not measured body routing.
 stem=cyl('front_abs.'+side+'.sensor_nose',4.8,18,(0,0,58),black,'Z',80)
 nose=cyl('front_abs.'+side+'.sensing_end',4.7,1.5,(0,0,49.8),mach,'Z',64)
 case=rounded('front_abs.'+side+'.moulded_sensor_head',(0,0,75.2),(17,13,17),black,2)
 tab=rounded('front_abs.'+side+'.integral_mounting_tab',(8,0,68.3),(20,13,3),black,.7);cut(tab,cyl('_mounting_through_hole',3.3,9,(13,0,68.3),mach))
 angle=-sg*pi*55/180
 for obj in (stem,nose,case,tab):obj.matrix_world=Matrix.Rotation(angle,4,'X')@obj.matrix_world
 pts=[(0,sg*75*sin(pi*55/180),75*cos(pi*55/180)),(-6,sg*73,62),(-42,sg*75,87),(-70,sg*70,110),(-112,sg*62,156),(-125,sg*75,201),(-139,sg*88,254),(-155,sg*98,318),(-100,sg*105,365),(-105,sg*105,389)]
 cable=path('front_abs.'+side+'.integral_cable',pts,2.7,black)
 clips=[]
 for x,y,z in [(-112,sg*62,156),(-155,sg*98,318)]:
  t=rounded('front_abs.'+side+'.integral_cable_mounting_tab',(x+5,y+sg*7,z),(4,25,12),steel,.9)
  cut(t,cyl('_cable_mounting_hole',3.3,10,(x+5,y+sg*13,z),mach,'X'))
  clips.append(t)
 plug=rounded('front_abs.'+side+'.integral_connector',(-105,sg*105,401),(22,15,26),black,2)
 cut(plug,rounded('_connector_socket',(-105,sg*105,412),(15,10,14),mach,1.5))
 contacts=[rounded('front_abs.'+side+'.terminal_'+str(j),(-109+8*j,sg*105,410),(2,3,10),gold,.35) for j in range(2)]
 save('front-sensor-'+side,[stem,nose,case,tab,cable,plug,*clips,*contacts])
save('front-sensor-bolt',fastener('front_abs.sensor_mount_bolt',3,18))
save('front-cable-bolt',fastener('front_abs.cable_clip_bolt',3,14))
print('ABS_MODULATOR_GEOMETRY_GENERATED')
