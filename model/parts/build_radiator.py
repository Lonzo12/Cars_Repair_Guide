"""Original educational EXZ10 5E-FE radiator and fan geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('RADIATOR_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Core reference: Fenix TOY2225-PA26A replacement nominal tube/fin area
# 628 mm wide, 325 high, 26 thick. Other dimensions and counts estimated.
al=mat('Brazed aluminium cooling core',(.50,.54,.56),.83,.36)
mach=mat('Machined aluminium',(.63,.66,.68),.82,.25)
finmat=mat('Thin aluminium corrugated fins',(.39,.43,.45),.81,.40)
steel=mat('Steel brackets',(.32,.35,.37),.79,.37)
zinc=mat('Zinc-coated fasteners',(.61,.63,.66),.82,.31)
black=mat('Black moulded radiator plastic',(.039,.049,.055),.03,.53)
rubber=mat('EPDM sealing rubber',(.028,.033,.029),.03,.66)
fanmat=mat('Black nylon fan',(.055,.061,.066),.01,.46)
copper=mat('Copper winding',(.57,.25,.10),.84,.29)
magnet=mat('Dark ferrite magnet',(.15,.16,.17),.4,.63)
brush=mat('Graphite brush',(.086,.09,.095),.18,.63)
white=mat('Translucent milky polyethylene',(.79,.83,.81),.01,.47)
white.diffuse_color=(.79,.83,.81,.74)
white.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=.74
white.surface_render_method='DITHERED'
brass=mat('Brass fittings',(.62,.45,.16),.7,.31)
def save(name,objs):return group('radiator_'+name.replace('-','_')+'_physical',objs,'radiator-'+name+'.glb')
def join(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Moulded union','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def tube(name,pts,ro,ri,m,n=64):
 v=[];f=[]
 for j,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(0,j-1)])).normalized()
  a=Vector((0,0,1));a=a-t*a.dot(t)
  if a.length<.1:a=Vector((0,1,0));a=a-t*a.dot(t)
  a.normalize();b=t.cross(a)
  for r in (ro,ri):
   for k in range(n):
    ang=k*math.tau/n;v.append(tuple(p+r*(cos(ang)*a+sin(ang)*b)))
 for j in range(len(pts)-1):
  for bank in range(2):
   for k in range(n):
    a=j*2*n+bank*n+k;b=j*2*n+bank*n+(k+1)%n;f.append((a,b,b+2*n,a+2*n))
 for j in [0,len(pts)-1]:
  for k in range(n):
   a=j*2*n+k;b=j*2*n+(k+1)%n;f.append((a,b,b+n,a+n))
 return mesh(name,v,f,m)
# Individual long flattened coolant tube with actual open rectangular lumen.
# 70 repeat instances, 8.95 pitch, 3.2 mm width, depth 26 and height 325.
def roundedrect(w,h,r,n=10):
 pts=[]
 for cx,cy,a0 in [(w/2-r,h/2-r,0),(-w/2+r,h/2-r,pi/2),(-w/2+r,-h/2+r,pi),(w/2-r,-h/2+r,3*pi/2)]:
  for j in range(n+1):
   a=a0+j*pi/2/n;pts.append((cx+r*cos(a),cy+r*sin(a)))
 return pts
outer=roundedrect(3.2,26,1.45);inner=roundedrect(2.25,24.8,1.0)
n=len(outer);v=[];f=[]
for zz in [-162.5,162.5]:
 for profile in [outer,inner]:v.extend((x,y,zz) for x,y in profile)
for k in range(n):
 j=(k+1)%n
 f.extend([(k,j,j+2*n,k+2*n),(k+n,k+3*n,j+3*n,j+n),(k,k+n,j+n,j),(2*n+k,2*n+j,3*n+j,3*n+k)])
save('tube',[mesh('radiator.core.open_flat_coolant_tube',v,f,al,False)])
# One continuous physical corrugated fin strip. Reuse one GLB per column;
# sheet is actual closed thin strip (not texture) with 162 corrugations.
v=[];f=[];n=325
for i in range(n+1):
 z=-162.5+325*i/n;x=2.83*(1 if i%2 else -1)
 for dx,y in [(-.10,-13),(.10,-13),(.10,13),(-.10,13)]:
  v.append((x+dx,y,z))
for i in range(n):
 for k in range(4):f.append((i*4+k,i*4+(k+1)%4,(i+1)*4+(k+1)%4,(i+1)*4+k))
f.extend([(0,3,2,1),tuple(4*n+k for k in range(4))])
save('fin-strip',[mesh('radiator.core.continuous_corrugated_aluminium_fin',v,f,finmat,False)])
# Header plate with actual elongated tube ports. 70 holes cut via mesh
# surface tiles instead of hundreds of boolean operations.
pitch=(628-3.2)/69
positions=[-312.4+i*pitch for i in range(70)]
# Header plate generated as disconnected but touching strip cells each with
# open slot; merged in one export, not separate false service parts.
verts=[];faces=[]
for x in positions:
 off=len(verts)
 # 4 corners outside and inside at Z±1.5; slot 3.4 by 26.3.
 for zz in [-1.5,1.5]:
  for w,d in [(pitch,35),(3.4,26.4)]:
   verts.extend([(x-w/2,-d/2,zz),(x+w/2,-d/2,zz),(x+w/2,d/2,zz),(x-w/2,d/2,zz)])
 for k in range(4):
  j=(k+1)%4
  faces.extend([(off+k,off+j,off+j+8,off+k+8),(off+k+4,off+k+12,off+j+12,off+j+4),(off+k,off+k+4,off+j+4,off+j),(off+k+8,off+j+8,off+j+12,off+k+12)])
header=mesh('radiator.core.header_plate_open_tube_slots',verts,faces,al,False)
save('header-plate',[header,block('radiator.header.edge_strip',(-322,0,0),(12,36,3),al,1),block('radiator.header.edge_strip',(322,0,0),(12,36,3),al,1)])
# Side rails of core are separate identical channels, not fused with core.
rail=block('radiator.core.side_channel',(0,0,0),(11,33,335),al,1)
cut(rail,block('_channel_inner',(1,0,0),(9,27,344),al,.5))
save('side-rail',[rail])
# Tank shells hollow and open at mating face, +Z away from core. Actual
# neck apertures and nipples are separate geometry of same molded tank.
def tank(name,upper):
 body=block('radiator.'+name+'.hollow_moulded_shell',(0,0,20),(651,48,40),black,8)
 cut(body,block('_tank_inner',(0,0,15),(643,39,40),black,6))
 flange=block('radiator.'+name+'.mating_flange',(0,0,2),(660,56,5),black,2)
 cut(flange,block('_flange_opening',(0,0,2),(640,39,15),black,1.5))
 objs=[body,flange]
 # Main inlet/outlet neck points backwards from face, on opposite sides.
 xx=-190 if upper else 210
 cut(body,cylinder('_main_neck_aperture',15.0,64,(xx,23,20),black,'Y',80))
 objs.append(lathe('radiator.'+name+'.open_hose_neck',[(15,22),(18.3,22),(18.3,48),(20,50),(18.3,53),(15,53)],black,n=96,axis='Y',centre=(xx,0,20)))
 if not upper:
  for xx in [-210,210]:cut(body,cylinder('_at_cooler_fitting_bore',8.7,30,(xx,0,38),black,verts=72))
 if upper:
  xx=235;cut(body,cylinder('_filler_aperture',19,28,(xx,0,38),black,'Z',96))
  neck=lathe('radiator.upper.open_filler_neck',[(19,40),(25,40),(25,53),(23,55),(20,55),(20,46),(19,46)],black,n=96,centre=(xx,0,0))
  objs.append(neck)
  for x in [-25,25]:objs.append(block('radiator.upper.bayonet_lug',(xx+x,0,50),(8,14,3),black,1))
  # Overflow nipple formed alongside filler neck, connected visually.
  objs.append(lathe('radiator.upper.overflow_nipple',[(2.7,20),(5,20),(5,37),(3.8,39),(2.7,39)],black,n=48,axis='Y',centre=(xx,0,48)))
 # Molded ribs across tanks and locating pins on sides.
 for x in range(-300,301,50):objs.append(block('radiator.'+name+'.reinforcing_rib',(x,-23,22),(3,4,30),black,1))
 for x in [-295,295]:
  objs.append(cylinder('radiator.'+name+'.locating_pin',8.5,25,(x,0,52),black,'Z',64))
 save(name,objs)
tank('upper-tank',True);tank('lower-tank',False)
# Gasket: continuous rectangular rounded perimeter, actual open volume.
pts=[(x,y,0) for x,y in roundedrect(650,45,7,16)]
save('tank-gasket',[path('radiator.tank.continuous_gasket',pts,1.65,rubber,True)])
# Single folded tab repeated along the header crimp, separate visual metal.
tab=block('radiator.header.crimp_tab',(0,0,3),(9,10,6),al,1)
cut(tab,block('_tab_opening',(0,1,3),(11,7,4),al,.4))
save('crimp-tab',[tab])
# Five curved pitched blades molded with a single fan hub (one physical
# blade wheel, not five individually serviceable blades). Axis Y.
hub=lathe('radiator.fan.open_moulded_hub',[(5,-11),(39,-11),(41,-4),(41,6),(37,12),(10,12),(5,8)],fanmat,n=112,axis='Y')
vs=[];fs=[];radial=14;chord=12
for blade in range(5):
 o=len(vs);base=math.tau*blade/5
 for layer in [-1,1]:
  for i in range(radial+1):
   t=i/radial;r=33+112*t
   for j in range(chord+1):
    u=j/chord;span=(.54-.20*t)*(u-.5);a=base+.48*t+span
    y=15*(u-.5)*(1-.35*t)+4*sin(pi*u)*sin(pi*t)+layer*(1.5-.65*t)
    vs.append((r*cos(a),y,r*sin(a)))
 size=(radial+1)*(chord+1)
 for layer in [0,1]:
  off=o+layer*size
  for i in range(radial):
   for j in range(chord):
    a=off+i*(chord+1)+j
    face=(a,a+1,a+chord+2,a+chord+1)
    fs.append(face if layer==1 else face[::-1])
 border=[j for j in range(chord+1)]+[i*(chord+1)+chord for i in range(1,radial+1)]+[radial*(chord+1)+j for j in range(chord-1,-1,-1)]+[i*(chord+1) for i in range(radial-1,0,-1)]
 for j,a in enumerate(border):
  b=border[(j+1)%len(border)];fs.append((o+a,o+b,o+size+b,o+size+a))
save('fan-wheel',[hub,mesh('radiator.fan.five_pitched_curved_blades',vs,fs,fanmat)])
# Air shroud moulded frame across core with circular fan tunnel, mounting
# lugs and webs, centre fan at X=-125 in assembly.
sh=block('radiator.shroud.open_rectangular_frame',(0,0,0),(640,4,341),black,4)
cut(sh,cylinder('_fan_clear_through_aperture',152,18,(-125,0,0),black,'Y',128))
# Other half stays as molded air-guide panel, not a solid fake radiator.
cut(sh,block('_adjacent_air_window',(150,0,0),(240,12,275),black,8))
ring=lathe('radiator.shroud.open_fan_tunnel',[(152,-4),(158,-4),(158,25),(152,25)],black,n=128,axis='Y',centre=(-125,0,0))
objs=[sh,ring]
for i in range(3):
 a=math.tau*i/3
 o=block('radiator.shroud.motor_support_strut',(-125+92*cos(a),23,92*sin(a)),(132,7,13),black,2)
 o.rotation_euler.y=-a;objs.append(o)
objs.append(lathe('radiator.shroud.motor_open_collar',[(29,20),(39,20),(39,28),(29,28)],black,n=96,axis='Y',centre=(-125,0,0)))
for x in [-310,310]:
 for z in [-154,154]:
  o=block('radiator.shroud.mount_ear',(x,0,z),(21,5,22),black,3);cut(o,cylinder('_shroud_mount_bore',3.5,20,(x,0,z),black,'Y',48));objs.append(o)
save('fan-shroud',objs)
print('RADIATOR_DRAFT_CORE_READY')
# Electric motor: a generic visual interpretation of the sealed motor
# physically split into stator can, magnets, rotor, bearings, brush gear,
# end plate, connector and screw. No electrical ratings or winding counts
# are claimed to match actual Denso assembly.
motor_can=lathe('radiator.motor.hollow_pressed_can',[(19,-2),(41,-2),(43,0),(43,45),(41,48),(37.5,48),(37.5,4),(19,4)],steel,n=120,axis='Y')
objs=[motor_can,lathe('radiator.motor.bearing_open_boss',[(8.6,-7),(19,-7),(19,-2),(8.6,-2)],mach,n=80,axis='Y')]
for a in [0,2*pi/3,4*pi/3]:
 o=block('radiator.motor.open_mounting_ear',(45*cos(a),3,45*sin(a)),(20,5,16),steel,3);o.rotation_euler.y=-a
 cut(o,cylinder('_motor_ear_hole',3.8,20,(49*cos(a),3,49*sin(a)),steel,'Y',48));objs.append(o)
save('motor-can',objs)
# One curved permanent magnet sector, four separately selectable examples.
n=64;vs=[];fs=[];arc=.98*pi/2
for y in [0,36]:
 for r in [29.5,37.2]:
  for j in range(n+1):
   a=-arc/2+arc*j/n;vs.append((r*cos(a),y,r*sin(a)))
for j in range(n):
 for a,b in [(0,n+1),(n+1,3*(n+1)),(3*(n+1),2*(n+1)),(2*(n+1),0)]:
  fs.append((a+j,a+j+1,b+j+1,b+j))
fs.extend([(0,n+1,3*(n+1),2*(n+1)),(n,2*n+1,4*n+3,3*n+2)])
save('motor-magnet',[mesh('radiator.motor.curved_ferrite_magnet',vs,fs,magnet)])
shaft=lathe('radiator.motor.rotor_stepped_shaft',[(.05,-21),(5,-21),(5,-8),(7,-8),(7,55),(5.5,55),(5.5,64),(.05,64)],mach,n=96,axis='Y')
rotor=cylinder('radiator.motor.laminated_armature_core',27,31,(0,19.5,0),steel,'Y',96)
cut(rotor,cylinder('_rotor_shaft_bore',7,42,(0,19.5,0),mach,'Y',72))
# real slots along core, representative winding loops
for i in range(12):
 a=i*math.tau/12;slot=block('_armature_slot',(25*cos(a),19.5,25*sin(a)),(8,35,5),steel,.6);slot.rotation_euler.y=-a;cut(rotor,slot)
objs=[shaft,rotor]
for i in range(12):
 a=i*math.tau/12
 def pt(r,y,offset):return (r*cos(a+offset),y,r*sin(a+offset))
 for offset in [-.048,0,.048]:
  objs.append(path('radiator.motor.copper_armature_loop',[pt(22,4,offset),pt(27,7,offset),pt(27,32,offset),pt(22,36,offset),pt(20,37,offset+.23),pt(27,32,offset+.30),pt(27,7,offset+.30),pt(20,4,offset+.23)],.52,copper,True))
# Commutator segments in same wound rotor subassembly; conductive pieces
# visibly separated, but number of slots/segments approximate.
for i in range(12):
 a=i*math.tau/12
 o=block('radiator.motor.commutator_segment',(10.5*cos(a),47,10.5*sin(a)),(4,10,4.7),copper,.4);o.rotation_euler.y=-a;objs.append(o)
save('motor-armature',objs)
bearing=[lathe('radiator.motor.bearing.inner_open_race',[(5.5,-3),(8.2,-3),(8.2,3),(5.5,3)],mach,n=80,axis='Y'),lathe('radiator.motor.bearing.outer_race',[(9.6,-3),(13.7,-3),(13.7,3),(9.6,3)],steel,n=80,axis='Y'),lathe('radiator.motor.bearing.shield',[(8.1,2.2),(9.8,2.2),(9.8,2.7),(8.1,2.7)],steel,n=80,axis='Y')]
save('motor-bearing',bearing)
end=cylinder('radiator.motor.rear_end_plate',40,4,(0,0,0),mach,'Y',112)
cut(end,cylinder('_rear_bearing_aperture',13.8,14,(0,0,0),mach,'Y',80))
for a in [0,2*pi/3,4*pi/3]:
 cut(end,cylinder('_end_plate_fastener_hole',2.7,14,(35*cos(a),0,35*sin(a)),mach,'Y',48))
save('motor-endplate',[end])
plate=lathe('radiator.motor.brush_holder_ring_open',[(12,-1.5),(33,-1.5),(33,1.5),(12,1.5)],black,n=96,axis='Y')
objs=[plate]
for s in [-1,1]:
 o=block('radiator.motor.brush_guide',(s*21,3,0),(22,7,9),black,1.2);cut(o,block('_brush_channel',(s*21,3,0),(26,4.6,5.4),black,.5));objs.append(o)
save('motor-brush-holder',objs)
save('motor-brush',[block('radiator.motor.graphite_brush',(0,0,0),(12,4.3,5.1),brush,.4),path('radiator.motor.brush_copper_pigtail',[(4,0,0),(9,2,1),(14,5,1)],.65,copper)])
pts=[(7*j/192,1.9*cos(j*math.tau*6/192),1.9*sin(j*math.tau*6/192)) for j in range(193)]
save('motor-brush-spring',[path('radiator.motor.brush_coil_spring',pts,.38,steel)])
con=block('radiator.motor.connector_body',(0,0,0),(21,17,14),black,2)
cut(con,block('_female_connector_void',(0,5,0),(15,11,9),black,1))
save('motor-connector',[con,*[block('radiator.motor.connector_terminal',(s*3.4,2,0),(2,7,1.8),brass,.25) for s in [-1,1]],path('radiator.motor.connector_pigtail',[(-5,-7,0),(-8,-24,5),(-13,-47,8)],1.4,rubber),path('radiator.motor.connector_pigtail',[(5,-7,0),(9,-25,6),(-11,-47,8)],1.4,rubber)])
# Generic plated hardware with independently inspectable geometry.
def bolt(name,r,L,head,h,pitch=1):
 save(name,[cylinder('radiator.'+name+'.hex_head',head,h,(0,0,h/2),zinc,verts=6),cylinder('radiator.'+name+'.shank',r,L,(0,0,-L/2),steel),helix('radiator.'+name+'.thread',r,r+.30,-L+.15,-L+min(L-1,15),pitch,zinc)])
bolt('motor-screw',2.4,14,4.7,3.6)
bolt('shroud-bolt',2.9,17,5.5,4.2)
bolt('support-bolt',3.8,22,6.7,5,1.25)
nut=cylinder('radiator.fan.hub_nut',7,7,(0,0,3.5),zinc,verts=6)
cut(nut,cylinder('_fan_nut_bore',4.9,17,(0,0,3.5),steel,verts=80))
save('fan-nut',[nut])
# Tank cap and pressure-valve internals are physically separate visual
# components of the cap subassembly. No pressure or spring rates asserted.
cap=lathe('radiator.radiator_cap.pressed_shell',[(18,-3),(24,-3),(27,0),(27,4),(24,8),(.1,8),(.1,4),(19,4),(19,0)],zinc,n=112)
tabs=[cap]
for s in [-1,1]:
 tabs.append(block('radiator.radiator_cap.wing',(s*27,0,4),(10,19,5),zinc,2))
save('pressure-cap-shell',tabs)
save('pressure-cap-seal',[lathe('radiator.pressure_cap.open_gasket',[(14,-1),(22,-1),(22,1),(14,1)],rubber,n=96)])
save('pressure-cap-valve',[lathe('radiator.pressure_cap.valve_plate',[(2.6,-1.5),(17,-1.5),(17,1.5),(3.6,1.5),(3.6,3),(2.6,3)],zinc,n=96)])
save('pressure-cap-valve-seal',[lathe('radiator.pressure_cap.valve_rubber_seat',[(5,-1),(16.5,-1),(16.5,1),(5,1)],rubber,n=96)])
save('pressure-cap-spring',[path('radiator.pressure_cap.open_coil',[(12*cos(a),12*sin(a),18*j/240) for j,a in [(j,j*math.tau*6/240) for j in range(241)]],1.1,steel)])
save('pressure-cap-pin',[lathe('radiator.pressure_cap.centre_pin',[(.1,0),(4,0),(4,3),(2.5,3),(2.5,24),(.1,24)],zinc,n=72)])
# Upper support channel and lower rubber isolator with open pin seat.
sup=block('radiator.upper_support.stamped_bracket',(0,0,0),(77,28,5),steel,3)
cut(sup,cylinder('_radiator_support_open_pin',9,14,(20,0,0),steel,verts=80))
cut(sup,cylinder('_support_body_bolt_hole',4.25,15,(-27,0,0),steel,verts=64))
save('upper-support',[sup,lathe('radiator.upper_support.integral_rubber_pad',[(9,-5),(15,-5),(15,-1),(9,-1)],rubber,n=80,centre=(20,0,0))])
save('lower-support',[lathe('radiator.lower_support.open_rubber_grommet',[(8.5,-9),(15,-9),(17,-5),(17,3),(21,5),(21,8),(9,8),(8.5,4)],rubber,n=96)])
# Reservoir: open neck & deep interior, visually translucent white plastic.
res=block('radiator.reserve_tank.hollow_moulded_shell',(0,0,78),(95,73,156),white,16)
cut(res,block('_reservoir_inner',(0,0,79),(88,66,147),white,13))
cut(res,cylinder('_reservoir_filler_opening',14.5,32,(0,0,154),white,verts=96))
neck=lathe('radiator.reserve_tank.open_filler_neck',[(14.5,153),(19,153),(19,168),(18,171),(14.5,171)],white,n=96)
seam=lathe('radiator.reserve_tank.neck_retaining_bead',[(14.5,167),(19,167),(20,169),(19,171),(14.5,171)],white,n=96)
objs=[res,neck,seam]
for z,w in [(45,30),(120,38)]:objs.append(block('radiator.reserve_tank.level_mark',(-15,-36,z),(w,2,1.5),black,.4))
save('reserve-tank',objs)
cap=lathe('radiator.reserve_cap.hollow_plastic_shell',[(18,-6),(23,-6),(24,-3),(24,4),(21,6),(.1,6),(.1,2),(18,2)],black,n=96)
cut(cap,cylinder('_reserve_cap_hose_bore',3,18,(0,0,2),black,verts=64))
save('reserve-cap',[cap,lathe('radiator.reserve_cap.hose_nipple',[(3,4),(5.3,4),(5.3,15),(6,17),(3,17)],black,n=64)])
strap=block('radiator.reserve_tank.bracket_stamped_plate',(0,0,0),(42,4,116),steel,3)
for z in [-43,43]:cut(strap,cylinder('_reserve_bracket_hole',3.5,14,(0,0,z),steel,'Y',48))
save('reserve-bracket',[strap,block('radiator.reserve_tank.lower_support_tab',(0,-13,-50),(42,25,4),steel,2)])
# Molded open rubber hoses (routing illustrative). Clamp geometry reuses
# spring band shapes when same catalogue identity is known.
hose_paths={
 'hose-upper':([(0,0,0),(0,23,0),(5,40,4),(23,56,13),(50,63,28),(66,67,50),(72,70,78),(72,78,104)],17,14),
 'hose-lower':([(0,0,0),(0,26,0),(8,45,5),(28,63,12),(60,71,22),(100,73,38),(130,71,60),(140,70,98),(137,70,145),(133,70,195)],17,14),
 'hose-inlet':([(0,0,0),(20,0,0),(37,0,8),(47,0,23),(55,0,55),(68,0,74),(96,0,80),(120,0,80)],16,13),
 'hose-bypass-two':([(0,0,0),(20,0,0),(42,0,10),(58,0,35),(70,0,45),(95,0,45),(108,0,35),(108,0,15)],8.9,6.1),
 'hose-reserve':([(0,0,0),(0,30,0),(12,65,10),(40,90,36),(78,110,68),(115,130,90),(165,130,94)],4.5,2.8),
}
for name,(points,ro,ri) in hose_paths.items():
 save(name,[tube('radiator.'+name+'.open_moulded_hose',points,ro,ri,rubber)])
def clamp(name,r,w):
 v=[];f=[];n=96
 for j in range(n+1):
  a=.08+(math.tau-.16)*j/n
  for z,rr in [(-w/2,r),(-w/2,r+1.0),(w/2,r+1.0),(w/2,r)]:v.append((rr*cos(a),rr*sin(a),z))
 for j in range(n):
  for k in range(4):f.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 f.extend([(3,2,1,0),tuple(4*n+k for k in range(4))])
 objs=[mesh('radiator.'+name+'.open_spring_band',v,f,zinc)]
 for s in [-1,1]:objs.append(block('radiator.'+name+'.formed_ear',(r+4,s*3,0),(8,2.5,w),zinc,1))
 save(name,objs)
clamp('main-hose-clamp',17.2,10)
clamp('inlet-hose-clamp',16.2,10)
clamp('reserve-hose-clamp',4.7,5.5)
# A/T integrated cooler: tube within lower tank, separate plated fittings,
# O-rings, washers and nuts. Shape and routing approximate; no hydraulics.
cooler=tube('radiator.automatic_transmission_oil_cooler.open_tube',[(-210,0,-17),(-210,0,-6),(-205,0,2),(-194,0,5),(-140,0,5),(0,0,5),(140,0,5),(194,0,5),(205,0,2),(210,0,-6),(210,0,-17)],7.6,5.5,brass)
save('at-oil-cooler',[cooler,*[lathe('radiator.oil_cooler.end_rim',[(5.5,-18),(10,-18),(10,-14),(5.5,-14)],brass,n=80,centre=(x,0,0)) for x in [-210,210]]])
save('at-cooler-fitting',[lathe('radiator.oil_cooler.hollow_fitting',[(5.5,-15),(8,-15),(8,-7),(10,-5),(10,6),(8,8),(8,18),(5.5,18)],brass,n=80),helix('radiator.oil_cooler.illustrative_thread',8,8.5,-14,-6,1.25,brass)])
save('at-cooler-oring',[path('radiator.oil_cooler.open_oring',[(10*cos(j*math.tau/100),10*sin(j*math.tau/100),0) for j in range(100)],1.5,rubber,True)])
save('at-cooler-washer',[lathe('radiator.oil_cooler.flat_washer',[(8.4,-.8),(14,-.8),(14,.8),(8.4,.8)],zinc,n=80)])
nut=cylinder('radiator.oil_cooler.open_flare_nut',12.5,10,(0,0,0),brass,verts=6);cut(nut,cylinder('_flare_nut_bore',8,20,(0,0,0),brass,verts=64))
save('at-cooler-nut',[nut])
print('RADIATOR_ALL_COMPONENTS_GENERATED',flush=True)
