"""Original educational EXZ10 front lower control arms, ball joints and stabilizer."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('ARM_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('ARM_ONLY','').split(',')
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
def save(n,objs):return group('front_arm_'+n.replace('-','_')+'_physical',objs,'front-arm-'+n+'.glb')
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

from front_arm_datum import BALL,LINKS,EYES,BAR_CENTRE_Y,BAR_CENTRE_Z,BX,bl
paint=mat('Coated stamped steel lower control arm',(.105,.115,.12),.68,.45)
cast=mat('Forged ball joint and bracket steel',(.32,.34,.355),.72,.46)
hard=mat('Polished ball stud steel',(.55,.58,.60),.88,.28)
rub=mat('Bonded suspension rubber',(.035,.04,.043),.03,.70)
zinc_m=mat('Plated suspension fastener',(.59,.61,.62),.82,.33)
def zplate(n,q,z0,z1,m,bev=0):
 N=len(q);v=[(x,y,z) for z in (z0,z1) for x,y in q];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 o=mesh(n,v,f,m,False)
 if bev:
  bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Pressed/forged edge radius','BEVEL');b.width=bev*S;b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def cyl(n,r,d,p,m=zinc_m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def zring(n,r0,r1,z0,z1,m,centre=(0,0,0),axis='Z'):return lathe(n,[(r0,z0),(r1,z0),(r1,z1),(r0,z1)],m,n=96,centre=centre,axis=axis)
def nut(n,r,dep,m=zinc_m):
 o=cyl(n+'.six_flats',r*1.7,dep,(0,0,0),m,N=6);cut(o,cyl('_bore',r,dep+6,(0,0,0),steel,N=56));return o
def stud(n,r,L,m=zinc_m):
 return [cyl(n+'.shank',r*.85,L,(0,0,-L/2),m),cyl(n+'.integral_head',r*1.8,5,(0,0,2.5),m,N=6),helix(n+'.visual_thread',r*.85,r,-L+.5,-3,1.25,m)]
for side,sg in [('lh',-1),('rh',1)]:
 # Local wheel-end coordinates, X outward, Z up, Y handed longitudinal.
 outline=[(-3,-21),(-22,-34),(-61,-39),(-117,-53),(-174,-74),(-227,-84),(-252,-72),(-253,-35),(-235,-15),(-219,11),(-235,55),(-276,81),(-286,103),(-266,127),(-234,118),(-197,83),(-152,56),(-93,37),(-44,32),(-8,24)]
 q=[(x,sg*y) for x,y in outline]
 o=zplate('lower_arm.'+side+'.stamped_main_shell',q,-92,-84,paint,2.0)
 # Pressed raised reinforcement ribs, one physical arm, not separate
 # aftermarket reinforcement. Flange and stabilizer opening actual.
 ribs=[]
 for j,verts in enumerate([[(-52,-18),(-124,-37),(-189,-54),(-230,-60)],[(-51,17),(-125,24),(-195,52),(-250,103)]],1):
  ribs.append(path('lower_arm.'+side+'.integral_pressed_rib_'+str(j),[(x,sg*y,-81) for x,y in verts],3.1,paint))
 for x,y,r in [(-18.5,0,15),(-30,-17,5.5),(-30,17,5.5),(-50,0,5.5),(-100,32,6.5)]:
  cut(o,cyl('_arm_mount_hole',r,30,(x,sg*y,-88),steel,N=56))
 # Clear the pivot axes through the stamped body too; seats are not blocked.
 cut(o,cyl('_front_pivot_shell_clearance',19.9,54,(-235,-sg*65,-84),steel,'Y',64))
 cut(o,cyl('_rear_pivot_shell_clearance',24.9,44,(-263,sg*100,-84),steel,'X',64))
 # Welded outer bushing housings, hollow pivot bores, actual lips.
 front=zring('arm.'+side+'.integral_front_bushing_sleeve',19.9,25,-25,25,paint,(-235,sg*-65,-84),'Y')
 rear=zring('arm.'+side+'.integral_rear_bushing_sleeve',24.9,31,-20,20,paint,(-263,sg*100,-84),'X')
 save('arm-'+side,[o,*ribs,front,rear])
 # Rear support bracket: hollow cylindrical saddle and two bolt ears.
 saddle=zring('arm_bracket.'+side+'.open_saddle',30.8,35,-20,20,cast,axis='X')
 feet=[]
 for sign in (-1,1):
  y=sign*35
  foot=block('arm_bracket.'+side+'.integral_mount_foot',(0,y,-22),(44,24,6),cast,2)
  cut(foot,cyl('_bracket_bolt_bore',6.5,18,(0,sign*36,-22),steel,N=48))
  feet.append(foot)
 save('rear-bracket-'+side,[saddle,*feet])
 # Lower ball joint housing with closed rear cap, real cup cavity and three
 # flange mounting positions. Two are integral/pressed studs in assembly.
 flange=zplate('ball_joint.'+side+'.forged_three_point_flange',[(-5,-24),(-24,-25),(-39,-12),(-39,12),(-24,25),(-5,24),(15,12),(15,-12)],-10,-4,cast,2)
 for x,y in [(-11.5,-17),(-11.5,17),(-31.5,0)]:cut(flange,cyl('_ball_flange_mount_bore',5.5,18,(x,sg*y,-7),steel,N=48))
 cup=lathe('ball_joint.'+side+'.hollow_forged_ball_socket',[(.05,-15),(14,-15),(19,-10),(19,1),(15,9),(12.4,9),(13,5),(13,0),(10.5,-8),(.05,-8)],cast,n=100)
 # flange central area cut for the genuine ball socket volume.
 cut(flange,cyl('_ball_socket_open_base',12.2,18,(0,0,-7),steel,N=64))
 cap=cyl('ball_joint.'+side+'.integral_socket_floor',1,7,(0,0,-11.5),cast,N=32)
 save('ball-housing-'+side,[flange,cup,cap])
# Each bonded bushing is represented by a physical unit, with independent
# visible material/metal sleeves and actual central bore.
for key,R,L,bor in [('front',19.8,44,6.5),('rear',24.8,38,8.0)]:
 outer=zring('bushing.'+key+'.bonded_outer_steel_sleeve',R-1.5,R,-L/2,L/2,cast)
 inner=zring('bushing.'+key+'.bonded_inner_steel_sleeve',bor,bor+3.2,-L/2-2,L/2+2,hard)
 rubber=zring('bushing.'+key+'.bonded_elastomer_web',bor+3.2,R-1.5,-L/2+1,L/2-1,rub)
 for a in (0,math.pi):
  # representative molded compliance voids; shape not a measured unit
  rr=(R+bor+2)/2
  cut(rubber,cyl('_rubber_compliance_void',3.8,L+5,(rr*cos(a),rr*sin(a),0),steel,N=40))
 save('bushing-'+key,[outer,inner,rubber])
# Ball stud: intact integral sphere and tapered pin. The cross-bore is
# real; nominal diameter/thread and taper unmeasured.
bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,radius=.0123);ball=bpy.context.object;ball.name='ball_stud.integral_spherical_head';ball.data.materials.append(hard)
for p in ball.data.polygons:p.use_smooth=True
stem=lathe('ball_stud.integral_taper_and_pin',[(.05,4),(8,4),(6.2,12),(5.8,20),(5.5,28),(5.5,36),(.05,36)],hard,n=80)
cut(stem,cyl('_cotter_pin_actual_cross_bore',1.35,22,(0,0,34),steel,'Y',40))
save('ball-stud',[ball,stem,helix('ball_stud.visual_thread',5.5,6,25,32,1.25,hard)])
save('ball-boot',[lathe('ball_joint.open_rubber_boot',[(15,0),(17,0),(19,3),(19,6),(12.8,10),(10,17),(7.5,20),(6.1,20),(6.1,16),(8.5,13),(14,5),(15,3)],rub,n=96)])
save('ball-boot-large-ring',[sectors('ball_boot.large_open_spring_ring',16.6,18.4,-.7,.7,.16,2*pi-.16,hard,96)])
save('ball-boot-small-ring',[sectors('ball_boot.small_open_spring_ring',6.5,8,-.6,.6,.16,2*pi-.16,hard,72)])
save('ball-mount-stud',stud('ball_joint.integral_mount_stud',5,21))
save('ball-mount-bolt',stud('ball_joint.mount_bolt',5,22))
save('ball-mount-nut',[nut('ball_joint.mount_nut',4.8,8)])
cn=zring('ball_joint.castle_nut_base',5.5,10,0,7,zinc_m)
for j in range(6):
 a=j*math.pi/3;o=block('castle_nut.integral_slot_wall',(8*cos(a),8*sin(a),9),(5,5,4),zinc_m,.4);o.rotation_euler.z=a
 if j==0:t=[cn]
 t.append(o)
save('ball-castle-nut',t)
save('ball-cotter',[path('ball_joint.split_cotter',[(0,-10,0),(0,-13,2),(0,-15,0),(0,-13,-2),(0,-10,0),(0,10,0),(0,13,2),(3,16,3)],1.0,zinc_m)])
save('arm-pivot-bolt',stud('lower_arm.pivot_bolt',6,64))
save('bracket-bolt',stud('lower_arm.rear_bracket_bolt',6,28))
save('bracket-small-bolt',stud('lower_arm.small_bracket_bolt',5,20))
save('arm-plug',[lathe('arm.subframe_access_plug',[(.05,-3),(6,-3),(7,0),(9,1),(9,4),(.05,4)],rub,n=72)])
save('arm-cover',[lathe('arm.small_access_hole_cover',[(.05,-2),(6,-2),(7,0),(10,0),(10,2),(.05,2)],rub,n=72)])
# Stabilizer geometry uses COMMON vehicle frame and exact provisional link
# eye positions derived from arm points. Centre portions are straight.
L=EYES['lh'];R=EYES['rh']
def smoothpath(pts):
 # cubic Catmull–Rom interpolation for broad curved bar bends
 out=[]
 for i in range(len(pts)-1):
  p0=Vector(pts[max(0,i-1)]);p1=Vector(pts[i]);p2=Vector(pts[i+1]);p3=Vector(pts[min(len(pts)-1,i+2)])
  for j in range(16):
   t=j/16;out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t)))
 out.append(pts[-1]);return out
pts=[(L[0]+20,L[1],L[2]),(L[0]+45,L[1]-15,L[2]-30),(L[0]+100,BAR_CENTRE_Y,BAR_CENTRE_Z),(BX[0]-45,BAR_CENTRE_Y,BAR_CENTRE_Z),(BX[0],BAR_CENTRE_Y,BAR_CENTRE_Z),(0,BAR_CENTRE_Y,BAR_CENTRE_Z),(BX[1],BAR_CENTRE_Y,BAR_CENTRE_Z),(BX[1]+45,BAR_CENTRE_Y,BAR_CENTRE_Z),(R[0]-100,BAR_CENTRE_Y,R[2]-55),(R[0]-45,R[1]-15,R[2]-30),(R[0]-20,R[1],R[2])]
objs=[path('stabilizer.continuous_bent_solid_bar',[bl(p) for p in smoothpath(pts)],9,paint)]
for side,p in EYES.items():objs.append(zring('stabilizer.integral_flattened_end_eye_'+side,6.2,14,-3,3,paint,bl(p)))
save('stabilizer-bar',objs)
# D-shaped split bushing and stamped bracket, axial bar path local X.
bush=block('stabilizer.split_D_bushing',(0,0,0),(40,34,33),rub,4)
cut(bush,cyl('_bar_bore',9.2,50,(0,0,0),steel,'X',64));cut(bush,block('_radial_split',(0,0,-14),(50,1.1,14),steel))
save('stabilizer-bush',[bush])
# U-shaped formed metal saddle with flats and two bolt bores. Cross section
# follows rubber outer contour; no attachment point is claimed exact.
strap=lathe('stabilizer.curved_saddle',[(16.4,-22),(19,-22),(19,22),(16.4,22)],cast,axis='X',n=80)
# Cut bottom half to make a U opening.
cut(strap,block('_saddle_bottom_opening',(0,0,-22),(50,50,27),steel))
feet=[]
for s in [-1,1]:
 o=block('stabilizer.integral_bracket_foot',(0,s*24,-9),(44,17,3.5),cast,1)
 cut(o,cyl('_stabilizer_bracket_bolt_bore',4.5,12,(0,s*26,-9),steel,N=48));feet.append(o)
save('stabilizer-bracket',[strap,*feet])
save('stabilizer-bracket-bolt',stud('stabilizer.mounting_bolt',4,18))
save('stabilizer-link-bolt',[lathe('stabilizer.vertical_link_stepped_rod',[(.05,-50),(4.8,-50),(4.8,-26),(6.2,-23),(6.2,23),(4.8,26),(4.8,50),(.05,50)],hard,n=72),helix('stabilizer.link_lower_thread',4.8,5.2,-49,-27,1.25,hard),helix('stabilizer.link_upper_thread',4.8,5.2,27,49,1.25,hard)])
save('stabilizer-link-cushion',[lathe('stabilizer.molded_rubber_cushion',[(5.4,-4.5),(12.8,-4.5),(15,-1),(15,1),(12.8,4.5),(5.4,4.5)],rub,n=80)])
save('stabilizer-link-retainer',[lathe('stabilizer.shaped_cushion_retaining_washer',[(5.4,-1.2),(14.5,-1.2),(16,1),(15,2.2),(13.5,.3),(5.4,.3)],zinc_m,n=80)])
save('stabilizer-link-nut',[nut('stabilizer.link_lock_nut',4.7,7)])
print('FRONT_ARMS_GEOMETRY_GENERATED')
