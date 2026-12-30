"""Original EXZ10 air cleaner mounting hardware, estimated dimensions."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('AIR_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
# Two distinct formed metal brackets, with physical bores, and catalog fasteners.
paint=mat('Black e-coated formed steel',(.065,.075,.085),.68,.42)
zinc=mat('Zinc-plated hardware',(.59,.61,.63),.81,.28)
dark=mat('Steel spring wire',(.36,.4,.43),.86,.3)
def save(name,objs):return group('air_'+name.replace('-','_')+'_physical',objs,'air-hardware-'+name+'.glb')
def plate(name,outline,width,material):
 n=len(outline);vs=[(x,y,z) for y in (-width/2,width/2) for x,z in outline]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(name,vs,fs,material,False)
# Z bracket under duct and shorter mounting connector. Bent profiles rather
# than duplicate generic tabs; envelope and bend locations are estimates.
b=plate('inlet_bracket.formed_z_profile',[(-16,-2), (13,-2),(18,-7),(36,-29),(60,-29),(60,-32),(34,-32),(15,-9),(11,-5),(-16,-5)],26,paint)
for x,z in [(0,-3.5),(48,-30.5)]:
 cut(b,cylinder('_physical_mount_bore',3.6,16,(x,0,z),paint,verts=64))
save('inlet-bracket',[b])
b=plate('connector_bracket.stamped_offset',[(-15,-2),(15,-2),(15,-25),(45,-25),(45,-28),(12,-28),(12,-5),(-15,-5)],24,zinc)
for x,z in [(0,-3.5),(33,-26.5)]:
 cut(b,cylinder('_physical_mount_bore',3.6,14,(x,0,z),paint,verts=64))
save('connector-bracket',[b])
# Smaller clamp shown independently. Radius chosen to fit illustrative
# existing resonator neck, not specified by OEM catalogue.
objs=[]
for z in (-2.6,2.6):
 pts=[(12.8*cos(.28+(math.tau-.56)*j/112),12.8*sin(.28+(math.tau-.56)*j/112),z) for j in range(113)]
 objs.append(path('resonator_clamp.open_wire',pts,1.0,dark))
objs += [block('resonator_clamp.bridge',(14,0,0),(5,9,8),zinc,1),cylinder('resonator_clamp.adjuster',2.1,15,(15,0,0),zinc,'Y',48),cylinder('resonator_clamp.hex_head',3.7,3.5,(15,8,0),zinc,'Y',6)]
save('resonator-clamp',objs)
def bolt(name,r,length,head,wash,pitch):
 # Bearing face Z=0, shaft projects negative Z; captive washer depicted as
 # part of its listed bolt-with-washer service item.
 core=cylinder(name+'.shaft',r*.83,length,(0,0,-length/2),zinc,'Z',64)
 headobj=cylinder(name+'.hex_head',head,head*.72,(0,0,head*.36),zinc,'Z',6)
 w=lathe(name+'.captive_washer',[(r,-1.1),(wash,-1.1),(wash,0),(r,0)],zinc,n=64)
 thread=helix(name+'.external_thread',r*.83,r,-length+.8,-1.2,pitch,zinc)
 save(name,[core,headobj,w,thread])
bolt('bolt-m6-short',3,20,5.8,7,1)
bolt('bolt-m6-case',3,18,5.8,7.7,1)
bolt('bolt-m8-bracket',4,20,7.5,9,1.25)
n=cylinder('mount_nut.hex_shell',5.8,5.2,(0,0,2.6),zinc,verts=6)
cut(n,cylinder('_nut_open_bore',2.6,10,(0,0,2.6),zinc,verts=64))
fl=lathe('mount_nut.flanged_bearing_face',[(2.6,0),(6.9,0),(6.9,1.5),(2.6,1.5)],zinc,n=64)
save('nut-m6',[n,fl])
print('AIR_HARDWARE_GEOMETRY_COMPLETE',flush=True)
