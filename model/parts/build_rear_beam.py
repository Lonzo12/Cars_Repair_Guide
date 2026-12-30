"""Original educational EXZ10 non-driven rear beam, trailing arm bushings and lateral control rod."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from rear_beam_datum import *
OUT=Path(os.environ.get('REAR_BEAM_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('REAR_BEAM_ONLY','').split(',')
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




paint=mat('Black e-coated rear axle steel',(.085,.095,.105),.72,.43)
steel=mat('Machined axle bearing journal',(.54,.57,.60),.88,.27)
zinc=mat('Zinc plated rear axle fastener',(.63,.65,.66),.84,.32)
rub=mat('Bonded suspension elastomer',(.033,.035,.039),.04,.72)
def save(n,objs):return group('rear_beam_'+n.replace('-','_')+'_physical',objs,'rear-beam-'+n+'.glb')
def cyl(n,r,l,p,m,axis='Z',N=64):return cylinder(n,r,l,p,m,axis,N)
def ring(n,r0,r1,length,p,m,axis='Z'):
 return lathe(n,[(r0,-length/2),(r1,-length/2),(r1,length/2),(r0,length/2)],m,n=96,axis=axis,centre=p)
def hollow_box_x(n,x0,x1,y,z,w,h,m,t=4):
 # Rounded rectangular hollow cross-section; open ends are closed by the
 # welded trailing-arm housings in the assembled physical part.
 vs=[];fs=[]
 for x in (x0,x1):
  for a in (0,t):
   for uy,uz in [(-1,-1),(-1,1),(1,1),(1,-1)]:
    vs.append(bl((x,y+uy*(h/2-a),z+uz*(w/2-a))))
 for offset in (0,4):
  for k in range(4):fs.append((offset+k,offset+(k+1)%4,8+offset+(k+1)%4,8+offset+k))
 for i in (0,8):
  for k in range(4):fs.append((i+k,i+(k+1)%4,i+(k+1)%4+4,i+k+4))
 return mesh(n,vs,fs,m,False)
def arm_box(n,rows,m):
 # Longitudinal pressed closed section varied from large spindle flange to
 # pivot eye. Internal hollow volume and real open stamped access apertures.
 vs=[];fs=[]
 for x,y,z,w,h in rows:
  for t in (0,3.2):
   for sx,sy in [(-1,-1),(-1,1),(1,1),(1,-1)]:vs.append(bl((x+sx*(w/2-t),y+sy*(h/2-t),z)))
 for i in range(len(rows)-1):
  for o in (0,4):
   for k in range(4):a=8*i+o+k;b=8*i+o+(k+1)%4;fs.append((a,b,b+8,a+8))
 for i in (0,len(rows)-1):
  for k in range(4):a=8*i+k;b=8*i+(k+1)%4;fs.append((a,b,b+4,a+4))
 return mesh(n,vs,fs,m,False)
beam=hollow_box_x('rear_axle.integral_hollow_rectangular_cross_beam',-598,598,-7,0,70,61,paint)
objs=[beam]
for side,sg in [('lh',-1),('rh',1)]:
 # Spindle centres and integral backing plate flanges. The seal/inner/outer
 # bearing journals use representative 38/29/17mm interface diameters;
 # lengths, taper, shoulder details and threads are approximate.
 arm=arm_box('rear_axle.'+side+'.welded_formed_trailing_arm',[(sg*604.5,-7,0,55,63),(sg*598,-4,50,68,55),(sg*591,3,130,58,42),(sg*576,14,260,48,34),(sg*566,28,393,47,35)],paint)
 for z,y,sz in [(110,1,58),(215,10,75),(322,20,42)]:
  cut(arm,block('_pressed_arm_lightening_aperture',(sg*(596 if z<180 else 577),-z,y),(110,sz,15),steel,5))
 # Through-eye pivot sleeve, welded to the trailing arm. Drill the arm's
 # fore end clear as well, allowing bonded bushing to be shown separately.
 p=PIVOTS[side]
 cut(arm,cyl('_front_pivot_arm_clearance',24,85,bl(p),steel,'X'))
 for yy in (-36,36):
  for zz in (-34,34):cut(arm,cyl('_brake_backing_bolt_access',5.3,40,(sg*HUB_ROOT,zz,yy),steel,'X'))
 objs.append(arm);objs.append(ring('rear_axle.'+side+'.integral_pivot_eye',24,30.5,61,bl(p),paint,'X'))
 # Flanged backing plate seats with 4 actual mounting bores and central
 # integral stub axle. The brake backing plate is modelled next.
 flange=block('rear_axle.'+side+'.integral_brake_backing_mount',(sg*HUB_ROOT,0,0),(9,106,112),paint,5)
 for yy in (-36,36):
  for zz in (-34,34):cut(flange,cyl('_backing_plate_bolt_hole',5.2,24,(sg*HUB_ROOT,zz,yy),steel,'X'))
 cut(flange,cyl('_abs_radial_mounting_bore',3.15,18,(sg*(HUB_ROOT+2),0,55),steel,'Z',48))
 objs.append(flange)
 # lathe axis X, mirrored along axle. Closed body and cotter cross bore.
 base=[(.05,0),(21.5,0),(21.5,8),(19,9),(19,16),(14.5,18),(14.5,34),(10.5,38),(8.73,40),(8.73,62),(8,63),(8,81),(.05,81)]
 profile=[(r,sg*z) for r,z in base]
 stub=lathe('rear_axle.'+side+'.integral_machined_stepped_spindle',profile,steel,n=96,centre=(sg*(HUB_ROOT+4),0,0),axis='X')
 cut(stub,cyl('_split_pin_cross_bore',1.8,28,(sg*(HUB_ROOT+4+75),0,0),steel,'Y',48))
 # Shallow anti-rotation washer keyway at the thread end, actual opening;
 # nominal keyway size is illustrative rather than a measured spline.
 cut(stub,block('_stop_washer_keyway',(sg*(HUB_ROOT+4+69.5),0,8),(16,3.2,4),steel))
 objs.append(stub)
 # Greased bearing journal, visual threaded M16-like section only.
 for j,(a,b) in enumerate(((64,72),(78,80)),1):
  thread=helix('rear_axle.'+side+'.visual_thread_'+str(j),7.35,8,a,b,1.5,steel)
  thread.rotation_euler.y=sg*pi/2;thread.location=(sg*(HUB_ROOT+4)*S,0,0);objs.append(thread)
 # Integrated shock lower mount. Two steel ears with open through bore.
 px,py,pz=SHOCK_BASE[side]
 for k in (-1,1):
  ear=block('rear_axle.'+side+'.integral_shock_clevis_ear',(px+k*21,-pz,py),(7,45,45),paint,3)
  cut(ear,cyl('_shock_clevis_bolt_bore',5.4,20,(px+k*21,-pz,py),steel,'X'));objs.append(ear)
 objs.append(block('rear_axle.'+side+'.integral_shock_bracket_bridge',(px,-pz-28,py-11),(51,12,28),paint,2))
 # Small integral brake-hose mounting tab (hose itself to be modelled).
 tab=block('rear_axle.'+side+'.welded_brake_line_tab',(sg*575,-70,29),(29,24,4),paint,2)
 cut(tab,cyl('_brake_line_tab_opening',5.5,12,(sg*575,-70,29),steel));objs.append(tab)
# Integral beam-side fixed lateral-control rod mount, eye bushing axis
# runs fore/aft (Blender Y); only one end is fixed to the beam.
x,y,z=PAN_BEAM
objs.append(block('rear_axle.integral_lateral_rod_mount',(x,-z-17,y),(52,24,54),paint,3))
objs.append(cyl('rear_axle.integral_lateral_rod_mount_stud',5.8,52,(x,-z+14,y),steel,'Y',64))
save('axle',[*objs])
# Bundled bonded trailing arm bushing: steel shell, rubber web/compliance
# cavities and independent inner sleeve are one physical bonded component.
outer=ring('rear_pivot.bonded_outer_shell',22.8,23.9,59,(0,0,0),paint)
inner=ring('rear_pivot.bonded_inner_sleeve',6.2,9.5,65,(0,0,0),steel)
web=ring('rear_pivot.bonded_elastomer',9.5,22.8,55,(0,0,0),rub)
for a in (0,pi):
 cut(web,cyl('_compliance_void',4.2,65,(15.7*cos(a),15.7*sin(a),0),steel))
save('pivot-bushing',[outer,inner,web])
# Catalogued rear arm seat with real bolt passage and contoured washer lip.
seat=lathe('rear_arm.bushed_plate_seat',[(6.2,-3),(19,-3),(24,0),(24,3),(18,5),(6.2,5)],zinc,n=96)
save('pivot-seat',[seat])
def bolt(n,r,l):
 return [cyl(n+'.shank',r*.85,l,(0,0,-l/2),zinc),cyl(n+'.flange',r*1.9,3,(0,0,1.5),zinc),cyl(n+'.hex_head',r*1.65,6,(0,0,5),zinc,N=6),helix(n+'.visual_thread',r*.85,r,-l+1,-4,1.5,zinc)]
save('pivot-bolt',bolt('rear_arm.mounting_bolt',6,79))
# Lateral rod local X axis, actual open eye rings transverse in local Z.
# Bushing inserts represented separately as bundled physical bonded units.
L=PAN_HALF
rod=[cyl('panhard.continuous_steel_tube',10,2*L-42,(0,0,0),paint,'X',96)]
for s,sg,rad in [('body',-1,24),('beam',1,26)]:
 rod.append(ring('panhard.integral_'+s+'_eye',rad-5,rad,26,(sg*L,0,0),paint,'Y'))
save('panhard-rod',rod)
for side,R in [('body',18.9),('beam',20.9)]:
 o=ring('panhard.'+side+'.bonded_outer_sleeve',R-1.5,R,26,(0,0,0),paint)
 i=ring('panhard.'+side+'.bonded_inner_sleeve',6.1,9,30,(0,0,0),steel)
 r=ring('panhard.'+side+'.bonded_elastomer',9,R-1.5,25,(0,0,0),rub)
 save('panhard-bush-'+side,[o,i,r])
save('panhard-bolt',bolt('panhard.lateral_rod_bolt',6,53))
save('panhard-washer',[ring('panhard.open_flat_plate_washer',6.2,16,3,(0,0,0),zinc)])
save('panhard-spring-washer',[lathe('panhard.formed_second_plate_washer',[(6.2,-1.5),(10,-1.5),(12,0),(12,2),(6.2,2)],zinc,n=72)])
nut=cyl('panhard.hex_retaining_nut',10,9,(0,0,0),zinc,N=6);cut(nut,cyl('_nut_opening',5.7,18,(0,0,0),steel))
save('panhard-nut',[nut])
print('REAR_BEAM_GEOMETRY_GENERATED')
