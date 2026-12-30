"""Original educational EXZ10 5E-FE cylinder head geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('CYLINDERHEAD_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Original EXZ10 educational geometry. Head datum = machined deck underside;
# Blender +Z becomes glTF +Y. Stations align with the short block.
# Nominal valve lengths, guide lengths, bucket and cam dimensions are from
# Toyota Raum 1997–2003 manual, pp. 37–39. All spatial placements approximate.
cast=mat('Cast aluminium head',(.37,.40,.43),.72,.41)
mach=mat('Machined aluminium faces',(.63,.66,.68),.83,.28)
steel=mat('Hardened steel',(.36,.39,.41),.90,.28)
polished=mat('Polished valve and journal steel',(.64,.67,.69),.88,.21)
brass=mat('Valve guide bronze visual',(.50,.35,.17),.78,.4)
dark=mat('Dark steel',(.16,.18,.21),.78,.36)
rubber=mat('Elastomer stem seal',(.045,.06,.052),.1,.57)
zinc=mat('Zinc plated fastener',(.56,.59,.62),.82,.34)
gasket_mat=mat('Multi-layer head gasket visual',(.23,.25,.27),.68,.42)
stations=[-132,-44,44,132]
support=[-176,-88,0,88,176]
ANGLE=math.radians(10)
def union(o,c):
 bpy.context.view_layer.objects.active=o
 b=o.modifiers.new('Joined casting','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def ball(name,r,pos,m,scale=(1,1,1)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r*S,location=mm(pos));o=bpy.context.object;o.name=name;o.scale=scale;o.data.materials.append(m);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);return o
def bore_between(name,r,a,b,m,verts=48,extra=0):
 a,b=Vector(a),Vector(b);delta=b-a;c=cylinder(name,r,delta.length+extra,(a+b)/2,m,verts=verts)
 c.rotation_mode='QUATERNION';c.rotation_quaternion=Vector((0,0,1)).rotation_difference(delta.normalized());return c
def valvepos(x,s,z):
 return (x,s*(13.5+(z-7)*math.tan(ANGLE)),z)
# Aluminium casting: wide deck flange with stepped side walls, sculpted
# cam valley, side bosses, two banks of lifter bores, and four open chambers.
head=block('cylinderhead.casting.hollow_machined_body',(0,0,48),(396,178,96),cast,7)
union(head,block('_deck_flange',(0,0,5),(397,188,10),cast,3))
union(head,block('_upper_cam_box',(-5,0,91),(414,149,44),cast,6))
# Central plug well channel is recessed, with discrete tube bosses added.
cut(head,block('_central_plug_valley',(-3,0,112),(367,34,39),cast,6))
# Cam pockets open upward at 16 locations. Bore depth is intentionally visual.
for s in [-1,1]:
 for x in stations:
  for dx in [-16,16]:
   xx=x+dx
   a=valvepos(xx,s,64);b=valvepos(xx,s,121)
   cut(head,bore_between('_bucket_counterbore',14.02,a,b,cast,verts=64))
# Actual spark plug wells running to the combustion chamber. Bosses with
# machined bores, not opaque painted circles.
for x in stations:
 cut(head,cylinder('_spark_plug_central_bore',7.2,130,(x,0,56),cast,verts=64))
 cut(head,cylinder('_well_counterbore',15,72,(x,0,86),cast,verts=72))
 # spherical elliptical chamber open from gasket face, no exact chamber volume
 cut(head,ball('_combustion_chamber',35,(x,0,-19),cast,(1,1,.88)))
# Four manifold mouths per side with actual connected paired branches.
for s in [-1,1]:
 for x in stations:
  cut(head,bore_between('_manifold_port',15.4,(x,s*103,38),(x,s*43,37),cast,verts=64))
  for dx in [-16,16]:
   xx=x+dx
   cut(head,bore_between('_port_branch',10.5,(x,s*47,37),(xx,s*17,10),cast,verts=48,extra=14))
   # guide through its supporting casting and seat relief at the underside
   cut(head,bore_between('_valve_guide_bore',5.55,valvepos(xx,s,23),valvepos(xx,s,71),cast,verts=64))
   cut(head,bore_between('_valve_seat_open',12.5,valvepos(xx,s,-4),valvepos(xx,s,16),cast,verts=64))
# Through bolt positions match the shortblock deck reference.
for x in [-174,-88,0,88,174]:
 for y in [-61,61]:
  cut(head,cylinder('_head_bolt_passage',5.2,132,(x,y,57),cast,verts=48))
  cut(head,cylinder('_head_bolt_recess',10.6,36,(x,y,98),cast,verts=64))
# Four spark plug sleeves integral to the casting, actual central opening.
objs=[head]
for x in stations:
 sleeve=lathe('cylinderhead.cast_plug_tower',[(15,55),(18,55),(18,96),(17,108),(15,108)],cast,n=80,centre=(x,0,0))
 objs.append(sleeve)
# Model machined port face bosses as real annular apertures, plus exterior
# ribs. Airflow/water jacket passages internal to casting are not exact.
for s in [-1,1]:
 for x in stations:
  flange=block('cylinderhead.machined_manifold_pad',(x,s*88,38),(68,10,46),mach,4)
  cut(flange,cylinder('_port_face_open',15.4,24,(x,s*88,38),mach,axis='Y',verts=64))
  for dx in [-25,25]:cut(flange,cylinder('_manifold_stud_aperture',3.4,21,(x+dx,s*88,38),mach,axis='Y',verts=40))
  objs.append(flange)
 for x in support:
  objs.append(block('cylinderhead.cast_external_reinforcement',(x,s*84,18),(10,14,28),cast,3))
# Machined half-journal saddles at five support stations each.
for i,x in enumerate(support):
 for s in [-1,1]:
  y=s*32;z=126
  base=block('cylinderhead.cam_lower_saddle',(x,y,112),(20,43,28),cast,3)
  cut(base,cylinder('_cam_journal_saddle',12.5 if i==0 else 11.5,26,(x,y,z),cast,axis='X',verts=84))
  for yy in [-15,15]:cut(base,cylinder('_cam_cap_bolt_passage',3.5,33,(x,y+yy,114),cast,verts=48))
  objs.append(base)
# Small deck water/oil transfer holes in a separate thin machined deck skin.
deck=block('cylinderhead.machined_deck_face',(0,0,.6),(394,184,1.2),mach,3)
for x in stations:cut(deck,cylinder('_deck_chamber',33.2,10,(x,0,0),mach,verts=104))
for x in [-174,-88,0,88,174]:
 for y in [-61,61]:cut(deck,cylinder('_deck_bolt',5.2,10,(x,y,0),mach,verts=48))
for x in [-158,-106,-69,-20,20,69,106,158]:
 for y in [-47,47]:cut(deck,cylinder('_deck_transfer_port',3.7,10,(x,y,0),mach,verts=40))
objs.append(deck)
# The already-modelled cover uses this visual flange outline. Continue
# the casting perimeter up to the cover gasket plane; the centre remains open.
outline=[(-212,-81),(-193,-86),(-163,-72),(-115,-72),(0,-72),(117,-72),(188,-70),(199,-61),(199,57),(190,67),(127,72),(0,72),(-112,72),(-168,74),(-185,84),(-208,84),(-217,71),(-217,-67)]
def outline_at(i,n=144):
 t=i/n*len(outline);j=int(t);u=t-j
 a,b,c,d=[Vector(outline[(j+k)%len(outline)]) for k in [-1,0,1,2]]
 return tuple(.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u))
v=[];f=[];n=144
for scale,z in [(.95,109),(.982,112),(1.0,125),(.975,126),(.918,126),(.91,110)]:
 for i in range(n):
  x,y=outline_at(i,n);v.append((3+x*scale,y*scale,z))
for j in range(6):
 k=(j+1)%6
 for i in range(n):f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
rail=mesh('cylinderhead.cast_open_cover_perimeter',v,f,cast)
# Real cam end reliefs open through the perimeter, not through the deck.
for x in [-206,195]:
 for y in [-32,32]:
  cut(rail,cylinder('_cam_relief',14.5,35,(x,y,126),cast,axis='X',verts=72))
objs.append(rail)
group('cylinder_head_11101_19436_visual_casting',objs,'cylinderhead-casting.glb')
print('CYLINDERHEAD_CASTING_GENERATED',flush=True)
if os.environ.get('CYLINDERHEAD_ONLY_CASTING')=='1':raise SystemExit(0)
# Head gasket with true bore, fastener and transfer openings.
g=block('cylinderhead.gasket.open_layered_sheet',(0,0,-.8),(396,184,1.6),gasket_mat,5)
for x in stations:cut(g,cylinder('_gasket_cylinder_aperture',38,8,(x,0,-.8),gasket_mat,verts=112))
for x in [-174,-88,0,88,174]:
 for y in [-61,61]:cut(g,cylinder('_gasket_bolt_aperture',5.8,8,(x,y,-.8),gasket_mat,verts=48))
for x in [-158,-106,-69,-20,20,69,106,158]:
 for y in [-47,47]:cut(g,cylinder('_gasket_transfer_aperture',3.6,8,(x,y,-.8),gasket_mat,verts=40))
rings=[lathe('cylinderhead.gasket.metal_fire_ring',[(38,-1.5),(39.8,-1.5),(39.8,-.05),(38,-.05)],mach,n=112,centre=(x,0,0)) for x in stations]
group('head_gasket_11115_11071',[g]+rings,'cylinderhead-gasket.glb')
print('CYLINDERHEAD_GASKET_GENERATED',flush=True)
# A pair of valve lengths from the actual repair manual; head diameters
# approximate. Closed valve head, neck, polished stem and keeper groove.
def valve(root,file,diam,L):
 r=diam/2
 prof=[(.04,0),(r-1.9,0),(r,.9),(r,2.2),(r-3.1,5.3),(6,8.0),(3.2,15),(2.99,17),(2.99,L-7),(2.55,L-5.8),(2.55,L-3.9),(2.99,L-3.5),(2.99,L-.5),(2.7,L),(.04,L)]
 o=lathe(root+'.head_and_polished_stem',prof,polished,n=120);group(root,[o],file)
valve('intake_valve_13711_11012','cylinderhead-valve-intake.glb',27,93.45)
valve('exhaust_valve_13715_11030','cylinderhead-valve-exhaust.glb',24,93.89)
def ring(root,file,prof,m,n=100):
 o=lathe(root+'.open_annular_profile',prof,m,n=n);group(root,[o],file)
def guide(root,file,L):
 ring(root,file,[(3.02,0),(5.3,0),(5.525,1.1),(5.525,L-1.1),(5.3,L),(3.02,L)],brass)
guide('intake_guide_11122_15030','cylinderhead-guide-intake.glb',38.5)
guide('exhaust_guide_visual_11122_10040','cylinderhead-guide-exhaust.glb',40.5)
ring('intake_seat_11131_11020','cylinderhead-seat-intake.glb',[(10.2,0),(13.7,0),(13.7,4.7),(12.8,5.3),(10.2,3.2)],steel)
ring('exhaust_seat_11135_11020','cylinderhead-seat-exhaust.glb',[(8.7,0),(12.3,0),(12.3,4.8),(11.5,5.3),(8.7,3.2)],steel)
# Stem seals include a lip and separate retaining band integrated in each
# physical seal model; no specification for materials or sealing performance.
def stemseal(root,file,coat):
 seal=lathe(root+'.elastomer_stepped_lip',[(3.0,0),(6.5,0),(7.2,1.6),(7.2,8.4),(4.5,11),(3.1,10.5),(3.1,6.3),(4,4.8),(4,1.5)],coat,n=100)
 girdle=lathe(root+'.steel_retaining_band',[(7.1,2.1),(7.5,2.1),(7.5,7.7),(7.1,7.7)],zinc,n=96)
 group(root,[seal,girdle],file)
stemseal('valve_stem_oil_seal_intake_visual','cylinderhead-seal-intake.glb',rubber)
blue=mat('Exhaust side elastomer visual',(.13,.09,.085),.12,.58)
stemseal('valve_stem_oil_seal_exhaust_visual','cylinderhead-seal-exhaust.glb',blue)
# Free-length 39.8 mm from manual. Real open coil, not solid cylinder.
pts=[]
for i in range(440):
 t=i/439;theta=t*math.tau*7.15;z=1.6+(39.8-3.2)*t
 pts.append((10.35*cos(theta),10.35*sin(theta),z))
spring=path('valve_spring_90501_25049.open_helical_wire',pts,1.6,steel)
group('valve_spring_90501_25049',[spring],'cylinderhead-valve-spring.glb')
ring('spring_seat_90201_16020','cylinderhead-spring-seat.glb',[(5.8,0),(12.3,0),(12.4,1.5),(5.8,1.5)],steel)
ring('spring_retainer_13741_16010','cylinderhead-spring-retainer.glb',[(3.3,0),(7.2,0),(11.5,3.6),(11.5,5.3),(5.1,5.3),(3.3,3.2)],steel)
# Separate physical split keeper halves, one reusable mesh; actual taper.
def half_ring(name,ri0,ri1,ro0,ro1,h,m):
 n=68;v=[];f=[]
 for r,z in [(ri0,0),(ro0,0),(ro1,h),(ri1,h)]:
  for j in range(n+1):
   a=.04+(math.pi-.08)*j/n;v.append((r*cos(a),r*sin(a),z))
 N=n+1
 for k in range(4):
  for j in range(n):f.append((k*N+j,k*N+j+1,((k+1)%4)*N+j+1,((k+1)%4)*N+j))
 f.extend([(0,N,2*N,3*N),(n,3*N+n,2*N+n,N+n)])
 return mesh(name,v,f,m)
keeper=half_ring('valve_keeper.split_tapered_half',2.6,2.6,4.1,5.0,5.3,polished)
group('valve_spring_split_keeper_physical_subcomponent',[keeper],'cylinderhead-valve-keeper.glb')
# Open-bottom bucket with actual hollow underside and flat shim pocket.
bucket=lathe('valve_lifter_13751_11010.hollow_bucket',[(.05,15),(13.6,15),(13.99,14.4),(13.99,0),(12.6,0),(12.6,11.4),(5,11.4),(5,13),(.05,13)],polished,n=120)
union(bucket,cylinder('_closed_lifter_center',.7,2,(0,0,14),polished,verts=40))
# Top shim is a separate circular disc with bevel, no selected thickness.
group('valve_lifter_13751_11010',[bucket],'cylinderhead-lifter.glb')
shim=cylinder('valve_adjusting_shim.visual_disc',12.5,2.8,(0,0,1.4),polished,verts=96)
group('valve_adjusting_shim_representative',[shim],'cylinderhead-shim.glb')
# Camshaft with real raised eccentric lobes, five concentric journals,
# cast intermediate segments, visual drive gears and threaded nose.
def cam_lobe(name,centre,phase,height,m):
 # total lobe height = base radius + opposite nose radius; measured
 # nominal outer height only, not measured profile or timing.
 n=132;base=15.4;nose=height-base;v=[];f=[]
 for x in [-6.7,6.7]:
  for j in range(n):
   a=math.tau*j/n;d=math.atan2(sin(a-phase),cos(a-phase))
   radius=base+(nose-base)*max(0,cos(d))**2.75
   v.append((centre+x,radius*cos(a),radius*sin(a)))
 for j in range(n):f.append((j,(j+1)%n,(j+1)%n+n,j+n))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))]);return mesh(name,v,f,m)
def gear(name,x,r0,r1,w,m,bore,teeth=44):
 n=teeth*6;v=[];f=[]
 for xx in [x-w/2,x+w/2]:
  for j in range(n):
   a=j*math.tau/n;r=(r0,r0,r1,r1,r0,r0)[j%6];v.append((xx,r*cos(a),r*sin(a)))
 for j in range(n):f.append((j,(j+1)%n,(j+1)%n+n,j+n))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))])
 o=mesh(name,v,f,m,False)
 if bore:cut(o,cylinder('_gear_open_hub_bore',bore,w+6,(x,0,0),m,axis='X',verts=96))
 return o
def cam(root,file,height,secondary):
 parts=[cylinder(root+'.continuous_shaft',10,384,(0,0,0),steel,axis='X',verts=84)]
 for j,x in enumerate(support):
  parts.append(cylinder(root+'.polished_journal',12.48 if j==0 else 11.48,19,(x,0,0),polished,axis='X',verts=96))
 for i,x in enumerate(stations):
  for dx in [-16,16]:
   phases=[pi/2,pi*1.5,pi*1.5,pi/2]
   phase=phases[i]+(.4 if secondary else 0)+(.1 if dx>0 else -.1)
   parts.append(cam_lobe(root+'.eccentric_lobe',x+dx,phase,height,steel))
 # Integrated driven gear as part of cam (visual tooth count, center spacing).
 parts.append(gear(root+'.integral_inter_cam_gear',185,28.8,32.2,12,steel,0))
 parts.append(cylinder(root+'.end_drive_nose',15 if not secondary else 12,27,(207,0,0),polished,axis='X',verts=80))
 if not secondary:
  parts.append(block(root+'.timing_key_visual',(210,0,14),(14,5,4),steel,1))
 group(root,parts,file)
cam('camshaft_intake_13501_11050_visual','cylinderhead-cam-intake.glb',42.36,False)
cam('camshaft_exhaust_variant_visual','cylinderhead-cam-exhaust.glb',41.66,True)
# Main cap and first journal cap are physically different bores; reuse across
# the remaining positions where dimensions are not confirmed.
def cap(root,file,r):
 o=block(root+'.upper_bridge',(0,0,10),(20,43,20),cast,4)
 cut(o,cylinder('_cam_cap_open_journal',r,28,(0,0,0),cast,axis='X',verts=96))
 for y in [-15,15]:cut(o,cylinder('_cap_bolt_bore',3.6,36,(0,y,9),cast,verts=48))
 faces=[]
 for y in [-15,15]:
  pad=block(root+'.machined_joint_face',(0,y,1),(19.5,11,2),mach,1)
  cut(pad,cylinder('_joint_face_open',3.6,8,(0,y,1),mach,verts=40));faces.append(pad)
 group(root,[o]+faces,file)
cap('camshaft_first_bearing_cap_physical','cylinderhead-cam-cap-first.glb',12.5)
cap('camshaft_bearing_cap_physical','cylinderhead-cam-cap.glb',11.5)
# The exhaust cam has a separately represented anti-backlash subgear, wave
# washer and circlip; mechanisms are visual and not timed.
sub=gear('cam_subgear_13529_74900.open_toothed_ring',0,28.8,32.2,4.5,steel,14,44)
for y in [-19,19]:cut(sub,cylinder('_subgear_access_hole',3.8,12,(0,y,0),steel,axis='X',verts=48))
group('camshaft_subgear_13529_74900',[sub],'cylinderhead-cam-subgear.glb')
pts=[(0.8*sin(3*i*math.tau/180),16.3*cos(i*math.tau/180),16.3*sin(i*math.tau/180)) for i in range(180)]
wave=path('camshaft_wave_washer_90206_42001.visual_wave',pts,.8,steel,True)
group('camshaft_wave_washer_90206_42001',[wave],'cylinderhead-cam-wave-washer.glb')
pts=[(0,16.2*cos(.23+(math.tau-.46)*j/115),16.2*sin(.23+(math.tau-.46)*j/115)) for j in range(116)]
clip=path('camshaft_subgear_snap_ring.open_c_clip',pts,1.2,dark)
group('camshaft_subgear_snap_ring_visual',[clip],'cylinderhead-cam-snap-ring.glb')
# External oil seal, head's semicircular end plug, circular housing plug.
seal=lathe('camshaft_oil_seal_90311_35035.double_lip',[(17.5,-4),(25,-4),(26,-2.5),(26,3),(25,4),(17.5,4),(18.6,2),(17.8,0)],rubber,n=104,axis='X')
group('camshaft_oil_seal_90311_35035',[seal],'cylinderhead-cam-seal.glb')
half=half_ring('camshaft_semicircular_plug_11183_11010',.15,.15,19,19,7,rubber)
group('camshaft_semicircular_plug_11183_11010',[half],'cylinderhead-half-plug.glb')
plug=lathe('camshaft_housing_plug_11188_11010.closed_stepped_disk',[(.1,-4),(19,-4),(20,-2),(20,4),(18.5,5),(.1,5)],rubber,n=96,axis='X')
group('camshaft_housing_plug_11188_11010',[plug],'cylinderhead-cam-plug.glb')
# Machined fasteners, actual thread relief and through washers.
def bolt(root,file,r,L,head,w,thread):
 objs=[cylinder(root+'.hex_head',head,w,(0,0,w/2),zinc,verts=6),cylinder(root+'.shank',r,L,(0,0,-L/2),steel,verts=64),helix(root+'.thread_visual',r,r+.45,-L+.6,-L+thread,1.25,steel)]
 group(root,objs,file)
bolt('head_set_bolt_90910_02100_visual','cylinderhead-head-bolt.glb',4.8,110,8.4,7.2,29)
bolt('head_set_bolt_90910_02101_visual','cylinderhead-head-bolt-long.glb',4.8,122,8.4,7.2,29)
ring('head_set_washer_90201_09024','cylinderhead-head-washer.glb',[(5,0),(10.2,0),(10.2,2.7),(5,2.7)],zinc)
bolt('camshaft_cap_bolt_visual','cylinderhead-cam-cap-bolt.glb',3.4,30,5.9,5,17)
# Six cover studs with double thread relief; length approximate.
objs=[cylinder('cover_stud.shank',2.8,66,(0,0,33),steel,verts=64),helix('cover_stud.bottom_thread',2.8,3.2,.5,12,1,steel),helix('cover_stud.top_thread',2.8,3.2,54,65.5,1,steel)]
group('cover_stud_90109_06080_visual',objs,'cylinderhead-cover-stud.glb')
# Coolant screw plug and crush gasket plus core plug.
bolt('head_taper_screw_plug_90341_20002_visual','cylinderhead-screw-plug.glb',8.8,12,11,5,11)
ring('head_screw_plug_gasket_90430_20004','cylinderhead-plug-gasket.glb',[(9,0),(12.4,0),(12.4,1.5),(9,1.5)],brass)
cup=lathe('head_core_plug_96411_42800.shallow_pressed_cup',[(.06,-3),(13,-3),(14,-2),(14,2.5),(12.8,2.5),(12.8,-1),(.06,-1)],zinc,n=104)
group('head_core_plug_96411_42800',[cup],'cylinderhead-core-plug.glb')
ring('head_ring_dowel_90253_08003','cylinderhead-ring-dowel.glb',[(2.8,-5),(4,-5),(4,5),(2.8,5)],zinc)
print('CYLINDERHEAD_ALL_COMPONENTS_GENERATED',flush=True)
