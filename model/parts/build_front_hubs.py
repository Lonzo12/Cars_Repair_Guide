"""Original illustrative front hub bearing, vented rotor and steering knuckles for EXZ10."""
import bpy, math, bmesh, os, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('HUB_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('HUB_ONLY','').split(',')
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




steel=mat('Machined hardened steel appearance',(.48,.50,.52),.85,.32)
zinc=mat('Plated transmission fastener',(.62,.63,.61),.82,.32)
stamped=mat('Dark stamped steel converter shell',(.31,.29,.27),.8,.4)
cast=mat('Cast aluminium front pump housing',(.50,.52,.54),.66,.45)
bronze=mat('Bronze thrust washer appearance',(.66,.46,.23),.82,.33)
friction=mat('Lock-up clutch friction material',(.27,.18,.095),.12,.75)
rubber=mat('ATF resistant seal appearance',(.045,.04,.038),.01,.65)
def save(n,objs):return group('front_hub_'+n.replace('-','_')+'_physical',objs,'front-hub-'+n+'.glb')
def ring(n,r0,r1,w,y,m,axis='Z',centre=(0,0,0)):
 return lathe(n,[(r0,y-w/2),(r1,y-w/2),(r1,y+w/2),(r0,y+w/2)],m,n=96,axis=axis,centre=centre)
def sweep(n,pts,outer,inner,m,segments=48):
 # Open, hollow bent tube; use transported frame with nonparallel reference.
 vs=[];fs=[];N=len(pts);last_u=None
 for i,p in enumerate(pts):
  tangent=(Vector(pts[min(i+1,N-1)])-Vector(pts[max(i-1,0)])).normalized()
  if last_u is None:
   ref=Vector((0,0,1)) if abs(tangent.z)<.95 else Vector((0,1,0));u=tangent.cross(ref).normalized()
  else:u=(last_u-tangent*last_u.dot(tangent)).normalized()
  last_u=u;v=tangent.cross(u).normalized()
  for r in [outer(i,N) if callable(outer) else outer,inner(i,N) if callable(inner) else inner]:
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
def axial_bolt(n,r,L,head,washer):return bolt(n,r,L,head,washer)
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

polished=mat('Polished wheel bearing steel',(.59,.61,.63),.88,.25)
grey=mat('Cast wheel end carbon steel',(.28,.30,.31),.76,.53)
cast_iron=mat('Vented cast iron friction rotor',(.32,.33,.34),.75,.49)
disc_face=mat('Machined brake rotor surfaces',(.53,.55,.56),.74,.42)
cage_m=mat('Dark bearing cage',(.20,.22,.23),.45,.42)
seal_m=mat('Wheel bearing seal rubber',(.05,.05,.055),.03,.63)
def axial(n,p,m,N=120):return lathe(n,p,m,n=N,axis='X')
def xring(n,r0,r1,x0,x1,m):return axial(n,[(r0,x0),(r1,x0),(r1,x1),(r0,x1)],m)
def axial_cyl(n,r,d,x,y,z,m,N=64):return cylinder(n,r,d,(x,y,z),m,'X',N)
def axial_thread(n,r0,r1,x0,x1,p,m):
 o=helix(n,r0,r1,x0,x1,p,m);o.rotation_euler.y=pi/2;return o
def polar(a,r):return (-r*sin(a),r*cos(a))
# Hub is one casting with bore, bearing seat, wheel flange and open stud
# bores. The separate four studs are not modeled as part of the casting.
hub=axial('hub.flange_and_bearing_seat',[(15.45,-37),(19,-37),(19,-8),(23,-5),(55,-5),(59,-2),(59,4),(55,6),(27.45,6),(27.45,12),(15.45,12)],grey)
for j in range(4):
 y,z=polar(j*pi/2,50);cut(hub,axial_cyl('_stud_bore',6.4,22,0,y,z,steel,48))
save('flange',[hub])
save('stud',[axial('wheel_stud.integral_head_and_shank',[(.1,-7),(9,-7),(9,-3),(6.7,-3),(6.7,4),(5.6,4),(5.6,31),(5.0,33),(.1,33)],zinc,80),
 axial_thread('wheel_stud.representative_thread',5.6,6.1,5,31,1.5,zinc)])
# 38 x 71 x 33/30 mm envelope from catalogued aftermarket equivalents.
# Groove form, ball count, contact angles and cages are illustrative.
save('bearing-outer-race',[axial('hub_bearing.one_piece_outer_race_two_grooves',[(29.3,-16.5),(35.5,-16.5),(35.5,16.5),(29.3,16.5),(29.1,12),(31.25,8),(29.1,4),(28,0),(29.1,-4),(31.25,-8),(29.1,-12)],polished)])
save('bearing-inner-race',[axial('hub_bearing.separate_inner_race',[(19,-7.5),(24,-7.5),(24,-4.7),(23.1,-2),(22.55,0),(23.1,2),(24,4.7),(24,7.5),(19,7.5)],polished)])
# Each cage is a single physical component with open slots; side rails and
# tangential bridges modeled geometrically rather than decals.
cg=[xring('bearing.cage_side_rail_in',26,30,-5.3,-3.6,cage_m),xring('bearing.cage_side_rail_out',26,30,3.6,5.3,cage_m)]
for j in range(14):
 a=(j+.5)*2*pi/14;y,z=polar(a,28)
 o=block('bearing.cage_integral_bridge_'+str(j+1),(0,y,z),(8.2,4.3,3.1),cage_m,.45)
 o.rotation_euler.x=a;cg.append(o)
save('bearing-cage',cg)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.0044,location=(0,0,0));ball=bpy.context.object;ball.name='hub_bearing.individual_ball';ball.data.materials.append(polished)
for p in ball.data.polygons:p.use_smooth=True
save('bearing-ball',[ball])
# Oil seal inner/inboard and outer, separate part IDs from EPC. Metal backing
# and pliable lip are bonded into one model each.
for n,R in [('seal-inner',28),('seal-outer',27)]:
 save(n,[axial(n+'.metal_backing',[(21,-2.3),(R,-2.3),(R,2.3),(24,2.3),(24,1),(R-1,1),(R-1,-1),(21,-1)],stamped),
 axial(n+'.rubber_radial_lip',[(19,-2.4),(21,-2.4),(23,-.5),(24,1.5),(20.9,1.5),(19.1,.2)],seal_m)])
