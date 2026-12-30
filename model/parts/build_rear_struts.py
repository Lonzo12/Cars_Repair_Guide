"""Original educational EXZ10 rear coil-over shock absorber and support."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))

OUT=Path(os.environ.get('REAR_STRUT_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('REAR_STRUT_ONLY','').split(',')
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




shell_m=mat('Black coated rear damper shell',(.077,.087,.095),.63,.42)
chrome=mat('Polished piston rod / machined steel',(.64,.66,.68),.89,.24)
zinc=mat('Zinc plated mount hardware',(.59,.62,.65),.81,.35)
spring_m=mat('Black painted spring steel',(.14,.16,.18),.64,.4)
rub=mat('Bonded rubber isolator',(.035,.039,.045),.025,.68)
cast_m=mat('Pressed support steel',(.26,.28,.30),.68,.44)
bump_m=mat('Moulded suspension bump elastomer',(.64,.48,.29),.03,.7)
steel=chrome
def save(n,objs):return group('rear_strut_'+n.replace('-','_')+'_physical',objs,'rear-strut-'+n+'.glb')
def cyl(n,r,d,p,m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m,axis='Z',centre=(0,0,0)):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=96,axis=axis,centre=centre)
# Origin at lower shock eye; top pin nominal around 405 mm assembled.
# Typical illustrative construction, no OEM internal dimensions or damping.
body=lathe('rear_damper.hollow_outer_reservoir',[(.05,25),(18,25),(22.5,33),(22.5,224),(23.5,232),(22.5,238),(18.6,238),(18.6,33),(.05,33)],shell_m,n=96)
bottom=cyl('rear_damper.integral_closed_floor',1,9,(0,0,29.5),shell_m)
seat=lathe('rear_damper.integral_pressed_lower_spring_seat',[(22.4,119),(32,114),(48,114),(62,124),(65,129),(63,133),(60,131),(47,119),(32,118),(22.4,124)],cast_m,n=96)
eye=ring('rear_damper.integral_lower_mount_eye',16.3,21,-16,16,shell_m,'X')
neck=block('rear_damper.integral_welded_eye_neck',(0,0,22),(28,25,13),shell_m,3)
save('shell',[body,bottom,seat,eye,neck])
# Bonded eye bushing: one physical unit and actual 10-mm nominal bore.
save('lower-eye-bushing',[ring('rear_eye.bonded_outer_shell',14.6,16.2,-15,15,steel),ring('rear_eye.bonded_inner_sleeve',5.15,8.0,-16,16,chrome),ring('rear_eye.elastomer_web',8,14.6,-14,14,rub)])
save('working-tube',[ring('rear_damper.open_inner_working_cylinder',15.4,17.8,36,225,chrome)])
rod=lathe('rear_damper.chrome_stepped_piston_rod',[(.05,130),(5.5,130),(5.5,144),(8.3,146),(8.3,383),(6,386),(6,405),(5,408),(.05,408)],chrome,n=96)
save('rod',[rod,helix('rear_damper.top_stem_visual_thread',5.8,6.2,386,407,1.25,chrome)])
piston=ring('rear_damper.annular_piston',5.6,15.15,-5.5,5.5,chrome)
for k in range(6):
 a=k*math.tau/6;cut(piston,cyl('_illustrative_port',1.3,16,(10.2*cos(a),10.2*sin(a),0),chrome,N=40))
save('piston',[piston])
save('piston-band',[ring('rear_damper.perimeter_piston_seal',14.5,15.4,-2.8,2.8,rub)])
def shim(n,r):
 q=ring(n,5.6,r,-.6,.6,steel)
 for k in range(6):
  a=k*math.tau/6;cut(q,cyl('_visual_valve_shim_hole',1.1,5,(9.8*cos(a),9.8*sin(a),0),chrome,N=30))
 return q
save('piston-shim',[shim('rear_damper.piston_valve_shim',12.8)])
def nut(n,r,L,R):
 o=cyl(n+'.six_flats',R,L,(0,0,0),zinc,N=6);cut(o,cyl('_nut_through_bore',r,L+6,(0,0,0),steel));return o
save('piston-nut',[nut('rear_damper.piston_retaining_nut',5.4,6,9)])
base=ring('rear_damper.base_valve_body',5.8,15.0,-6,6,steel)
for k in range(6):
 a=k*math.tau/6;cut(base,cyl('_representative_base_port',1.5,16,(10.5*cos(a),10.5*sin(a),0),steel,N=36))
save('base-valve',[base])
save('base-shim',[shim('rear_damper.base_valve_shim',13.5)])
save('base-retainer',[ring('rear_damper.base_retainer',6,15.2,-1.3,1.3,zinc)])
save('rod-guide',[lathe('rear_damper.rod_guide',[(8.4,-5),(17.9,-5),(18.3,-2),(18.3,5),(13.5,7),(8.4,7)],chrome,n=96)])
save('rod-seal',[lathe('rear_damper.radial_oil_seal',[(8.25,-3),(14,-3),(17.5,-1),(17.5,3),(13,3),(8.35,1)],rub,n=96)])
save('rod-retainer',[ring('rear_damper.rod_guide_retainer',12.5,18.6,-1.2,1.2,zinc)])
# Representative continuous coaxial coil spring; no claimed spring rate,
# free length, installed/load or compression specification.
pts=[];turns=6.75;length=239
for j in range(641):
 t=j/640;a=2*pi*turns*t;z=length*(t-.052*sin(2*pi*t)/(2*pi));R=51.5-2.8*cos(2*pi*t);pts.append((R*cos(a),R*sin(a),z))
save('coil-spring',[path('rear_spring.continuous_steel_coil',pts,5.7,spring_m)])
save('lower-insulator',[lathe('rear_spring.lower_rubber_seat',[(42,-3),(56,-3),(62,-1),(62,3),(54,4),(42,3)],rub,n=96)])
# EPC bump/cover illustrated as one service part; two material zones remain
# within one physical asset to avoid inventing separately orderable pieces.
bump=lathe('rear_shock_bumper.upper_elastomer_jounce_stop',[(8.5,78),(16,78),(19,83),(19,92),(16,99),(20,107),(18,115),(15,123),(8.5,123)],bump_m,n=96)
p=[(z,22+5*(.5+.5*cos(j*pi))) for j,z in enumerate(range(0,91,6))]
boot=lathe('rear_shock_bumper.integral_open_dust_bellows',[(r,z) for z,r in p]+[(r-2.2,z) for z,r in reversed(p)],rub,n=96)
save('bumper-boot',[bump,boot])
# Paired attachment studs and pressed upper support; no front-style
# steering bearing on the rear non-steering axle.
top=lathe('rear_support.integral_pressed_upper_spring_seat',[(10,-4),(24,-6),(44,-7),(61,-8),(63,-4),(61,1),(45,4),(24,7),(10,4)],cast_m,n=96)
flange=block('rear_support.integral_oval_body_mounting_flange',(0,0,10),(112,63,5),cast_m,5)
cut(flange,cyl('_central_stem_opening',10.5,20,(0,0,10),steel))
for x in (-42,42):cut(flange,cyl('_integral_stud_bore',4.3,16,(x,0,10),steel))
save('support-shell',[top,flange])
save('support-rubber',[lathe('rear_support.bonded_isolator',[(6.1,-8),(18,-10),(29,-7),(31,0),(27,8),(16,10),(6.1,8)],rub,n=96)])
save('upper-insulator',[lathe('rear_spring.upper_rubber_insulator',[(40,-3),(55,-4),(61,-2),(61,4),(54,5),(40,3)],rub,n=96)])
save('cushion-retainer',[lathe('rear_shock.upper_cushion_retainer',[(6.1,-2),(16,-3),(23,-1),(23,1.5),(16,3),(6.1,2)],zinc,n=96)])
def bolt(n,r,L):
 return [cyl(n+'.shank',r*.85,L,(0,0,-L/2),zinc),cyl(n+'.captive_flange',r*1.9,2.5,(0,0,1.25),zinc),cyl(n+'.head',r*1.65,5.5,(0,0,4),zinc,N=6),helix(n+'.visual_thread',r*.85,r,-L+1,-4,1.5,zinc)]
save('lower-bolt',bolt('rear_shock.lower_mount_bolt',5,60))
save('lower-nut',[nut('rear_shock.lower_mount_nut',4.8,8,8.6)])
save('mount-stud',[cyl('rear_support.stud_shank',3.8,21,(0,0,0),zinc),cyl('rear_support.stud_integral_head',6,3,(0,0,-10.5),zinc),helix('rear_support.stud_visual_thread',3.6,4,-2,10,1.25,zinc)])
save('mount-nut',[nut('rear_support.mounting_nut',3.8,7,7)])
save('stem-nut',[nut('rear_shock.piston_stem_top_nut',5.8,9,10.5)])
print('REAR_STRUT_GEOMETRY_GENERATED')
