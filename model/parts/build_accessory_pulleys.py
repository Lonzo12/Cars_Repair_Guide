"""Original educational EXZ10 5E-FE revised accessory pulley geometries with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('DRIVE_PULLEY_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# 4PK pitch 3.56 mm from Continental PK catalogue. Diameter and exact
# fit are visual estimates; original datum, bore and face retained.
steel=mat('Forged crank steel',(.35,.37,.40),.85,.34)
seal=mat('Oil-resistant seal',(.03,.033,.036),.05,.65)
pulley=[lathe('shortblock.crank_pulley.machined_hub',[(14.2,-15),(31,-15),(33,-12),(33,12),(30,15),(14.2,15)],steel,n=112,axis='X'),
lathe('shortblock.crank_pulley.rubber_damper_ring',[(30,-11),(37,-11),(37,11),(30,11)],seal,n=112,axis='X')]
profile=[(36,-14),(52,-14),(56,-11),(56,-7.12)]
for i in range(4):
 x=-7.12+i*3.56
 profile.extend([(56,x+.35),(53,x+1.05),(53,x+2.51),(56,x+3.21),(56,x+3.56)])
profile.extend([(56,11),(52,14),(36,14)])
pulley.append(lathe('shortblock.crank_pulley.visual_poly_v_track',profile,steel,n=128,axis='X'))
for i in range(4):
 a=2*pi*i/4;y,z=29*cos(a),29*sin(a)
 # actual holes in machined hub beyond bore, count/position visual.
 cut(pulley[0],cylinder('_pulley_mount_bore',4.2,39,(0,y,z),steel,axis='X',verts=56))
group('crankshaft_pulley_13470_11030',pulley,'shortblock-crank-pulley.glb')

mach=mat('Machined aluminium mating face',(.63,.66,.68),.82,.25)
dark=mat('Black pressed pulley steel',(.045,.052,.058),.73,.33)
profile=[(13,-9),(31,-9),(43,-5),(50,-11),(55,-9),(55,-7.12)]
for i in range(4):
 x=-7.12+i*3.56
 profile.extend([(55,x+.35),(52,x+1.05),(52,x+2.51),(55,x+3.21),(55,x+3.56)])
profile.extend([(55,9),(51,11),(44,8),(35,2),(13,3)])
pulley=lathe('cooling.pump.pulley.pressed_grooved_rim',profile,dark,n=128,axis='X')
for i in range(3):
 a=math.tau*i/3;cut(pulley,cylinder('_stud_bore',4.3,42,(0,21*cos(a),21*sin(a)),mach,'X',64))
group('cooling_pump_pulley_physical',[pulley],'cooling-pump-pulley.glb')

mach=mat('Machined aluminium',(.63,.65,.66),.86,.24)
steel=mat('Dark steel pulley',(.15,.16,.18),.85,.29)
profile=[(8,-11),(25,-11),(29,-10),(29,-7.12)]
for i in range(4):
 z=-7.12+i*3.56
 profile.extend([(29,z+.35),(26,z+1.05),(26,z+2.51),(29,z+3.21),(29,z+3.56)])
profile.extend([(29,10),(27.6,11),(8,11)])
pulley=[lathe('alternator.pulley.visual_poly_v_grooves',profile,steel,n=128),
lathe('alternator.pulley.machined_bore',[(8,-11),(12,-11),(12,11),(8,11)],mach,n=96)]
group('alternator_pulley_27411_11060',pulley,'alternator-pulley.glb')
print('THREE_ACCESSORY_PULLEYS_REBUILT',flush=True)
