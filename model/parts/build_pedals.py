"""Original Toyota Raum EXZ10 pedal hardware visual reconstruction."""
import bpy, math, bmesh, os, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=Path(os.environ.get('PEDAL_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('PEDAL_ONLY','').split(',')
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
def save(n,objs):return group('pedal_'+n.replace('-','_')+'_physical',objs,'pedal-'+n+'.glb')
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
# Right-hand-drive pedal geometry: X lateral, Blender Y rearward, Z up.
# Pivot is origin. Measured mounting profiles and load/dynamic behavior unknown.
steel_p=mat('Stamped black e-coated pedal steel',(.095,.105,.12),.74,.35)
rub_p=mat('Black rubber tread and bump stops',(.045,.047,.050),.02,.69)
zinc_p=mat('Bright zinc pedal fastening hardware',(.61,.63,.65),.8,.37)
nylon=mat('Pale polymer pedal pivot bearing',(.72,.71,.59),.02,.5)
def side_plate(n,points,x0,x1,m=steel_p,bevel=1.4):
 o=plate_yz(n,x0,x1,points,m);bpy.context.view_layer.objects.active=o
 b=o.modifiers.new('Rounded stamped edge','BEVEL');b.width=bevel*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name);return o
def drilled(n,center,size,r,axis='X',m=steel_p):
 o=rounded(n,center,size,m,1);cut(o,cyl('_real_mounting_bore',r,max(size)+10,center,mach,axis,64));return o
def pivot_tube(n,r0,r1,x0,x1,m=steel_p):return ring(n,r0,r1,x0,x1,m,'X',N=88)
def spring_hooks(n,L,R,wire,turns):
 pts=[(-L/2-5,-5,0),(-L/2-8,0,0),(-L/2-3,5,0),(-L/2,0,R)]
 for j in range(361):
  t=j/360;a=t*turns*math.tau;pts.append((-L/2+L*t,R*cos(a),R*sin(a)))
 pts.extend([(L/2+4,0,R),(L/2+8,-4,0),(L/2+11,0,0),(L/2+6,5,0)])
 return path(n,pts,wire,spring)
def footpad(n,w,h,th):
 plate=rounded(n+'.rubber_base',(0,0,0),(w,h,th),rub_p,3)
 # Ribbed walking surface with a shallow hollow reverse recess.
 cut(plate,rounded('_pad_rear_attachment_recess',(0,0,-th/2),(w-9,h-8,5),mach,2))
 ribs=[]
 for i in range(int(w//7)-1):
  x=-w/2+7+7*i
  for j in range(int(h//10)-1):
   y=-h/2+8+10*j
   o=rounded(n+'.integral_grip_block',(x,y,th/2+.8),(4.3,7.4,2.0),rub_p,.75);o.rotation_euler.z=.24 if j%2 else -.24;ribs.append(o)
 return [plate,*ribs]
# Brake pedal 47101-46030, support 55106-46030.
# Clevis center z=-90, aligned to the prior fork. Foot pad on integral plate.
outline=[(-13,13),(14,13),(17,-10),(13,-44),(12,-82),(12,-110),(26,-164),(56,-221),(104,-275),(118,-282),(110,-301),(91,-293),(46,-240),(8,-175),(-8,-117),(-10,-94),(-10,-69),(-17,-30)]
arm=side_plate('brake_pedal.stamped_steel_arm',outline,-4.8,4.8,steel_p,2)
cut(arm,cyl('_clevis_pin_through_hole',4.2,18,(0,0,-90),mach,'X',64))
cut(arm,cyl('_pivot_clearance_bore',6.6,40,(0,0,0),mach,'X',64))
pivot=pivot_tube('brake_pedal.integral_pivot_sleeve',6.6,12.5,-15,15)
foot=rounded('brake_pedal.integral_tread_plate',(0,111,-277),(91,56,4),steel_p,3)
foot.rotation_euler.x=-.55
cushions=[]
for j,(y,z) in enumerate([(15,-44),(-8,-125)],1):
 t=rounded('brake_pedal.integral_stop_switch_tab_'+str(j),(0,y,z),(21,5,20),steel_p,1.5);cut(t,cyl('_stop_cushion_through_bore',3.2,12,(0,y,z),mach,'Y',64));cushions.append(t)
hook=drilled('brake_pedal.integral_return_spring_hook',(9,-8,-25),(8,14,12),2.6,'X')
save('brake-arm',[arm,pivot,foot,hook,*cushions])
save('brake-pad',footpad('brake_pedal',96,60,8))
# Firewall mounting face and two reinforced channel cheeks. Actual four
# booster stud apertures preserve its existing physical hardware.
flange=rounded('brake_pedal.support.integral_firewall_mounting_plate',(0,-50,-90),(99,3,102),steel_p,4)
cut(flange,cyl('_booster_pushrod_opening',23.5,12,(0,-50,-90),mach,'Y',80))
for x in (-37,37):
 for z in (-127,-53):cut(flange,cyl('_booster_stud_through_hole',4.5,12,(x,-50,z),mach,'Y'))
cheeks=[]
for sg in (-1,1):
 q=side_plate('brake_pedal.support.integral_pivot_cheek',[(-49,-54),(-49,25),(-22,27),(15,14),(30,-1),(20,-27),(-30,-39)],sg*19-2,sg*19+2,steel_p,2)
 cut(q,cyl('_support_pivot_through_bore',5.3,10,(sg*19,0,0),mach,'X',64))
 if sg==1:
  for z in (-40,-8):cut(q,cyl('_stroke_sensor_mount_hole',2.7,10,(sg*19,20,z),mach,'X'))
  cut(q,cyl('_stroke_sensor_shaft_clearance',7.3,10,(sg*19,20,-24),mach,'X'))
 cheeks.append(q)
top=rounded('brake_pedal.support.integral_under_dash_flange',(0,-20,24),(67,64,4),steel_p,2)
for x in (-27,27):cut(top,cyl('_dash_bolt_through_hole',4.2,12,(x,-13,24),mach))
tabs=[]
for y,z in [(34,-44),(-25,-125)]:
 t=rounded('brake_pedal.support.integral_switch_mount',(0,y,z),(44,4,23),steel_p,2);cut(t,cyl('_switch_through_mount',6.3,13,(0,y,z),mach,'Y',64));tabs.append(t)
 for x in (-18,18):tabs.append(rounded('brake_pedal.support.integral_switch_tab_brace',(x,(y-49.2)/2,z),(4,abs(y+49.2)+3,8),steel_p,1))
sensormount=rounded('brake_pedal.support.integral_stroke_sensor_mount',(22,20,-24),(3,21,43),steel_p,1)
cut(sensormount,cyl('_stroke_sensor_pivot_clearance',7.3,9,(22,20,-24),mach,'X'))
for z in (-40,-8):cut(sensormount,cyl('_stroke_sensor_bolt_through',2.7,9,(22,20,z),mach,'X'))
hook=drilled('brake_pedal.support.integral_return_hook',(9,-39,10),(8,14,12),2.6,'X')
save('brake-support',[flange,*cheeks,top,*tabs,sensormount,hook])
save('brake-pivot-bush',[pivot_tube('brake_pedal.polymer_open_bushing',5.25,6.55,-6.5,6.5,nylon),pivot_tube('brake_pedal.integral_bush_flange',5.25,9,-7,-5.8,nylon)])
save('brake-pivot-collar',[pivot_tube('brake_pedal.steel_pivot_distance_sleeve',5.05,5.23,-15,15,zinc_p)])
save('brake-pivot-bolt',fastener('brake_pedal.pivot_bolt',5,46,zinc_p))
save('brake-pivot-washer',[ring('brake_pedal.flat_pivot_washer',5.2,9,-1,1,zinc_p,'Z')])
save('brake-pivot-nut',nut('brake_pedal.pivot_nut',5.2,8.5,7))
pin=cyl('brake_pedal.clevis_pin_shank',3.95,30,(0,0,0),zinc_p,'X',80);cut(pin,cyl('_clevis_pin_retaining_hole',1.35,12,(-13,0,0),mach,'Z',48))
save('clevis-pin',[pin,cyl('brake_pedal.clevis_integral_head',6,2,(16,0,0),zinc_p,'X')])
save('clevis-clip',[path('brake_pedal.spring_hairpin_clip',[(0,-8,0),(0,-2,0),(0,5,0),(1,8,0),(4,6,0),(4,0,0),(7,-3,0),(4,-8,0)],.9,zinc_p)])
save('brake-return-spring',[spring_hooks('brake_pedal.helical_tension_return_spring',38,7,1.4,13)])
for n,d in [('stop-cushion-one',9),('stop-cushion-two',11)]:
 save(n,[lathe('brake_pedal.'+n+'.moulded_mushroom',[(.05,-6),(3,-6),(3.6,-4),(3.1,-1),(d/2,0),(d/2,4),(2,6),(.05,6)],rub_p,n=88,axis='Y')])
save('support-bolt',fastener('brake_pedal.support_bolt',4,16,zinc_p))
save('support-nut',nut('brake_pedal.support_nut',4.1,7.2,6))
# Switch 84340-32050 approximate plunger and external connector, no wiring function.
sw=lathe('brake.stop_switch.threaded_external_body',[(.05,-16),(5.8,-16),(6,-8),(6,7),(9,8),(9,12),(.05,12)],zinc_p,n=80,axis='Y')
cut(sw,cyl('_switch_plunger_opening',2.5,12,(0,-15,0),mach,'Y'))
head=rounded('brake.stop_switch.integral_connector',(0,16,0),(19,15,18),black,2)
cut(head,rounded('_open_connector_socket',(0,22,0),(13,13,11),mach,1))
contacts=[rounded('brake.stop_switch.integral_contact',(x,19,0),(2,7,4),gold,.4) for x in (-4,4)]
save('stop-switch',[sw,head,*contacts,cyl('brake.stop_switch.plunger',2.4,9,(0,-20,0),nylon,'Y')])
save('stop-switch-nut',nut('brake.stop_switch.locknut',6.15,10.2,5))
# Approximate pedal stroke sensor assembly per catalog 89510-46010.
sensor=rounded('brake.stroke_sensor.molded_body',(0,0,0),(15,31,27),black,3)
pivot2=pivot_tube('brake.stroke_sensor.integral_rotary_boss',3,7,-12,-7,nylon)
ears=[]
for z in (-16,16):ears.append(drilled('brake.stroke_sensor.integral_mounting_ear',(0,0,z),(4,16,11),2.5,'X',black))
conn=rounded('brake.stroke_sensor.integral_connector',(0,19,0),(13,14,16),black,2);cut(conn,rounded('_sensor_connector_opening',(0,24,0),(9,10,11),mach,1))
save('stroke-sensor',[sensor,pivot2,cyl('brake.stroke_sensor.rotary_link_shaft',2.7,9,(-13,0,0),mach,'X'),*ears,conn,*[rounded('brake.stroke_sensor.integral_contact',(0,23,z),(2,5,1.5),gold,.2) for z in (-3,0,3)]])
arm2=rounded('brake.stroke_sensor.rotary_link_arm',(0,12,0),(4,32,8),zinc_p,1.5)
for y in (0,24):cut(arm2,cyl('_sensor_link_pivot_hole',2.8,9,(0,y,0),mach,'X'))
save('stroke-sensor-arm',[arm2])
save('stroke-sensor-bolt',fastener('brake.stroke_sensor.mount_screw',2.5,16,zinc_p))
# Foot-operated parking brake bracket and pedal 46130/46210.
park_outline=[(-25,26),(-7,35),(19,29),(27,4),(20,-27),(24,-92),(41,-151),(65,-218),(78,-249),(74,-268),(56,-262),(40,-220),(18,-170),(-4,-104),(-12,-46),(-26,-12)]
park=side_plate('parking_pedal.stamped_actuating_arm',park_outline,-5,5,steel_p,1.8)
cut(park,cyl('_parking_pedal_pivot_bore',8.1,20,(0,0,0),mach,'X',64))
for y,z in [(-15,-18),(10,18)]:cut(park,cyl('_park_lever_auxiliary_hole',3.3,14,(0,y,z),mach,'X',48))
pleft=pivot_tube('parking_pedal.integral_pivot_hub',8.1,15,-14,14)
pfoot=rounded('parking_pedal.integral_foot_tread_plate',(0,74,-245),(52,38,4),steel_p,2);pfoot.rotation_euler.x=-.48
ph=drilled('parking_pedal.integral_arm_return_hook',(-16,5,-25),(26,10,9),2.5,'X')
save('parking-arm',[park,pleft,pfoot,ph])
save('parking-pad',footpad('parking_pedal',56,42,7))
base=rounded('parking_pedal.bracket.integral_floor_side_mount',(0,-42,-7),(76,4,105),steel_p,3)
for x,z in [(-26,-38),(26,-38),(0,35)]:cut(base,cyl('_parking_bracket_mounting_bore',4.2,14,(x,-42,z),mach,'Y'))
cheeks=[]
for x in (-17,17):
 q=side_plate('parking_pedal.bracket.integral_cheek',[(-43,-51),(-42,48),(0,38),(30,14),(20,-38),(-12,-48)],x-2,x+2,steel_p,2)
 cut(q,cyl('_parking_pivot_shaft_through_hole',5.3,9,(x,0,0),mach,'X'))
 cut(q,cyl('_pawl_pivot_through_hole',3.3,9,(x,-23,20),mach,'X'));cheeks.append(q)
upper=rounded('parking_pedal.bracket.integral_upper_mount',(0,-25,43),(58,36,4),steel_p,2)
for x in (-24,24):cut(upper,cyl('_parking_upper_bolt_through_hole',4.2,12,(x,-25,43),mach,'Z'))
hook=drilled('parking_pedal.bracket.integral_return_hook',(-23,-27,20),(12,12,10),2.7,'X')
save('parking-bracket',[base,*cheeks,upper,hook,rounded('parking_pedal.bracket.integral_cross_brace',(0,-25,38),(38,17,4),steel_p,1)])
save('parking-pivot-bush',[pivot_tube('parking_pedal.polymer_pivot_bushing',5.15,8,-6,6,nylon),pivot_tube('parking_pedal.integral_bush_shoulder',5.15,10,-7,-5,nylon)])
save('parking-pivot-bolt',fastener('parking_pedal.pivot_shaft_bolt',5,40,zinc_p))
save('parking-return-spring',[spring_hooks('parking_pedal.return_tension_spring',36,6,1.4,12)])
save('parking-spring-damper',[lathe('parking_pedal.rubber_spring_damper',[(1,-8),(4,-8),(4.3,-6),(4,5),(3,8),(1,8)],rub_p,n=88,axis='X')])
save('parking-stop',[lathe('parking_pedal.moulded_stop',[(.05,-4),(3.5,-4),(3.5,-1),(8,0),(8,4),(4,6),(.05,6)],rub_p,n=88,axis='Y')])
# Representative tooth sector and pawl detail; actual mechanism profiles unknown.
sectorxy=[]
for j in range(31):
 a=.12+j*1.5/30;r=31 if j%2==0 else 35;sectorxy.append((r*cos(a),r*sin(a)))
sectorxy += [(19*cos(.12+j*1.5/30),19*sin(.12+j*1.5/30)) for j in reversed(range(31))]
gear=side_plate('parking_pedal.approximate_ratchet_tooth_sector',sectorxy,-3,3,zinc_p,.35)
save('parking-ratchet',[gear])
pawl=side_plate('parking_pedal.approximate_pawl',[(-11,-6),(12,-4),(17,2),(7,10),(-8,10)],-3,3,zinc_p,.7)
cut(pawl,cyl('_pawl_pivot_opening',3.3,10,(0,-2,0),mach,'X'));save('parking-pawl',[pawl])
save('parking-pawl-pin',[cyl('parking_pedal.pawl_pivot_pin',3,36,(0,0,0),zinc_p,'X'),cyl('parking_pedal.pawl_integral_pin_head',5,2,(20,0,0),zinc_p,'X')])
save('parking-pawl-spring',[spring_hooks('parking_pedal.pawl_tension_spring',15,3.2,.8,8)])
save('parking-switch',[rounded('parking_pedal.moulded_indicator_switch',(0,0,0),(18,15,24),black,2),cyl('parking_pedal.switch_actuating_plunger',2.4,8,(0,-10,0),nylon,'Y'),rounded('parking_pedal.integral_connector',(0,9,0),(12,12,14),black,1)])
save('parking-mount-bolt',fastener('parking_pedal.bracket_bolt',4,20,zinc_p))
# Accelerator rod assembly 78120-46010 with integral pedal plate, knuckle support.
rod=path('accelerator.pedal.integral_bent_rod',[(0,-25,33),(0,-12,10),(0,-9,0),(0,0,-10),(0,8,-38),(0,24,-87),(0,48,-145),(0,85,-218)],5.5,steel_p)
pivot3=pivot_tube('accelerator.integral_pivot_tube',3.3,9,-10,10)
f=rounded('accelerator.integral_tread_plate',(0,89,-211),(43,81,4),steel_p,2);f.rotation_euler.x=-.48
rubber=footpad('accelerator_pedal',45,83,5)
for o in rubber:o.matrix_world=Matrix.Translation(Vector(mm((0,91,-207))))@Matrix.Rotation(-.48,4,'X')@o.matrix_world
save('accelerator-rod',[rod,pivot3,f,*rubber])
br=rounded('accelerator.bracket.integral_firewall_base',(0,-25,0),(43,4,53),steel_p,3)
for z in (-16,16):cut(br,cyl('_firewall_bolt_hole',3.3,12,(0,-25,z),mach,'Y'))
sides=[]
for x in (-13,13):
 q=rounded('accelerator.bracket.integral_pivot_ear',(x,-10,0),(4,30,25),steel_p,2);cut(q,cyl('_accelerator_pivot_bore',3.2,10,(x,0,0),mach,'X'));sides.append(q)
save('accelerator-support',[br,*sides])
save('accelerator-pivot-pin',[cyl('accelerator.machined_pivot_pin',3,34,(0,0,0),zinc_p,'X'),cyl('accelerator.integral_pin_head',5,2,(18,0,0),zinc_p,'X')])
save('accelerator-return-spring',[coil_x('accelerator.torsion_return_coil',-5,5,10.3,1,5),path('accelerator.integral_torsion_spring_leg_a',[(-5,10.3,0),(-5,19,5),(-5,22,12)],1,spring),path('accelerator.integral_torsion_spring_leg_b',[(5,10.3,0),(5,17,-6),(5,19,-14)],1,spring)])
clip=ring('accelerator.open_eclip_parent_ring',3,5,-.7,.7,zinc_p,'X',N=64);cut(clip,rounded('_open_installation_slot',(0,5,0),(5,5,1.8),mach))
save('accelerator-clip',[clip])
save('accelerator-mount-bolt',fastener('accelerator.pedal_support_bolt',3,32,zinc_p))
print('PEDAL_GEOMETRY_GENERATED')
