"""Original EXZ10 magnetic clutch and representative SC08C scroll compressor geometry."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('AC_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
# EXZ10 photographed exterior + EPC 871293. SC08C scroll internals are
# representative only: same clutch is also used with a TV12C family; exact
# compressor type, sizes, clearance, materials and positions not confirmed.
# Common X-axis datum: clutch belt pitch plane x=0, compressor rear is -X.
cast=mat('Clean graphite cast aluminum',(.24,.27,.28),.69,.45)
steel=mat('Machined bearing and shaft',(.55,.58,.62),.86,.28)
black=mat('Dark phosphate clutch steel',(.10,.11,.12),.72,.40)
copper=mat('Enamel copper winding',(.70,.28,.075),.52,.36)
seal=mat('Refrigerant sealing elastomer',(.042,.044,.043),.02,.58)
plastic=mat('Connector and coil insulation',(.075,.06,.045),.08,.56)
brass=mat('Bronze bearing cage',(.54,.39,.19),.75,.40)
al=mat('Machined scroll aluminum',(.58,.61,.64),.76,.31)
def save(n,objs):return group('ac_'+n.replace('-','_')+'_physical',objs,'ac-'+n+'.glb')
def ring(name,r0,r1,w,at,m,axis='X',centre=(0,0,0)):
 b=min(.45,(r1-r0)*.28,w*.20)
 return lathe(name,[(r0,at-w/2),(r1-b,at-w/2),(r1,at-w/2+b),(r1,at+w/2-b),(r1-b,at+w/2),(r0,at+w/2)],m,n=96,axis=axis,centre=centre)
def prism(name,outline,width,m,at=0):
 n=len(outline);vs=[(x,y,z) for x in [at-width/2,at+width/2] for y,z in outline]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(name,vs,fs,m,False)
def sphere(name,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*S,location=(0,0,0));o=bpy.context.object;o.name=name;o.data.materials.append(m)
 for p in o.data.polygons:p.use_smooth=True
 return o
def split_ring(name,r0,r1,w,m,at=0,gap=.30):
 n=110;vs=[];fs=[]
 for j in range(n+1):
  t=gap/2+(2*pi-gap)*j/n
  for x,r in [(at-w/2,r0),(at-w/2,r1),(at+w/2,r1),(at+w/2,r0)]:vs.append((x,r*cos(t),r*sin(t)))
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 fs += [(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
 return mesh(name,vs,fs,m)
# Four physically grooved pulley, open back stator recess (r32..48) and
# separate bearing at r13..24. 110 mm visual datum from photographed seller.
p=[(24,-9),(30,-9),(30,6),(48,6),(48,-11),(52,-11),(55,-9),(55,-7.12)]
for i in range(4):
 x=-7.12+i*3.56;p.extend([(55,x+.35),(52,x+1.05),(52,x+2.51),(55,x+3.21),(55,x+3.56)])
p.extend([(55,9),(51,11),(24,11)])
save('clutch-rotor',[lathe('ac.clutch_rotor.four_pk_grooves_open_cup',p,black,n=144,axis='X')])
# Bearing two races have an internal rolling path with 10 open cage
# windows and ten replaceable physical ball instances (quantity visual).
save('bearing-outer',[lathe('ac.clutch_bearing.outer_race',[(18.1,-8),(23.6,-8),(24,-7.5),(24,7.5),(23.6,8),(18.1,8),(18.1,3),(19.35,1.2),(19.65,0),(19.35,-1.2),(18.1,-3)],steel,n=120,axis='X')])
save('bearing-inner',[lathe('ac.clutch_bearing.inner_race',[(13,-8),(16.8,-8),(16.8,-3),(15.55,-1.2),(15.25,0),(15.55,1.2),(16.8,3),(16.8,8),(13,8)],steel,n=120,axis='X')])
# A continuous two-ring cage with open windows between the bridges.
# Rings sit to either side of the balls, avoiding race overlap.
cage=[ring('ac.clutch_bearing.cage_front_ring',17.0,17.9,.9,4.2,brass),
      ring('ac.clutch_bearing.cage_rear_ring',17.0,17.9,.9,-4.2,brass)]
for j in range(10):
 a=2*pi*(j+.5)/10
 o=block('ac.clutch_bearing.cage_bridge',(0,17.45*cos(a),17.45*sin(a)),(8.9,.9,1.1),brass,.17)
 o.rotation_euler.x=a;cage.append(o)
save('bearing-cage',cage);save('bearing-ball',[sphere('ac.clutch_bearing.ball',2.2,steel)])
save('bearing-shield',[ring('ac.clutch_bearing.dust_shield',13.2,23.4,.8,0,black)])
save('snap-bearing',[split_ring('ac.clutch_rotor.internal_retaining_ring',21.8,25.7,1.4,steel,0,.26)])
save('snap-stator',[split_ring('ac.stator.external_retaining_ring',12.6,16.3,1.25,steel,0,.38)])
# Magnet field unit: metal stator cup, annular insulating bobbin, distinct
# enamel winding, local plug and two metallic contact pins.
save('stator-case',[lathe('ac.stator.open_annular_cup',[(31,-15),(46,-15),(47,-14),(47,4),(44,4),(44,-11),(34,-11),(34,4),(31,4)],cast,n=120,axis='X'),
 block('ac.stator.cast_connector_lug',(-13,49,0),(9,13,15),cast,2)])
bob=lathe('ac.stator.coil_bobbin',[(34.5,-10.9),(43.5,-10.9),(43.5,-9.9),(35.5,-9.9),(35.5,2.8),(43.5,2.8),(43.5,3.7),(34.5,3.7)],plastic,n=120,axis='X')
save('stator-bobbin',[bob])
# Actual winding layers represented by one physical continuous winding
# with visible turns on the exposed outer surface (not electrical values).
coil=ring('ac.stator.enamel_winding_body',35.5,42.4,12.5,-3.55,copper)
turns=path('ac.stator.exposed_winding_turns',[(-9.6+12.1*j/1600,42.25*cos(2*pi*23*j/1600),42.25*sin(2*pi*23*j/1600)) for j in range(1601)],.27,copper)
save('stator-coil',[coil,turns])
plug=block('ac.stator.connector_shell',(-16,59,0),(18,14,14),plastic,1.9)
cut(plug,block('_open_connector_socket',(-16,65,0),(12,12,9),plastic,1))
save('stator-connector',[plug])
save('stator-pin',[block('ac.stator.contact_pin',(0,0,0),(1.4,12,1.5),brass,.25)])
def smooth_points(points):
 out=[]
 for j in range(len(points)-1):
  p0=Vector(points[max(j-1,0)]);p1=Vector(points[j]);p2=Vector(points[j+1]);p3=Vector(points[min(j+2,len(points)-1)])
  for k in range(13):
   t=k/13;out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
 out.append(points[-1]);return out
save('stator-lead',[path('ac.stator.insulated_local_lead',smooth_points([(-13,47,-4),(-19,50,-7),(-21,58,-7),(-18,62,-5)]),1.35,plastic)])
# Front magnetic hub subassembly: disc, friction annulus, three distinct
# spring straps and six rivets. Hub and plate share a local datum.
hubplate=prism('ac.clutch_hub.three_lobed_plate',[(20,0),(9,15),(-11,18),(-20,0),(-11,-18),(9,-15)],4.5,black,2)
cut(hubplate,cylinder('_hub_bore',7.3,16,(2,0,0),black,'X',80))
save('clutch-hub',[ring('ac.clutch_hub.open_spline_seat',7.3,16,13,1,steel),hubplate])
save('clutch-friction-disc',[ring('ac.clutch_hub.friction_annulus',30,49,3.5,0,black)])
save('clutch-strap',[block('ac.clutch_hub.spring_strap',(0,0,0),(2.2,31,9),steel,1.2)])
save('clutch-rivet',[cylinder('ac.clutch_hub.rivet_head',3.2,1.9,(0,0,0),steel,'X',40),cylinder('ac.clutch_hub.rivet_shank',1.8,4.0,(-2,0,0),steel,'X',40)])
save('clutch-shim',[ring('ac.clutch_shim.open_annulus',7.8,12,1.4,0,steel)])
# Body casting hollow axial path; open extended nose supports the clutch
# bearing, not the turning shaft (bore r8.5). Four photographed cast ears.
front=lathe('ac.front_housing.open_tapered_shell',[(8.5,9),(13,9),(13,-22),(25,-22),(28,-29),(40,-42),(54,-52),(58,-57),(58,-79),(46,-79),(46,-58),(34,-48),(8.5,-44)],cast,n=128,axis='X')
objs=[front,ring('ac.front_housing.stator_seat',14,32,7,-19,cast)]
for j in range(2):
 for side in [-1,1]:
  y=side*50;z=(-1 if j==0 else 1)*38
  o=cylinder('ac.front_housing.axial_mount_ear',12,13,(-65,y,z),cast,'X',80)
  cut(o,cylinder('_mount_bore',4.8,40,(-65,y,z),cast,'X',80));objs.append(o)
for j in range(8):
 a=2*pi*j/8
 ob=prism('ac.front_housing.cast_stiffening_web',[(24,-3),(25,3),(47,3),(47,-3)],16,cast,-47);ob.rotation_euler.x=a;objs.append(ob)
save('front-housing',objs)
# Open central chamber and rear cap with real lateral port openings.
barrel=ring('ac.chamber.open_cast_barrel',46,56,46,-102,cast)
bar=[barrel]
for j in range(4):
 a=pi/4+j*pi/2;rect=block('ac.chamber.cast_external_rib',(-102,54*cos(a),54*sin(a)),(42,9,6),cast,1.4);rect.rotation_euler.x=a;bar.append(rect)
save('chamber',bar)
rearwall=ring('ac.rear_cover.open_chamber_wall',46,57,15,-132.5,cast)
back=cylinder('ac.rear_cover.closed_end_plate',54,5,(-142.5,0,0),cast,'X',128)
ports=[rearwall,back]
# Positive/negative Z ports through wall; two external cast bosses.
for axis,r,centre,cpos in [('Z',9,(-132.5,0,58),(-132.5,0,54)),('Y',7,(-132.5,58,0),(-132.5,54,0))]:
 o=cylinder('ac.rear_cover.radial_port_boss',r+4,19,centre,cast,axis,80)
 cut(rearwall,cylinder('_radial_port_opening',r,34,cpos,cast,axis,80))
 cut(o,cylinder('_refrigerant_passage',r,45,cpos,cast,axis,80));ports.append(o)
# Four visible end-cap fastener recesses within the peripheral wall.
for j in range(4):
 a=pi/4+j*pi/2;y,z=49*cos(a),49*sin(a)
 cut(back,cylinder('_rear_cap_fastener_bore',3.4,18,(-143,y,z),cast,'X',56))
 cut(rearwall,cylinder('_rear_wall_blind_bore',3.1,13,(-138,y,z),cast,'X',56))
for y,z in [(50,38),(-50,38),(50,-38),(-50,-38)]:
 o=cylinder('ac.rear_cover.axial_mount_lug',11,15,(-132,y,z),cast,'X',80)
 cut(o,cylinder('_rear_mount_bore',4.8,35,(-132,y,z),cast,'X',80));ports.append(o)
save('rear-cover',ports)
save('housing-gasket',[ring('ac.compressor.peripheral_gasket',46,55,1,0,seal)])
save('shaft-seal',[lathe('ac.shaft_seal.two_lip_open_seal',[(7.4,-2.5),(11.3,-2.5),(11.8,-2),(11.8,2),(11.3,2.5),(7.4,2.5),(8.4,0)],seal,n=100,axis='X')])
# Representative scroll unit, not confirmed for all EXZ10 variants.
# Two true open Archimedean wraps, thickness 3.2 and pitch 14.45,
# opposite orientation and 1.4 mm illustrative orbit. Internal geometry
# intentionally diagrammatic, not pressure/clearance or service values.
def spiral(name,phase,start_x,end_x,cy,cz,m):
 n=420;vs=[];fs=[]
 for j in range(n+1):
  t=4.16*pi*j/n;r=7.8+2.30*t;a=t+phase
  dy=2.30*cos(a)-r*sin(a);dz=2.30*sin(a)+r*cos(a);L=sqrt(dy*dy+dz*dz)
  y=cy+r*cos(a);z=cz+r*sin(a);ny=-dz/L*1.6;nz=dy/L*1.6
  vs += [(start_x,y+ny,z+nz),(start_x,y-ny,z-nz),(end_x,y-ny,z-nz),(end_x,y+ny,z+nz)]
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 fs += [(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
 return mesh(name,vs,fs,m)
fixed=cylinder('ac.scroll.fixed_plate',44,5,(-121.5,0,0),al,'X',128)
cut(fixed,cylinder('_central_discharge_opening',4.4,16,(-121.5,0,0),al,'X',80))
save('fixed-scroll',[fixed,spiral('ac.scroll.fixed_open_wrap',0,-119,-97,0,0,al)])
mov=cylinder('ac.scroll.orbiting_plate',42,5,(-94.5,1.4,0),al,'X',128)
boss=ring('ac.scroll.eccentric_bearing_socket',12.6,20,9,-87.5,al,centre=(0,1.4,0))
save('orbiting-scroll',[mov,boss,spiral('ac.scroll.orbiting_open_wrap',pi,-119,-97,1.4,0,al)])
# Separate crank shaft has a coaxial neck, eccentric journal at rear.
shaft=[cylinder('ac.crankshaft.main_shaft',7.6,101,(-38.5,0,0),steel,'X',96),
 cylinder('ac.crankshaft.eccentric_pin',6.3,12,(-87.5,1.4,0),steel,'X',96),
 cylinder('ac.crankshaft.drive_end',7.3,12,(17,0,0),steel,'X',96)]
for component in (shaft[0],shaft[2]):cut(component,cylinder('_clutch_bolt_axial_bore',3.5,25,(15,0,0),steel,'X',64))
save('crankshaft',shaft)
weight=cylinder('ac.counterweight.eccentric_weight',23,9,(-77,0,0),steel,'X',96)
cut(weight,cylinder('_counterweight_shaft_opening',8,20,(-77,0,0),steel,'X',80))
cut(weight,block('_weight_relief',(-77,18,0),(22,24,58),steel,1))
save('counterweight',[weight])
save('needle-outer',[ring('ac.needle_bearing.outer_race',11.3,12.5,8,0,steel)])
save('needle-inner',[ring('ac.needle_bearing.inner_race',6.3,7.5,8,0,steel)])
nc=ring('ac.needle_bearing.windowed_cage',8.0,10.9,6.8,0,brass)
for j in range(12):
 a=2*pi*j/12;y,z=9.45*cos(a),9.45*sin(a)
 cut(nc,cylinder('_needle_window',1.12,14,(0,y,z),brass,'X',40))
save('needle-cage',[nc])
save('needle-roller',[cylinder('ac.needle_bearing.individual_roller',1.0,6.4,(0,0,0),steel,'X',64)])
# Anti-rotation key ring (representative scroll family geometry).
old=ring('ac.scroll.anti_rotation_ring',29,41,4,0,steel)
keys=[old]
for j in range(4):
 a=j*pi/2;o=block('ac.scroll.anti_rotation_key',(0,35*cos(a),35*sin(a)),(7,11,6),steel,.6);o.rotation_euler.x=a;keys.append(o)
save('anti-rotation-ring',keys)
save('discharge-valve',[block('ac.scroll.reed_discharge_valve',(0,0,0),(0.8,23,7),steel,.35)])
save('discharge-stop',[block('ac.scroll.reed_valve_stop',(0,0,0),(2.6,23,7),steel,.5)])
# Cast engine-side compressor bracket, three aligned compressor mounting
# bores and four separate engine-side holes. Installed vehicle position unknown.
bracket=prism('ac.mount.cast_bracket_outline',[(-58,-48),(-28,-47),(-27,-24),(35,-45),(55,-40),(55,-19),(25,-15),(45,47),(25,52),(6,24),(-31,23),(-39,47),(-62,47),(-54,15),(-102,27),(-109,-29),(-58,-27)],12,cast,-153)
mounts=[(-50,-38),(50,-38),(50,38)]
for y,z in mounts:cut(bracket,cylinder('_compressor_mount_bore',4.6,30,(-153,y,z),cast,'X',72))
for y,z in [(-96,-19),(-96,19),(-66,-19),(-66,19)]:
 cut(bracket,cylinder('_engine_bracket_bore',4.6,30,(-153,y,z),cast,'X',72))
# bosses for accurate 3 visible long-bolt holes, connected with triangular ribs
parts=[bracket]
for y,z in mounts:
 # Ribbed arms bridge the cast flange to each actual bored mounting boss.
 u=math.hypot(y,z);v=(-z/u*5,y/u*5);b=(y*.50,z*.50)
 parts.append(prism('ac.mount.cast_braced_arm',[(b[0]+v[0],b[1]+v[1]),(y*.90+v[0],z*.90+v[1]),(y*.90-v[0],z*.90-v[1]),(b[0]-v[0],b[1]-v[1])],10,cast,-153))
 o=ring('ac.mount.compressor_bored_boss',4.6,10,13,-152,cast,centre=(0,y,z))
 parts.append(o)
save('mount-bracket',parts)
def bolt(n,r,L,h,head,pitch=1.25):
 save(n,[cylinder(n+'.hex_head',h,head,(0,0,head/2),steel,verts=6),
 cylinder(n+'.shank',r,L,(0,0,-L/2),steel),
 helix(n+'.visual_thread',r,r+.33,-L+.2,-L+min(20,L-1),pitch,steel)])
bolt('bolt-clutch',3.6,18,6.5,5);bolt('bolt-compressor',3.7,104,6.8,6);bolt('bolt-bracket',3.7,24,6.8,5)
# Internal bolts without verified OEM number, shown as representative parts.
bolt('bolt-case',3.0,16,5.6,4,1.0);bolt('bolt-reed',1.6,7,3.0,2.5,.7)
print('EXZ10_AC_COMPRESSOR_COMPONENTS_GENERATED',flush=True)
