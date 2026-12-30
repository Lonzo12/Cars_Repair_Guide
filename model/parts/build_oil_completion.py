"""Original educational 5E-FE service geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('OIL_COMPLETION_OUTPUT_DIR',P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
 only=os.environ.get('OIL_COMPLETION_ONLY','').split(',')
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
# Original visual reconstruction of the EXZ10 5E-FE cylinder head cover and
# service interfaces. Dimensions are estimates constrained to existing assets,
# never factory dimensions, torque settings, fitment or pressure calibration.
alloy=mat('Grey cast aluminium',(.34,.36,.37),.73,.37)
machined=mat('Machined aluminium edge',(.58,.59,.61),.84,.29)
steel=mat('Pressed baffle steel',(.44,.46,.47),.80,.38)
zinc=mat('Plated steel fastener',(.56,.58,.60),.86,.26)
black=mat('Oil resistant black elastomer',(.025,.028,.033),0,.65)
poly=mat('Connector polymer black',(.035,.043,.047),.02,.45)
gray=mat('Switch grey reinforced polymer',(.35,.36,.33),.03,.51)
gold=mat('Terminal metal',(.71,.56,.31),.8,.32)
iron=mat('Local cast engine block',(.19,.21,.22),.65,.48)
amber=mat('Illustrative oil colour',(.43,.18,.027),.05,.27)
funnelmat=mat('Orange service funnel',(.89,.27,.035),0,.42)
traymat=mat('Dark polypropylene drain container',(.04,.055,.065),0,.55)
groundmat=mat('Level floor reference',(.21,.23,.25),0,.76)
chockmat=mat('Bright rubber wheel chock',(.73,.30,.035),.03,.60)
tiremat=mat('Tire tread rubber',(.025,.028,.03),0,.73)
rim=mat('Wheel educational metallic rim',(.39,.42,.43),.75,.33)
red=mat('Red oil warning symbol',(.85,.025,.022),.04,.35)
# Photo shows a widened filler end and narrowed main rectangle, raised central
# spark plug wells, longitudinal embossed ribs and an underside oil baffle.
outline=[(-212,-81),(-193,-86),(-163,-72),(-115,-72),(0,-72),(117,-72),(188,-70),(199,-61),(199,57),(190,67),(127,72),(0,72),(-112,72),(-168,74),(-185,84),(-208,84),(-217,71),(-217,-67)]
def outline_at(i,n=144):
 t=i/n*len(outline);j=int(t);u=t-j
 a,b,c,d=[Vector(outline[(j+k)%len(outline)]) for k in [-1,0,1,2]]
 return tuple(.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u))
def solid_outline(name,rings,m):
 n=144;v=[];f=[]
 for scale,z in rings:
  for i in range(n):
   x,y=outline_at(i,n);v.append((x*scale,y*scale,z))
 for j in range(len(rings)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 f += [tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
 return mesh(name,v,f,m)
def contour_ring(name,rows,m):
 n=144;v=[];f=[]
 for scale,z in rows:
  for i in range(n):
   x,y=outline_at(i,n);v.append((x*scale,y*scale,z))
 for j in range(len(rows)):
  k=(j+1)%len(rows)
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
 return mesh(name,v,f,m)
cover=solid_outline('head_cover.hollow_cast_shell',[(1,0),(1.005,3),(1,5),(.956,9),(.937,16),(.918,42),(.898,48),(.879,51)],alloy)
inner=solid_outline('_cover_inner_cavity',[(.958,-8),(.958,6),(.916,13),(.896,38),(.865,44),(.838,45.2)],alloy);cut(cover,inner)
# Four genuine open spark-plug wells and square recessed bosses.
wells=[-135,-47,41,129]
for x in wells:
 cut(cover,cylinder('_plug_tube_opening',16.8,82,(x,0,43),alloy,verts=72))
 cut(cover,block('_square_recess',(x,0,52),(43,41,11),alloy,4))
# Filler location on widened left corner corresponds to photo. Hole through
# actual roof; collar mates with existing visual cap and seal.
fx,fy=-174,48
cut(cover,cylinder('_filler_through_roof',19.7,80,(fx,fy,39),alloy,verts=96))
# Camshaft semicircular lower reliefs in the end walls (visible underside).
for x in [-209,191]:
 cut(cover,cylinder('_camshaft_end_relief',24,37,(x,-28,0),alloy,axis='X',verts=72))
 cut(cover,cylinder('_camshaft_end_relief2',24,37,(x,28,0),alloy,axis='X',verts=72))
objs=[cover]
objs.append(contour_ring('head_cover.peripheral_cast_seam',[(.973,1.5),(1.009,1.5),(1.009,3.7),(.977,3.7)],machined))
neck=lathe('head_cover.open_filler_neck',[(19.4,47),(25.5,47),(26.6,50),(26.6,68),(25.5,72),(19.4,72)],alloy,centre=(fx,fy,0))
objs.append(neck)
objs.append(lathe('head_cover.filler_machined_lip',[(19.4,70),(26.5,70),(26.5,72),(19.4,72)],machined,centre=(fx,fy,0)))
# Internal visual helix corresponds to the cap model, not a factory thread spec.
th=helix('head_cover.illustrative_female_thread',19.4,18.1,55,68.5,3.1,machined);th.location=mm((fx,fy,0));objs.append(th)
# Recess liners square outside, circular and open inside.
for x in wells:
 b=block('head_cover.recessed_well_rim',(x,0,48),(45,43,6),machined,3)
 cut(b,cylinder('_well_rim_hole',16.6,20,(x,0,48),alloy,verts=72));objs.append(b)
 objs.append(lathe('head_cover.plug_tube_collar',[(16.8,41),(20,41),(20.1,44),(17,44),(16.8,43)],alloy,centre=(x,0,0),n=64))
# photo four central plug holes and multiple recessed fastener positions on sides
mounts=[(-134,-48),(43,-48),(173,-48),(-125,50),(67,50),(113,50)]
for i,(x,y) in enumerate(mounts):
 cut(cover,cylinder('_fastener_through_bore',4.4,75,(x,y,42),alloy,verts=48))
 objs.append(lathe('head_cover.fastener_cast_boss',[(4.4,47),(9.5,47),(10.3,49),(9.7,51.5),(4.4,51.5)],alloy,centre=(x,y,0),n=64))
# Raised longitudinal ribs across front row, stop around each fastener.
for y in [-29,-35,-41,-47,-53,-59]:
 spans=[(-165,-151),(-119,25),(183,184)] if -53<=y<=-35 else [(-165,-151),(-119,25),(60,155),(183,184)]
 for a,b in spans:objs.append(block('head_cover.cast_longitudinal_rib',((a+b)/2,y,50.9),(b-a,1.4,1.9),alloy,.52))
# Model's embossed identification is part geometry rather than a texture.
objs.append(label('head_cover.cast_TOYOTA_wordmark','TOYOTA',(111,-43,52.2),23.5,alloy))
# Breather/PCV stubs shown locally with open bores. Exact fitting types and
# routing are not assigned separate part numbers here.
# First aperture is a real seating bore for the separate 90480-18006
# PCV grommet. Second breather tube remains the integral open stub.
cut(cover,cylinder('_pcv_grommet_seating_bore',7.95,40,(157,49,48),alloy,verts=96))
objs.append(lathe('head_cover.open_pcv_mounting_boss',[(7.95,48),(10.2,48),(10.2,52),(7.95,52)],alloy,centre=(157,49,0),n=96))
for x,y,r in [(177,58,6.5)]:
 cut(cover,cylinder('_breather_hole',r-2,40,(x,y,48),alloy,verts=48))
 objs.append(lathe('head_cover.open_breather_stub',[(r-2,49),(r,49),(r+1,54),(r,58),(r,66),(r+1,67),(r-2,67)],alloy,centre=(x,y,0),n=48))
# Thin underside baffle with four true openings, fastener/rivet relief.
baffle=block('head_cover.internal_pressed_oil_baffle',(13,0,23),(310,112,2.6),steel,8)
for x in wells:
 cut(baffle,cylinder('_baffle_opening',18.5,14,(x,0,23),steel,verts=64))
for x in [-133,-47,40,132]:
 for y in [-43,43]:
  cut(baffle,cylinder('_baffle_rivet_opening',2.1,12,(x,y,23),steel,verts=32))
objs.append(baffle)
for x in [-125,-45,40,122]:
 for y in [-34,34]:
  objs.append(block('head_cover.baffle_stiffening_bead',(x,y,21.5),(29,6,2.7),steel,1.1))
# Cast roof is planar; keep its normals flat after booleans rather than
# interpolating across the large top n-gon and creating faceted reflections.
cover.data.update()
for face in cover.data.polygons:
 if abs(face.normal.z)>.93:face.use_smooth=False
coverroot=group('raum_5efe_cylinder_head_cover_1120111030',objs,'oil-cylinder-head-cover.glb')
# Separate contour gasket, not manufactured tolerance.
gasket=contour_ring('head_cover_gasket.moulded_open_perimeter',[(.951,-1.9),(.971,-2.5),(.988,-1),(.988,1.3),(.971,2.1),(.951,1.2)],black)
gasketroot=group('raum_cover_gasket_1121311041',[gasket],'oil-cylinder-head-cover-gasket.glb')
wellseal=lathe('spark_tube_seal.open_double_lip',[(12.2,-4),(16,-4),(17,0),(16.8,3),(13.3,4),(12.1,1.5)],black,n=96)
wellroot=group('raum_spark_tube_gasket_1119315010',[wellseal],'oil-spark-tube-gasket.glb')
# Closed domed acorn nut and open rubber/metal sealing washer, repeated in UI.
nut=cylinder('head_cover_cap_nut.hex_body',6.9,6.8,(0,0,3.4),zinc,verts=6)
cut(nut,cylinder('_blind_thread_bore',3.05,8,(0,0,1),zinc,verts=48))
nutdome=lathe('head_cover_cap_nut.closed_domed_top',[(.05,6),(6,6),(6.6,6.7),(6.4,8.1),(5.1,10.7),(2.8,11.6),(.05,12)],zinc,n=72)
nutroot=group('raum_cover_cap_nut_9017606028',[nut,nutdome],'oil-cover-cap-nut.glb')
sealwasher=lathe('head_cover_sealing_washer.open_bore',[(3.2,0),(9,0),(9.4,1.1),(9,2.0),(3.2,2.0)],black,n=80)
washerinsert=lathe('head_cover_sealing_washer.metal_insert',[(3.2,1.4),(7.0,1.4),(7.2,2.1),(3.2,2.1)],zinc,n=80)
coverwasherroot=group('raum_cover_seal_washer_9021006013',[sealwasher,washerinsert],'oil-cover-seal-washer.glb')

# Toyota 90404-19007 union geometry from EPC 150460: both ends threaded,
# open bore and internal wrench opening. One thread mates visually with W68/3.
union=lathe('oil_filter_union.hollow_core',[(5.5,-17),(8.85,-17),(9.0,-15.8),(9.0,-3.2),(9.7,-2.5),(9.7,2.5),(8.9,3),(8.85,15),(8.4,16),(5.5,16)],zinc,n=100)
# Internal hex in exposed end. No exact tool size asserted.
cut(union,cylinder('_internal_hex_recess',6.1,9,(0,0,13),zinc,verts=6))
unia=helix('oil_filter_union.visible_thread_a',8.85,9.45,-15.4,-4.0,25.4/16,zinc)
unib=helix('oil_filter_union.visible_thread_b',8.85,9.45,3.4,14.4,25.4/16,zinc)
unionroot=group('raum_filter_union_9040419007',[union,unia,unib],'oil-filter-union.glb')

# Local service interface, not separate OEM cylinder block. Reinterpret
# original engine model's filter-side round casting as a hollow annular oil
# feed groove and central threaded journal. No calibrated passages.
mount=[block('oil_filter_mount.local_cast_block',(-14,0,-37),(118,116,35),iron,8)]
base=lathe('oil_filter_mount.machined_seating_face',[(10.3,-21),(44,-21),(46,-18),(46,-4),(43,0),(31.7,0),(31.7,-3),(15,-3),(15,0),(10.3,0)],machined,n=144)
mount.append(base)
mount.append(lathe('oil_filter_mount.central_open_union_socket',[(8.9,-25),(14.7,-25),(15.3,-21),(15.3,-4),(10,-3),(10,0),(8.9,0)],alloy,n=96))
# Machined gasket land 27.5..31 and inset oil passages, not a fluid solver.
mount.append(lathe('oil_filter_mount.gasket_land',[(26.9,-2),(31.9,-2),(32,.05),(27,.05)],machined,n=144))
for a in [0,pi*.5,pi,pi*1.5]:
 x,y=20*cos(a),20*sin(a)
 mount.append(lathe('oil_filter_mount.inlet_port_surround',[(3.4,-3.5),(5.3,-3.5),(5.3,-1.0),(3.4,-1.0)],alloy,centre=(x,y,0),n=48))
for x,y in [(-48,-48),(-48,48),(38,-48),(38,48)]:
 ear=block('oil_filter_mount.local_cast_rib',(x,y,-22),(14,18,20),iron,2.3);mount.append(ear)
mountroot=group('local_oil_filter_block_interface_context',mount,'oil-filter-mount-context.glb')

# Genuine 83530-28020 visual from manufacturer part photographs: threaded
# stem, hex, grey ribbed insulator and black rectangular socket.
switch=[]
switch.append(lathe('oil_pressure_switch.open_stem',[(1.6,-12.5),(4.85,-12.5),(5.4,-11),(5.4,-1),(6.2,0),(6.2,1),(1.6,1)],zinc,n=96))
switch.append(helix('oil_pressure_switch.illustrative_stem_thread',5.05,5.85,-11,-1,1.25,zinc))
body=cylinder('oil_pressure_switch.hex_body',11.8,8,(0,0,4),zinc,verts=6);switch.append(body)
switch.append(lathe('oil_pressure_switch.grey_insulating_body',[(.15,8),(11.1,8),(11.5,9),(11,12),(9.2,17),(8.5,19),(.15,19)],gray,n=90))
for j in range(6):
 a=2*pi*j/6;o=block('oil_pressure_switch.moulded_insulator_rib',(9*cos(a),9*sin(a),14),(4,3,8.2),gray,1.0);o.rotation_euler.z=a;switch.append(o)
sock=block('oil_pressure_switch.hollow_electrical_socket',(0,0,23),(14,14,12),poly,2)
cut(sock,block('_connector_open_socket',(0,0,28),(10,9,9),poly,1.2));switch.append(sock)
switch.append(block('oil_pressure_switch.visible_terminal',(0,0,25),(3.4,.8,5),gold,.1))
switch.append(block('oil_pressure_switch.connector_latch',(0,-7.4,22),(7,3.3,5),poly,.6))
switchroot=group('raum_oil_pressure_switch_8353028020_visual',switch,'oil-pressure-switch.glb')

# Preparation scene: simplified ground and tire, chocks. Not an actual wheel
# part, jack/lift simulation or verified vehicle support point.
prep=[]
prep.append(block('oil_preparation.level_floor',(0,0,-4),(650,300,8),groundmat,6))
# tire radius ~205 in local teaching scale, horizontal axle Y.
tire=lathe('oil_preparation.local_tire',[(117,-42),(176,-48),(197,-39),(205,-25),(205,25),(197,39),(176,48),(117,42)],tiremat,centre=(0,0,204),axis='Y',n=120)
prep.append(tire)
prep.append(lathe('oil_preparation.local_wheel_rim',[(34,-47),(115,-47),(122,-43),(122,43),(115,47),(34,47)],rim,centre=(0,0,204),axis='Y',n=96))
prep.append(cylinder('oil_preparation.local_hub',43,74,(0,0,204),rim,axis='Y',verts=72))
for i in range(10):
 a=2*pi*i/10;x=77*cos(a);z=204+77*sin(a)
 o=block('oil_preparation.local_wheel_spoke',(x,-40,z),(76,9,13),rim,2);o.rotation_euler.y=-a;prep.append(o)
# Compact wedge with real slope, positioned adjacent to both tire footprint
# sides. This proves only the visual instruction, never actual stability.
def wedge(name,sign):
 # plane from ground x=±84 to 204; highest point placed against tire side.
 pts=[(84,0),(198,0),(198,82),(110,20)]
 v=[(sign*(x-14),y,z) for y in [-44,44] for x,z in pts]
 faces=[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)]
 o=mesh(name,v,faces,chockmat)
 return o
prep.extend([wedge('oil_preparation.chock_front',1),wedge('oil_preparation.chock_rear',-1)])
for s in [-1,1]:
 for j in range(4):
  x=s*(110+17*j);z=20+(abs(x)+14-110)*(62/88)+1
  prep.append(path('oil_preparation.chock_tread',[(x,-41,z),(x,41,z)],1.45,tiremat))
preproot=group('local_wheel_chocks_educational_context',prep,'oil-preparation-context.glb')
# Open shallow waste oil tray, local context. No volume rating asserted.
tray=loft('oil_drain_tray.open_containment', (172,122,24,lambda x,y:(x,y,-34)),(164,114,20,lambda x,y:(x,y,-30)),[(178,128,27,lambda x,y:(x,y,-28)),(190,140,32,lambda x,y:(x,y,0)),(183,133,30,lambda x,y:(x,y,0)),(172,122,24,lambda x,y:(x,y,-25))],traymat)
trayroot=group('local_waste_oil_tray_context',[tray],'oil-drain-tray-context.glb')
# Local cropped drain interface for the reassembly/inspection stages, not
# an additional factory part. This patch shares the existing plug datum.
patch=block('oil_drain_seat.local_pressed_pan_patch',(0,0,4.2),(69,65,8.4),steel,3.2)
cut(patch,cylinder('_drain_seat_open_passage',6.2,24,(0,0,4),steel,verts=72))
p_ring=lathe('oil_drain_seat.machined_open_boss',[(6.2,0),(10.6,0),(12.2,.8),(12.0,3),(6.2,3)],machined,n=96)
seatroot=group('local_drain_pan_seat_teaching_context',[patch,p_ring],'oil-drain-seat-context.glb')
# Small illustrative stream; no simulation or measured flow.
drips=[]
for j in range(6):
 z=-j*12-2
 drips.append(path('oil_drain_stream.visual_drop',[(.4*sin(j),0,z),(.4*sin(j+1),0,z-6)],1.3,amber))
driproot=group('oil_drain_stream_visual_context',drips,'oil-drain-stream-context.glb')
# Open funnel with hollow long spout, cap is NOT part of funnel.
funnel=lathe('oil_funnel.open_bowl_and_spout',[(7,-49),(9,-49),(10,-46),(10,0),(15,8),(42,51),(47,55),(47,58),(44,58),(40,53),(36,48),(12,7),(7,0)],funnelmat,n=108)
funnelroot=group('oil_filling_funnel_teaching_context',[funnel],'oil-funnel-context.glb')
pour=[]
for j in range(5):
 z=53+j*13;pour.append(path('oil_pour.visual_stream_segment',[(0,0,z),(1.5*sin(j*.65),0,z+8)],1.45,amber))
pourroot=group('oil_filling_stream_context',pour,'oil-pour-context.glb')
# Simple symbolic warning indicator on a dark plate, no exact dashboard
# cluster or state simulation. User must observe the real car indicator.
warn=[block('oil_warning.symbol_panel',(0,0,-2),(78,44,4),poly,4)]
warn.append(path('oil_warning.oil_can_outline',[(-18,-6,1),(-18,9,1),(-4,9,1),(5,4,1),(18,11,1),(24,8,1),(10,-1,1),(2,-7,1),(-18,-6,1)],1.7,red))
warn.append(path('oil_warning.handle',[(-18,0,1),(-25,0,1),(-25,9,1),(-18,9,1)],1.65,red))
warn.append(path('oil_warning.drop',[(25,4,1),(22.8,-3,1),(24,-6,1),(27,-6,1),(28,-3,1),(25,4,1)],1.65,red))
warnroot=group('oil_pressure_warning_symbol_context',warn,'oil-warning-context.glb')
if os.environ.get('OIL_COMPLETION_NO_RENDER')=='1':
 print('SELECTED OIL COMPLETION ASSETS EXPORTED');sys_exit=__import__('sys').exit;sys_exit(0)
roots=(coverroot,gasketroot,wellroot,nutroot,coverwasherroot,unionroot,mountroot,switchroot,preproot,trayroot,seatroot,driproot,funnelroot,pourroot,warnroot)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=820;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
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

active([coverroot]);render('31-oil-head-cover.jpg',(160,-470,380),(-4,0,28),495)
active([coverroot,gasketroot]);gasketroot.location.z=-.025;render('32-oil-cover-underside.jpg',(95,430,-330),(-4,0,15),500)
active([unionroot,mountroot,switchroot]);unionroot.location=mm((0,0,33));switchroot.location=mm((65,25,10));render('33-oil-filter-mount.jpg',(125,-170,145),(10,0,12),226)
active([wellroot,nutroot,coverwasherroot]);wellroot.location=mm((-27,0,0));nutroot.location=mm((24,0,0));coverwasherroot.location=mm((0,0,0));render('34-oil-cover-hardware.jpg',(55,-95,80),(0,0,0),90)
active([preproot]);render('35-oil-preparation.jpg',(630,-930,620),(0,0,164),840)
active([trayroot,funnelroot,warnroot]);trayroot.location=mm((-40,0,0));funnelroot.location=mm((175,0,70));warnroot.location=mm((175,100,0));render('36-oil-service-contexts.jpg',(490,-600,420),(0,0,12),530)
print('OIL_COMPLETION_ASSETS_COMPLETE',flush=True)
