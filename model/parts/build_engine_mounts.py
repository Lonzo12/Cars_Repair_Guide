"""Original educational EXZ10 engine mounting geometry; see fig. 110546-A."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('MOUNT_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
# Toyota EPC 110546-A, EXZ10, not the EXZ15 inset. These are original
# educational shape estimates, not measurements or a mechanical fit claim.
# Blender coordinates: X = sleeve axis, Z up, Y body-foot direction.
# GLTF coordinates: X, Z, -Y. All dimensions in this script are illustrative.
steel=mat('Zinc plated sleeve and hardware',(.55,.57,.60),.82,.32)
dark=mat('Black pressed and welded steel',(.12,.14,.15),.65,.43)
cast=mat('Cast aluminium brackets',(.43,.46,.48),.72,.44)
rubber=mat('Bonded rubber vibration isolator',(.036,.038,.035),.03,.74)
def save(name,objs):
 return group('mount_'+name.replace('-','_')+'_physical',objs,'mount-'+name+'.glb')
def prism(name,outline,width,m,axis='Z',at=0):
 n=len(outline);vs=[]
 for t in (at-width/2,at+width/2):
  for a,b in outline:vs.append((a,b,t) if axis=='Z' else (t,a,b) if axis=='X' else (a,t,b))
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(name,vs,fs,m,False)
def sleeve(name,r0,r1,w,m,axis='X',centre=(0,0,0)):
 return lathe(name,[(r0,-w/2),(r1-.55,-w/2),(r1,-w/2+.55),(r1,w/2-.55),(r1-.55,w/2),(r0,w/2)],m,n=96,axis=axis,centre=centre)
def foot(name,x,y,w,l,z,thick,holes,material=dark):
 ob=block(name,(x,y,z),(w,l,thick),material,2.7)
 for hx,hy,hr in holes:cut(ob,cylinder('_mount_hole',hr,thick*4,(hx,hy,z),material,'Z',80))
 return ob
# Each bonded insulator has three independently viewable constituent pieces.
# They are NOT three separate purchasable OEM parts. Shell housing and
# welded body-foot/ribs are a single component, with real bores in the feet.
def bonded(prefix,outer,rad,w,bore):
 shell=sleeve(prefix+'.outer_steel_ring',rad-3,rad,w,dark)
 # Recessed rubber web, two opposed relief windows leaving continuous rubber
 # around the sleeve and the outer bond, no blocked central bore.
 isol=sleeve(prefix+'.bonded_rubber',10,rad-3,w-4,rubber)
 for sign in [-1,1]:
  cut(isol,cylinder('_relief_void',rad*.18,w+12,(0,sign*rad*.58,0),rubber,'X',80))
 save(prefix+'-rubber',[isol])
 save(prefix+'-sleeve',[sleeve(prefix+'.steel_inner_sleeve',bore,10,w+3,steel)])
 save(prefix+'-shell',[shell]+outer)
# RH shell: elongated pressed foot, small bridge connecting ring to body.
bonded('rh',[
 foot('rh.body_mounting_foot',0,39,80,36,-35,7,[(-28,40,5.7),(28,40,5.7)]),
 prism('rh.curved_steel_web',[(0,-35),(54,-35),(54,-28),(39,-17),(33,-1),(31,-10),(23,-23),(13,-30)],38,dark,'X'),
 ],34,44,5.4)
# Rear shell: wide triangular pressed steel saddle, five open bolt holes.
# Plate tapers its back edge and rises beside the bush.
rear=prism('rear.wide_stamped_mounting_plate',[(-62,9),(-55,75),(-25,92),(25,92),(55,75),(62,9),(26,-2),(-26,-2)],8,dark,'Z',-38)
for x,y in [(-49,13),(49,13),(-41,68),(41,68),(0,81)]:cut(rear,cylinder('_rear_mount_hole',6.5,32,(x,y,-38),dark,'Z',80))
bonded('rear',[
 rear,
 prism('rear.triangular_rib',[(0,-38),(78,-38),(54,-23),(35,-12),(34,-3),(30,-17),(19,-30)],8,dark,'X',-20),
 prism('rear.triangular_rib_mirror',[(0,-38),(78,-38),(54,-23),(35,-12),(34,-3),(30,-17),(19,-30)],8,dark,'X',20)
 ],37,49,5.5)
# LH ring and compact lower support, distinct from the right and rear.
bonded('lh',[
 foot('lh.lower_tab',0,21,65,30,-34,7,[(-21,21,6),(21,21,6)]),
 prism('lh.stamped_support',[(-4,-34),(34,-34),(31,-24),(30,-7),(25,-16),(17,-26),(5,-30)],30,dark,'X')
 ],31,43,6.2)
# Brackets visually reconstructed as separate castings, with bored
# pivot ears and machined pads. Axial datum matches the illustrative
# sleeve; body locations are deliberately NOT installed in the car.
def ears(prefix,w,r,below=-30):
 objs=[]
 for x in (-w/2-6,w/2+6):
  o=prism(prefix+'.cast_pivot_ear',[(-14,-18),(-17,5),(-10,15),(10,15),(17,5),(15,-18),(7,below),(-15,below)],8,cast,'X',x)
  cut(o,cylinder('_aligned_axial_pivot_bore',r,30,(x,0,0),cast,'X',80))
  objs.append(o)
 return objs
# Bracket arch and flange are on the opposite (-Y) side of the rubber's
# body foot. Actual fastener interface and cast contour are inferred.
rh=ears('rh',44,5.6,-39)
rh+= [foot('rh.engine_lower_flange',0,-27,64,52,-89,11,[(-18,-42,5.6),(18,-42,5.6),(0,-12,5.6)],cast),
  prism('rh.cast_arch',[(-46,-88),(-7,-88),(1,-39),(-13,-23),(-21,-37),(-35,-64)],42,cast,'X')]
for x in [-23,23]:
 rh.append(prism('rh.reinforcing_rib',[(-44,-86),(-9,-86),(-5,-38),(-16,-28),(-27,-58)],9,cast,'X',x))
# Stud pad with actual open vertical hole, separate stud and nut.
rh.append(foot('rh.upper_stud_pad',0,-17,48,27,-40,9,[(-13,-17,4.6),(13,-17,5.6)],cast))
save('rh-bracket',rh)
rear_bracket=ears('rear',49,5.6,-33)
rear_bracket += [foot('rear.lower_pad',0,-47,72,53,-57,10,[(-22,-47,5.6),(22,-47,5.6)],cast),
 prism('rear.offset_cast_web',[(-69,-57),(-22,-57),(-4,-30),(-11,-18),(-26,-36),(-57,-42)],42,cast,'X')]
for x in [-25,25]:
 rear_bracket.append(prism('rear.cast_reinforcing_rib',[(-62,-56),(-22,-56),(-6,-31),(-11,-17),(-28,-38)],10,cast,'X',x))
save('rear-bracket',rear_bracket)
lh=ears('lh',43,6.4,-34)
lh += [foot('lh.transmission_flange',0,-26,82,48,-69,11,[(-27,-25,5.6),(27,-25,5.6)],cast),
 foot('lh.upper_transmission_plate',0,-46,74,39,-42,10,[(-23,-46,5.6),(23,-46,5.6),(0,-58,5.6)],cast),
 prism('lh.cast_curved_web',[(-42,-68),(-9,-68),(-2,-35),(-17,-22),(-31,-25),(-49,-37)],37,cast,'X')]
for x in [-23,23]:lh.append(prism('lh.reinforcing_rib',[(-43,-68),(-10,-68),(-5,-38),(-21,-27),(-29,-48)],8,cast,'X',x))
save('lh-bracket',lh)
# Actual OEM references from EPC; bolt shapes/lengths and pitches are
# visual estimates only. Bolt coordinate origin is underside of head;
# GLTF shaft is along -Y, so installers can align the head with a pad.
def bolt(name,r,L,h,w,pitch=1.5,flange=False):
 objs=[cylinder(name+'.hex_head',h,w,(0,0,w/2),steel,verts=6),cylinder(name+'.shank',r,L,(0,0,-L/2),steel),helix(name+'.thread',r,r+.36,-L+.20,-L+min(22,L-1),pitch,steel)]
 if flange:objs.append(cylinder(name+'.integral_flange',h+1.7,2.4,(0,0,1.2),steel,verts=64))
 save(name,objs)
for name,r,L,h,w,flange in [('bolt-10268',4.6,42,8,6,False),('bolt-10355',4.6,34,8,6,True),('bolt-10312',4.6,76,8,6,False),('bolt-10266',4.6,39,8,6,False),('bolt-08202',3.6,28,6.7,5,False),('bolt-12226',5.5,36,9.3,7,True),('bolt-10215',4.6,32,8,6,False),('bolt-12191',5.5,76,9.3,7,True),('bolt-10623',4.6,32,8,6,True),('bolt-10127',4.6,30,8,6,False)]:
 bolt(name,r,L,h,w,1.25 if r<4 else 1.5,flange)
nut=cylinder('90179-10088.flange_hex',8.2,8,(0,0,0),steel,verts=6)
cut(nut,cylinder('_open_bore',4.9,25,(0,0,0),steel,'Z',80))
save('nut-10088',[nut])
print('EXZ10_MOUNT_PHYSICAL_PARTS_GENERATED',flush=True)
