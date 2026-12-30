"""Original parametric visual models for the first repair guide; Blender 4.x.
Geometry is illustrative, never an engineering/production drawing.
Run: blender -b --factory-startup --python build_parts.py
"""
import bpy, math, os, json
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent
M=P.parent.parent/'public'/'parts'/'raum-5efe'; R=P.parent.parent/'docs'/'parts'
M.mkdir(parents=True,exist_ok=True); R.mkdir(parents=True,exist_ok=True)
from math import sin,cos,pi,sqrt
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
# Coordinates below are reference dimensions in mm; each part is exported as metres.
S=.001
def mm(v): return tuple(float(x)*S for x in v)
def mat(name,c,metal=0,rough=.36):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
green=mat('Filter | dark coated steel',(.055,.16,.09),.55,.28)
steel=mat('Stamped steel',(.48,.51,.53),.85,.29)
edge=mat('Machined edge',(.67,.70,.73),.84,.23)
dark=mat('Nitrile rubber seal',(.025,.029,.031),.05,.64)
plugmat=mat('Zinc plated steel',(.45,.48,.5),.86,.32)
threadmat=mat('Thread flanks',(.51,.54,.56),.88,.24)
magnetmat=mat('Magnet',(.12,.13,.15),.65,.38)
washermat=mat('Sealing washer',(.43,.46,.49),.65,.46)
def mesh(name,vs,fs,m, smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata([mm(x) for x in vs],[],fs);me.update()
 o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o.data.materials.append(m)
 if smooth:
  for p in me.polygons:p.use_smooth=True
 return o
def lathe(name,profile,m,n=96,flute=None):
 vs=[]; fs=[]
 for r,z in profile:
  for j in range(n):
   a=2*pi*j/n; rad=r+(flute(r,z,a) if flute else 0);vs.append((rad*cos(a),rad*sin(a),z))
 for i in range(len(profile)):
  k=(i+1)%len(profile)
  for j in range(n):fs.append((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
 return mesh(name,vs,fs,m,True)
def cyl(name,r,depth,z,m,verts=96,x=0,y=0,bevel=0):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r*S,depth=depth*S,location=mm((x,y,z)))
 o=bpy.context.object;o.name=name;o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Rounded corners','BEVEL');b.width=bevel*S;b.segments=3
  bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=b.name)
  for p in o.data.polygons:p.use_smooth=(len(p.vertices)==4)
 return o
def cut(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Opening','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def helix(name,root,crest,start,end,pitch,m,internal=False):
 # closed swept triangular/truncated trapezoid profile around a real helix
 count=math.ceil((end-start)/pitch*64);vs=[];fs=[]
 for j in range(count+1):
  t=j/count; a=2*pi*(end-start)/pitch*t; z=start+(end-start)*t
  # blend ends to core
  taper=min(1,max(0,j/32),max(0,(count-j)/32))
  for rad,dz in [(root,-.40*pitch),(root+(crest-root)*taper,-.12*pitch),(root+(crest-root)*taper,.12*pitch),(root,.40*pitch)]:
   vs.append((rad*cos(a),rad*sin(a),z+dz))
 for j in range(count):
  for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 fs.extend([(3,2,1,0),(count*4,count*4+1,count*4+2,count*4+3)])
 return mesh(name,vs,fs,m,True)
def group(name,objs):
 e=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(e)
 for o in objs:o.parent=e
 return e
def export(group,path):
 bpy.ops.object.select_all(action='DESELECT');group.select_set(True)
 for o in group.children_recursive:o.select_set(True)
 bpy.context.view_layer.objects.active=group
 bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
# Filter W 68/3: 66x75mm (catalog); seal 55/62 mm. Exterior shape is interpreted.
objs=[]
def flute(r,z,a):
 amp=max(0,min(1,(z-55)/8,(73-z)/4))
 return -.82*amp*((1+cos(14*a))/2)**3 if r>30 else 0
objs.append(lathe('oil_filter.shell',[(31.5,2.4),(32.4,3),(33,4.5),(33,55),(33,63),(32.8,69),(31.8,72.5),(29.3,74.2),(24,75),(0.18,75),(0.18,72.8),(24,72.8),(28.4,71.5),(30,69),(31,62),(31.5,3.4)],green,168,flute))
objs.append(cyl('oil_filter.top_center',.22,2.2,73.9,green,32));objs.append(lathe('oil_filter.rolled_seam',[(31.2,1.2),(32,1.2),(32.8,1.8),(33,2.7),(32.8,3.7),(32,4.4),(31.2,3.8)],edge,144))
# Holes are actual voids in steel plate, not decals.
plate=cyl('oil_filter.base_plate',31.5,3.1,2.8,steel,128,bevel=.35)
cut(plate,cyl('_cut centre',9.55,9,2.8,steel))
for j in range(8):
 a=2*pi*j/8
 cut(plate,cyl('_cut inlet',3.05,9,2.8,steel,36,20*cos(a),20*sin(a)))
objs.append(plate)
objs.append(lathe('oil_filter.threaded_boss',[(8.96,0.8),(12.8,.8),(13.5,1.7),(13.5,5.9),(12.6,6.6),(9.55,6.6),(9.55,1.5)],edge,120))
objs.append(helix('oil_filter.internal_thread',9.55,8.65,1.7,5.5,25.4/16,threadmat,True))
objs.append(lathe('oil_filter.gasket',[(27.5,0.9),(27.55,.3),(28,0),(30.6,0),(31,.4),(31,1.8),(30.5,2.3),(28,2.3),(27.5,1.8)],dark,144))
# Black valve visible behind inlets, with small separation from threaded outlet.
objs.append(lathe('oil_filter.anti_drainback_valve',[(13.8,5),(24.9,5),(26,5.8),(24.9,6.8),(15.5,6.8),(13.8,6)],dark,120))
filter_root=group('raum_5efe_oil_filter_w68_3',objs)
export(filter_root,M/'oil-filter-w68-3.glb')
# Drain plug compatible aftermarket Masuma M-49. Published: M12x1.25, 14 mm wrench, 30.2 overall.
# Approximate head and magnet geometry; not an OEM geometry assertion.
objs=[]
head=cyl('drain_plug.hex_head',14/sqrt(3),6.6,3.3,plugmat,6,bevel=.45)
objs.append(head)
objs.append(lathe('drain_plug.flange',[(5.7,5.8),(8.9,5.8),(9.5,6.25),(9.5,7.55),(9,8),(5.7,8)],edge,96))
objs.append(lathe('drain_plug.core',[(.12,7.7),(5.4,7.7),(5.55,8.5),(5.4,9.4),(5.25,25.4),(4.9,26),(.12,26)],plugmat,96))
objs.append(helix('drain_plug.m12x1_25_thread',5.26,6,9.0,25.2,1.25,threadmat))
objs.append(cyl('drain_plug.magnet',3.35,4.2,28.1,magnetmat,80,bevel=.25))
plug_root=group('raum_5efe_drain_plug_m49',objs)
export(plug_root,M/'drain-plug-m49.glb')
# Separate actual open washer, no filled inner disk.
washer=lathe('drain_washer.ring',[(6.1,.2),(6.3,0),(10.3,0),(10.5,.22),(10.5,1.18),(10.3,1.4),(6.3,1.4),(6.1,1.2)],washermat,144)
washer_root=group('raum_5efe_drain_washer', [washer]);export(washer_root,M/'drain-washer.glb')
# Independent parts staged in exploded order. Geometry itself remains at real-world scale.
# Camera renders catalog views, so appearance can be checked without opening a GLB.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=48
scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=900
scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True
scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.24,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.35
scene.view_settings.view_transform='AgX'
def cam_at(pos,target,scale):
 bpy.ops.object.camera_add(location=mm(pos));cam=bpy.context.object
 cam.rotation_euler=(Vector(mm(target))-cam.location).to_track_quat('-Z','Y').to_euler()
 cam.data.type='ORTHO';cam.data.ortho_scale=scale*S;cam.data.clip_start=.0001;cam.data.clip_end=10;scene.camera=cam
def area(name,pos,target,power,size):
 bpy.ops.object.light_add(type='AREA',location=mm(pos));o=bpy.context.object;o.name=name;o.data.energy=power;o.data.shape='DISK';o.data.size=size*S;o.rotation_euler=(Vector(mm(target))-o.location).to_track_quat('-Z','Y').to_euler();return o
def render(name,pos,target,scale):
 cam_at(pos,target,scale);scene.render.filepath=str(R/name);bpy.ops.render.render(write_still=True)
area('Key',(140,-180,220),(0,0,30),9,145)
area('Fill',(-150,100,130),(0,0,30),6,125)
area('Rim',(65,180,-50),(0,0,30),4,95)
plug_root.location=mm((64,0,0));washer_root.location=mm((64,0,37))
render('01-overview.png',(150,-240,165),(22,0,36),155)
# underside visual check
plug_root.hide_render=True;washer_root.hide_render=True
for o in (*plug_root.children_recursive,*washer_root.children_recursive):o.hide_render=True
render('02-filter-base.png',(60,-85,-115),(0,0,16),96)
# detailed drain parts
for o in filter_root.children_recursive:o.hide_render=True
for o in (*plug_root.children_recursive,*washer_root.children_recursive):o.hide_render=False
plug_root.hide_render=False;washer_root.hide_render=False;plug_root.location=(0,0,0);washer_root.location=mm((0,0,38))
render('03-drain-parts.png',(65,-90,68),(0,0,20),66)
# Clean reusable Blender content (not camera clutter), all named part groups at independent origin.
for o in list(bpy.data.objects):
 if o.type in ('LIGHT','CAMERA'):bpy.data.objects.remove(o,do_unlink=True)
for rt in (filter_root,plug_root,washer_root):
 rt.location=(0,0,0);rt.hide_render=False
 for o in rt.children_recursive:o.hide_render=False
# The script is the editable source; the original standalone bundle also includes a .blend.
print('ASSET_BUILD_COMPLETE')
