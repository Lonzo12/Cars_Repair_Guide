"""Original educational EXZ10 5E-FE short block geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('SHORTBLOCK_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# EXZ10 5E-FE inline four. Nominal bore 74 mm and stroke 87 mm are
# corroborated in service literature. All other dimensions and internal
# shape estimates are visual, NOT machining or repair specifications.
# Coordinates: X runs along crank centre, Z vertical Blender => Y glTF.
# Crank axis Z=0; deck Z=204; nominal cylinder spacing is a visual estimate.
cast=mat('Grey cast iron cylinder block',(.30,.32,.34),.58,.5)
mach=mat('Machined cast iron deck',(.48,.5,.52),.78,.3)
alloy=mat('Cast aluminium piston',(.59,.61,.62),.69,.33)
steel=mat('Forged crank steel',(.35,.37,.40),.85,.34)
polished=mat('Polished bearing journal',(.67,.70,.71),.9,.21)
bronze=mat('Bronze thrust/bearing',(.63,.47,.27),.78,.38)
black=mat('Dark iron liner',(.17,.18,.20),.63,.45)
seal=mat('Oil-resistant seal',(.03,.033,.036),.05,.65)
zinc=mat('Plated small fastener',(.52,.54,.56),.8,.32)
stations=[-132,-44,44,132]
def unite(o,c):
 bpy.context.view_layer.objects.active=o
 b=o.modifiers.new('Joined casting','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT'
 bpy.ops.object.modifier_apply(modifier=b.name)
 bpy.data.objects.remove(c,do_unlink=True)
# True drilled cylinders in deck, hollow lower case with webs and lateral
# freeze plug recesses. Visual compartments, not water-jacket simulation.
body=block('shortblock.casting.upper_iron_block',(0,0,116),(377,186,176),cast,9)
skirt=block('_lower_skirt',(0,0,9),(389,214,76),cast,7)
unite(body,skirt)
cavity=block('_crankcase_opening',(0,0,-6),(358,184,84),cast,8)
cut(body,cavity)
for x in stations:cut(body,cylinder('_nominal_74mm_bore',37,196,(x,0,112),cast,verts=104))
# Deck rim visually machined and 4 actual 74mm holes.
deck=block('shortblock.machined_deck',(0,0,203.5),(376,184,2.5),mach,5)
for x in stations:cut(deck,cylinder('_deck_bore',37,10,(x,0,203.5),mach,verts=104))
for x in [-174,-88,0,88,174]:
 for y in [-61,61]:
  cut(body,cylinder('_head_bolt_hole',5.4,45,(x,y,197),cast,verts=48));cut(deck,cylinder('_head_deck_hole',5.4,10,(x,y,203.5),mach,verts=48))
for x in [-158,-106,-69,-20,20,69,106,158]:
 for y in [-47,47]:cut(deck,cylinder('_deck_coolant_port_visual',3.7,9,(x,y,203.5),mach,verts=40))
# end journal opening into the underside cavity; no exact seal counterbore.
cut(body,cylinder('_crank_axis_end_openings',29,420,(0,0,0),cast,axis='X',verts=104))
objs=[body,deck]
for x in [-176,-88,0,88,176]:
 web=block('shortblock.cast_main_bearing_saddle',(x,0,25),(25,173,50),cast,3)
 cut(web,cylinder('_main_bearing_upper_arc',27,34,(x,0,0),cast,axis='X',verts=96))
 for y in [-37,37]:
  cut(web,cylinder('_main_cap_bolt_bore',5,60,(x,y,21),cast,verts=64))
 objs.append(web)
# Oil-pan flange ribs and raised cast bosses. Core plug recesses at the
# side shown on reference diagram, actual count/positions unmeasured.
for y in [-99,99]:
 for x in [-176,-88,0,88,176]:
  rib=block('shortblock.cast_reinforcing_rib',(x,y,90),(13,15,153),cast,2)
  objs.append(rib)
 for x,plug_r in [(-88,12.5),(0,15),(88,17.5)]:
  # shallow circular pocket cut normal to side; no claim of water passages.
  cut(body,cylinder('_core_plug_recess',plug_r,12,(x,y*.94,114),cast,axis='Y',verts=72))
  objs.append(lathe('shortblock.core_plug_rim',[(plug_r,-2),(plug_r+3.5,-2),(plug_r+3.5,2),(plug_r,2)],mach,n=72,centre=(x,y*.94,114),axis='Y'))
 for x in [-172,-86,0,86,172]:
  objs.append(block('shortblock.oil_pan_flange_mount_boss',(x,y,-26),(26,22,9),cast,2))
group('toyota_5efe_cylinder_block_11401_19599',objs,'shortblock-cylinder-block.glb')
print('SHORTBLOCK_CASTING_GENERATED')

# Main cap is a physical, non-separately numbered component of the block
# assembly. True semicircular bearing saddle and vertical bolt clearances.
cap=block('shortblock.main_cap.lower_cast_body',(0,0,-17),(25,92,34),cast,4)
cut(cap,cylinder('_main_cap_open_saddle',27,34,(0,0,0),cast,axis='X',verts=96))
for y in [-37,37]:cut(cap,cylinder('_main_cap_bolt_bore',5.3,49,(0,y,-17),cast,verts=64))
capface=[]
for y in [-37,37]:
 flat=block('shortblock.main_cap.machined_joint_face',(0,y,-.6),(24,16,1.2),mach,1)
 cut(flat,cylinder('_joint_face_bore',5.3,9,(0,y,0),mach,verts=48));capface.append(flat)
group('main_bearing_cap_subcomponent',[cap]+capface,'shortblock-main-cap.glb')
# Half-shell bearings with actual split (not a closed washer); axial X.
def half_shell(name,ri,ro,length,upper=True,m=bronze,oil_hole=False):
 vs=[];faces=[];n=70
 a0=0 if upper else pi
 for x,r in [(-length/2,ri),(-length/2,ro),(length/2,ro),(length/2,ri)]:
  for k in range(n+1):
   a=a0+pi*k/n;vs.append((x,r*cos(a),r*sin(a)))
 N=n+1
 for k in range(4):
  for j in range(n):faces.append((k*N+j,k*N+j+1,((k+1)%4)*N+j+1,((k+1)%4)*N+j))
 faces.extend([(0,N,2*N,3*N),(n,3*N+n,2*N+n,N+n)])
 o=mesh(name,vs,faces,m)
 if oil_hole:cut(o,cylinder('_bearing_lubrication_opening',2.3,8,(0,0,(ri+ro)/2),m,verts=48))
 return o
group('main_bearing_upper_11701_11012_01',[half_shell('shortblock.main_bearing.upper_shell',25,26.9,23,True,bronze,True)],'shortblock-main-bearing-upper.glb')
group('main_bearing_lower_11701_11012_01',[half_shell('shortblock.main_bearing.lower_shell',25,26.9,23,False,bronze)],'shortblock-main-bearing-lower.glb')
group('connecting_rod_bearing_upper_13041_11010_01',[half_shell('shortblock.rod_bearing.upper_shell',21.5,23,21,True,bronze)],'shortblock-rod-bearing-upper.glb')
group('connecting_rod_bearing_lower_13041_11010_01',[half_shell('shortblock.rod_bearing.lower_shell',21.5,23,21,False,bronze)],'shortblock-rod-bearing-lower.glb')
thrust=half_shell('shortblock.thrust_washer.half_open_crescent',25.3,36,2.7,True,bronze)
# illustrative shallow face grooves represented as narrow radial recesses.
for a in [.65,1.6,2.45]:
 y,z=30*cos(a),30*sin(a)
 groove=block('_thrust_face_oil_groove',(1.25,y,z),(1,13,1.3),bronze,0)
 groove.rotation_euler.x=a
 cut(thrust,groove)
group('crankshaft_thrust_washer_11011_11010',[thrust],'shortblock-thrust-washer.glb')

# Inline-four crankshaft. Five coaxial main journals, four offset crankpins,
# two counterweight webs per throw. Nominal stroke 87 mm sets 43.5 mm
# radial offset; proportions of web, fillet and journal width visual estimates.
# X positive towards accessory pulley, piston phase 1/4 up 2/3 down.
def web(name,x,sign):
 # Smooth tapered web silhouette around main hub, crankpin and counterweight.
 pts=[(-23,-49),(-33,-36),(-35,-20),(-28,-3),(-26,20),(-25,42),(-16,60),(0,65),(16,60),(25,42),(26,20),(28,-3),(35,-20),(33,-36),(23,-49)]
 vs=[(x+dx,y,z*sign) for dx in [-12,12] for y,z in pts]
 N=len(pts);faces=[tuple(range(N-1,-1,-1)),tuple(range(N,N*2))]
 for j in range(N):faces.append((j,(j+1)%N,(j+1)%N+N,j+N))
 o=mesh(name,vs,faces,steel,False)
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Forged edge radius','BEVEL');b.width=.002;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
crank=[]
for x in [-176,-88,0,88,176]:
 crank.append(cylinder('shortblock.crank.main_journal',25,24,(x,0,0),polished,axis='X',verts=96))
for i,x in enumerate(stations):
 sign=1 if i in [0,3] else -1;z=43.5*sign
 crank.append(cylinder('shortblock.crank.crankpin',21.5,24,(x,0,z),polished,axis='X',verts=96))
 for dx in [-21,21]:crank.append(web('shortblock.crank.forged_counterweight',x+dx,sign))
# Front snout and rear flange, with a ring of actual bolt holes at rear.
crank.append(lathe('shortblock.crank.front_snout',[(.1,-3),(25,-3),(25,8),(17.5,10),(17.5,25),(14,27),(14,77),(.1,77)],polished,n=96,centre=(188,0,0),axis='X'))
flange=cylinder('shortblock.crank.rear_bolted_flange',46,15,(-197,0,0),steel,axis='X',verts=104)
for i in range(6):
 a=2*pi*i/6
 cut(flange,cylinder('_flywheel_mount_hole',4,25,(-197,31*cos(a),31*sin(a)),steel,axis='X',verts=48))
crank.append(flange)
crank.append(cylinder('shortblock.crank.rear_seal_journal',40,7,(-187,0,0),polished,axis='X',verts=104))
crank.append(cylinder('shortblock.crank.rear_central_spigot',12,17,(-207,0,0),polished,axis='X',verts=64))
group('toyota_crankshaft_13401_11040',crank,'shortblock-crankshaft.glb')
# Connecting rod body with an open split big end and small-end pin bore.
rod=block('shortblock.rod.forged_upper_big_end',(0,0,15),(22,67,30),steel,5)
cut(rod,cylinder('_rod_big_open_eye',23,30,(0,0,0),steel,axis='X',verts=96))
for y in [-28,28]:cut(rod,cylinder('_rod_bolt_channel',4.3,42,(0,y,15),steel,verts=56))
beam=block('shortblock.rod.forged_I_section_shank',(0,0,76),(17,25,103),steel,4)
# two deep side pockets create the characteristic I-section instead of flat bars.
for x in [-9,9]:cut(beam,block('_i_beam_recess',(x,0,76),(8,15,86),steel,3))
small=lathe('shortblock.rod.small_end_pin_eye',[(9.1,-10.5),(14.5,-10.5),(14.5,10.5),(9.1,10.5)],steel,n=96,centre=(0,0,130.5),axis='X')
group('connecting_rod_body_13201_19088',[rod,beam,small],'shortblock-connecting-rod.glb')
rod_cap=block('shortblock.rod.lower_cap',(0,0,-15),(22,67,30),steel,4)
cut(rod_cap,cylinder('_rod_cap_open_eye',23,30,(0,0,0),steel,axis='X',verts=96))
for y in [-28,28]:cut(rod_cap,cylinder('_rod_cap_bolt_channel',4.3,42,(0,y,-15),steel,verts=56))
group('connecting_rod_cap_subcomponent',[rod_cap],'shortblock-rod-cap.glb')

# Piston crown + thin skirt shell + pin bosses; origin at wrist-pin axis.
# Nominal visual bore envelope 74 mm, crown flat with shallow valve reliefs.
piston_profile=[(0.1,30),(34.7,30),(36.8,28.8),(36.95,27.8),(36.95,24),(35.5,24),(35.5,22.6),(36.95,22.6),(36.95,19),(35.5,19),(35.5,17.6),(36.95,17.6),(36.95,14),(35.1,14),(35.1,11),(36.85,11),(36.85,-23),(35,-29),(32,-29),(32,-23),(32,20),(27,25),(0.1,25)]
pist=lathe('shortblock.piston.open_skirt_and_ring_grooves',piston_profile,alloy,n=128)
# Close the lathe centre without filling the skirt.
unite(pist,cylinder('_crown_solid_center',.7,5,(0,0,27.5),alloy,verts=40))
# paired real pin holes through cylindrical skirts and thick bosses.
cut(pist,cylinder('_wrist_pin_cross_bore',9.1,85,(0,0,0),alloy,axis='X',verts=96))
for y in [-36,36]:
 cut(pist,block('_piston_skirt_side_relief',(0,y,-23),(31,13,14),alloy,4))
for x in [-12,12]:
 for y in [-13,13]:
  # shallow pocket visual only, not a valve clearance specification.
  cut(pist,cylinder('_valve_relief_visual',10,2.6,(x,y,30),alloy,verts=72))
pistons=[pist]
for x in [-25,25]:
 pistons.append(lathe('shortblock.piston.reinforced_wrist_pin_boss',[(9.1,-9),(16,-9),(17,0),(16,9),(9.1,9)],alloy,n=96,centre=(x,0,0),axis='X'))
group('piston_13101_11121_01',pistons,'shortblock-piston.glb')
group('piston_wrist_pin_subcomponent',[lathe('shortblock.wrist_pin.open_hollow_steel',[(5.8,-29),(9,-29),(9,29),(5.8,29)],polished,n=96,axis='X')],'shortblock-piston-pin.glb')
def split_ring(name,ro,ri,height,m,gap=.13):
 vs=[];faces=[];N=109
 for r,z in [(ri,-height/2),(ro,-height/2),(ro,height/2),(ri,height/2)]:
  for j in range(N):
   a=gap/2+(2*pi-gap)*j/(N-1);vs.append((r*cos(a),r*sin(a),z))
 for k in range(4):
  for j in range(N-1):faces.append((k*N+j,k*N+j+1,((k+1)%4)*N+j+1,((k+1)%4)*N+j))
 faces.extend([(0,N,2*N,3*N),(N-1,4*N-1,3*N-1,2*N-1)])
 return mesh(name,vs,faces,m)
group('piston_ring_set_top_compression',[split_ring('shortblock.ring.top_compression_split',36.99,35.4,1.2,steel)],'shortblock-piston-ring-top.glb')
group('piston_ring_set_second_compression',[split_ring('shortblock.ring.second_compression_split',36.99,35.4,1.2,black)],'shortblock-piston-ring-second.glb')
group('piston_ring_set_oil_rail',[split_ring('shortblock.ring.oil_rail_split',36.99,35.1,.6,polished)],'shortblock-oil-ring-rail.glb')
pts=[]
for i in range(360):
 a=.075+(2*pi-.15)*i/359;pts.append((35.8*cos(a),35.8*sin(a),.85*sin(54*a)))
group('piston_oil_ring_expander',[path('shortblock.ring.waved_oil_expander',pts,.43,steel)],'shortblock-oil-ring-expander.glb')
print('SHORTBLOCK_ROTATING_COMPONENTS_GENERATED')

# The timing and accessory crank pulleys use the same X-axis datum.
# Grooves and tooth count visually interpreted from EPC, not belt selection.
def timing_gear(name,teeth,r0,r1,width,m,bore):
 v=[];f=[];n=teeth*6;rr=[r0,r0,r1,r1,r0,r0]
 for x in [-width/2,width/2]:
  for k in range(n):
   a=2*pi*k/n;r=rr[k%6];v.append((x,r*cos(a),r*sin(a)))
 for i in range(n):f.append((i,(i+1)%n,(i+1)%n+n,i+n))
 f.extend([tuple(range(n-1,-1,-1)),tuple(range(n,n*2))])
 o=mesh(name,v,f,m,False);cut(o,cylinder('_timing_gear_bore',bore,width+8,(0,0,0),m,axis='X',verts=96));return o
tg=timing_gear('shortblock.crank_timing_pulley.visual_teeth',20,24,28,27,steel,14.2)
cut(tg,block('_timing_pulley_keyway',(0,14,0),(35,5.2,5.5),steel))
group('crankshaft_timing_pulley_13521_11030',[tg],'shortblock-crank-timing-pulley.glb')
group('crankshaft_timing_guide_13566_11020',[lathe('shortblock.timing_guide.open_rim_plate',[(14.2,-1.2),(28,-1.2),(31,-2.5),(32,-1),(31,.3),(28,1.2),(14.2,1.2)],steel,n=104,axis='X')],'shortblock-crank-timing-guide.glb')
key=block('shortblock.crank.segment_key',(0,0,0),(13,5,4.5),steel,1)
group('crankshaft_key_90280_05005',[key],'shortblock-crank-key.glb')
# Damper pulley: stepped hub, rubber interface, actual external belt grooves.
pulley=[lathe('shortblock.crank_pulley.machined_hub',[(14.2,-15),(31,-15),(33,-12),(33,12),(30,15),(14.2,15)],steel,n=112,axis='X'),
lathe('shortblock.crank_pulley.rubber_damper_ring',[(30,-11),(37,-11),(37,11),(30,11)],seal,n=112,axis='X')]
profile=[(36,-14),(52,-14),(56,-11),(56,-7.12)]
for i in range(4):
 x=-7.12+i*3.56
 profile.extend([(56,x+.35),(53,x+1.05),(53,x+2.51),(56,x+3.21),(56,x+3.56)])
profile.extend([(56,11),(52,14),(36,14)])
pulley.append(lathe('shortblock.crank_pulley.visual_poly_v_track',profile,steel,n=128,axis='X'))
for i in range(4):
 a=2*pi*i/4;y,z=29*cos(a),29*sin(a)
 # actual holes in machined hub beyond bore, count/position visual.
 cut(pulley[0],cylinder('_pulley_mount_bore',4.2,39,(0,y,z),steel,axis='X',verts=56))
group('crankshaft_pulley_13470_11030',pulley,'shortblock-crank-pulley.glb')
import sys
sys.path.insert(0,str(P))
from secondary_drive_datum import secondary_profile
second=[lathe('shortblock.crank_pulley2.open_four_pk_cup',secondary_profile(),steel,n=128,axis='X')]
for i in range(4):
 a=2*pi*i/4;y,z=29*cos(a),29*sin(a)
 cut(second[0],cylinder('_secondary_pulley_bore',4.2,40,(0,y,z),steel,axis='X',verts=56))
group('crankshaft_secondary_pulley_44319_10011',second,'shortblock-crank-pulley-secondary.glb')
# Radial lip seals and rear carrier. Visual lip cross sections and mount holes;
# no verified tolerances or installation advice.
frontseal=lathe('shortblock.front_crank_seal.double_lip',[(17.5,-4),(25,-4),(26,-3),(26,3),(25,4),(17.5,4),(19,2),(18,0)],seal,n=104,axis='X')
group('front_crankshaft_oil_seal_90311_35040',[frontseal],'shortblock-front-crank-seal.glb')
rearseal=lathe('shortblock.rear_crank_seal.double_lip',[(40,-5),(49,-5),(51,-3.8),(51,3.8),(49,5),(40,5),(41.7,2),(40.8,-.2)],seal,n=128,axis='X')
group('rear_crankshaft_oil_seal_90311_80012',[rearseal],'shortblock-rear-crank-seal.glb')
carrier=lathe('shortblock.rear_seal_retainer.open_cast_ring',[(51,-5),(63,-5),(65,-3),(65,3),(63,5),(51,5)],alloy,n=112,axis='X')
for i in range(6):
 a=i*2*pi/6;y,z=58*cos(a),58*sin(a);cut(carrier,cylinder('_rear_seal_carrier_fastener_aperture',3.1,16,(0,y,z),alloy,axis='X',verts=48))
group('rear_oil_seal_retainer_11381_10021',[carrier],'shortblock-rear-seal-retainer.glb')
# Individual cup-style freeze plugs, variant diameters purely illustrative.
def cupplug(root,file,r):
 p=lathe(root+'.pressed_cup_shallow',[(.08,-3),(r-1,-3),(r,-2),(r,3),(r-1.2,3),(r-1.2,-.9),(.08,-.9)],zinc,n=80,axis='Y')
 group(root,[p],file)
cupplug('core_plug_no1_96411_62500','shortblock-core-plug-1.glb',12.5)
cupplug('core_plug_no2_96411_63000','shortblock-core-plug-2.glb',15)
cupplug('core_plug_no3_96411_63500','shortblock-core-plug-3.glb',17.5)
def pin(root,file,r,length,sleeve=False):
 if sleeve:o=lathe(root+'.ring_dowel_open_bore',[(r-1.1,-length/2),(r,-length/2),(r,length/2),(r-1.1,length/2)],zinc,n=80,axis='X')
 else:o=lathe(root+'.straight_pin',[(.05,-length/2),(r-.3,-length/2),(r,-length/2+.4),(r,length/2-.4),(r-.3,length/2),(.05,length/2)],zinc,n=64,axis='X')
 group(root,[o],file)
pin('locating_pin_90250_06068','shortblock-dowel-small.glb',3,11)
pin('locating_pin_90250_10017','shortblock-dowel-large.glb',5,20)
pin('locating_ring_dowel_90253_15003','shortblock-dowel-ring-large.glb',7.5,12,True)
pin('locating_ring_dowel_90253_12001','shortblock-dowel-ring-small.glb',6,10,True)
# Water drain cock as depicted. True spout hole, no pressure simulation.
cock=[lathe('shortblock.water_drain_cock.through_body',[(2.5,-13),(6,-13),(6,-5),(8,-4),(8,4),(4.8,4),(4.8,11),(2.5,11)],zinc,n=80),
lathe('shortblock.water_drain_cock.spout',[(2,-3),(4,-3),(4,13),(2,13)],bronze,n=64,centre=(8,0,0),axis='X'),
cylinder('shortblock.water_drain_cock.hex_head',8,4,(0,0,11),zinc,verts=6)]
group('cylinder_block_water_drain_cock_90345_52001',cock,'shortblock-water-drain-cock.glb')
group('dipstick_guide_o_ring_96721_19010',[path('shortblock.dipstick_guide.o_ring',[(6.8*cos(2*pi*j/100),6.8*sin(2*pi*j/100),0) for j in range(100)],1,seal,True)],'shortblock-dipstick-guide-oring.glb')
# Repeated fastening hardware: threads have relief, but not exact fit or length.
def bolt(root,file,r,length,head,thread,w=4,washer=False):
 objs=[cylinder(root+'.hex_head',head,w,(0,0,w/2),zinc,verts=6),cylinder(root+'.shank',r,length,(0,0,-length/2),steel,verts=64)]
 objs.append(helix(root+'.threads_visual',r,r+.4,-length+.8,-length+thread,1.2,steel))
 if washer:objs.append(lathe(root+'.washer',[(r+.4,-.7),(head+1,-.7),(head+1,.8),(r+.4,.8)],zinc,n=64))
 group(root,objs,file)
bolt('main_cap_bolt_90105_10007','shortblock-main-cap-bolt.glb',4.7,59,8.5,26,6,True)
bolt('connecting_rod_bolt_13265_10022','shortblock-rod-bolt.glb',3.8,64,5.8,18,4)
bolt('crankshaft_pulley_bolt_90105_12051','shortblock-crank-pulley-bolt.glb',5.7,42,10,35,7,True)
bolt('crankshaft_secondary_pulley_bolt_91611_60820','shortblock-secondary-pulley-bolt.glb',3.8,20,6.4,15,4,True)
bolt('oil_pan_fastener_90119_06719','shortblock-oil-pan-bolt.glb',2.8,18,5.4,14,3.5,True)
stud=[cylinder('shortblock.oil_pan_stud.shank',2.8,33,(0,0,0),steel,verts=48),helix('shortblock.oil_pan_stud.lower_thread',2.8,3.2,-15,-5,1,steel),helix('shortblock.oil_pan_stud.upper_thread',2.8,3.2,5,15,1,steel)]
group('oil_pan_stud_90116_06151',stud,'shortblock-oil-pan-stud.glb')
def nut(root,file,ri,hexr,w):
 o=cylinder(root+'.open_hex',hexr,w,(0,0,0),zinc,verts=6);cut(o,cylinder('_nut_bore',ri,w+5,(0,0,0),zinc,verts=64));group(root,[o],file)
nut('connecting_rod_nut_90179_08014','shortblock-rod-nut.glb',4.1,6.8,6)
nut('oil_pan_nut_90179_06106','shortblock-oil-pan-nut.glb',3.2,5.8,5)
print('SHORTBLOCK_ALL_COMPONENTS_GENERATED')