snap=sectors('bearing.large_split_snap_ring',34.5,38.3,-1.1,1.1,.16,2*pi-.16,grey,120);snap.rotation_euler.y=pi/2
save('bearing-snap',[snap])
# Vented rotor envelope from ERA/Nipparts J3302123: OD254, 18 mm friction
# thickness, 43 mm overall height, PCD100, 55 mm centre bore. All internal
# vanes approximate; surfaces/hat/vanes one physical disc asset.
# A hollow shell and drilled face form the integral hat.
hat=xring('disc.integral_hat_mounting_face',27.5,70.75,-5,0,cast_iron)
for j in range(4):
 y,z=polar(j*pi/2,50);cut(hat,axial_cyl('_mounting_stud_bore',6.7,15,-2.5,y,z,steel,56))
shell=axial('disc.integral_hat_shell',[(63,-25),(69,-25),(70.75,-5),(65,-5)],cast_iron)
inner=xring('disc.inboard_machined_friction_ring',73,127,-43,-37,disc_face)
outer=xring('disc.outboard_machined_friction_ring',69,127,-31,-25,disc_face)
vanes=[]
for j in range(32):
 a=j*2*pi/32
 # Back-swept blade, actual air opening between the rings. No flow/spec claim.
 verts=[]
 for x in (-37,-31):
  for r,b in [(73,a),(125,a+.09),(125,a+.13),(73,a+.07)]:
   y,z=polar(b,r);verts.append((x,y,z))
 vanes.append(mesh('disc.integral_vent_vane_'+str(j+1),verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],cast_iron,False))
# The working faces are flat machined annuli, not a rounded/smoothed dish.
# Preserve smooth curved circumferences, split normals at planar end faces.
for obj in (hat,shell,inner,outer):
 for poly in obj.data.polygons:
  if abs(poly.normal.x)>.96:poly.use_smooth=False
save('vented-disc',[hat,shell,inner,outer,*vanes])
# Hub axle nut, separate castellated locking cap and split cotter pin.
nut=axial_cyl('axle.hex_nut',19.5,16,0,0,0,zinc,6)
cut(nut,axial_cyl('_nut_thread_bore',11.3,24,0,0,0,steel,80))
save('axle-nut',[nut])
cap=[xring('axle.locking_cap.open_ring',16,20,-4,3,zinc)]
for j in range(6):
 a=j*pi/3;y,z=polar(a,18.5);o=block('axle.lock_cap_tab_'+str(j+1),(5,y,z),(7,8,3),zinc,.65);o.rotation_euler.x=a;cap.append(o)
