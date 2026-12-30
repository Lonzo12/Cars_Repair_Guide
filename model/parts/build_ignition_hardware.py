"""Original educational EXZ10 5E-FE ignition geometry with visual estimates."""
import bpy, math, bmesh
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=P.parent.parent/'public'/'parts'/'raum-5efe'; R=P.parent.parent/'docs'/'parts'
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
# Remaining ignition bracket hardware per EPC 190368B. Length, pitch, head
# sizes and washer form are visual estimates, not confirmed dimensions.
zinc=mat('Zinc plated hardware',(.58,.59,.55),.82,.31)
alloy=mat('Cast cylinder head aluminium',(.40,.42,.43),.73,.42)
tool=mat('Satin chrome spark plug wrench',(.66,.68,.70),.87,.24)
rubber=mat('Rubber socket plug retainer',(.025,.026,.029),0,.65)
def bolt(root,file,major,length,hexaf,washer,threaded):
 objs=[cylinder('bolt.hex_head',hexaf/sqrt(3),5,(0,0,2.5),zinc,verts=6)]
 if washer:objs.append(lathe('bolt.captive_washer',[(major*.51,-1.6),(hexaf*.71,-1.6),(hexaf*.74,-1),(hexaf*.71,0),(major*.51,0)],zinc,n=64))
 objs.append(cylinder('bolt.shank',major*.42,length,(0,0,-length/2),zinc,verts=72))
 objs.append(helix('bolt.visual_thread',major*.42,major*.5,-length+.7,-length+threaded,1,zinc))
 group(root,objs,file)
bolt('coil_mount_bolt_91643_80620','ignition-coil-mount-bolt.glb',6,20,10,True,15)
bolt('bracket_bolt_91645_80822','ignition-bracket-bolt.glb',8,22,12,True,17)
# Stud drawing depicts double-ended fastener; exact dimensions unmeasured.
stud=[cylinder('stud.center_shank',3.45,30,(0,0,0),zinc),cylinder('stud.grip_flats',4.35,6,(0,0,0),zinc,verts=6),helix('stud.lower_thread',3.45,4,-14.6,-3.5,1.25,zinc),helix('stud.upper_thread',3.45,4,3.5,14.6,1.25,zinc)]
group('ignition_bracket_stud_92112_80818',stud,'ignition-bracket-stud.glb')
nut=cylinder('bracket_nut.open_hex_body',7.5,6.5,(0,0,3.25),zinc,verts=6)
cut(nut,cylinder('_nut_bore',3.65,12,(0,0,3.25),zinc,verts=64))
flange=lathe('bracket_nut.flange',[(3.65,0),(8.75,0),(8.95,1),(7.5,1.8),(3.65,1.8)],zinc,n=72)
thread=helix('bracket_nut.inner_thread',3.65,3.3,.6,6,1.25,zinc)
group('bracket_nut_90179_08054',[nut,flange,thread],'ignition-bracket-nut.glb')

# Teaching contexts: an isolated deep 16 mm socket with true hex cavity and
# square drive recess, and a cutaway local well with seat. Not actual car parts.
socket=lathe('plug_socket.open_chrome_body',[(0.05,0),(10.4,0),(11.1,1.5),(11.1,53),(9.7,57),(0.05,57)],tool,n=96)
cut(socket,cylinder('_socket_hex',16.3/sqrt(3),21,(0,0,10),tool,verts=6))
cut(socket,cylinder('_socket_plug_clearance',7,38,(0,0,30),tool,verts=72))
cut(socket,block('_socket_drive_recess',(0,0,56),(10.1,10.1,14),tool,.15))
obj=[socket,lathe('plug_socket.internal_retainer',[(3.8,33),(6.95,33),(6.95,39),(3.8,39)],rubber,n=72)]
for a in range(0,360,20):
 angle=a*pi/180; o=block('plug_socket.knurl',(10.5*cos(angle),10.5*sin(angle),51),(1.9,1.6,6),tool,.25);o.rotation_euler.z=angle;obj.append(o)
group('context_deep_spark_plug_socket',obj,'ignition-socket-context.glb')
# Local seat drilling through aluminium: actual hole and counterbore, not
# the factory head or a claim of measured well depth.
seat=block('plug_seat.local_cast_patch',(0,0,-16),(70,65,32),alloy,5)
cut(seat,cylinder('_plug_thread_bore',7.05,42,(0,0,-16),alloy,verts=96))
cut(seat,cylinder('_seat_counterbore',10,5,(0,0,1),alloy,verts=96))
seat.name='plug_seat.local_cast_patch'
# Cropped well tube with a quarter removed to permit viewing the plug in place.
well=lathe('plug_seat.local_well_tube',[(13.1,0),(16.5,0),(16.5,66),(13.1,66)],alloy,n=80)
cut(well,block('_well_section_cut',(18,-18,35),(36,36,85),alloy))
group('context_spark_plug_local_seat',[seat,well],'ignition-seat-context.glb')
print('IGNITION_HARDWARE_AND_CONTEXTS_GENERATED')
