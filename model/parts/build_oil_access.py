"""Original visual models of 5E-FE oil access parts. Blender 4.x.
Catalogue IDs and visible features are sourced in parts.json; all dimensions
here are visual estimates, NOT fitment, thread or level calibration specifications.
Run: blender -b --factory-startup --python model/parts/build_oil_access.py
"""
import bpy, math
from pathlib import Path
from mathutils import Vector
from math import pi, sin, cos
P=Path(__file__).resolve().parent
OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
R=P.parent.parent/'docs'/'parts'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
S=.001
def mm(v):return tuple(x*S for x in v)
def mat(name,c,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
plastic=mat('Moulded black polymer',(.022,.025,.030),.02,.48)
mark=mat('Raised marking',(.053,.056,.060),.03,.48)
rubber=mat('Oil-resistant sealing ring',(.025,.028,.032),0,.78)
yellow=mat('Yellow grip polymer',(.80,.40,.009),0,.43)
steel=mat('Dipstick spring steel',(.48,.51,.53),.85,.27)
tube=mat('Oil guide steel',(.25,.28,.30),.76,.39)
def mesh(name,vs,fs,m,smooth=False):
 me=bpy.data.meshes.new(name);me.from_pydata([mm(x) for x in vs],[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for p in me.polygons:p.use_smooth=smooth
 return o
def lathe(name,profile,m,n=144,lobe=None):
 vs=[];fs=[]
 for r,z in profile:
  for j in range(n):
   a=2*pi*j/n;rad=r+(lobe(r,z,a) if lobe else 0);vs.append((rad*cos(a),rad*sin(a),z))
 for i in range(len(profile)):
  k=(i+1)%len(profile)
  for j in range(n):fs.append((i*n+j,i*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
 return mesh(name,vs,fs,m,True)
def cyl(name,r,h,z,m,verts=80):
 bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=r*S,depth=h*S,location=mm((0,0,z)));o=bpy.context.object;o.name=name;o.data.materials.append(m);return o
def block(name,centre,size,m,rounding=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=mm(centre));o=bpy.context.object;o.name=name;o.dimensions=mm(size);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if rounding:
  b=o.modifiers.new('Rounded stamped edges','BEVEL');b.width=rounding*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def path(name,pts,r,m,cyclic=False):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.resolution_u=12;c.bevel_depth=r*S;c.bevel_resolution=3;c.use_fill_caps=True
 s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,point in zip(s.points,pts):p.co=(*mm(point),1)
 s.use_cyclic_u=cyclic;o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o.select_set(False);return o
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
def group(name,objs,file):
 e=bpy.data.objects.new(name,None);bpy.context.collection.objects.link(e)
 for o in objs:o.parent=e
 bpy.ops.object.select_all(action='DESELECT');e.select_set(True)
 for o in e.children_recursive:o.select_set(True)
 bpy.context.view_layer.objects.active=e;bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True);return e
# Six scalloped grip ears, raised top, hollow male neck and real helical relief.
# In Blender +Z is up toward the top face, neck extends toward -Z.
def lobes(r,z,a):
 return (4.0*max(0,min(1,(r-25)/3))*max(0,min(1,2.8*((1+cos(6*a))/2)-1.0)))
cap=[lathe('filler_cap.grip',[(24,0),(26,0),(28,.8),(28,7.8),(27,9),(24,10),(24,8.8),(22.8,8.8),(22.8,1),(24,1)],plastic,192,lobes),cyl('filler_cap.top',23.8,2.4,8.6,plastic),lathe('filler_cap.top_bead',[(22.5,9.7),(23.7,9.7),(24,10.2),(23.5,10.7),(22.8,10.7)],plastic),lathe('filler_cap.hollow_neck',[(14.5,-17),(17.3,-17),(17.9,-16),(17.9,-.8),(20,0),(20,1.3),(14.5,1.3)],plastic),helix('filler_cap.external_thread',17.8,19.0,-15,-2.6,3.1,plastic),label('filler_cap.engine_oil','ENGINE OIL',(0,5,9.84),5.6,mark)]
# Embossed oil-can pictogram is original mesh, not a downloaded decal.
cap += [path('filler_cap.oil_can',[(-9,-5,10),(-9,-11,10),(3,-11,10),(12,-4,10),(6,-5,10),(3,-8,10),(-5,-8,10),(-5,-5,10),(-9,-5,10)],.48,mark),path('filler_cap.handle_mark',[(-9,-7,10),(-13,-7,10),(-13,-3,10),(-9,-3,10),(-9,-7,10)],.42,mark),path('filler_cap.drop',[(13,-5,10),(12.2,-7.5,10),(13,-8.5,10),(13.8,-7.5,10),(13,-5,10)],.38,mark)]
caproot=group('raum_5efe_filler_cap',cap,'oil-filler-cap.glb')
seal=lathe('filler_gasket.sealing_ring',[(18.8,.5),(19.2,0),(23.8,0),(24.3,.5),(24.3,2),(23.8,2.5),(19.2,2.5),(18.8,2)],rubber)
sealroot=group('raum_5efe_filler_gasket',[seal],'oil-filler-gasket.glb')
# Approximate yellow teardrop loop based on a photographed EXZ10 5E-FE.
# Blade and marks are deliberately illustrative; no actual calibrated level range.
# Build the ring with a continuous hollow surface rather than a solid backing.
ring=[]
for j in range(96):
 a=2*pi*j/96;ring.append((11*cos(a)*(1+.16*sin(a)),0,16+14*sin(a)))
needle=[path('dipstick.yellow_open_grip',ring,2.8,yellow,True),block('dipstick.moulded_grip_shank',(0,0,0),(10,7,10),yellow,1.3),lathe('dipstick.stop_and_sealing_lip',[(1,0),(5.3,0),(5.8,-1),(5.8,-3),(3.15,-3.5),(3.15,-12),(2.7,-15),(1,-15)],yellow),block('dipstick.spring_steel_blade',(0,0,-192.5),(4.7,1.05,355),steel,.42)]
# Small etched ticks on blade top; not actual MIN/MAX scale.
for z in (-352,-328):
 needle.append(block('dipstick.illustrative_level_mark',(0,-.58,z),(4.6,.14,.75),tube,.05))
for i in range(8):
 z=-350+2.8*i
 needle.append(path('dipstick.textured_reference_'+str(i),[(-2,-.56,z),(2,-.56,z+2.5)],.11,tube))
needleroot=group('raum_5efe_oil_level_gauge',needle,'oil-level-gauge.glb')
# Guide tube: straight local teaching section with hollow lumen and rolled mouth;
# actual routing and bracket cannot be inferred from the reference photograph.
guide=[lathe('dipstick_guide.hollow_tube',[(3.5,0),(5,0),(5.4,-2),(5,-4),(5,-150),(4.7,-152),(3.5,-152)],tube),lathe('dipstick_guide.rolled_lip',[(3.5,0),(4,1),(5.8,1),(6.1,0),(5.8,-1),(5,-2),(3.5,-2)],steel),lathe('dipstick_guide.lower_collar',[(4.5,-144),(6.3,-144),(6.6,-145),(6.6,-149),(5,-150),(4.5,-150)],tube)]
guideroot=group('raum_5efe_oil_level_guide_local_section',guide,'oil-level-guide.glb')
# Catalog views, no external textures. Light scale matches the local scene.
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False
scene.render.resolution_x=1000;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90;scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.35,.4,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.6
scene.view_settings.view_transform='AgX'
def active(roots):
 for r in (caproot,sealroot,needleroot,guideroot):
  for o in r.children_recursive:o.hide_render=r not in roots
lights=[]
def render(file,pos,target,scale):
 for o in list(lights):bpy.data.objects.remove(o,do_unlink=True)
 lights.clear()
 if scene.camera:bpy.data.objects.remove(scene.camera,do_unlink=True)
 bpy.ops.object.camera_add(location=mm(pos));o=bpy.context.object;o.rotation_euler=(Vector(mm(target))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=scale*S;o.data.clip_start=.0001;scene.camera=o
 for name,dx,dy,dz,p in [('Key',-1,-1.5,2,1),('Fill',1.5,-.5,.8,.65),('Rim',.5,1.5,.9,.8)]:
  bpy.ops.object.light_add(type='AREA',location=mm((target[0]+dx*scale,target[1]+dy*scale,target[2]+dz*scale)));a=bpy.context.object;a.name=name;a.data.energy=p*scale**2*.00009;a.data.shape='DISK';a.data.size=scale*.85*S;a.rotation_euler=(Vector(mm(target))-a.location).to_track_quat('-Z','Y').to_euler();lights.append(a)
 scene.render.filepath=str(R/file);bpy.ops.render.render(write_still=True)
active([caproot,sealroot]);sealroot.location=mm((0,0,-24));render('04-oil-cap.jpg',(90,-125,100),(0,0,-5),100);render('05-oil-cap-underside.jpg',(70,-120,-110),(0,0,-5),104)
active([needleroot,guideroot]);guideroot.location=mm((32,0,-50));render('06-dipstick.jpg',(220,-650,-100),(12,0,-168),580)
render('07-dipstick-tip.jpg',(40,-120,-340),(0,0,-346),68)
render('08-dipstick-grip.jpg',(40,-100,55),(0,0,8),75)
print('OIL_ACCESS_ASSETS_COMPLETE',flush=True)
