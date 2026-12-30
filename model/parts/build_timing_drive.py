"""Original educational EXZ10 5E-FE timing drive geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('TIMING_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Original visual timing drive. Wheel centre coordinates are estimates from
# the schematic on p.31, adapted to the documented 1024-mm pitch length.
# Axial X; 2D coordinates (glTF Z,Y) become Blender (X,-horizontal,vertical).
# This is not a timing setup or belt replacement guide.
rubber=mat('Black timing belt elastomer',(.032,.036,.039),.03,.62)
toothmat=mat('Timing belt tooth surface',(.052,.055,.056),.05,.52)
steel=mat('Machined pulley steel',(.44,.48,.50),.84,.28)
dark=mat('Dark pulley steel',(.19,.21,.23),.8,.36)
zinc=mat('Fastener plated steel',(.62,.65,.66),.84,.28)
plastic=mat('Moulded timing cover black',(.045,.049,.057),.06,.56)
# Signed radii: positive outer/toothed wheel, negative back-side idler.
# Nominal pitch radius crank 20*8/(2*pi), cam 40*8/(2*pi); those tooth counts
# interpreted from 2:1 timing relationship and existing crank visual, not OEM.
def wheel_path(w):
 tang=[]
 for i,(x,y,r) in enumerate(w):
  X,Y,R=w[(i+1)%len(w)];dx,dy=X-x,Y-y;d=math.hypot(dx,dy);q=(r-R)/d
  ux,uy=dx/d,dy/d;k=sqrt(1-q*q);n=(ux*q-uy*k,uy*q+ux*k)
  tang.append(((x+r*n[0],y+r*n[1]),(X+R*n[0],Y+R*n[1])))
 segs=[];L=0
 for i,(x,y,r) in enumerate(w):
  a=tang[i-1][1];b=tang[i][0];A=math.atan2(a[1]-y,a[0]-x);B=math.atan2(b[1]-y,b[0]-x)
  delta= -((A-B)%(2*pi)) if r>0 else (B-A)%(2*pi)
  arc=abs(r*delta);segs.append((L,arc,'arc',(x,y,abs(r),A,delta)));L+=arc
  p,q=tang[i];line=math.dist(p,q);segs.append((L,line,'line',(p,q)));L+=line
 return L,segs
def w_for(oil):
 return [(32,330,40*8/(2*pi)),(35,200,-23),(oil,35,29.3),(0,0,20*8/(2*pi)),(-18,95,-26)]
lo,hi=85,100
for _ in range(50):
 mid=(lo+hi)/2
 if wheel_path(w_for(mid))[0]<1024:lo=mid
 else:hi=mid
w=w_for((lo+hi)/2);L,segs=wheel_path(w)
assert abs(L-1024)<.001,(L,w)
def sample(length):
 s=length%L
 for start,span,k,data in segs:
  if s<start+span:
   t=(s-start)/span
   if k=='line':
    p,q=data;dx=(q[0]-p[0])/span;dy=(q[1]-p[1])/span
    return (p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,dx,dy)
   x,y,r,a,da=data;phi=a+da*t;direction=1 if da>0 else -1
   return (x+r*cos(phi),y+r*sin(phi),-direction*sin(phi),direction*cos(phi))
 raise AssertionError(s)
def vertex(axial,length,inset):
 h,v,dx,dy=sample(length);return (axial,-(h+dy*inset),v-dx*inset)
# Closed 26mm-wide band, true contiguous loop and 128 raised inward teeth.
n=1024;vs=[];fs=[]
for i in range(n):
 s=i*L/n
 for x,d in [(-13,-2),(13,-2),(13,2),(-13,2)]:vs.append(vertex(x,s,d))
for j in range(n):
 for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*((j+1)%n)+(k+1)%4,4*((j+1)%n)+k))
band=mesh('timing_belt.continuous_26mm_band',vs,fs,rubber)
# Teeth are geometry islands in one material mesh, not 128 draw calls.
# The belt remains a single physical catalogue part.
tooth_v=[];tooth_f=[]
for i in range(128):
 s=i*8
 p=[(-2.5,2),(-1.7,4.3),(1.7,4.3),(2.5,2)]
 v=[vertex(x,s+ds,d) for x in [-12.7,12.7] for ds,d in p]
 faces=[(3,2,1,0),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
 offset=len(tooth_v);tooth_v.extend(v);tooth_f.extend(tuple(offset+j for j in face) for face in faces)
assert len(tooth_v)==128*8 and len(tooth_f)==128*6
teeth=mesh('timing_belt.128_raised_teeth',tooth_v,tooth_f,toothmat,False)
group('timing_belt_13568_19116_128_teeth',[band,teeth],'timing-belt.glb')
print('TIMING_BELT_GENERATED',L,'wheel centres visual:',w,flush=True)
if os.environ.get('TIMING_ONLY_BELT')=='1':raise SystemExit(0)
# Toothed cam wheel and oil-pump wheel with true hub bore, teeth and openings.
def gear(root,file,pitchR,teethN,width,bore,spokes=5):
 n=teethN*6;v=[];f=[]
 for x in [-width/2,width/2]:
  for i in range(n):
   a=math.tau*i/n;r=pitchR+(1 if i%6 in [2,3] else -2.7)
   v.append((x,r*cos(a),r*sin(a)))
 for j in range(n):f.append((j,(j+1)%n,(j+1)%n+n,j+n))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]);o=mesh(root+'.toothed_wheel',v,f,steel,False)
 cut(o,cylinder('_central_hub_bore',bore,width+10,(0,0,0),steel,axis='X',verts=96))
 if spokes:
  for i in range(spokes):
   a=i*math.tau/spokes;rad=pitchR*.57
   cut(o,cylinder('_open_lightening_hole',pitchR*.235,width+10,(0,rad*cos(a),rad*sin(a)),steel,axis='X',verts=72))
 hub=lathe(root+'.stepped_open_hub',[(bore,-width/2-3),(bore+5,-width/2-3),(bore+6,-width/2),(bore+6,width/2),(bore+5,width/2+3),(bore,width/2+3)],dark,n=104,axis='X')
 group(root,[o,hub],file)
gear('camshaft_timing_pulley_13523_11020_visual','timing-cam-pulley.glb',40*8/(2*pi),40,27,15,5)
gear('oil_pump_drive_pulley_13524_11020_visual','timing-oil-pump-pulley.glb',29.3,23,27,8.4,3)
def idler(root,file,R,W):
 wheel=lathe(root+'.smooth_bearing_outer_race',[(12,-W/2),(R-1,-W/2),(R,-W/2+1),(R,W/2-1),(R-1,W/2),(12,W/2)],steel,n=120,axis='X')
 inner=lathe(root+'.independent_open_bearing_inner_race',[(5.2,-W/2),(12,-W/2),(12,W/2),(5.2,W/2)],dark,n=104,axis='X')
 seals=[lathe(root+'.rubber_bearing_end_seal',[(8.2,x-1),(15.5,x-1),(15.5,x+1),(8.2,x+1)],rubber,n=96,axis='X') for x in [-W/2+1,W/2-1]]
 group(root,[wheel,inner]+seals,file)
idler('timing_idler_no1_13505_11040_visual','timing-idler-one.glb',24,29)
idler('timing_idler_no2_13503_11030_visual','timing-idler-two.glb',21,28)
print('TIMING_INITIAL_COMPONENTS_GENERATED',flush=True)
# The two removable moulded covers and a backing shield, derived visually
# from the manual diagram. Their open backs and mounting holes are real.
def contour_mesh(name,outline,rows,m):
 # rows are axial depth and outline scale about the visual centroid.
 avg=(sum(x for x,y in outline)/len(outline),sum(y for x,y in outline)/len(outline))
 n=len(outline);v=[];f=[]
 for depth,scale in rows:
  for h,z in outline:
   h=avg[0]+(h-avg[0])*scale;z=avg[1]+(z-avg[1])*scale;v.append((depth,-h,z))
 for j in range(len(rows)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 f.extend([tuple(range(n-1,-1,-1)),tuple((len(rows)-1)*n+i for i in range(n))]);return mesh(name,v,f,m,False)
def cover(root,file,outline,holes,opening=None,m=plastic):
 depth=8 if 'upper' in root else 0
 outer=contour_mesh(root+'.moulded_shell',outline,[(-17,1),(15+depth,1),(21+depth,.95),(23+depth,.92)],m)
 inner=contour_mesh('_open_back_cavity',outline,[(-22,.91),(14+depth,.91),(19+depth,.87)],m);cut(outer,inner)
 objs=[outer]
 for h,z in holes:
  cut(outer,cylinder('_cover_bolt_through_bore',3.6,70,(0,-h,z),m,axis='X',verts=48))
  lip=lathe(root+'.moulded_bolt_boss',[(3.6,16+depth),(8,16+depth),(8,22+depth),(3.6,22+depth)],m,n=64,centre=(0,-h,z),axis='X');objs.append(lip)
 if opening:
  h,z,r=opening
  cut(outer,cylinder('_shaft_passage',r,70,(0,-h,z),m,axis='X',verts=96))
  objs.append(lathe(root+'.shaft_opening_rim',[(r,19),(r+5,19),(r+5,24),(r,24)],m,n=96,centre=(0,-h,z),axis='X'))
 # small ribs on front moulded face; no copied graphics
 for i in range(3):
  z=300+i*10 if 'upper' in root else 45+i*12
  objs.append(block(root+'.face_rib',(23+depth,5,z),(3,40,3),m,1))
 group(root,objs,file)
upper=[(-47,234),(-47,290),(-31,363),(-8,386),(56,390),(88,373),(97,333),(84,286),(69,251),(49,234)]
lower=[(-35,-40),(-58,-17),(-60,86),(-45,112),(-32,190),(-47,240),(50,240),(67,228),(64,153),(104,80),(121,37),(112,0),(77,-28),(35,-43)]
cover('timing_cover_upper_11302_11100_visual','timing-cover-upper.glb',upper,[(-40,260),(49,382),(86,340),(56,245)])
cover('timing_cover_lower_11303_11031_visual','timing-cover-lower.glb',lower,[(-45,75),(-35,225),(58,225),(111,48),(72,-25)],(0,0,30))
back=contour_mesh('timing_backplate_11323_10011.visual_shield',[(-45,230),(-48,360),(-17,385),(67,386),(96,360),(90,260),(65,219)],[(0,1),(3,1)],steel)
cut(back,cylinder('_camshaft_through_bore',18,12,(0,-32,330),steel,axis='X',verts=96))
for h,z in [(-35,250),(80,348),(45,375),(66,233)]:cut(back,cylinder('_backplate_bolt_bore',4,12,(0,-h,z),steel,axis='X',verts=48))
group('timing_backplate_11323_10011',[back],'timing-cover-back.glb')
# Elastic perimeter gaskets as independent moulded strips with open centre.
def gasket(root,file,outline):
 pts=[(0,-h,z) for h,z in outline]
 o=path(root+'.continuous_perimeter',pts,1.9,rubber,True);group(root,[o],file)
gasket('timing_cover_gasket_11328_11061_visual','timing-cover-gasket-one.glb',lower)
gasket('timing_cover_gasket_11329_11010_visual','timing-cover-gasket-two.glb',upper)
# Tension spring separate from the idler; visual hook and open coil.
pts=[]
for i in range(320):
 t=i/319;a=t*math.tau*8;pts.append((4*cos(a),4*sin(a),-19+38*t))
spring=path('timing_tensioner_spring.open_coil',pts,1.0,steel)
hooks=[]
for s in [-1,1]:
 pts=[(0,4*cos(a),s*(22+4*sin(a))) for a in [j*1.78*pi/96 for j in range(97)]]
 hooks.append(path('timing_tensioner_spring.open_hook',pts,1,steel))
group('timing_tension_spring_90506_15003',[spring]+hooks,'timing-tension-spring.glb')
bracket=block('timing_tension_spring_bracket.visual_stamped_plate',(0,0,0),(5,38,23),steel,2)
for y in [-12,12]:cut(bracket,cylinder('_bracket_mount_hole',3.4,14,(0,y,0),steel,axis='X',verts=48))
group('timing_tension_spring_bracket_13558_11050',[bracket],'timing-tension-bracket.glb')
print('TIMING_COVERS_AND_SPRING_GENERATED',flush=True)
# Separate mounting hardware; sizes solely visual unless documented.
def bolt(root,file,r,L,head,w,thread):
 parts=[cylinder(root+'.hex_head',head,w,(0,0,w/2),zinc,verts=6),cylinder(root+'.shaft',r,L,(0,0,-L/2),steel,verts=64),helix(root+'.illustrative_thread',r,r+.35,-L+.4,-L+thread,1.0,steel)]
 group(root,parts,file)
bolt('timing_camshaft_pulley_bolt_90119_08A00_visual','timing-cam-bolt.glb',4.1,30,7.4,5.5,18)
bolt('timing_tensioner_bolt_90105_08206_visual','timing-idler-bolt.glb',4.0,36,7.7,5.5,22)
bolt('timing_cover_bolt_91511_60620_visual','timing-cover-bolt.glb',2.8,19,5.4,4.0,14)
bolt('timing_back_plate_bolt_90119_06084_visual','timing-backplate-bolt.glb',2.8,24,5.8,4.2,16)
def washer(root,file,ri,ro,t):
 o=lathe(root+'.open_annular_washer',[(ri,0),(ro,0),(ro,t),(ri,t)],zinc,n=96)
 group(root,[o],file)
washer('cam_timing_gear_bolt_washer_13579_74010','timing-cam-washer.glb',4.5,12.1,2.6)
washer('timing_tensioner_bolt_washer_physical','timing-idler-washer.glb',4.3,10.8,2.2)
washer('timing_cover_bolt_washer_physical','timing-cover-washer.glb',3.1,7.1,1.4)
# Camshaft locating dowel, physical subcomponent; separate OEM not verified.
pin=lathe('timing_cam_locating_dowel.stepped_pin',[(.05,0),(2.25,0),(2.5,.4),(2.5,8.6),(2.15,9),(.05,9)],polished if 'polished' in globals() else zinc,n=72)
group('timing_cam_locating_pin_visual',[pin],'timing-cam-pin.glb')
# Engine lifting eyes: stamped bent bracket, true bolt and hook apertures,
# their exact mount locations left to later full-engine hierarchy.
def hanger(root,file,shift):
 plate=block(root+'.stamped_steel_eye',(0,0,15),(6,38,58),steel,5)
 cut(plate,cylinder('_lifting_eye_open',11.5,20,(0,0,30),steel,axis='X',verts=72))
 for y in [-9,9]:cut(plate,cylinder('_eye_mount_bore',4.3,20,(0,y,-7),steel,axis='X',verts=50))
 foot=block(root+'.folded_mounting_foot',(7+shift,0,-8),(20,32,6),steel,2)
 for y in [-9,9]:cut(foot,cylinder('_foot_bolt_hole',4.2,16,(8+shift,y,-8),steel,verts=50))
 group(root,[plate,foot],file)
hanger('engine_lifting_hanger_12281_11031','timing-engine-hanger-one.glb',0)
hanger('engine_lifting_hanger_12282_11062','timing-engine-hanger-two.glb',3)
print('TIMING_ALL_COMPONENTS_GENERATED',flush=True)
# Separate stamped tensioner support arm physical subcomponent of the roller
# assembly. The long eye and central pivot are through apertures.
arm=block('timing_tensioner_arm.stamped_support', (0,7.5,6.5),(5,34,28),steel,5)
cut(arm,cylinder('_tensioner_pivot',5.3,14,(0,0,0),steel,axis='X',verts=64))
cut(arm,cylinder('_tensioner_spring_eye',2.5,14,(0,15,13),steel,axis='X',verts=48))
group('timing_tensioner_arm_physical_subcomponent_13505_11040',[arm],'timing-tension-arm.glb')
print('TIMING_TENSION_ARM_GENERATED',flush=True)
