"""Original educational EXZ10 5E-FE ignition geometry with visual estimates."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from ignition_datum import ROUTES,TOWERS,COIL_END_Y,local_blender,smooth,MOUNT_HOLES,HEAD_HOLES
OUT=Path(os.environ.get('IGNITION_OUTPUT_DIR',P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
 selected=os.environ.get('IGNITION_ONLY','').split(',')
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
# Components reconstructed from Toyota EPC figure 190368B and Denso K16TR11
# application/identification tables. All unmeasured envelope/routing values
# are visual estimates; the plug's nominal thread diameter, reach, hex and
# gap refer to the listed type. Nothing here is a manufacturing CAD drawing.
cer=mat('Glazed alumina ceramic',(.91,.9,.84),.05,.24)
steel=mat('Plated steel shell',(.55,.57,.60),.82,.25)
nickel=mat('Nickel electrode',(.45,.47,.49),.87,.37)
dark=mat('Moulded ignition polymer',(.032,.037,.045),.04,.43)
grayconnector=mat('Grey NO.1/4 low voltage connector',(.29,.31,.32),.03,.43)
rubber=mat('Silicone insulating boot',(.035,.039,.042),.0,.66)
wire=mat('Black high-voltage silicone cable',(.043,.051,.058),.0,.44)
lam=mat('Laminated magnetic core steel',(.23,.25,.27),.72,.43)
bright=mat('Tin plated terminals',(.73,.74,.70),.85,.28)
zinc=mat('Zinc plated bracket steel',(.48,.49,.45),.8,.38)
green=mat('Dark green ceramic marking',(.045,.21,.12),.03,.41)
white=mat('Identification lettering',(.68,.69,.63),0,.6)
# Plug seating face at Z=0; major diameter 14, 19 mm reach, hex AF 16.
plug=[]
plug.append(lathe('plug.steel_shell',[(3.3,-19),(6.15,-19),(6.3,-18.7),(6.25,-1.8),(7,-.8),(8.25,0),(8.25,2.8),(7.6,3.5),(7.6,12.4),(6.4,13.4),(5.45,13.4),(5.45,1),(3.3,-1)],steel,n=96))
plug.append(helix('plug.M14x1_25_visual_thread',6.24,7,-18.45,-1.1,1.25,steel))
hexbody=cylinder('plug.16mm_AF_hex',16/sqrt(3),9.6,(0,0,7.6),steel,verts=6)
cut(hexbody,cylinder('_hex_center',5.35,13,(0,0,7.6),steel));plug.append(hexbody)
plug.append(lathe('plug.sealing_gasket',[(6.5,-.9),(9.2,-.9),(9.5,-.2),(9.3,.8),(6.45,.8)],steel))
# continuous ribbed glazed insulator, with a smaller insulating nose below shell.
profile=[(.05,-20),(2.8,-20),(3.5,-17),(3.7,-4),(4.9,3),(5.1,12),(5.25,16),(5.05,22)]
for z in [23,27,31,35,39]:
 profile.extend([(4.6,z),(5.5,z+.7),(5.5,z+1.7),(4.55,z+2.6)])
profile.extend([(4.5,43),(3.8,46),(3.05,47),(.05,47)])
plug.append(lathe('plug.ribbed_ceramic_insulator',profile,cer))
plug.append(lathe('plug.solid_terminal',[(.05,46),(2.05,46),(2.05,48.5),(3.15,49.1),(3.25,53.3),(2.7,54),(.05,54)],bright))
plug.append(cylinder('plug.nickel_center_electrode',1.27,3.1,(0,0,-21.55),nickel,verts=64))
# two distinct side electrodes, not a single projected J-hook; nominal gap to
# centre electrode side is 1.1 mm. Flat tips stop short of the central pin.
for sign in [-1,1]:
 # Bent nickel strip with a flat side facing the centre electrode.
 outline=[(6.45,-18.7),(6.45,-21.6),(5.1,-23.1),(2.37,-23.1),(2.37,-21.25),(4.05,-21.25),(4.55,-20.6),(4.55,-18.7)]
 verts=[(sign*x,y,z) for y in [-1.25,1.25] for x,z in outline];N=len(outline)
 faces=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 plug.append(mesh('plug.double_ground_electrode_'+str(sign),verts,faces,nickel,False))
# Thin raised green type code (placed horizontally on a flattened-looking band);
# keep marking on one exposed side, no copied textures.
t=label('plug.K16TR11_type_mark','K16TR11',(0,-5.1,19.3),2.25,green);t.rotation_euler.x=pi/2;plug.append(t)
group('denso_K16TR11_90919_01192',plug,'ignition-spark-plug.glb')

# Twin-tower coil shape from catalogue, mounting ears with genuine through
# bores and hollow high-voltage sockets. Two catalogue references separate;
# the internal winding topology and exact differences are not documented.
def coil(pair,part,side):
 objs=[]
 body=block('coil.epoxy_moulded_body',(0,0,25),(66,43,50),dark,5);objs.append(body)
 # central laminated E-core exposed at both sides. Thin lamination seams.
 for y in [-24,24]:
  c=block('coil.core_side_plate',(0,y,24),(58,5,52),lam,2);objs.append(c)
  for z in range(3,49,3):objs.append(block('coil.core_lamination_seam',(0,y+(.0 if y<0 else .3),z),(55,5.7,.20),dark,0))
 for x in [-34,34]:
  foot=block('coil.open_mounting_ear',(x,0,2),(24,34,4),lam,4)
  cut(foot,cylinder('_mount_bore',4.1,10,(x+(-4 if x<0 else 4),0,2),steel));objs.append(foot)
  objs.append(lathe('coil.mount_eye_reinforcement',[(4.1,3.7),(7.2,3.7),(7.2,5.9),(4.1,5.9)],steel,centre=(x+(-4 if x<0 else 4),0,0),n=48))
 for x in [-16,16]:
  objs.append(lathe('coil.open_high_voltage_tower',[(5.5,42),(10.2,42),(11.2,46),(10.1,51),(9.5,63),(9.7,67),(8.7,70),(5.5,70)],dark,centre=(x,0,0),n=72))
  objs.append(lathe('coil.recessed_contact',[(1.5,52),(3.1,52),(3.1,59),(1.5,59)],bright,centre=(x,0,0),n=48))
  objs.append(lathe('coil.tower_sealing_rib',[(9.1,59),(10.2,59.4),(10.2,61),(9.1,61.4)],dark,centre=(x,0,0),n=64))
 # Connector cavity with four visible recessed contacts per manual;
 # exact contact dimensions and pinout are not asserted.
 y=-29*side
 connector=grayconnector if pair=='14' else dark
 socket=block('coil.low_voltage_connector_shell',(7,y,19),(28,23,18),connector,2.7)
 cut(socket,block('_connector_opening',(7,y-5*side,19),(22,23,12),dark,1.5));objs.append(socket)
 # Raum manual p69 depicts four contacts; visual blades, no pinout or
 # connector dimensions asserted. They are part of the potted coil unit.
 for j,px in enumerate([-.5,4.5,9.5,14.5],1):
  objs.append(block('coil.recessed_connector_contact_'+str(j),(px,y+1.5*side,19),(1.3,10,2.3),bright,.22))
 objs.append(block('coil.connector_lock_tab',(7,y,29),(15,15,3),connector,1))
 for z in [14,20,26,32]:objs.append(block('coil.moulded_rib',(0,21*side,z),(61,3.2,2),dark,.7))
 text=label('coil.reference_mark',part,(0,-23.2,29),4,white);text.rotation_euler.x=pi/2;objs.append(text)
 group('raum_5efe_ignition_coil_'+pair,objs,'ignition-coil-'+pair+'.glb')
coil('14','90919-02226',1)
coil('23','90919-02220',-1)

# Four physical leads: relaxed installed routes share the exact visual
# endpoint datum with the coil bracket. These are not measured cable lengths.
def lead(n):
 objs=[]
 # Boot sleeve reaches the plug terminal inside the project's 152mm well.
 objs.append(lathe('lead.plug_boot_open_bore',[(5,-104),(8.5,-104),(9.8,-101),(9.8,-92),(8,-88),(7.4,-15),(11,-8),(11,0),(7,4),(5,1)],rubber,n=64))
 for z in [-101,-97,-93]:objs.append(lathe('lead.plug_boot_seal_rib',[(8.8,z-1),(10.1,z-.4),(10.1,z+.6),(8.8,z+1)],rubber,n=48))
 splash=block('lead.square_splash_cover',(0,0,-1),(39,36,5),rubber,5)
 cut(splash,cylinder('_splash_cable_hole',6.8,10,(0,0,-1),rubber));objs.append(splash)
 objs.append(lathe('lead.top_strain_relief',[(3.7,-3),(8,-3),(8,4),(6.6,9),(5.8,15),(3.7,15)],rubber,n=64))
 points=[local_blender(q,n) for q in smooth(ROUTES[n-1])]
 objs.append(path('lead.relaxed_resistive_cable',points,3.55,wire))
 # Cable-end cylindrical boot fits over open tower rather than blocking it.
 centre=local_blender((TOWERS[n-1][0],COIL_END_Y,TOWERS[n-1][2]),n)
 x,y,z=centre
 objs.append(path('lead.coil_end_elbow',[(x+11,y,z+16),(x+4,y,z+14),(x,y,z+11),(x,y,z+3)],6.6,rubber))
 objs.append(lathe('lead.coil_socket_open_bore',[(9.7,-23),(12.2,-23),(13,-20),(12.2,-5),(10.4,1),(6.3,7),(3.6,7),(3.6,0),(9.7,0)],rubber,centre=centre,n=64))
 objs.append(lathe('lead.recessed_spring_contact',[(1.9,-29),(3.0,-29),(3,-7),(1.9,-7)],bright,centre=centre,n=48))
 for zz in [-19,-16]:objs.append(lathe('lead.coil_boot_grip_rib',[(12,zz-1),(13,zz-.5),(13,zz+.5),(12,zz+1)],rubber,centre=centre,n=48))
 # An identification sleeve denotes the cylinder lead without claiming a pinout.
 mark=label('lead.cylinder_identification',str(n),(10,0,2),5,white)
 objs.append(mark)
 group('raum_5efe_resistive_cord_'+str(n),objs,'ignition-lead-'+str(n)+'.glb')
for n in range(1,5):lead(n)

# Tower holder and the two cable clamps are independent plastic pieces, with
# open cable retention geometry as in the catalogue illustration.
def clip(name,positions,width,file,foot=False):
 objs=[]
 for x in positions:
  # open arc with arms rising toward the open mouth (not a solid ring)
  pts=[(x+5.5*cos(a),0,8+5.5*sin(a)) for a in [pi*.05 + i/45*pi*1.9 for i in range(46)]]
  # rotate arc so opening is upwards (first/last near high Z).
  pts=[(x-(z-8),y,8+(xx-x)) for xx,y,z in pts]
  for y in [-width/2+1.5,width/2-1.5]:
   objs.append(path(name+'.open_spring_jaw',[(xx,y,zz) for xx,_,zz in pts],1.5,dark))
  objs.append(block(name+'.base',(x,0,1),(14,width,3.6),dark,.9))
  objs.append(block(name+'.jaw_bridge',(x,0,3),(7,width,3.5),dark,1))
  for s in [-1,1]:objs.append(block(name+'.retention_lip',(x+s*4.5,0,12.4),(2.5,width,2),dark,.6))
 if len(positions)>1:objs.append(block(name+'.common_bridge',(0,0,1.2),(positions[-1]-positions[0],width,3),dark,1))
 if foot:
  tab=block(name+'.mount_tab',(positions[-1]+12,0,1.7),(20,width+3,4),dark,2)
  cut(tab,cylinder('_bolt_bore',3.5,8,(positions[-1]+15,0,1.7),dark));objs.append(tab)
 group(name,objs,file)
# Four independent connector retainers at the high-voltage towers; shape
# interpreted as an open keyed collar with two opposing retaining ears.
holder=lathe('tower_holder.open_keyed_collar',[(10.0,0),(13.7,0),(14.5,2),(14.5,7),(13.2,9),(12.9,9),(12.9,4),(10.0,4)],dark,n=80)
cut(holder,block('_holder_slot',(0,-14,6),(5,9,10),dark,.4))
holders=[holder]
for x in [-15,15]:
 holders.append(block('tower_holder.locking_lug',(x,0,4),(6,9,5),dark,1.5))
group('lead_holder_19539_11020',holders,'ignition-tower-holder.glb')
clip('resistive_clamp_90929_01258',[-14,0,14],13,'ignition-cord-clamp-1.glb',True)
clip('resistive_clamp_90464_00561',[-7,7],10,'ignition-cord-clamp-3.glb')

# Formed sheet carrier, coordinated mounting foot and side face datums.
# Two bolts plus one stud/nut attach to the cylinder head end in EPC 190368B.
plate=block('bracket.stamped_base',(0,0,0),(199,61,3.2),zinc,6)
for x in MOUNT_HOLES:cut(plate,cylinder('_coil_mount_hole',4.3,12,(x,0,0),zinc))
objs=[plate]
# Non-mounting rolled edge and pressed stiffeners outside the coil feet.
objs.append(block('bracket.outer_return_edge',(0,29.5,-6),(179,3,12),zinc,1))
for x in [-55,55]:objs.append(block('bracket.pressed_stiffener',(x,24,-2),(36,4,3),zinc,.8))
# In local Blender -Y points to engine end (+X after layout rotation).
# Three bent attachment tongues extend to the head plane, with open holes.
for x in HEAD_HOLES:
 arm=block('bracket.offset_attachment_arm',(x,-44,-1.5),(26,32,3.6),zinc,3);objs.append(arm)
 flange=block('bracket.vertical_head_attachment_ear',(x,-60,-12),(26,3.4,26),zinc,3)
 cut(flange,cylinder('_bracket_head_bore',4.5,12,(x,-60,-15),zinc,axis='Y'))
 objs.append(flange)
 # Small pressed gusset at each bend.
 objs.append(block('bracket.bend_gusset',(x+8,-54,-5),(5,12,9),zinc,.8))
group('raum_ignition_bracket_19968_11030',objs,'ignition-coil-bracket.glb')

# One separately identifiable small bolt; other catalogue hardware can be
# added when the exact item subtype is checked. Thread dimensions estimated.
bolt=[cylinder('bolt.hex_head',5.7,4.8,(0,0,2.4),zinc,verts=6),cylinder('bolt.captive_washer',7.6,1.3,(0,0,-.55),zinc),cylinder('bolt.shank',2.55,18,(0,0,-10),zinc),helix('bolt.visual_thread',2.5,3,-18.2,-2.3,1,zinc)]
group('raum_ignition_bolt_90119_06595',bolt,'ignition-bolt.glb')
print('IGNITION_ASSETS_GENERATED')