save('axle-lock-cap',cap)
save('axle-cotter-pin',[path('axle.split_cotter_pin_loop_and_legs',[(0,-6,0),(0,-9,2.5),(0,-12,1),(0,-12,-1),(0,-9,-2.5),(0,-6,0),(0,9,0),(1,14,0),(5,17,0)],1.3,zinc)])
# Handed knuckle outline is an original approximation of EPC silhouette;
# actual hub space and fastener bores are cut out. Top strut, ball stud and
# steering link ears are integrated into one casting, not separate blocks.
def knuckle(side):
 sg=1 if side=='rh' else -1
 Y=lambda v:sg*v
 outline=[(-31,41),(-21,56),(-17,98),(15,99),(22,57),(31,40),(42,27),(68,15),(79,1),(74,-17),(49,-27),(35,-35),(23,-47),(22,-65),(-19,-65),(-23,-45),(-39,-36),(-59,-30),(-63,-18),(-48,-5),(-57,19),(-48,39)]
 points=[(Y(y),z) for y,z in outline];N=len(points)
 vv=[(x,y,z) for x in (-25,-12) for y,z in points];ff=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 o=mesh('knuckle.'+side+'.cast_upright',vv,ff,grey,False)
 # Light outer edge chamfer prior to cutting bores.
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Cast edge radius','BEVEL');b.width=.002;b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name)
 cut(o,axial_cyl('_bearing_bore',35.5,54,0,0,0,steel,96))
 for z in (63,84):cut(o,axial_cyl('_strut_bolt_bore',7.75,55,0,Y(0),z,steel,56))
 for y,z in ((-47,28),(-48,-22)):cut(o,axial_cyl('_caliper_bracket_bore',6.3,55,0,Y(y),z,steel,56))
 # steering ear/ball-joint bores oriented near vertical; actual taper unmeasured
 # Extended inboard cast steering arm to clear the project brake rotor.
 ear=block('knuckle.'+side+'.integral_steering_arm',(-49,Y(65),0),(53,24,16),grey,3)
 cut(ear,cylinder('_steering_link_bore',6.2,42,(-62,Y(65),0),steel,'Z',64))
 cut(o,cylinder('_lower_ball_stud_bore',6,45,(-18.5,Y(0),-54),steel,'Z',64))
 collar=xring('knuckle.'+side+'.integral_bearing_seat',35.5,45,-17,17,grey)
 # Sensor mount on inboard side of upright, approx. cast extension.
 # Actual sensor tip faces the relief ring on the outer CV joint.
 mount=block('knuckle.'+side+'.integral_abs_sensor_mount',(-36,0,62),(34,22,9),grey,2)
 cut(mount,cylinder('_wheel_speed_sensor_through_bore',5.1,20,(-48,0,62),steel,'Z',64))
 cut(mount,cylinder('_wheel_speed_sensor_bolt_bore',3.2,20,(-35,0,62),steel,'Z',48))
 web=block('knuckle.'+side+'.integral_abs_sensor_mount_web',(-24.5,0,51),(12,15,24),grey,2)
 R=Matrix.Rotation(-sg*pi*55/180,4,'X')
 mount.matrix_world=R@mount.matrix_world;web.matrix_world=R@web.matrix_world
 return [o,collar,mount,web,ear]
for side in ('lh','rh'):save('knuckle-'+side,knuckle(side))
# Strut-to-knuckle bolt, nut and separate plain washer. Nominal fastener
# shapes illustrate the assembly; not installation torque/thread specs.
save('knuckle-strut-bolt',[axial('strut.mounting_bolt_shank',[(.05,-44),(7,-44),(7,0),(9,0),(9,2),(.05,2)],zinc),
 axial_cyl('strut.hex_head',12.5,9,5,0,0,zinc,6),axial_thread('strut.visual_thread',6.5,7.2,-43,-18,1.5,zinc)])
nut=axial_cyl('strut.hex_nut',12.6,11,0,0,0,zinc,6);cut(nut,axial_cyl('_nut_bore',6.7,18,0,0,0,steel,64));save('knuckle-strut-nut',[nut])
save('knuckle-strut-washer',[xring('strut.plain_thrust_washer',7.7,13.5,-1.15,1.15,zinc)])
print('FRONT_HUBS_GEOMETRY_GENERATED')
