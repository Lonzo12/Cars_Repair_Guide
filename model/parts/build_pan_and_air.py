"""Original visual meshes for 5E-FE sump and air-cleaner assembly (Blender 4.x).
Only the A-1165 filter element envelope is manufacturer-dimensioned. The sump,
cleaner shell, clips and their placement are interpreted from catalogue images.
They are NOT production drawings, fitment/torque data or a factory repair manual.
"""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('PAN_AIR_OUTPUT_DIR',P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
S=.001

def mm(v):return tuple(x*S for x in v)
def mat(name,c,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
steel=mat('Black pressed and painted steel',(.035,.04,.045),.55,.27)
metal=mat('Machined drain boss',(.26,.28,.30),.82,.29)
plastic=mat('Moulded air cleaner polymer',(.027,.030,.035),.04,.49)
edge=mat('Reinforced plastic frame',(.045,.048,.053),.02,.46)
seal=mat('Elastomer sealing edge',(.016,.019,.022),0,.68)
paper=mat('Off-white pleated cellulose',(.81,.79,.70),0,.72)
clipmat=mat('Spring steel clips',(.34,.36,.39),.87,.31)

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
 only=os.environ.get('PAN_AIR_ONLY','').split(',')
 if only==[''] or file in only:bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
 return e

# A structured rounded-rectangle grid gives a non-self-intersecting continuous
# stamped wall and a floor with longitudinally varying depth. Outer and inner
# surfaces share corresponding perimeters and are joined at the rim.
NX=56;NY=32
B=[(i,0) for i in range(NX+1)]+[(NX,j) for j in range(1,NY+1)]+[(i,NY) for i in range(NX-1,-1,-1)]+[(0,j) for j in range(NY-1,0,-1)]
def xy(i,j,w,h,r):
 y=(2*j/NY-1)*h;dy=max(0,abs(y)-(h-r));extent=w-r+sqrt(max(0,r*r-dy*dy));return (2*i/NX-1)*extent,y

def loft(name,outer_floor,inner_floor,rings,m):
 # floors: (w,h,r,point function), then ordered perimeter rings from outside to inside.
 vs=[];fs=[]
 def floor(desc,up):
  w,h,r,f=desc;off=len(vs)
  for j in range(NY+1):
   for i in range(NX+1):vs.append(f(*xy(i,j,w,h,r)))
  def k(i,j):return off+j*(NX+1)+i
  for j in range(NY):
   for i in range(NX):
    a=(k(i,j),k(i+1,j),k(i+1,j+1),k(i,j+1));fs.append(a if up else a[::-1])
  return [k(i,j) for i,j in B]
 def connect(a,b):
  for j in range(len(a)):
   k=(j+1)%len(a);fs.append((a[j],a[k],b[k],b[j]))
 last=floor(outer_floor,False)
 for w,h,r,f in rings:
  q=list(range(len(vs),len(vs)+len(B)));vs.extend(f(*xy(i,j,w,h,r)) for i,j in B);connect(last,q);last=q
 q=floor(inner_floor,True);connect(last,q)
 return mesh(name,vs,fs,m)

def rr_ring(name,profile,m):
 # profile entries: half-length, half-width, corner radius, height.
 vs=[];fs=[];n=len(B)
 for w,h,r,z in profile:vs.extend((*xy(i,j,w,h,r),z) for i,j in B)
 for l in range(len(profile)):
  k=(l+1)%len(profile)
  for j in range(n):fs.append((l*n+j,l*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
 return mesh(name,vs,fs,m)

def smoothstep(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

# 1. Stamped oil sump with deep well, shallow end, pressed ribs, open interior,
# ten through flange holes and an OPEN bottom drain. Dimensions are estimates
# matching the existing engine model's flange envelope, not OEM measurements.
def depth(x):return 128-54*smoothstep(-52,34,x)
def floor_z(x,y):
 rib=0
 for rx in (-65,-33,15,68,105,143):
  rib+=4*math.exp(-((x-rx)/5)**2)*max(0,1-(abs(y)/72)**6)
 return -depth(x)+rib

def end_dip(x,y):
 end=smoothstep(169,190,abs(x));return -34*end*max(0,1-(abs(y)/84)**2)**1.2

def side_point(t,inside=False):
 def f(x,y):
  base=floor_z(x,y)+(1.8 if inside else 0);top=end_dip(x,y)-(0 if inside else 1.8)
  # Wall stampings visible on both sides, fading at floor and flange.
  r=0
  for p in (-145,-118,-94,-70,-45,-20,6,32,57,84,112,139):r+=2.7*math.exp(-((x-p)/4.1)**2)
  w=r*sin(pi*t)**1.4*smoothstep(57,86,abs(y));y+=math.copysign(w,y)
  return x,y,base+(top-base)*t
 return f
of=(173,89,25,lambda x,y:(x,y,floor_z(x,y)))
inf=(171.2,87.2,24,lambda x,y:(x,y,floor_z(x,y)+1.8))
rs=[]
for t,w,h,r in [(0.035,175,91,24),(0.10,178,94,22),(.23,180,97,19),(.58,182,100,17),(.87,183,102,15),(1,183,103,14)]:rs.append((w,h,r,side_point(t)))
rs += [(198,118,19,lambda x,y:(x,y,end_dip(x,y)-1.8)),(198,118,19,lambda x,y:(x,y,end_dip(x,y))),(181.2,101.2,14,lambda x,y:(x,y,end_dip(x,y)))]
for t,w,h,r in reversed([(0.035,173.2,89.2,24),(.10,176.2,92.2,22),(.23,178.2,95.2,19),(.58,180.2,98.2,17),(.87,181.2,100.2,15)]):rs.append((w,h,r,side_point(t,True)))
pan=loft('oil_pan.pressed_shell',of,inf,rs,steel)
# Full through holes, not painted dots. Hole locations/number reflect diagram interpretation.
for x in (-163,-81.5,0,81.5,163):
 for y in (-111,111):cut(pan,cylinder('_flange_hole',3.6,15,(x,y,0),metal,verts=40))
# Actual drain hole in the deep floor, separate machined ring around the opening.
port=(-120,40,-130.2)
cut(pan,cylinder('_drain_bore',6.3,24,(-120,40,-128),metal))
boss=lathe('oil_pan.drain_boss',[(6.3,0),(11.6,0),(12.7,1.3),(12.7,3.0),(10.5,4.0),(6.3,4.0)],metal,centre=port)
# The boss is re-used as the scene close-up anchor. GLTF axis conversion:
# Blender (-120,40,-130.2) mm -> glTF (-.120,-.1302,-.040) m.
panroot=group('raum_5efe_oil_pan',[pan,boss],'oil-pan.glb')

# 2. Sakura A-1165 equivalent, 180 x 167 x 51 mm outer envelope per maker.
# Real alternating pleated sheets with narrow reinforcing ribs, no flat texture.
air=[rr_ring('air_filter.outer_upper_frame',[(90,83.5,9,-1.5),(90,83.5,9,-5),(85,78.5,8,-7),(82,75.5,7,-6),(82,75.5,7,-1.5)],edge),rr_ring('air_filter.perimeter_seal',[(89.5,83,9,0),(90,83.5,9,-1.2),(89.5,83,9,-3.4),(83,76.5,7,-3.4),(82.6,76.1,7,-1.1),(83,76.5,7,0)],seal),rr_ring('air_filter.lower_frame',[(85.5,79,8,-5),(85.5,79,8,-50),(84.5,78,8,-51),(82,75.5,7,-51),(82,75.5,7,-5)],plastic)]
# Pleats run across the short dimension in two panels divided by the centre rib.
for q,(lo,hi) in enumerate([(-74,-2.3),(2.3,74)]):
 v=[];f=[];folds=35
 for i in range(folds*2+1):
  x=-81+162*i/(folds*2);z=-5.4 if i%2==0 else -48.5
  for dy in (lo,hi):
   v.extend([(x,dy,z),(x,dy,z-.33)])
 for i in range(folds*2):
  a=i*4;b=(i+1)*4
  f.extend([(a,b,b+2,a+2),(a+1,a+3,b+3,b+1),(a,a+1,b+1,b),(a+2,b+2,b+3,a+3)])
 f.extend([(0,2,3,1),(folds*8,folds*8+1,folds*8+3,folds*8+2)])
 air.append(mesh('air_filter.pleated_media_'+str(q),v,f,paper,False))
air.append(block('air_filter.centre_reinforcement',(0,0,-3.8),(165,4.2,4.5),edge,.75))
for x in (-56,0,56):air.append(block('air_filter.lower_support',(x,0,-49.7),(3.2,153,2.2),edge,.4))
airroot=group('raum_5efe_a1165_filter',air,'air-filter-a1165.glb')

# 3. Air cleaner case and cap. Local visual reconstruction around the known
# element envelope. External ribbing, hollow intake/output openings, separate
# lid and removable clips follow the catalogue diagram, not a scan of OEM parts.
def box_bottom(x,y):return -99+9*smoothstep(40,88,x)
base=loft('air_cleaner.lower_hollow_case',(86,80,12,lambda x,y:(x,y,box_bottom(x,y))),(83.3,77.3,11,lambda x,y:(x,y,box_bottom(x,y)+2.7)),[
 (90,83,12,lambda x,y:(x,y,box_bottom(x,y)+7)),(94,87,11,lambda x,y:(x,y,-52)),(95,89,12,lambda x,y:(x,y,-9)),(98,92,12,lambda x,y:(x,y,-5)),(98,92,12,lambda x,y:(x,y,0)),(91,84,10,lambda x,y:(x,y,0)),(91,84,10,lambda x,y:(x,y,-5)),(92,86,10,lambda x,y:(x,y,-9)),(91.3,84.3,10,lambda x,y:(x,y,-52)),(87.3,80.3,10,lambda x,y:(x,y,box_bottom(x,y)+9))],plastic)
# Air enters through a non-solid rectangular duct on the lower case's front face.
cut(base,block('_lower_inlet_void',(0,-89,-67),(73,42,32),plastic,3))
baseparts=[base]
# rectangular hollow duct generated as open ring sections, placed along Y.
rect=rr_ring('air_cleaner.inlet_duct',[(43,21,5,0),(43,21,5,-22),(37,16.5,4,-22),(37,16.5,4,0)],plastic);rect.rotation_euler.x=pi/2;rect.location=mm((0,-110,-67));baseparts.append(rect)
for x in (-67,-46,-24,23,44,65):
 for y in (-88,88):baseparts.append(block('air_cleaner.lower_vertical_rib',(x,y,-47),(4,5,78),edge,1.6))
# Two molded clip pivots on the front and two rear cap locating tabs.
for x in (-63,63):
 baseparts.append(block('air_cleaner.clip_pivot',(x,-94,-27),(25,11,10),edge,2))
 baseparts.append(block('air_cleaner.rear_socket',(x,94,-7),(25,12,10),plastic,2))
for x,y in [(-83,86),(83,-86)]:
 tab=block('air_cleaner.mounting_ear',(x,y,-82),(31,29,5),edge,3);cut(tab,cylinder('_ear_hole',4,12,(x,y,-82),plastic,verts=40));baseparts.append(tab)
baseroot=group('raum_5efe_air_cleaner_case',baseparts,'air-cleaner-case.glb')
# Lid is intentionally open at bottom, top surface domed and ribbed, with true side neck.
# Reuse loft upside-down: roof is the outer floor and its inner surface.
def roof(x,y):return 59-12*smoothstep(25,87,x)-4*(abs(y)/78)**2
lid=loft('air_cleaner.upper_hollow_cap',(86,77,12,lambda x,y:(x,y,roof(x,y))),(83.5,74.5,10,lambda x,y:(x,y,roof(x,y)-2.5)),[
 (91,83,12,lambda x,y:(x,y,roof(x,y)-5)),(94,88,12,lambda x,y:(x,y,17)),(95,89,12,lambda x,y:(x,y,5)),(98,92,12,lambda x,y:(x,y,5)),(98,92,12,lambda x,y:(x,y,0)),(91,84,10,lambda x,y:(x,y,0)),(91,84,10,lambda x,y:(x,y,6)),(91.5,85.5,10,lambda x,y:(x,y,17)),(88.5,80.5,10,lambda x,y:(x,y,roof(x,y)-7))],plastic)
cut(lid,cylinder('_outlet_void',25,45,(-94,0,31),plastic,axis='X'))
cut(lid,cylinder('_iat_sensor_seating_bore',7.55,28,(-60,-48,60),plastic,verts=96))
lidparts=[lid,lathe('air_cleaner.open_iat_mounting_boss',[(7.55,56),(10,56),(10,60),(7.55,60)],edge,centre=(-60,-48,0),n=96),lathe('air_cleaner.open_outlet',[(25,-23),(29,-23),(30,-19),(29,-17),(29,0),(27,2),(25,2)],edge,centre=(-94,0,31),axis='X')]
for y in (-57,-39,-21,-3,15,33,51):
 spans=[(-77,-74),(-46,81)] if y in (-57,-39) else [(-77,81)]
 for a,b in spans:
  if b-a<8:continue
  pts=[(x,y,roof(x,y)+.8) for x in range(a,b,5)]+[(b,y,roof(b,y)+.8)];lidparts.append(path('air_cleaner.top_reinforcing_rib',pts,2.5,edge))
for x in (-63,63):
 lidparts.append(block('air_cleaner.hook_seat',(x,-91,8),(25,13,8),edge,2))
 lidparts.append(block('air_cleaner.rear_locating_tongue',(x,92,-2),(21,12,4),edge,1.5))
caproot=group('raum_5efe_air_cleaner_upper_cap',lidparts,'air-cleaner-cap.glb')
# Separate folded spring clip: paired instances, not a downloaded model.
clip=[path('air_cleaner.clip.spring_wire',[(-9,0,0),(-9,-4,7),(-9,-4,23),(-8,0,32),(8,0,32),(9,-4,23),(9,-4,7),(9,0,0)],1.75,clipmat),block('air_cleaner.clip.overcentre_lever',(0,-5,12),(21,4,18),clipmat,1.4),path('air_cleaner.clip.pivot_bar',[(-11,0,0),(11,0,0)],2.1,clipmat)]
cliproot=group('raum_5efe_air_cleaner_clip',clip,'air-cleaner-clip.glb')

if os.environ.get('PAN_AIR_NO_RENDER')=='1':
 print('SELECTED PAN AIR ASSETS EXPORTED');__import__('sys').exit(0)
# Studio renders for verification, separately from GLBs. No external textures.
roots=(panroot,airroot,baseroot,caproot,cliproot)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1000;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.35,.40,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65;scene.view_settings.view_transform='AgX'
def active(rs):
 for rt in roots:
  for o in rt.children_recursive:o.hide_render=rt not in rs
lights=[]
def render(file,pos,target,scale):
 for o in lights:bpy.data.objects.remove(o,do_unlink=True)
 lights.clear()
 if scene.camera:bpy.data.objects.remove(scene.camera,do_unlink=True)
 bpy.ops.object.camera_add(location=mm(pos));o=bpy.context.object;o.rotation_euler=(Vector(mm(target))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=scale*S;o.data.clip_start=.0001;scene.camera=o
 for name,dx,dy,dz,power in [('Key',-1,-1.5,2,1),('Fill',1.5,-.5,.8,.7),('Rim',.5,1.5,-.9,1.1)]:
  bpy.ops.object.light_add(type='AREA',location=mm((target[0]+dx*scale,target[1]+dy*scale,target[2]+dz*scale)));a=bpy.context.object;a.name=name;a.data.energy=power*scale**2*.00013;a.data.shape='DISK';a.data.size=scale*.85*S;a.rotation_euler=(Vector(mm(target))-a.location).to_track_quat('-Z','Y').to_euler();lights.append(a)
 scene.render.filepath=str(R/file);bpy.ops.render.render(write_still=True)
active([panroot]);render('09-oil-pan-bottom.jpg',(440,-480,-430),(0,0,-58),480);render('10-oil-pan-interior.jpg',(360,-450,490),(0,0,-50),490)
active([airroot]);render('11-air-filter.jpg',(260,-290,280),(0,0,-22),270)
active([airroot,baseroot,caproot,cliproot]);airroot.location=mm((0,0,77));caproot.location=mm((0,0,141));cliproot.location=mm((63,-104,-27))
# Second identical clip for the assembly preview only, after GLB exports.
bpy.context.view_layer.update()
for obj in cliproot.children_recursive:
 if obj.type=='MESH':
  copy=obj.copy();bpy.context.collection.objects.link(copy);copy.parent=None;copy.matrix_world=obj.matrix_world.copy();copy.location.x-=126*S
render('12-air-cleaner-exploded.jpg',(380,-500,330),(0,0,54),540)
print('PAN_AND_AIR_ASSETS_COMPLETE',flush=True)
