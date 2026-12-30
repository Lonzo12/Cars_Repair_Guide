"""Original educational EXZ10 5E-FE accessory drive belt geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('DRIVE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Original visually indicative multi-rib belts. Nominal 4PK820 / 4PK1100
# from MASUMA, 3.56mm pitch from Continental PK catalogue; effective path
# is formed by external tangents and circular arcs around nominal visual
# centers, not verified actual installed routing.
rubber=mat('EPDM poly V belt',(.033,.037,.034),.03,.62)
cloth=mat('Belt reinforcement edge',(.085,.09,.085),.06,.68)
steel=mat('Stamped accessory support steel',(.34,.37,.40),.77,.35)
zinc=mat('Plated mounting hardware',(.57,.60,.62),.8,.31)
def save(name,objs):return group('accessory_'+name.replace('-','_')+'_physical',objs,'accessory-'+name+'.glb')
def tangent(w):
 angles=[]
 for j,(y,z,r) in enumerate(w):
  yy,zz,rr=w[(j+1)%len(w)];d=math.hypot(yy-y,zz-z)
  angles.append(math.atan2(zz-z,yy-y)-math.acos((r-rr)/d))
 return angles
def length(w):
 a=tangent(w);L=0
 for j,(y,z,r) in enumerate(w):
  yy,zz,rr=w[(j+1)%len(w)]
  L+=math.sqrt((yy-y)**2+(zz-z)**2-(r-rr)**2)+r*((a[j]-a[j-1])%math.tau)
 return L
def belt(name,base,target):
 lo=.55;hi=1.8
 for k in range(70):
  m=(lo+hi)/2;w=[(y*m,z*m,r) for y,z,r in base]
  if length(w)<target:lo=m
  else:hi=m
 scale=(lo+hi)/2;w=[(y*scale,z*scale,r) for y,z,r in base]
 assert abs(length(w)-target)<.001
 a=tangent(w);samples=[]
 for j,(y,z,r) in enumerate(w):
  start=a[j-1];span=(a[j]-start)%math.tau
  for k in range(49):
   ang=start+span*k/48;n=(cos(ang),sin(ang));samples.append((y+r*n[0],z+r*n[1],*n))
 # Cross-section around 4 PK ribs, axial width 14.24 mm and visible
 # longitudinal rib valleys and crowns. Radial profile is illustrative.
 pitch=3.56;width=4*pitch
 profile=[(-width/2,1.55),(width/2,1.55),(width/2,-.45)]
 for j in range(4):
  pos=width/2-j*pitch
  profile += [(pos-.45,-.50),(pos-1.28,-3.05),(pos-2.30,-3.05),(pos-3.11,-.50),(pos-pitch,-.45)]
 vs=[];fs=[];q=len(profile)
 for y,z,ny,nz in samples:
  # Blender coordinates: X axial, Y and Z form the visual plane;
  # resulting glTF Y up, Z horizontal.
  for x,r in profile:vs.append((x,-z-r*nz,y+r*ny))
 for i in range(len(samples)):
  ii=(i+1)%len(samples)
  for j in range(q):fs.append((i*q+j,i*q+(j+1)%q,ii*q+(j+1)%q,ii*q+j))
 o=mesh('accessory.'+name+'.continuous_four_rib_loop',vs,fs,rubber,False)
 save(name,[o])
 print(name,'nominal effective path',length(w),'visual wheel centers',w,flush=True)
belt('alternator-belt',[(0,0,56),(186,65,55),(137,181,29)],820)
import sys
sys.path.insert(0,str(P))
from secondary_drive_datum import SECONDARY_BASE,SECONDARY_LENGTH
belt('ac-ps-belt',SECONDARY_BASE,SECONDARY_LENGTH)
# Stamped generator adjusting bar with elongated arcuate slot, fixed eye.
# Original illustrative positions, based on EPC 16381-11030.
outline=[(-15,-12),(-15,55),(-7,83),(4,121),(10,159),(38,159),(42,145),(36,121),(30,79),(13,49),(13,-12)]
n=len(outline);v=[(x,y,z) for y in [-3,3] for x,z in outline]
f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
bar=mesh('accessory.adjuster.stamped_curved_bar',v,f,steel,False)
cut(bar,cylinder('_fixed_eye',5.1,18,(0,0,0),steel,'Y',72))
# Build closed curved slot cutter from a path of tangent segment capsules.
for j in range(14):
 t=j/13;x=14+11*t;z=85+60*t
 cut(bar,cylinder('_adjuster_slot',4.7,16,(x,0,z),steel,'Y',64))
save('adjusting-bar',[bar])
def bolt(name,r,L,h,w,pitch=1.25):
 save(name,[cylinder('accessory.'+name+'.hex_head',h,w,(0,0,w/2),zinc,verts=6),cylinder('accessory.'+name+'.shank',r,L,(0,0,-L/2),steel),helix('accessory.'+name+'.thread',r,r+.35,-L+.2,-L+min(20,L-1),pitch,zinc)])
bolt('adjuster-bolt',3.65,40,6.8,5)
bolt('pivot-bolt',4.6,76,8.3,6.5,1.5)
save('pivot-spacer',[lathe('accessory.pivot_spacer.open_sleeve',[(4.8,-10),(9.5,-10),(9.5,10),(4.8,10)],steel,n=80)])
# Cast alternator lower bracket 12511-11020 and bush 90387-10013.
# Two mounting holes and aligned pivot lugs are real open bores.
cast=mat('Cast aluminium accessory support',(.42,.44,.46),.67,.42)
base=block('accessory.bracket.cast_mounting_flange',(0,110,0),(67,9,48),cast,4)
for x in (-21,21):
 cut(base,cylinder('_block_mount_bore',4.8,24,(x,110,0),cast,'Y',72))
objs=[base]
for x in (-20,20):
 arm=block('accessory.bracket.ribbed_pivot_arm',(x,55,0),(11,110,32),cast,3)
 eye=cylinder('accessory.bracket.pivot_machined_eye',15,12,(x,0,0),cast,'X',80)
 cut(eye,cylinder('_aligned_pivot_bore',5.2,24,(x,0,0),cast,'X',80))
 objs += [arm,eye]
 for z in [-13,13]:
  rib=block('accessory.bracket.cast_stiffening_rib',(x,55,z),(13,94,4.5),cast,1.5)
  objs.append(rib)
save('alternator-bracket',objs)
bolt('bracket-bolt',3.65,24,6.7,5)
print('ACCESSORY_DRIVE_COMPONENTS_GENERATED',flush=True)
