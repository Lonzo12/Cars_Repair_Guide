"""Original educational EXZ10 5E-FE intake and exhaust manifold geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('MANIFOLD_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Original 5E-FE visual geometry based on EXZ10 EPC 1701, 2211 and
# actual removed-engine photos. Port spacings reuse our educational head
# datum, not a factory port drawing. Millimetres, Blender Z-up.
cast=mat('Grey cast aluminium intake',(.49,.52,.54),.69,.43)
mach=mat('Machined gasket face',(.66,.69,.71),.81,.27)
steel=mat('Steel throttle shaft and fasteners',(.42,.45,.48),.85,.31)
zinc=mat('Zinc plated hardware',(.57,.60,.63),.79,.32)
brass=mat('Throttle brass plate and terminals',(.62,.43,.14),.72,.28)
oxide=mat('Oxidised cast iron exhaust',(.25,.18,.14),.61,.60)
shieldmat=mat('Stamped heat shield',(.55,.55,.51),.76,.43)
gasketmat=mat('Graphite fibre gasket',(.22,.25,.24),.12,.71)
metal_gasket=mat('Embossed stainless gasket',(.58,.59,.60),.84,.36)
rubber=mat('Rubber sealing ring',(.025,.029,.026),.03,.68)
poly=mat('Black injection moulded sensor',(.038,.047,.054),.02,.56)
copper=mat('Copper actuator winding',(.6,.25,.10),.8,.31)
green=mat('Blue-green injector connector',(.08,.30,.32),.05,.48)
bronze=mat('Fuel injector body steel',(.42,.34,.21),.76,.32)
def save(name,objs):
 only=os.environ.get('MANIFOLD_ONLY','').split(',')
 if only!=[''] and name not in only:return None
 return group('manifold_'+name.replace('-','_')+'_physical',objs,'manifold-'+name+'.glb')
def join(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Original casting union','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def smooth(points,n=7):
 # Catmull-Rom centerline and endpoint tangents. Endpoints remain exact.
 p=list(map(Vector,points));out=[]
 for j in range(len(p)-1):
  a,b,c,d=p[max(0,j-1)],p[j],p[j+1],p[min(len(p)-1,j+2)]
  for k in range(n):
   t=k/n
   out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
 out.append(tuple(p[-1]));return out
def tube(name,points,ro,ri,m,n=64,sub=6):
 pts=smooth(points,sub) if sub>1 else points;v=[];f=[]
 for j,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(0,j-1)])).normalized()
  a=Vector((1,0,0));a=a-t*a.dot(t)
  if a.length<.1:a=Vector((0,1,0));a=a-t*a.dot(t)
  a.normalize();b=t.cross(a)
  # optionally radius changes along length
  w=j/(len(pts)-1)
  for rad in [ro,ri]:
   r=rad[0]+(rad[1]-rad[0])*w if isinstance(rad,tuple) else rad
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
stations=[-132,-44,44,132]
def flange(name,y,depth,m,r=15.5):
 o=block(name,(0,y,0),(338,depth,47),m,4 if depth>3 else .6)
 for x in stations:
  cut(o,cylinder('_open_port',r,depth+8,(x,y,0),m,'Y',88))
  for dx in [-25,25]:cut(o,cylinder('_stud_hole',4.2,depth+8,(x+dx,y,0),m,'Y',48))
 return o
# One cast intake manifold: machined head flange, four long hollow curved
# runners entering a hollow common plenum, and throttle flange at left end.
fl=flange('intake.manifold.machined_four_port_flange',4,8,mach)
objs=[fl]
# Outer plenum rounded on both ends, cavity and throttle throat actually open.
# X axis; forward port centre Y=105,Z=144.
pl=lathe('intake.manifold.hollow_cast_plenum',[(29,-153),(36,-153),(43,-142),(48,-129),(49,-108),(49,105),(46,128),(38,142),(2,146),(.15,143),(.15,136),(33,134),(39,123),(41,104),(41,-108),(40,-128),(34,-140),(29,-144)],cast,n=128,centre=(0,105,144),axis='X')
# Close the axial cap centre: lathe's 0.15 mm numerical core is not a real bleed hole.
join(pl,cylinder('_closed_plenum_cap_centre',2.0,7, (140,105,144),cast,'X',64))
for x in stations:
 end=x*.74
 # Four open connections to plenum; upper end of runner penetrates cavity.
 cut(pl,cylinder('_plenum_runner_port',15.5,57,(end,105,107),cast,'Z',72))
 objs.append(tube('intake.manifold.hollow_curved_runner',[(x,8,0),(x,28,1),(x,53,13),(x*.97,90,40),(x*.87,124,73),(end,120,98),(end,105,116)],(20,19),15.2,cast))
cut(pl,cylinder('_brake_booster_vacuum_through_port',4.5,36,(115,105,190),cast,'Z',64))
objs.append(pl)
objs.append(lathe('intake.manifold.integral_brake_booster_vacuum_takeoff',[(4.5,186),(8.2,186),(7.2,197),(6.5,210),(7.5,210),(7.5,213),(4.5,213)],cast,n=80,centre=(115,105,0)))
thfl=block('intake.manifold.machined_throttle_flange',(-153,105,144),(9,79,79),mach,5)
cut(thfl,cylinder('_throttle_flange_open_bore',29,25,(-153,105,144),mach,'X',96))
for u in [-30,30]:
 for v in [-30,30]:cut(thfl,cylinder('_throttle_flange_bolt_hole',4.2,25,(-153,105+u,144+v),mach,'X',48))
objs.append(thfl)
# Vacuum take-off and injector bosses cast integrally, hollow where visible.
objs.append(lathe('intake.manifold.vacuum_nipple',[(2.7,188),(5,188),(5,203),(6,205),(2.7,205)],cast,n=64,centre=(70,105,0)))
for x in stations:
 o=lathe('intake.manifold.open_injector_boss',[(6.2,12),(12,12),(12,28),(9,30),(6.2,30)],mach,n=64,centre=(x,22,0))
 objs.append(o)
save('intake-casting',objs)
save('intake-gasket',[flange('intake.gasket.open_four_port_graphite',0,1.3,gasketmat,15.5)])
# Cast manifold stay and surge tank stay, pressed/ribbed open bolt eyes.
def stay(name,L,w,h,offset=0):
 o=block('intake.'+name+'.pressed_steel_stay',(0,0,0),(w,h,L),steel,2.2)
 for z in [-L/2+10,L/2-10]:
  cut(o,cylinder('_stay_bolt_hole',4.3,h+16,(0,0,z),steel,'Y',56))
 ribs=[o,block('intake.'+name+'.formed_stiffening_rib',(0,h/2+1,0),(w*.54,4,L-32),steel,1.2)]
 return save(name,ribs)
stay('manifold-stay',120,27,5)
stay('surge-stay',90,22,4.5)
stay('exhaust-support',102,24,5)
# Exhaust manifold one cast 4-to-1, gas channels actual hollow shell.
# Outward direction -Y, down to collector under port center.
objs=[flange('exhaust.manifold.machined_four_port_flange',-4,8,oxide,15.5)]
# Collector cup widening at top; four runners blend into open upper volume.
coll=lathe('exhaust.manifold.hollow_merge_collector',[(24,-135),(29,-135),(34,-130),(39,-112),(43,-93),(39,-78),(34,-78),(34,-86),(37,-94),(35,-112),(27,-130),(24,-130)],oxide,n=128,centre=(12,-104,0))
# End of four runners in top of collector bowl; bore open at ends.
for k,x in enumerate(stations):
 side=-1 if x<0 else 1
 end=12+side*(22 if abs(x)>50 else 7)
 objs.append(tube('exhaust.manifold.hollow_cast_runner',[(x,-8,0),(x,-31,-3),(x*.94,-63,-18),(x*.62,-91,-40),(end,-104,-75),(end,-104,-98)],(20,18),15,oxide))
cut(coll,cylinder('_oxygen_sensor_probe_opening',8.6,37,(24,-132,-86),oxide,'Z',96))
objs.append(coll)
out=block('exhaust.manifold.outlet_flange',(12,-104,-135),(85,68,8),oxide,6)
cut(out,cylinder('_exhaust_collector_open_bore',24,26,(12,-104,-135),oxide,'Z',92))
out_mounts=[(-21,-104),(43,-104)]
for x,y in out_mounts:cut(out,cylinder('_exhaust_flange_stud_hole',5.8,25,(x,y,-135),oxide,verts=56))
objs.append(out)
# Sensor threaded boss visual, no pinout or calibration.
objs.append(lathe('exhaust.manifold.oxygen_sensor_thread_boss',[(8.5,-83),(13,-83),(13,-58),(8.5,-58)],oxide,n=64,centre=(24,-132,0)))
save('exhaust-casting',objs)
save('exhaust-gasket',[flange('exhaust.gasket.open_stainless_gasket',0,1.6,metal_gasket,15.5)])
# Stamped rounded, three actual vent apertures and return lips.
outline=[(-150,40),(-142,63),(-123,73),(123,73),(142,63),(150,40),(143,15),(126,-23),(89,-56),(43,-73),(-43,-73),(-89,-56),(-126,-23),(-143,15)]
n=len(outline)
v=[(x,y,z) for y in [-1.5,1.5] for x,z in outline]
f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
sh=mesh('exhaust.heat_shield.pressed_face',v,f,shieldmat,False)
# Three slots are real cutouts in an approximately stamped tapered plate.
for x,z,w,h in [(-73,24,65,17),(73,24,65,17),(0,-9,17,61)]:
 cut(sh,block('_vent_open_slot',(x,0,z),(w,16,h),shieldmat,4))
for x,z in [(-130,43),(130,43),(-47,-54),(47,-54)]:cut(sh,cylinder('_shield_screw_hole',3.5,16,(x,0,z),shieldmat,'Y',56))
# Formed return lip follows the tapered perimeter, not straight box walls.
v=[];f=[]
for y,scale in [(-1.5,1),(17,.97),(17,.955),(.8,.985)]:
 v.extend((x*scale,y,z*scale) for x,z in outline)
for band in range(4):
 for j in range(n):f.append((band*n+j,band*n+(j+1)%n,((band+1)%4)*n+(j+1)%n,((band+1)%4)*n+j))
save('heat-shield',[sh,mesh('exhaust.heat_shield.formed_perimeter_return',v,f,shieldmat,False)])
# Tiny fasteners individually inspectable. Studs in visual sizes; no thread
# specification is asserted without exact source.
def bolt(name,r,L,head,h,pitch=1):
 save(name,[cylinder('manifolds.'+name+'.hex_head',head,h,(0,0,h/2),zinc,verts=6),cylinder('manifolds.'+name+'.shank',r,L,(0,0,-L/2),steel),helix('manifolds.'+name+'.thread',r,r+.32,-L+.25,-L+min(L-1,16),pitch,zinc)])
def stud(name,r,L,pitch=1.25):
 save(name,[cylinder('manifolds.'+name+'.stud_shank',r,L,(0,0,0),steel),helix('manifolds.'+name+'.inner_thread',r,r+.35,-L/2+.2,-L/2+9,pitch,zinc),helix('manifolds.'+name+'.outer_thread',r,r+.35,L/2-10,L/2-.2,pitch,zinc)])
def nut(name,r,h,head):
 o=cylinder('manifolds.'+name+'.hex_nut',head,h,(0,0,h/2),zinc,verts=6);cut(o,cylinder('_nut_open_bore',r,2*h+4,(0,0,h/2),steel,verts=80));save(name,[o])
stud('head-stud-eight',3.65,33)
stud('head-stud-ten',4.6,39,1.5)
nut('head-nut-ten',4.5,9,8.5)
bolt('stay-bolt',3.65,24,6.5,5,1.25)
bolt('shield-bolt',2.8,14,5.5,4)
# Throttle body axis X, inlet toward negative X (toward rear of vehicle).
# Standalone face datum X=0, installed onto plenum negative-X flange.
body=block('throttle.body.machined_cast_flange',(-4,0,0),(8,79,79),mach,5)
# The visual inlet neck tapers to meet the earlier 60 mm-ID rubber cuff.
# These joined surfaces are approximate; no factory fitting dimensions claimed.
join(body,lathe('_cast_barrel_outer',[(28,-64),(30.1,-64),(30.1,-52),(38,-45),(38,-3.5),(28,-3.5)],cast,n=112,axis='X'))
cut(body,cylinder('_main_throttle_open_bore',29,84,(-32,0,0),mach,'X',112))
for y in [-30,30]:
 for z in [-30,30]:cut(body,cylinder('_mount_through_port',4.2,18,(-4,y,z),mach,'X',56))
# Shaft perpendicular to intake bore Z axis. Real shaft bore plus cheeks.
for z in [-35,35]:join(body,cylinder('_shaft_cast_boss',10,12,(-33,0,z),cast,'Z',64))
cut(body,cylinder('_butterfly_shaft_bore',4.3,105,(-33,0,0),mach,verts=80))
# Idle air bypass housing under the throttle throat with open port.
idle=block('throttle.body.idle_valve_mating_pad',(-28,0,-35),(45,54,7),cast,4)
for y in [-13,13]:cut(idle,cylinder('_idle_bypass_passage',5.8,18,(-29,y,-35),cast,verts=64))
save('throttle-housing',[body,idle,lathe('throttle.body.open_inlet_retention_bead',[(29,-64),(30.1,-64),(31.4,-62),(30.1,-60),(29,-60)],mach,n=96,axis='X')])
fl=block('throttle.gasket.open_mating_flange',(0,0,0),(1.4,79,79),gasketmat,.5)
# Subtract physical holes rather than exporting a blank plate.
cut(fl,cylinder('_throttle_gasket_bore',29,10,(0,0,0),gasketmat,'X',96))
for y in [-30,30]:
 for z in [-30,30]:cut(fl,cylinder('_throttle_gasket_hole',4.2,10,(0,y,z),gasketmat,'X',56))
save('throttle-gasket',[fl])
plate=cylinder('throttle.butterfly.circular_brass_plate',28.5,2.2,(0,0,0),brass,'X',112)
for z in [-11.4,11.4]:cut(plate,cylinder('_butterfly_screw_hole',1.35,9,(0,0,z),brass,'X',48))
save('butterfly-plate',[plate])
shaft=lathe('throttle.shaft.stepped_spindle',[(.05,-49),(4,-49),(4,-32),(3.7,-30),(3.7,32),(4,35),(4,45),(3,49),(.05,49)],steel,n=96)
cut(shaft,block('_butterfly_plate_slot',(0,0,0),(2.4,11,58),steel,.35))
for z in [-11.4,11.4]:cut(shaft,cylinder('_shaft_screw_hole',1.35,12,(0,0,z),steel,'X',48))
save('butterfly-shaft',[shaft])
bolt('butterfly-screw',1.25,7,2.5,1.8,.45)
# Curved cable drum with genuine groove and spring ear, shaft-axis Z.
cam=lathe('throttle.cable_cam.open_grooved_drum',[(4,-3),(20,-3),(24,0),(24,2),(20,3),(20,6),(23,7),(23,10),(4,10)],steel,n=100)
ear=block('throttle.cable_cam.spring_stop_ear',(20,0,3),(17,8,4),steel,1.5);cut(ear,cylinder('_cable_anchor_hole',2.3,10,(23,0,3),steel,verts=48))
# A separate approximate accelerator anchor, opposite the existing A/T cable ear.
# Exact dual-cable cam construction is not established.
second=block('throttle.cable_cam.illustrative_second_cable_ear',(-23,0,3),(13,8,4),steel,1.5);cut(second,cylinder('_second_cable_anchor_hole',2.5,10,(-27,0,3),steel,verts=48))
save('throttle-cam',[cam,ear,second])
pts=[(12*cos(j*math.tau*6/260),12*sin(j*math.tau*6/260),j*13/260) for j in range(261)]
pts=[(23,0,-1)]+pts+[(24,0,15)]
save('throttle-return-spring',[path('throttle.return_spring.open_torsion_helix',pts,1.05,steel)])
save('throttle-shaft-washer',[lathe('throttle.shaft_washer.open_ring',[(4,-.7),(8,-.7),(8,.7),(4,.7)],zinc,n=80)])
nut('throttle-shaft-nut',3.8,5,6.5)
stud('throttle-mount-stud',3.65,28)
bolt('throttle-mount-bolt',3.65,25,6.5,5,1.25)
# TPS housing, real hollow connector and shaft opening. Physical electrical
# sensor represented as outer housing and generic internal rotor, no pinout.
sens=block('throttle.tps.hollow_sensor_shell',(0,0,6),(42,38,15),poly,4)
cut(sens,cylinder('_tps_shaft_socket',5.2,12,(0,0,-2),poly,verts=72))
for x in [-17,17]:cut(sens,cylinder('_tps_mounting_hole',2.7,28,(x,0,6),poly,verts=56))
socket=block('throttle.tps.hollow_connector',(0,23,8),(23,23,14),poly,2.5)
cut(socket,block('_tps_connector_cavity',(0,29,8),(16,16,9),poly,1.5))
save('throttle-tps',[sens,socket,*[block('throttle.tps.connector_terminal',(x,27,8),(1.8,9,1.6),brass,.2) for x in [-5,0,5]]])
save('throttle-tps-rotor',[lathe('throttle.tps.rotating_shaft_coupler',[(3.7,0),(10,0),(10,4),(3.7,4)],poly,n=80),block('throttle.tps.rotating_contact',(6,0,4),(7,2,1.1),brass,.2)])
bolt('tps-screw',2.35,11,4.4,3.2)
# Separate idle speed control (ISC) housing, rotor/pintle, coil, cover.
idle=block('throttle.isc.cast_housing',(0,0,-10),(47,54,20),cast,4)
for y in [-13,13]:
 cut(idle,cylinder('_isc_open_air_port',5.9,30,(0,y,-10),cast,verts=72))
cut(idle,cylinder('_isc_actuator_bore',9.5,34,(0,0,-17),cast,verts=80))
for x in [-18,18]:
 for y in [-21,21]:cut(idle,cylinder('_isc_screw_bore',2.7,34,(x,y,-10),cast,verts=48))
save('isc-housing',[idle])
g=block('throttle.isc.open_cover_gasket',(0,0,0),(45,52,1.2),gasketmat,.4)
for y in [-13,13]:cut(g,cylinder('_isc_gasket_port',5.9,10,(0,y,0),gasketmat,verts=64))
for x in [-18,18]:
 for y in [-21,21]:cut(g,cylinder('_isc_gasket_screw_hole',2.7,10,(x,y,0),gasketmat,verts=48))
save('isc-gasket',[g])
save('isc-pintle',[lathe('throttle.isc.valve_pintle',[(.1,0),(3,0),(5,5),(6.5,12),(3.5,13),(3.5,22),(.1,22)],steel,n=96)])
save('isc-coil',[lathe('throttle.isc.open_coil_bobbin',[(5,-1),(12,-1),(12,18),(5,18)],poly,n=80),path('throttle.isc.illustrative_copper_winding',[(11.9*cos(j*math.tau*18/500),11.9*sin(j*math.tau*18/500),j*17/500) for j in range(501)],.43,copper)])
cover=block('throttle.isc.actuator_cover',(0,0,-7),(34,34,19),poly,3)
cut(cover,cylinder('_isc_cover_hollow_bore',12.5,23,(0,0,-1),poly,verts=80))
socket=block('throttle.isc.connector_open_shell',(0,19,-8),(22,24,15),poly,2)
cut(socket,block('_isc_connector_cavity',(0,26,-8),(15,12,9),poly,1))
save('isc-cover',[cover,socket,*[block('throttle.isc.pin',(x,25,-8),(1.7,8,1.6),brass,.25) for x in [-5,0,5]]])
bolt('isc-screw',2.35,16,4.4,3.2)
# Fuel rail and four identical removable injectors with independent sealing
# O-rings, lower cushions and delivery spacers. No flow or pressure model.
rail=lathe('fuel.rail.hollow_delivery_pipe',[(6,-153),(10,-153),(12,-150),(12,150),(10,153),(6,153)],steel,n=96,axis='X')
objs=[rail]
for x in stations:
 # Injector cup open bore, downward axis Z.
 objs.append(lathe('fuel.rail.open_injector_cup',[(7.5,-17),(11,-17),(11,-2),(7.5,-2)],mach,n=80,centre=(x,0,0)))
 for u in [0]:cut(rail,cylinder('_rail_feed_hole',5.8,20,(x,0,-5),steel,verts=64))
for x in [-115,115]:
 ear=block('fuel.rail.mounting_ear',(x,18,0),(20,34,5),steel,3)
 cut(ear,cylinder('_rail_mount_bore',4.1,15,(x,26,0),steel,verts=56));objs.append(ear)
save('fuel-rail',objs)
inj=[lathe('fuel.injector.steel_body_and_inlet',[(5.9,-28),(7.5,-28),(8,-25),(8,-7),(10,-5),(10,10),(7,14),(7,24),(6,27),(3,27),(3,19),(2.6,16),(2.6,-20),(3,-24),(3,-28)],bronze,n=96)]
# Insulated connector side and open socket.
shell=block('fuel.injector.electrical_connector',(11,0,2),(19,17,15),green,2.5)
cut(shell,block('_injector_socket_void',(17,0,2),(12,11,9),green,1.3))
inj.append(shell)
for y in [-3,3]:inj.append(block('fuel.injector.connector_terminal',(16,y,2),(8,1.6,1.7),brass,.25))
save('injector-body',inj)
save('injector-oring',[path('fuel.injector.upper_o_ring',[(6.4*cos(j*math.tau/96),6.4*sin(j*math.tau/96),0) for j in range(96)],1.25,rubber,True)])
save('injector-insulator',[lathe('fuel.injector.lower_vibration_insulator',[(6.2,-3),(11,-3),(12,-1),(12,3),(6.2,3)],rubber,n=88)])
save('fuel-rail-spacer',[lathe('fuel.rail.mounting_spacer_open_tube',[(4.2,-8),(8.8,-8),(8.8,8),(4.2,8)],poly,n=80)])
bolt('fuel-rail-bolt',3.65,27,6.6,5,1.25)
# Rail-end pressure regulator and pulsation damper, external visual shells
# and diaphragms. No pressure rating or functional fuel-system design.
reg=[lathe('fuel.regulator.pressed_shell',[(.1,-5),(23,-5),(25,-2),(25,6),(21,12),(17,14),(10,14),(10,8),(15,7),(19,3),(19,0),(.1,0)],mach,n=112),lathe('fuel.regulator.vacuum_nipple',[(2,14),(4,14),(4,27),(2,27)],zinc,n=64),lathe('fuel.regulator.rail_connector_open',[(4,-21),(8,-21),(9,-17),(9,-5),(4,-5)],mach,n=80)]
save('fuel-regulator',reg)
save('fuel-regulator-diaphragm',[lathe('fuel.regulator.flexible_diaphragm',[(.1,-1),(13,-1),(21,-2),(22,0),(21,2),(13,1),(.1,1)],rubber,n=96)])
save('fuel-damper',[lathe('fuel.pulsation_damper.pressed_shell',[(.1,-5),(19,-5),(21,-2),(21,8),(18,12),(.1,12),(.1,8),(15,8),(16,3),(16,0),(.1,0)],steel,n=96),lathe('fuel.pulsation_damper.open_connector',[(3.2,-21),(7,-21),(7,-13),(8,-9),(10.4,-8),(10.4,-5),(3.2,-5)],mach,n=80)])
print('MANIFOLD_ALL_COMPONENTS_GENERATED',flush=True)
