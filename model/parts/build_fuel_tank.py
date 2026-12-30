"""Original illustrative EXZ10 fuel tank physical component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
from rear_body_datum import FILLER_UPPER,CAP_SEAT_START,CAP_SEAT_END,CAP_SEAT_Y,CAP_SEAT_Z
OUT=Path(os.environ.get('TANK_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('TANK_ONLY','').split(',')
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


steel=mat('Stamped coated fuel tank steel',(.20,.22,.225),.67,.49)
zinc=mat('Zinc plated metal',(.58,.60,.61),.8,.31)
rubber=mat('Fuel resistant elastomer appearance',(.05,.05,.045),.01,.66)
plastic=mat('Moulded dark polymer',(.035,.039,.042),0,.55)
ceramic=mat('Representative sender resistive substrate',(.76,.70,.56),0,.68)
copper=mat('Copper electrical contacts',(.62,.32,.11),.8,.29)
def save(n,objs):return group('tank_'+n.replace('-','_')+'_physical',objs,'tank-'+n+'.glb')
def ring(n,r0,r1,w,y,m,axis='Z',centre=(0,0,0)):
 return lathe(n,[(r0,y-w/2),(r1,y-w/2),(r1,y+w/2),(r0,y+w/2)],m,n=96,axis=axis,centre=centre)
def sweep(n,pts,outer,inner,m,segments=48):
 # Open, hollow bent tube; use transported frame with nonparallel reference.
 vs=[];fs=[];N=len(pts)
 for i,p in enumerate(pts):
  tangent=(Vector(pts[min(i+1,N-1)])-Vector(pts[max(i-1,0)])).normalized()
  ref=Vector((0,0,1)) if abs(tangent.z)<.95 else Vector((0,1,0))
  u=tangent.cross(ref).normalized();v=tangent.cross(u).normalized()
  for r in [outer,inner]:
   for j in range(segments):
    q=Vector(p)+r*(cos(2*pi*j/segments)*u+sin(2*pi*j/segments)*v);vs.append(tuple(q))
 for i in range(N-1):
  for j in range(segments):
   k=(j+1)%segments
   a=2*segments*i;b=2*segments*(i+1)
   fs.extend([(a+j,a+k,b+k,b+j),(a+segments+j,b+segments+j,b+segments+k,a+segments+k)])
 for i in [0,N-1]:
  a=2*segments*i
  for j in range(segments):
   k=(j+1)%segments;fs.append((a+j,a+segments+j,a+segments+k,a+k))
 return mesh(n,vs,fs,m)
def bolt(n,r,length,head,washer,m=zinc):
 shaft=cylinder(n+'.shank',r*.82,length,(0,0,-length/2),m,verts=64)
 h=cylinder(n+'.hex_head',head,head*.72,(0,0,head*.36),m,verts=6)
 w=ring(n+'.captive_washer',r,washer,1.1,-.55,m)
 return [shaft,h,w,helix(n+'.visual_thread',r*.82,r,-length+.65,-1.3,1,m)]
def open_hex(n,outer,r,depth,z,m,axis='Z'):
 o=cylinder(n,outer,depth,(0,0,z) if axis=='Z' else (z,0,0),m,axis=axis,verts=6)
 cut(o,cylinder('_bore',r,depth+6,(0,0,z) if axis=='Z' else (z,0,0),m,axis=axis,verts=72));return o
def sectors(n,r0,r1,z0,z1,a0,a1,m,steps=44):
 vs=[];fs=[]
 for z in [z0,z1]:
  for r in [r0,r1]:
   for i in range(steps+1):
    a=a0+(a1-a0)*i/steps;vs.append((r*cos(a),r*sin(a),z))
 N=steps+1
 for j in range(steps):
  fs += [(j,j+1,N+j+1,N+j),(2*N+j,3*N+j,3*N+j+1,2*N+j+1),(j,2*N+j,2*N+j+1,j+1),(N+j,N+j+1,3*N+j+1,3*N+j)]
 fs += [(0,N,3*N,2*N),(N-1,2*N-1,4*N-1,3*N-1)]
 return mesh(n,vs,fs,m,False)

# Original visual shell outline, based on EXZ10 manual and EPC drawing.
# Width and depth are representative, not measured dimensions or volume.
outline=[(-400,-218),(-360,-243),(-175,-243),(-135,-195),(-45,-195),(0,-236),(230,-248),(321,-210),(382,-142),(408,24),(396,154),(339,217),(222,235),(130,200),(-82,212),(-242,244),(-363,216),(-411,153),(-422,-91)]
def closed_smooth(pts,n=5):
 out=[]
 for i in range(len(pts)):
  a,b,c,d=[pts[k%len(pts)] for k in (i-1,i,i+1,i+2)]
  for j in range(n):
   t=j/n;out.append(tuple(.5*(2*b[k]+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-d[k])*t*t+(-a[k]+3*b[k]-3*c[k]+d[k])*t*t*t) for k in range(2)))
 return out
outline=closed_smooth(outline);N=len(outline)
# Closed sheet top/bottom surfaces, not solid tank masses. Annular rings,
# perimeter flange and inner/outer skins share real edge walls.
def half(n,sign):
 prof=[(1.018,0),(1.018,sign*3),(1.0,sign*3),(1.0,sign*17),(.985,sign*46),(.95,sign*70),(.88,sign*85),(.74,sign*89),(.18,sign*89),(.02,sign*89),(.02,sign*87),(.18,sign*87),(.74,sign*87),(.88,sign*83),(.947,sign*68),(.982,sign*45),(.996,sign*17),(.996,0)]
 v=[];f=[]
 for scale,z in prof:
  for x,y in outline:v.append((x*scale,y*scale,z))
 for i in range(len(prof)):
  if i==9:continue
  j=(i+1)%len(prof)
  for k in range(N):
   l=(k+1)%N;f.append((i*N+k,i*N+l,j*N+l,j*N+k))
 for i in (9,10):
  c=len(v);v.append((0,0,prof[i][1]))
  for k in range(N):f.append((i*N+k,i*N+(k+1)%N,c))
 o=mesh(n,v,f,steel)
 # Centre sealed on both sheet skins with triangulated disks.
 # Two top holes: pump and tank vent, plus filler attachment toward rear flank.
 # Radius and mounting pattern are illustrative.
 if sign>0:
  for x,y,r in [(-125,15,53),(15,-83,26),(235,102,26)]:
   cut(o,cylinder('_tank_opening',r,48,(x,y,86),steel,verts=96))
 return o
top=half('tank.stamped_upper_shell',1)
# Folded socket collars extend above stamped shell, not filled-in lids.
collars=[]
for x,y,r,outer in [(-125,15,53,66),(15,-83,26,34),(235,102,26,37)]:
 o=lathe('tank.open_service_neck',[(r,86),(outer,86),(outer,94),(r,94)],steel,n=96,centre=(x,y,0))
 for i in range(8 if r==53 else 4 if outer==34 else 5):
  count=8 if r==53 else 4 if outer==34 else 5;pitch=59 if r==53 else 29 if outer==34 else 31;a=2*pi*i/count+(pi/4 if outer==34 else 0);cut(o,cylinder('_neck_screw_hole',2.6 if r==53 else 2.8,16,(x+pitch*cos(a),y+pitch*sin(a),90),steel))
 collars.append(o)
ribs=[]
for x,y,L in [(180,-70,160),(235,-137,100),(-250,100,105),(-250,-110,105)]:
 ribs.append(block('tank.upper_raised_pressing',(x,y,90),(L,16,6),steel,2.5))
save('upper-shell',[top,*collars,*ribs])
save('lower-shell',[half('tank.stamped_lower_shell',-1),*[block('tank.lower_raised_pressing',(x,y,-90),(L,17,6),steel,2.5) for x,y,L in [(190,-70,175),(-230,45,190),(170,100,175)]]])
# Longitudinal formed ribs in top and bottom as independent welded sheet features
# integrated in the shell asset later if required. Four separate side spacers.
side=block('tank.side_spacer',(0,0,0),(46,30,5),zinc,2)
cut(side,cylinder('_mount_hole',5.5,20,(0,0,0),zinc))
save('side-spacer',[side])
save('mount-bolt',bolt('tank.side_mount_bolt',5,26,9,12))
gasket=lathe('tank.pump_access_annular_gasket',[(53,-1.6),(65,-1.6),(65,1.6),(53,1.6)],rubber)
for i in range(8):
 a=i*pi/4;cut(gasket,cylinder('_gasket_screw_clearance',2.8,12,(59*cos(a),59*sin(a),0),rubber))
save('pump-gasket',[gasket])
# Pump carrier top plate with mounting bores and central welded outlets.
plate=cylinder('tank.pump_carrier_plate',65,4,(0,0,0),zinc,verts=112)
for i in range(8):
 a=i*pi/4;cut(plate,cylinder('_mount_hole',2.8,16,(59*cos(a),59*sin(a),0),zinc))
for x,y,r in [(-14,10,5.5),(19,-12,4.1),(6,17,8.5)]:
 cut(plate,cylinder('_carrier_passage',r,16,(x,y,0),zinc))
save('pump-carrier-plate',[plate])
save('pump-plate-screw',bolt('tank.pump_plate_screw',2.5,10,4.8,5.6))
# Pump bracket legs and circular foot seat; reuse original pump parts in assembly.
bracket=block('carrier.formed_vertical_support',(27,0,-81),(3,27,162),zinc,1.2)
foot=ring('carrier.open_lower_pump_support',15,24,3,-166,zinc)
connect=block('carrier.folded_mount_ear',(22,0,-165),(15,24,3),zinc)
ear=block('carrier.sender_mounting_ear',(36,-8,-55),(38,3,24),zinc,1)
for x in [23,49]:cut(ear,cylinder('_sender_mount_bore',2,12,(x,-8,-55),zinc,'Y'))
save('pump-support',[bracket,foot,connect,ear])
save('pump-outlet-tube',[sweep('carrier.hollow_feed_outlet',smooth([(0,0,-27),(0,0,-19),(-14,10,-8),(-14,10,5),(-14,16,22),(-14,39,26),(-14,61,26)],7),4.6,3.2,zinc)])
save('pump-return-tube',[sweep('carrier.hollow_return_pipe',smooth([(19,-12,-100),(19,-12,-25),(19,-12,6),(19,-19,20),(19,-49,20)],7),4,2.6,zinc)])
# Sender separate float, arm, resistor and carrier parts.
sender=block('sender.moulded_resistor_housing',(0,0,0),(33,12,25),plastic,2)
cut(sender,block('_sender_resistor_recess',(0,5,0),(25,7,18),plastic,1.5))
for x in [-13,13]:cut(sender,cylinder('_fixing_hole',2.2,20,(x,0,0),plastic,'Y'))
save('sender-housing',[sender])
save('sender-float-arm',[path('sender.bent_float_arm',smooth([(0,0,0),(0,-8,0),(24,-8,-8),(68,-8,-25),(100,-8,-40)],8),1.8,zinc)])
save('sender-float',[block('sender.moulded_floating_body',(0,0,0),(36,23,24),plastic,4)])
save('sender-plate',[block('sender.ceramic_resistive_plate',(0,0,0),(25,2,15),ceramic,1),*[block('sender.representative_resistive_track',(-11+j*2,1.2,0),(1.1,.28,11-abs(5-j)*.55),copper,.1) for j in range(12)]])
save('sender-contact',[path('sender.flexible_sliding_contact',smooth([(-9,0,0),(0,0,0),(9,1,4)],8),1.4,copper)])
save('sender-screw',bolt('sender.mount_screw',2,18,3.8,4.5))
print('FUEL TANK INITIAL PARTS GENERATED')

# Electrical pass-through and connector cap are representative physical shapes.
socket=block('carrier.connector.insulated_pass_through',(0,0,0),(25,20,16),plastic,2.5)
cut(socket,block('_connector_socket',(0,0,6),(18,13,12),plastic,1))
save('pump-connector',[socket])
save('pump-connector-seal',[lathe('carrier.connector_round_pass_through_seal',[(8,-1.2),(12,-1.2),(12,1.2),(8,1.2)],rubber)])
save('connector-terminal',[block('carrier.flat_contact_pin',(0,0,0),(2.2,0.8,18),copper,.3)])
save('connector-screw',bolt('carrier.connector_retainer_screw',2,10,3.8,4.5))
# Two short insulated leads from carrier to pump; length/routing estimated.
def wire(n,points,r=1.4):return path(n,smooth(points,8),r,plastic)
save('pump-wire',[wire('carrier.insulated_pump_lead',[(-10,4,-67),(-18,-14,-49),(-7,-18,-30),(6,17,-9)]),
                  wire('carrier.insulated_pump_return',[(-4,4,-67),(-11,-8,-49),(-1,-6,-35),(10,17,-9)])])
# Access cover belongs to floor above tank. It is not part of the pressurised assembly.
cover=block('tank.floor_access_cover',(0,0,4),(174,144,7),steel,11)
rim=block('tank.floor_access_cover_rolled_rim',(0,0,0),(192,161,2.8),zinc,12)
for x,y in [(-83,-56),(83,-56),(-83,56),(83,56)]:cut(rim,cylinder('_hatch_mount_hole',3,12,(x,y,0),steel))
save('hatch-cover',[cover,rim])
seal=block('tank.hatch_seal_outer',(0,0,0),(189,158,4),rubber,12)
cut(seal,block('_inner_opening',(0,0,0),(170,139,10),rubber,11))
save('hatch-seal',[seal])
# Vent flange/valve/pipe: through openings, not visual solid placeholders.
ventfl=lathe('vent.open_mounting_flange',[(12,-2),(34,-2),(34,2),(12,2)],zinc)
for a in [pi/4,3*pi/4,5*pi/4,7*pi/4]:cut(ventfl,cylinder('_vent_mount',2.6,12,(29*cos(a),29*sin(a),0),zinc))
save('vent-flange',[ventfl])
ventg=ring('vent.open_gasket',26,34,2,0,rubber)
for a in [pi/4,3*pi/4,5*pi/4,7*pi/4]:cut(ventg,cylinder('_vent_mount',2.8,12,(29*cos(a),29*sin(a),0),rubber))
save('vent-gasket',[ventg])
save('vent-screw',bolt('vent.mounting_screw',2.4,10,4.3,5.2))
valve=lathe('vent.cutoff_valve.open_body',[(12,0),(23,0),(23,-23),(20,-31),(8,-31),(8,-27),(17,-27),(20,-22),(20,-4),(12,-4)],plastic)
for a in [0,pi/2,pi,3*pi/2]:
 x,y=18*cos(a),18*sin(a)
 p=cylinder('_side_opening',4,18,(x,y,-18),plastic,'X' if a in [0,pi] else 'Y',verts=48);cut(valve,p)
save('vent-cutoff-body',[valve])
save('vent-float',[cylinder('vent.representative_float',13,16,(0,0,0),plastic),cylinder('vent.float_stem',5,8,(0,0,12),plastic)])
save('vent-valve-seal',[ring('vent.elastomer_seat',5,12,2,0,rubber)])
save('vent-tube',[sweep('vent.hollow_formed_tube',[local_blender(v) for v in smooth([(15,98,83),(15,114,83),(36,125,83),(87,121,70),(158,111,51),(230,100,25),(300,95,-12),(380,93,-40)],10)],5,3.1,zinc),lathe('vent.open_welded_flange_adapter',[(3.1,98),(12,98),(12,100),(5,104),(3.1,104)],zinc,centre=(15,-83,0))])
# Lower filler flange, angled open welded lower filler pipe and connection hoses.
fillerf=lathe('filler.lower_pipe_flange',[(20.5,-2),(37,-2),(37,2),(20.5,2)],zinc)
for k in range(5):
 a=2*pi*k/5;cut(fillerf,cylinder('_filler_mount',3,14,(31*cos(a),31*sin(a),0),zinc))
save('filler-flange',[fillerf])
fg=ring('filler.lower_flange_gasket',21,37,2,0,rubber)
for k in range(5):
 a=2*pi*k/5;cut(fg,cylinder('_filler_gasket_mount',3.2,12,(31*cos(a),31*sin(a),0),rubber))
save('filler-gasket',[fg])
def route(n,pts,r,inner,m):
 return sweep(n,[local_blender(v) for v in smooth(pts,12)],r,inner,m,64)
lower=route('filler.lower_open_pipe',[(235,98,-102),(235,115,-102),(260,130,-102),(305,130,-105),(351,130,-105)],21,19,zinc)
cut(lower,cylinder('_open_breather_port',6.1,24,(305,84,130),zinc,'Y'))
save('lower-filler-pipe',[lower])
save('filler-hose',[route('filler.open_flexible_hose',[(343,130,-105),(370,130,-105),(401,143,-126),(430,166,-138),(445,166,-138)],24.5,21,rubber)])
upper=route('filler.upper_open_neck',FILLER_UPPER,21,19,zinc)
cut(upper,cylinder('_open_breather_port',6.1,24,(510,137,234),zinc,'Y'))
save('inlet-pipe',[upper,
                 lathe('filler.machined_cap_seat',[(19.2,CAP_SEAT_START),(25,CAP_SEAT_START),(25,CAP_SEAT_END),(19.2,CAP_SEAT_END)],zinc,n=96,axis='X',centre=(0,-CAP_SEAT_Z,CAP_SEAT_Y))])
# Note: local Blender axis='X' profile-centre (x,y,z) straight tube aligns with q.
# A 280 mm catalogue breather hose, actual route here representative.
save('filler-breather-hose',[route('filler.breather_hose',[(305,130,-70),(305,130,-40),(345,155,-36),(405,170,-55),(460,200,-76),(510,234,-98),(510,234,-122)],8.5,6.0,rubber)])
# Two welded breather nipples, visibly open, at interfaces.
save('filler-breather-nipple',[lathe('filler.open_breather_nipple',[(6,-13),(8,-13),(8,-9),(7.5,-7),(7.5,13),(6,13)],zinc)])
def clamp(n,inner,outer,w):
 band=sectors(n+'.open_band',inner,outer,-w/2,w/2,.13,2*pi-.13,zinc,96)
 ears=[]
 for y in [-3.6,3.6]:
  e=block(n+'.clamp_ear',(outer+4,y,0),(12,3,w),zinc,1.1);cut(e,cylinder('_screw_through',2.6,11,(outer+5,y,0),zinc,'Y'));ears.append(e)
 return [band,*ears]
save('filler-clamp',clamp('filler.main_clamp',24.6,26.2,12))
save('breather-clamp',clamp('filler.breather_clamp',8.6,10.0,9))
save('clamp-screw',bolt('filler.clamp_screw',2.4,16,4.5,5.2))
# Cap knob, threaded plug and seal. Original generic shape with actual thread relief.
cap=lathe('filler.cap.moulded_grip_shell',[(26,-4),(33,-4),(34,5),(31,10),(3,10),(3,6),(26,6)],plastic,n=128)
handle=block('filler.cap.moulded_hand_grip',(0,0,12),(56,13,12),plastic,3.6)
for a in [j*pi/8 for j in range(16)]:
 rib=block('filler.cap.radial_grip_rib',(32*cos(a),32*sin(a),2),(4,5,12),plastic,1);rib.rotation_euler.z=a
 if a==0:ribs_cap=[]
 ribs_cap.append(rib)
save('filler-cap',[cap,handle,cylinder('filler.cap.closed_crown',28,4,(0,0,6),plastic),*ribs_cap])
save('cap-thread',[lathe('filler.cap.hollow_threaded_plug',[(12,-24),(17,-24),(17.4,-20),(17.4,-3),(26,-3),(26,1),(12,1)],plastic),helix('filler.cap.outer_thread',17.4,18.9,-20,-5,4,plastic)])
save('cap-gasket',[ring('filler.cap.sealing_ring',20,25,3,0,rubber)])
# Distinct stamped filler shield and rear floor heat shield; shape representative.
def shield_mesh(n,L,W,rise,m):
 xs=[-L/2,-L/2+14,-L*.32,-L*.15,0,L*.15,L*.32,L/2-14,L/2]
 ys=[-W/2,-W*.39,-W*.26,-W*.13,0,W*.13,W*.26,W*.39,W/2]
 v=[];f=[]
 for thick in [0,1.5]:
  for j,x in enumerate(xs):
   for k,y in enumerate(ys):
    z=rise*(1-(2*y/W)**2)+2.2*(j%2)+thick;v.append((x,y,z))
 nx=len(xs);ny=len(ys);o=nx*ny
 for j in range(nx-1):
  for k in range(ny-1):
   a=j*ny+k;b=a+ny;f.extend([(a,a+1,b+1,b),(o+a,o+b,o+b+1,o+a+1)])
 for j in [0,nx-1]:
  for k in range(ny-1):
   a=j*ny+k;f.append((a,o+a,o+a+1,a+1))
 for k in [0,ny-1]:
  for j in range(nx-1):
   a=j*ny+k;f.append((a,a+ny,o+a+ny,o+a))
 return mesh(n,v,f,m)
shield=mat('Aluminized sheet heat protector',(.70,.68,.62),.77,.42)
def shield_with_tabs(n,L,W,rise):
 o=shield_mesh(n,L,W,rise,shield)
 tabs=[]
 for x in [-L/2+15,L/2-15]:
  for y in [-W/2-8,W/2+8]:
   b=block(n+'.mount_tab',(x,y,1),(20,19,2),shield,2);cut(b,cylinder('_mount_hole',3.2,12,(x,y,1),shield));tabs.append(b)
 return [o,*tabs]
save('filler-shield',shield_with_tabs('filler.curved_protector',220,105,35))
save('tank-heat-shield',shield_with_tabs('tank.rear_floor_heat_shield',240,130,24))
save('shield-bolt',bolt('tank.shield_mount_bolt',3,14,5.5,7))
print('FUEL TANK COMPLETE DRAFT ASSETS GENERATED')
# Filler neck enclosure rings and two open guards; attachment to body remains illustrative.
save('inlet-box-ring-one',[lathe('filler.inlet_box.outer_ring',[(26,-4),(43,-4),(43,2),(40,5),(26,5)],rubber)])
save('inlet-box-ring-two',[lathe('filler.inlet_box.inner_ring',[(25,-4),(36,-4),(40,2),(39,5),(25,5)],plastic)])
save('filler-cover',[sectors('filler.open_curved_tube_cover',24,27,-29,29,-.15,pi+.15,plastic,72)])
save('filler-protector',shield_with_tabs('filler.longitudinal_pipe_protector',170,83,32))
