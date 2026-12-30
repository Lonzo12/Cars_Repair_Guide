"""Original visual geometry of Raum EXZ10 air intake and battery service parts.
Battery envelope uses published GS Yuasa GHC-40B19R dimensions. Other forms,
mounting placement, cable/duct routing, terminal and thread dimensions are
catalogue/photo interpretations, not measured OEM geometry or repair settings.
"""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('INTAKE_OUTPUT_DIR',P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
 only=os.environ.get('INTAKE_ONLY','')
 if not only or file==only:bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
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

# Additional material families; procedural surfaces only, no downloaded models.
rubber=mat('Moulded black intake rubber',(.026,.031,.035),0,.57)
lead=mat('Lead alloy posts',(.46,.49,.51),.77,.36)
zinc=mat('Zinc plated hardware',(.50,.54,.58),.82,.30)
terminal=mat('Tin-plated battery terminal',(.54,.54,.50),.82,.29)
red=mat('Red terminal protection',(.64,.032,.018),0,.43)
black=mat('Black cable sheath',(.018,.020,.022),0,.58)
white=mat('Moulded light lettering',(.80,.82,.84),0,.48)
casebody=mat('Battery polypropylene',(.045,.050,.055),.03,.55)
casecover=mat('Battery flat lid',(.025,.028,.032),.02,.47)
indicator=mat('Indicator lens, illustrative',(.05,.35,.10),.05,.20)

def helix(name,r0,r1,start,end,pitch,m,centre=(0,0,0),axis='Z'):
 vs=[];fs=[];n=math.ceil((end-start)/pitch*48)
 for j in range(n+1):
  t=j/n;a=2*pi*(end-start)/pitch*t;z=start+(end-start)*t;k=min(1,j/14,(n-j)/14)
  for r,dz in [(r0,-.42*pitch),(r0+(r1-r0)*k,-.12*pitch),(r0+(r1-r0)*k,.12*pitch),(r0,.42*pitch)]:
   x,y=r*cos(a),r*sin(a);v=(x,y,z+dz) if axis=='Z' else (z+dz,x,y) if axis=='X' else (x,z+dz,y);vs.append(tuple(v[i]+centre[i] for i in range(3)))
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 fs.extend([(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]);return mesh(name,vs,fs,m)

def label(name,body,pos,size,m,rotation=(0,0,0)):
 c=bpy.data.curves.new(name,'FONT');c.body=body;c.align_x='CENTER';c.align_y='CENTER';c.size=size*S;c.extrude=.12*S;c.bevel_depth=.04*S
 o=bpy.data.objects.new(name,c);bpy.context.collection.objects.link(o);o.location=mm(pos);o.rotation_euler=rotation;o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object

def sweep_wall(name,centres,sections,m,n=96,rectangular=False):
 # Each section specifies (outer width radius, outer height radius, thickness).
 # Centreline tangent and perpendicular frame follow the local run. Ends have
 # actual open lumens and joined annular rims, not opaque caps.
 vs=[];fs=[];count=len(centres)
 for i,c in enumerate(centres):
  tangent=(Vector(centres[min(i+1,count-1)])-Vector(centres[max(0,i-1)])).normalized()
  height=Vector((0,0,1));side=tangent.cross(height).normalized();height=side.cross(tangent).normalized()
  w,h,wall=sections[i]
  for inner in (False,True):
   for j in range(n):
    angle=2*pi*j/n;u,v=cos(angle),sin(angle)
    if rectangular:u=math.copysign(abs(u)**.42,u);v=math.copysign(abs(v)**.42,v)
    pt=Vector(c)+side*u*(w-(wall if inner else 0))+height*v*(h-(wall if inner else 0));vs.append(tuple(pt))
 for i in range(count-1):
  for j in range(n):
   k=(j+1)%n;start=2*n*i;end=2*n*(i+1)
   fs.extend([(start+j,start+k,end+k,end+j),(start+n+j,end+n+j,end+n+k,start+n+k)])
 for i in (0,count-1):
  start=2*n*i
  for j in range(n):
   k=(j+1)%n;fs.append((start+j,start+n+j,start+n+k,start+k))
 return mesh(name,vs,fs,m)

# 1. Air cleaner hose: 17880-11231, diagram's rubber bellows and terminal sleeves.
# Shape and local diameter chosen to mate with the previously built visual lid.
centres=[];sections=[]
for i in range(121):
 s=180*i/120;t=s/180;b=smoothstep(18,154,s)
 cy=12*b;cz=6*b
 bell=max(0,smoothstep(24,34,s)*(1-smoothstep(143,157,s)))
 rad=33.6+3.6*bell*(.5-.5*cos(2*pi*(s-32)/14))
 centres.append((-s,cy,cz));sections.append((rad,rad,3.5+1.5*bell))
hose=sweep_wall('air_hose.continuous_open_bellows',centres,sections,rubber)
# Small side takeoff as seen on diagram; its exact diameter and orientation are visual estimates.
cut(hose,cylinder('_side_takeoff_bore',8.3,35,(-110,-23,4),rubber,axis='Y'))
nipple=lathe('air_hose.open_side_takeoff',[(8.3,-18),(10.7,-18),(11.4,-16),(10.7,-12),(10.5,1),(13,3),(12.5,6),(8.3,6)],rubber,centre=(-110,-28,4),axis='Y')
hoseroot=group('raum_intake_hose_1788011231',[hose,nipple],'air-intake-hose.glb')

# 2. 96111-10690 wire hose clamp, two parallel rings plus screw and bridge.
# Open wire paths and an actual helical screw, rather than a generic steel band.
cl=[]
for x in (-3.5,3.5):
 pts=[]
 for j in range(145):
  a=.28+(2*pi-.56)*j/144;pts.append((x,35.0*sin(a),35.0*cos(a)))
 pts=[(x,9.7,38.5),*pts,(x,-9.7,38.5)]
 cl.append(path('hose_clamp.double_wire_loop',pts,1.65,zinc))
cl += [block('hose_clamp.bridge',(0,-8.5,38.0),(13,6,7),zinc,1.2),cylinder('hose_clamp.adjuster_core',2.5,23,(0,0,40.5),zinc,axis='Y',verts=48),helix('hose_clamp.adjuster_thread',2.5,3.0,-10,10,1.2,zinc,centre=(0,0,40.5),axis='Y'),cylinder('hose_clamp.adjuster_head',4.8,4,(0,13.5,40.5),zinc,axis='Y',verts=6)]
clroot=group('raum_intake_double_wire_clamp_9611110690',cl,'air-hose-clamp.glb')

# 3. Upstream rectangular inlet (17750-11030). A hollow swept snorkel follows
# only the approximate diagram silhouette; global routing isn't asserted.
cs=[];sects=[]
for j in range(81):
 t=j/80;cs.append((106*smoothstep(.12,.82,t),-154*t,26*smoothstep(.08,.72,t)))
 sects.append((43-5*smoothstep(.08,.34,t)+19*smoothstep(.67,1,t),21-8*smoothstep(.06,.55,t)+2*smoothstep(.76,1,t),2.6))
inlet=sweep_wall('air_inlet.hollow_snorkel',cs,sects,plastic,n=96,rectangular=True)
# Molded attachment ear extends sideways beyond the duct wall. Its through
# hole and supporting ribs mate with the new visual mounting bracket.
ear=block('air_inlet.moulded_mount_ear',(44,-113,9),(42,22,3),edge,2)
cut(ear,cylinder('_ear_through_hole',3.6,12,(30,-113,9),plastic,verts=64))
ribs=[block('air_inlet.ear_root_rib',(x,-113,11),(4,15,3.5),edge,.6) for x in (56,61)]
inletroot=group('raum_air_cleaner_inlet_1775011030',[inlet,ear,*ribs],'air-inlet-snorkel.glb')
if os.environ.get('INTAKE_ONLY')=='air-inlet-snorkel.glb':
 print('AIR_INLET_ASSET_COMPLETE',flush=True)
 raise SystemExit(0)

# 4. Small resonator 17894-11120. Hollow molded chamber with connected neck,
# mounting tab, and actual lumen, approximate catalogue diagram proportions.
ch=block('air_resonator.moulded_chamber',(0,0,-42),(77,55,70),plastic,9)
cut(ch,block('_resonator_cavity',(0,0,-42),(71,49,64),plastic,7))
cut(ch,cylinder('_resonator_neck_bore',8.6,25,(0,0,-7),plastic))
neck=lathe('air_resonator.open_neck',[(8.6,-8),(13,-8),(13,-4),(11,-2),(11,7),(12.1,8.6),(12.1,11),(10,12),(8.6,12)],plastic)
tab=block('air_resonator.mount_tab',(46,0,-34),(23,27,5),edge,3);cut(tab,cylinder('_resonator_tab_hole',4.2,12,(48,0,-34),plastic))
resroot=group('raum_air_resonator_1789411120',[ch,neck,tab],'air-resonator.glb')

# 5. Standard-size B19R service example, GHC-40B19R manufacturer envelope:
# length 187 mm, width 127, case height 202, posts total 227 mm.
# Terminals nearest viewer: positive on the right, negative on the left (R).
bat=[block('battery.sealed_polypropylene_case',(0,0,95.5),(183,123,191),casebody,3.2),block('battery.bottom_rim',(0,0,4),(187,127,8),casecover,2.1),block('battery.flat_lid',(0,0,196.5),(187,127,11),casecover,2.2)]
for x in (-73,-49,-25,0,25,49,73):
 for y in (-60.5,60.5):bat.append(block('battery.moulded_side_rib',(x,y,95),(3,2.4,171),casebody,.9))
for x in (-74,-44,-14,14,44,74):
 bat.append(cylinder('battery.flush_vent_cap',7.5,1.8,(x,15,200.9),casecover,verts=48))
 # Recess-like cross representation on the molded cap, not an instruction to open it.
 bat.append(block('battery.cap_moulded_slot',(x,15,202),(9.5,1.35,.3),edge,.12))
# Folded carrying handle on lid, placed away from terminal row.
bat += [path('battery.folded_carry_handle',[(-83,26,198),(-83,42,205),(-62,50,207),(62,50,207),(83,42,205),(83,26,198)],3.1,casecover),cylinder('battery.indicator_bezel',6.6,2.0,(-33,32,202),edge),cylinder('battery.indicator_lens',4.9,1.1,(-33,32,203.3),indicator)]
# Real tapered post geometry, nominal outline approximated from thin JIS posts.
for x,r,n in [(66,7.4,'positive'),(-66,6.5,'negative')]:
 bat.append(lathe('battery.'+n+'_post',[(.01,0),(10.2,0),(10.2,2),(r,3),(r,7),(r-1.1,24),(r-1.4,25),(.01,25)],lead,centre=(x,-42,202)))
 bat.append(block('battery.'+n+'_symbol_horizontal',(x,-18,202.7),(12,2.1,1.2),red if n=='positive' else white,.3))
 if n=='positive':bat.append(block('battery.positive_symbol_vertical',(x,-18,202.7),(2.1,12,1.2),red,.3))
# Model identifier and front safety reminder, original text (no brand art).
bat += [block('battery.front_label_panel',(0,-62.2,104),(139,1.2,57),edge,2),label('battery.model_mark','12 V  ·  B19R',(0,-63,113),15,white,rotation=(pi/2,0,0)),label('battery.visual_mark','SERVICE MODEL',(0,-63,91),7,white,rotation=(pi/2,0,0))]
batroot=group('raum_b19r_battery_example',bat,'battery-b19r.glb')

# 6. Battery carrier 74431-14020, shallow pressed tray and separate holes.
tray=loft('battery_carrier.shallow_tray',(101,72,7,lambda x,y:(x,y,-4)),(98.5,69.5,6,lambda x,y:(x,y,0)),[(101,72,7,lambda x,y:(x,y,5)),(99,70,6,lambda x,y:(x,y,5))],casebody)
for x in (-49,49):cut(tray,cylinder('_carrier_floor_hole',5.2,17,(x,0,0),steel))
trayparts=[tray]
for y in (-78,78):
 tab=block('battery_carrier.hook_anchor',(0,y,-1.8),(27,25,4),steel,2.0);cut(tab,cylinder('_j_rod_hook_hole',4.4,13,(0,y,-1.8),steel));trayparts.append(tab)
trayroot=group('raum_battery_carrier_7443114020',trayparts,'battery-carrier.glb')

# 7. Stamped U-channel hold-down bridge 74404-16200; curved central section,
# two mounting holes and downturned support feet. Contact plane = Z 0.
vs=[];fs=[]
for i in range(65):
 y=-88+176*i/64;z=4+7*(1-smoothstep(44,72,abs(y)))
 for x,dz in [(-12,0),(-12,6),(-9,8),(9,8),(12,6),(12,0),(9,0),(9,5),(-9,5),(-9,0)]:vs.append((x,y,z+dz))
for i in range(64):
 for j in range(10):fs.append((10*i+j,10*i+(j+1)%10,10*(i+1)+(j+1)%10,10*(i+1)+j))
fs.extend([tuple(range(9,-1,-1)),tuple(640+j for j in range(10))]);bar=mesh('battery_clamp.stamped_channel',vs,fs,steel,False)
for y in (-78,78):cut(bar,cylinder('_hold_down_hole',3.8,30,(0,y,10),steel))
barparts=[bar];
for y in (-34,34):barparts.append(block('battery_clamp.contact_foot',(0,y,3.5),(25,24,7),rubber,1.8))
barroot=group('raum_battery_hold_down_7440416200',barparts,'battery-hold-down.glb')

# 8/9. Two independent J-hook rods from the diagram (different OEM IDs).
# Local origin is the hook attachment plane; length/profile are illustrative.
def rod(name,file,mirror=1):
 pts=[(0,6,5),(0,6,-3),(0,3,-7),(0,-2,-7),(0,-6,-4),(0,-6,1),(0,0,6),(0,0,195)]
 pts=[(x,y*mirror,z) for x,y,z in pts]
 objs=[path('battery_rod.hooked_shank',pts,2.8,zinc),lathe('battery_rod.thread_core',[(.01,192),(2.55,192),(2.55,235),(2.15,236),(.01,236)],zinc),helix('battery_rod.external_thread',2.55,3.0,195,235,.96,zinc)]
 return group(name,objs,file)
rodA=rod('raum_battery_clamp_rod_7445116030','battery-clamp-rod-a.glb')
rodB=rod('raum_battery_clamp_rod_7445116040','battery-clamp-rod-b.glb',-1)

# 10. Separate flanged hex nut 90179-06146, true hollow bore and inner thread relief.
hexnut=cylinder('battery_clamp_nut.hex_body',6.0,6.0,(0,0,4.2),zinc,verts=6);cut(hexnut,cylinder('_nut_through_bore',3.05,15,(0,0,3),zinc))
nutparts=[hexnut,lathe('battery_clamp_nut.flange',[(3.05,0),(7.2,0),(7.4,.5),(6.9,1.8),(3.05,1.8)],zinc),helix('battery_clamp_nut.inner_thread',3.05,2.55,2,6.5,.96,zinc)]
nutroot=group('raum_battery_clamp_nut_9017906146',nutparts,'battery-clamp-nut.glb')

# 11/12. Local terminal clamp assemblies with open split collars and cable
# stubs only; positive catalogue number, negative clamp is not a confirmed SKU.
def collar(name,inner,outer,h,m):
 vs=[];fs=[];n=100
 for j in range(n+1):
  a=.18+(2*pi-.36)*j/n
  for r,z in [(inner,0),(outer,0),(outer,h),(inner-.8,h)]:vs.append((r*cos(a),r*sin(a),z))
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*(j+1)+k,4*(j+1)+(k+1)%4,4*j+(k+1)%4))
 fs.extend([(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]);return mesh(name,vs,fs,m)
def cable_terminal(name,file,ispos):
 r=7.5 if ispos else 6.65;color=red if ispos else black;direction=1 if ispos else -1
 objs=[collar('battery_terminal.split_open_collar',r,r+4,9,terminal),block('battery_terminal.clamp_ear_1',(r+5,4.4,4.5),(10,4.2,9),terminal,.7),block('battery_terminal.clamp_ear_2',(r+5,-4.4,4.5),(10,4.2,9),terminal,.7),cylinder('battery_terminal.pinch_bolt',2.6,16,(r+6,0,4.5),zinc,axis='Y'),cylinder('battery_terminal.pinch_head',4.6,3,(r+6,9,4.5),zinc,axis='Y',verts=6),cylinder('battery_terminal.pinch_nut',4.6,4,(r+6,-9,4.5),zinc,axis='Y',verts=6)]
 objs.extend([block('battery_terminal.cable_lug',(-14,0,4.5),(15,14,7),terminal,1.5),lathe('battery_terminal.crimp_sleeve',[(2.5,-8),(6,-8),(6,7),(2.5,7)],terminal,centre=(-22,0,4.5),axis='X'),path('battery_terminal.short_insulated_cable',[(-26,0,4.5),(-40,0,4.5),(-49,0,0),(-57,-5,-12),(-61,-6,-22)],5.2,color)])
 return group(name,objs,file)
plusterm=cable_terminal('raum_positive_terminal_9098205034','battery-terminal-positive.glb',True)
minusterm=cable_terminal('raum_negative_terminal_visual','battery-terminal-negative.glb',False)

# 13. Separate red protective boot, open underside and cable exit. Generic
# visual component; catalogue part number and exact shape not confirmed.
boot=block('battery_positive_cover.shell',(-8,0,10),(49,37,26),red,5)
cut(boot,block('_cover_inside',(-8,0,3),(44,32,34),red,4))
cut(boot,block('_cover_cable_exit',(-31,0,3),(17,16,16),red,2))
bootroot=group('raum_positive_terminal_protection_visual',[boot,label('battery_positive_cover.symbol','+',(-5,0,23.1),12,white)],'battery-positive-cover.glb')

# Preview renders (not externally sourced images). Keep all asset geometry
# at original local origin in exported GLBs; staging only after export.
roots=(hoseroot,clroot,inletroot,resroot,batroot,trayroot,barroot,rodA,rodB,nutroot,plusterm,minusterm,bootroot)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=22;scene.cycles.use_denoising=False;scene.render.resolution_x=1000;scene.render.resolution_y=800;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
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
active([hoseroot,clroot]);clroot.location=mm((-4,0,0));render('13-intake-hose-clamp.jpg',(160,-320,185),(-90,0,0),270)
active([inletroot,resroot]);resroot.location=mm((145,-50,30));render('14-inlet-resonator.jpg',(350,-340,260),(60,-75,0),330)
active([batroot]);render('15-battery-b19r.jpg',(300,-400,310),(0,0,110),395)
active([trayroot,barroot,rodA,rodB,nutroot]);barroot.location=mm((0,0,202));rodA.location=mm((0,-78,0));rodB.location=mm((0,78,0));nutroot.location=mm((0,-78,224));render('16-battery-hold-down.jpg',(245,-385,350),(0,0,105),410)
active([plusterm,minusterm,bootroot]);plusterm.location=mm((60,-30,0));minusterm.location=mm((-60,35,0));bootroot.location=mm((60,-30,42));render('17-battery-terminal-parts.jpg',(100,-360,280),(-20,0,15),270)
print('INTAKE_AND_BATTERY_ASSETS_COMPLETE',flush=True)
