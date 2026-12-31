"""Original educational EXZ10 front lower body steering support and splash shields."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from front_support_datum import *
OUT=Path(os.environ.get('SUPPORT_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('SUPPORT_ONLY','').split(',')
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




paint=mat('Black e-coated chassis steel',(.08,.095,.11),.68,.43)
steel=mat('Blue-grey zinc plated steel',(.50,.55,.59),.80,.32)
plastic=mat('Graphite moulded underbody polymer',(.045,.05,.06),.06,.67)
def save(n,objs):return group('front_support_'+n.replace('-','_')+'_physical',objs,'front-support-'+n+'.glb')
def cyl(n,r,l,p,m,axis='Z',N=64):return cylinder(n,r,l,p,m,axis,N)
def zplate(n,pts,zlo,zhi,m):
 N=len(pts);vs=[(x,y,z) for z in (zlo,zhi) for x,y in pts]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return mesh(n,vs,fs,m,False)
def flange(n,p,w,l,r,m=paint):
 x,y,z=bl(p);o=block(n,(x,y,z),(w,l,5),m,2)
 cut(o,cyl('_real_through_mount_hole',r,16,(x,y,z),steel));return o
# Hollow, formed steering member. Its cross-section varies along the broad
# bowed centre and the side rises. This is one welded physical service part;
# outer channel ends have real open profiles rather than opaque surfaces.
stations=[(L-46,-86,-344,35,25),(L-10,-100,-334,52,34),(L+65,-103,-314,68,42),(L+140,-102,-314,75,46),((L+R)/2,-102,-314,70,44),(R-140,-102,-314,75,46),(R-65,-87,-320,68,42),(R+10,-81,-341,52,34),(R+46,-80,-352,35,25)]
def tube_rect(n,rows,mat):
 vs=[];fs=[]
 for x,y,z,w,h in rows:
  for t in (0,3):
   for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(bl((x,y+u*(h/2-t),z+v*(w/2-t))))
 for i in range(len(rows)-1):
  for offset in (0,4):
   for k in range(4):
    a=8*i+offset+k;b=8*i+offset+(k+1)%4
    fs.append((a,b,b+8,a+8))
 for i in (0,len(rows)-1):
  for k in range(4):
   a=8*i+k;b=8*i+(k+1)%4;fs.append((a,b,b+4,a+4))
 return mesh(n,vs,fs,mat,False)
main=tube_rect('steering_support.hollow_formed_crossmember',stations,paint)
# Representative stamped service apertures in the web, suggested by the EPC
# depiction; positions and shape are illustrative. Bores are genuine geometry.
WEB_SLOTS=[(L+100,29,14),(L+235,50,18),((L+R)/2,61,20),(R-225,48,18),(R-100,29,14)]
for j,(x,w,h) in enumerate(WEB_SLOTS,1):
 cut(main,block('_web_access_'+str(j),(x,314,-101),(w,120,h),steel,4))
objs=[main]
for j,p in enumerate(MEMBER_BOLTS,1):
 objs.append(flange('steering_support.integral_end_mount_foot_'+str(j),p,43,52,6.5))
for j,p in enumerate(RACK_PADS,1):
 pad=flange('steering_support.integral_rack_mounting_pad_'+str(j),p,52,96,5.5)
 x,y,z=bl(p)
 for off in (-36,36):cut(pad,cyl('_rack_bracket_foot_bore',5.6,16,(x,y+off,z),steel))
 objs.append(pad)
 # Illustrative rearward welded bracket extension to support the rack mount.
 stand=block('steering_support.integral_rack_mount_riser_'+str(j),(x,y,z-12),(40,25,20),paint,2)
 cut(stand,cyl('_rack_mount_bore',5.5,30,(x,y,z-12),steel));objs.append(stand)
 ext=block('steering_support.integral_rack_extension_'+str(j),(x,356,-79),(42,94,14),paint,2)
 cut(ext,cyl('_rack_extension_service_bore',5.6,40,(x,364,-79),steel));objs.append(ext)
for side in ('lh','rh'):
 for j,p in enumerate(BACK_BOLTS[side],1):
  x,y,z=p
  seat=flange('steering_support.integral_lower_arm_seat_'+side+'_'+str(j),(x,y+11.3,z),32,27,7.8)
  # Sculpt clearance to the existing rear sleeve and bracket outer envelope.
  # This is only a local geometric clearance, not measured tolerances.
  from front_arm_datum import mat as rotmat,vec
  axis=vec(rotmat(I['frontarms/'+side+'/rear-bushing']['rotation']),(0,0,1))
  # rear-bushing model has local axis glTF Y rather than Z; use wheel datum X.
  from front_arm_datum import wheel_targets
  axis=vec(rotmat(wheel_targets()[side]['rotation']),(1,0,0))
  def clear(o):
   c=cyl('_rear_bushing_envelope',36.5,60,bl(REAR[side]),steel)
   c.rotation_mode='QUATERNION';c.rotation_quaternion=Vector(bl(axis)).to_track_quat('Z','Y')
   cut(o,c)
  clear(seat);objs.append(seat)
  # Folded integral wings join each real seat to the crossmember, passing
  # to its inboard side rather than filling a bushing opening. The welded
  # wing is a non-measured visual reconstruction, not load-bearing CAD.
  inward=1 if side=='lh' else -1
  pts=[(x+inward*21,y+14,z),(x+inward*44,-93,z-10),(x+inward*55,-98,-326)]
  if side=='rh' and j==2:
   # Route around the existing bent anti-roll bar instead of crossing it.
   pts=[(x-12,y+14,z-11),(x-17,y+14,z-31),(x-35,-105,z-40),(x-55,-98,-326)]
  wing=path('steering_support.integral_formed_seat_wing_'+side+'_'+str(j),[bl(p) for p in pts],7,paint)
  clear(wing);objs.append(wing)
save('steering-member',objs)
# Same OEM on both sides; a straight pressed/curved brace with bored ends.
# Each assembled location is provisional and uses one shared asset.
brace=zplate('lower_brace.pressed_steel_body',[(-15,-96),(15,-96),(18,-80),(12,-54),(11,54),(18,80),(15,96),(-15,96),(-18,80),(-11,54),(-12,-54),(-18,-80)],-3,3,paint)
for y in (-84,84):cut(brace,cyl('_brace_mount_hole',6.5,15,(0,y,0),steel))
ribs=[path('lower_brace.integral_rolled_rib_'+str(j),[(sg*7,y,3) for y in (-65,-30,0,30,65)],2,paint) for j,sg in enumerate((-1,1),1)]
save('brace',[brace,*ribs])
def bolt(n,r,l):
 return [cyl(n+'.shank',r*.85,l,(0,0,-l/2),steel),cyl(n+'.flange',r*1.9,2.5,(0,0,1.25),steel),cyl(n+'.hex_head',r*1.55,5,(0,0,4),steel,N=6),helix(n+'.visual_thread',r*.85,r,-l+1,-3,1.25,steel)]
save('member-bolt',bolt('steering_support.mounting_bolt',6,28))
# Open-edged molded splash protection, low thin panel with integral ribs,
# corner tabs and standing side splash wall. Data from EPC outlines, not scans.
for side in ('lh','rh'):
 if side=='lh':outline=[(-654,64),(-603,56),(-460,50),(-263,95),(-85,160),(-84,345),(-120,379),(-445,395),(-654,315)]
 else:outline=[(-68,170),(95,88),(270,50),(466,60),(563,100),(573,315),(350,395),(0,379),(-68,348)]
 # XY in Blender: glTF Z is negated; Y up is Blender Z.
 q=[(x,-z) for x,z in outline]
 panel=zplate('splash_cover.'+side+'.moulded_thin_panel',q,-218,-214,plastic)
 if side=='rh':
  cut(panel,block('_open_exhaust_heat_clearance',(12,-85,-216),(84,190,30),steel,7))
 for x,y,z in COVER_HOLES[side]:
  # holes sit on tabs integral to protective plastic; each is genuinely open.
  tab=block('splash_cover.'+side+'.integral_mount_tab',(x,-z,-216),(25,25,5),plastic,3)
  cut(tab,cyl('_cover_fastener_opening',3.5,14,(x,-z,-216),steel))
  # panel can overlap tab, so drill corresponding hole in panel.
  cut(panel,cyl('_cover_through_hole',3.5,15,(x,-z,-216),steel))
  if side=='lh' and x==COVER_HOLES[side][0][0]:parts=[panel]
  elif side=='rh' and x==COVER_HOLES[side][0][0]:parts=[panel]
  parts.append(tab)
 for j in range(5):
  x=(-565+j*87) if side=='lh' else (30+j*94)
  rib=path('splash_cover.'+side+'.integral_moulded_rib_'+str(j+1),[(x,-115,-213),(x+12,-180,-207),(x+23,-270,-207),(x+7,-335,-213)],3,plastic)
  if side=='rh' and j==0:cut(rib,block('_open_exhaust_heat_clearance',(12,-85,-216),(84,190,40),steel,7))
  parts.append(rib)
 # Upturned edge with rounded lip at outer side.
 x=(-645 if side=='lh' else 556)
 # Standing scalloped splash wall, separate geometry within the physical molded
 # shield, with reinforcing vertical ribs. It remains thin and open.
 wall=[(-115,-216),(-304,-216),(-304,-174),(-275,-157),(-238,-163),(-190,-151),(-145,-168),(-115,-181)]
 N=len(wall);vs=[(a,y,z) for a in (x-3,x+3) for y,z in wall]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 parts.append(mesh('splash_cover.'+side+'.integral_contoured_outer_lip',vs,fs,plastic,False))
 d=1 if side=='lh' else -1
 for j,y in enumerate((-144,-185,-224,-267),1):
  parts.append(path('splash_cover.'+side+'.integral_upright_rib_'+str(j),[(x+d*3,y,-213),(x+d*5,y-3,-198),(x+d*4,y-6,-179)],2,plastic))
 save('undercover-'+side,parts)
save('cover-bolt',bolt('undercover.flanged_bolt',3,15))
nut=cyl('undercover.flanged_nut',5.8,5,(0,0,0),steel,N=6)
cut(nut,cyl('_nut_through_bore',2.8,12,(0,0,0),steel))
save('cover-nut',[nut])
clip=[block('cover_joining_clip.spring_lower_jaw',(0,0,-2),(21,12,2),steel,1),block('cover_joining_clip.spring_upper_jaw',(0,0,2),(21,12,2),steel,1),block('cover_joining_clip.integral_fold',(9,0,0),(3,12,6),steel,1)]
for o in clip[:2]:cut(o,cyl('_clip_open_mount_bore',3,10,(0,0,0),steel))
save('cover-clip',clip)
print('FRONT_SUPPORT_GEOMETRY_GENERATED')
