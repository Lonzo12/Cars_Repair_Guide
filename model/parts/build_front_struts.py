"""Original illustrative EXZ10 MacPherson strut, spring and mount meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('STRUT_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('STRUT_ONLY','').split(',')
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
def save(n,objs):return group('front_strut_'+n.replace('-','_')+'_physical',objs,'front-strut-'+n+'.glb')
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

from mathutils import Matrix
shell_m=mat('Painted strut steel shell',(.075,.085,.095),.57,.48)
chrome=mat('Polished damper rod and bearings',(.62,.65,.68),.9,.25)
spring_m=mat('Painted suspension spring steel',(.16,.18,.20),.64,.42)
rubber_m=mat('Molded suspension rubber',(.038,.043,.046),.02,.68)
bump_m=mat('Elastomer jounce bumper',(.66,.53,.31),.02,.75)
cast_m=mat('Pressed mount and spring seat steel',(.25,.27,.29),.68,.42)
def zring(n,r0,r1,a,b,m):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=96)
def zcyl(n,r,d,z,m,N=64):return cylinder(n,r,d,(0,0,z),m,'Z',N)
def apply_strut_transform(o):
 # Local damper axis tilted inward about 0.06 rad from vertical, lower
 # datum at x=-125 and wheel-local y=100 mm. The clevis holes stay on the
 # previous knuckle datum and are NOT tilted.
 T=Matrix.Translation(Vector(mm((-125,0,100)))) @ Matrix.Rotation(-.06,4,'Y')
 o.matrix_world=T@o.matrix_world
 return o
def xprism(n,outline,x0,x1,m,bevel=0):
 N=len(outline);v=[(x,y,z) for x in (x0,x1) for y,z in outline];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 o=mesh(n,v,f,m,False)
 if bevel:
  bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Rounded casting edge','BEVEL');b.width=bevel*S;b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
# Two handed strut shells: integral steel can, welded spring seat and
# knuckle clevis. The shell has an actual internal void open at the top.
for side,sg in [('lh',-1),('rh',1)]:
 body=lathe('strut.'+side+'.open_outer_reservoir_tube',[(.05,0),(23,0),(25,7),(25,265),(26,272),(24,278),(21.5,278),(21.5,10),(.05,10)],shell_m,n=100)
 cap=zcyl('strut.'+side+'.integral_bottom_floor',1,10,5,shell_m,24)
 seat=lathe('strut.'+side+'.integral_lower_spring_seat',[(24,200),(32,196),(59,197),(75,205),(79,209),(78,213),(74,213),(58,202),(33,201),(24,206)],cast_m,n=100)
 # Two clevis ears straddle the already modeled knuckle plate x=-25..-12.
 # Real X-axis bores at local wheel Y=63,84.
 ears=[]
 for j,(x0,x1) in enumerate([(-35,-27),(-10,-2)],1):
  o=xprism('strut.'+side+'.integral_clevis_ear_'+str(j),[(-16,50),(15,50),(20,66),(18,92),(11,107),(-14,107),(-20,88)],x0,x1,cast_m,2)
  for z in (63,84):cut(o,cylinder('_strut_mount_bore',7.75,20,((x0+x1)/2,0,z),steel,'X',56))
  ears.append(o)
 web=block('strut.'+side+'.welded_fork_web',(-88,0,116),(120,38,20),cast_m,4)
 hose_tab=block('strut.'+side+'.integral_hose_tab',(-129,sg*30,165),(22,6,25),cast_m,2)
 cut(hose_tab,cylinder('_hose_tab_hole',4.1,20,(-129,sg*30,165),steel,'Y',40))
 save('shell-'+side,[apply_strut_transform(body),apply_strut_transform(cap),apply_strut_transform(seat),*ears,web,hose_tab])
# Typical twin tube educational architecture. Internal parts represent a
# generic damper cutaway, not confirmation of exact OEM valve construction.
save('working-cylinder',[lathe('damper.hollow_working_tube',[(17.8,12),(20.2,12),(20.2,262),(17.8,262)],chrome,n=96)])
save('rod',[lathe('damper.stepped_chrome_piston_rod',[(.05,118),(6.4,118),(6.4,136),(10.2,138),(10.2,391),(8.3,395),(8.3,412),(7.2,415),(.05,415)],chrome,n=96),helix('damper.upper_visual_thread',8.3,8.8,395,413,1.4,chrome)])
pis=lathe('damper.annular_piston',[(6.5,-6),(15.3,-6),(17.6,-4),(17.6,4),(15.3,6),(6.5,6)],chrome,n=96)
for j in range(8):
 a=math.tau*j/8;cut(pis,cylinder('_visual_piston_orifice',1.35,17,(11*cos(a),11*sin(a),0),steel,verts=32))
save('piston',[pis])
# Piston bypass holes are clearly visual educational locations, not hydraulic data.
for name,R,N in [('piston-shim',14.3,8),('base-shim',15,8)]:
 disk=zring(name+'.separate_valve_shim',6.6,R,-.6,.6,steel)
 for j in range(N):
  a=2*pi*j/N;cut(disk,cylinder('_illustrative_shim_opening',1.5,5,(10.3*cos(a),10.3*sin(a),0),steel,verts=24))
 save(name,[disk])
save('piston-seal-band',[zring('damper.piston_perimeter_seal_band',16.4,17.8,-2.7,2.7,rubber_m)])
nut=cylinder('damper.piston_retaining_nut',10.5,7,(0,0,0),zinc,verts=6);cut(nut,zcyl('_piston_nut_bore',6.25,12,0,steel,64));save('piston-nut',[nut])
base=zring('damper.base_valve_open_housing',6.9,17.6,-7,7,steel)
for j in range(6):
 a=math.tau*j/6;cut(base,cylinder('_visual_base_valve_port',2.0,18,(12*cos(a),12*sin(a),0),steel,verts=32))
save('base-valve',[base])
save('base-retainer',[zring('damper.base_valve_retainer',7,18,-1.2,1.2,zinc)])
save('rod-guide',[lathe('damper.rod_guide_machined_collar',[(10.3,-7),(20.8,-7),(21.3,-2),(21.3,6),(16,8),(10.3,8)],steel,n=96)])
save('rod-seal',[lathe('damper.rod_seal_radial_lip',[(10.1,-3),(16,-3),(19,-1),(19,2.7),(14,2.7),(10.2,.9)],rubber_m,n=96)])
save('rod-guide-ring',[zring('damper.rod_guide_retaining_ring',15,21.8,-1,1,zinc)])
# Original helical wire spring. End pitch closes progressively.
points=[]
turns=6.25;length=155
for j in range(601):
 t=j/600;a=math.tau*turns*t
 # Smooth terminal pitch; compressed display height is not free length.
 z=length*(t-.035*sin(2*pi*t)/(2*pi))
 R=64-3*cos(2*pi*t)
 points.append((R*cos(a),R*sin(a),z))
save('coil-spring',[path('front_coil_spring.continuous_steel_wire',points,6.15,spring_m)])
save('spring-lower-insulator',[lathe('spring.lower_rubber_insulator',[(49,-4),(68,-4),(75,-1),(75,4),(66,5),(49,4)],rubber_m,n=100)])
save('spring-upper-insulator',[lathe('spring.upper_rubber_insulator',[(48,-4),(66,-5),(75,-3),(75,3),(65,5),(48,4)],rubber_m,n=100)])
save('spring-upper-seat',[lathe('spring.upper_pressed_dish',[(12,-2),(24,-4),(49,-2),(73,-6),(79,-4),(79,0),(72,4),(49,5),(23,5),(12,4)],cast_m,n=100)])
save('bump-stop',[lathe('damper.elastic_bump_stop',[(10.6,0),(20,0),(23,6),(24,11),(19,15),(24,20),(25,27),(20,33),(24,40),(21,46),(16,53),(16,61),(10.6,61)],bump_m,n=80)])
# Separate illustrative bellows/dust protection within coil; not asserted
# as a separately orderable part.
p=[(z,28+7*(.5+.5*cos(j*pi))) for j,z in enumerate(range(0,121,6))]
save('dust-bellows',[lathe('damper.open_flexible_protective_bellows',[(r,z) for z,r in p]+[(r-2.4,z) for z,r in reversed(p)],rubber_m,n=80)])
# Top mount: pressed triangular-ish flange with three stud openings,
# separate bonded rubber and exemplary support bearing.
top=lathe('strut_top_mount.stamped_support_shell',[(14,-6),(35,-6),(48,-10),(59,-8),(60,3),(53,7),(34,7),(14,4)],cast_m,n=96)
for j in range(3):
 a=j*math.tau/3;cut(top,cylinder('_top_mount_stud_bore',4.6,20,(50*cos(a),50*sin(a),0),steel,verts=40))
save('top-mount-shell',[top])
save('top-mount-rubber',[lathe('strut_top_mount.bonded_rubber_isolator',[(12.3,-12),(20,-14),(32,-9),(36,0),(30,8),(18,12),(12.3,10)],rubber_m,n=96)])
save('top-bearing-outer',[zring('strut_top_support.outer_bearing_race',25,34,-4,4,chrome)])
save('top-bearing-inner',[zring('strut_top_support.inner_bearing_race',17,24,-4,4,chrome)])
cg=[zring('strut_top_support.cage_inner_rail',23.5,25.2,-1.8,1.8,cast_m),zring('strut_top_support.cage_outer_rail',26.8,28.5,-1.8,1.8,cast_m)]
for j in range(16):
 a=(j+.5)*math.tau/16;o=block('strut_top_support.cage_integral_bridge_'+str(j),(26*cos(a),26*sin(a),0),(5,2.2,3.6),cast_m,.3);o.rotation_euler.z=a;cg.append(o)
save('top-bearing-cage',cg)
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.0028);ball=bpy.context.object;ball.name='strut_top_support.individual_bearing_ball';ball.data.materials.append(chrome)
for p in ball.data.polygons:p.use_smooth=True
save('top-bearing-ball',[ball])
save('top-dust-seal',[zring('strut_top_support.dust_seal',15,35,-1.4,1.4,rubber_m)])
save('top-dust-cap',[lathe('top_mount.open_protective_cap',[(21,0),(35,0),(36,3),(33,13),(20,18),(.05,18),(.05,16),(19,16),(31,11),(33,2),(21,2)],rubber_m,n=96)])
save('mount-stud',[zcyl('strut_mount.stud_core',4,24,0,zinc,48),zcyl('strut_mount.stud_head',6.3,3,-12,zinc,56),helix('strut_mount.stud_visual_thread',3.7,4.3,-2,11,1.25,zinc)])
nut=zcyl('strut_mount.hex_nut',7.2,6.5,0,zinc,6);cut(nut,zcyl('_mount_nut_bore',3.8,12,0,steel,56));save('mount-nut',[nut])
nut=zcyl('strut_piston_rod.top_hex_nut',13.7,12,0,zinc,6);cut(nut,zcyl('_rod_nut_bore',8,18,0,steel,64));save('rod-top-nut',[nut])
print('FRONT_STRUT_GEOMETRY_GENERATED')
