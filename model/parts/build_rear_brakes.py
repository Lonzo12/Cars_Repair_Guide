"""Original educational EXZ10 rear drum brake hardware and wheel cylinder."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from rear_hub_datum import *
OUT=Path(os.environ.get('REAR_BRAKE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('REAR_BRAKE_ONLY','').split(',')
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




paint=mat('Black e-coated backing plate steel',(.085,.095,.105),.68,.45)
cast=mat('Cast grey wheel cylinder',(.39,.41,.43),.75,.38)
hard=mat('Machined brake hardware steel',(.52,.56,.59),.86,.3)
zinc=mat('Plated brake mounting hardware',(.63,.65,.66),.8,.33)
fric=mat('Dark brown friction lining',(.24,.17,.105),.05,.78)
rub=mat('Moulded brake cylinder rubber',(.025,.029,.033),.015,.7)
spring_m=mat('Blue-black spring steel',(.21,.24,.28),.8,.36)
brass=mat('Gold-tinted plated adjuster',(.59,.45,.22),.76,.39)
def save(n,objs):return group('rear_brake_'+n.replace('-','_')+'_physical',objs,'rear-brake-'+n+'.glb')
def cyl(n,r,d,p,m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m,axis='X',centre=(0,0,0)):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=96,axis=axis,centre=centre)
def xplate(n,pts,xlo,xhi,m):
 N=len(pts);vs=[(x,y,z) for x in (xlo,xhi) for y,z in pts]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 o=mesh(n,vs,fs,m,False);return o
def sector_x(n,r0,r1,x0,x1,a0,a1,m,N=80):
 pts=[(r1*cos(a0+(a1-a0)*j/N),r1*sin(a0+(a1-a0)*j/N)) for j in range(N+1)]
 pts += [(r0*cos(a0+(a1-a0)*j/N),r0*sin(a0+(a1-a0)*j/N)) for j in range(N,-1,-1)]
 return xplate(n,pts,x0,x1,m)
def rounded_prism(n,pts,x0,x1,m):
 o=xplate(n,pts,x0,x1,m);bpy.context.view_layer.objects.active=o
 b=o.modifiers.new('Pressed edge radius','BEVEL');b.width=.7*S;b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name);return o
# Backing shield is handed because of plug/cable and cylinder-bracket details.
# Hub local X outward; axial plate at root, outer lip recessed behind drum.
for side,sg in [('rh',1),('lh',-1)]:
 plate=lathe('rear_brake.'+side+'.integral_pressed_backing_shield',[(22.5,.65),(60,.65),(78,2.8),(94,-1.5),(102,-2.5),(106,-2.5),(107.2,-1.2),(107.2,.05),(104.5,.1),(101,0),(94,.4),(78,4.8),(60,2.65),(22.5,2.65)],paint,n=160,axis='X')
 for y in (-34,34):
  for z in (-36,36):cut(plate,cyl('_beam_mount_bolt_bore',5.4,22,(0,y,z),hard,'X',56))
 # Axial clearance holes for the cylinder fluid/bleeder bosses, two screws.
 for y in (-18,18):cut(plate,cyl('_wheel_cylinder_mount_bore',3.3,20,(0,y,76),hard,'X',48))
 cut(plate,block('_cylinder_central_port_clearance',(0,0,76),(22,29,18),hard,2))
 for y in (-79,79):cut(plate,cyl('_shoe_hold_down_pin_bore',2.9,18,(0,y,0),hard,'X',48))
 for y,z,ry,rz in [(sg*62,54,15,8),(-sg*72,-45,13,8)]:
  cut(plate,block('_adjust_inspection_opening',(0,y,z),(14,ry,rz),hard,2))
 # Approximate separate parking cable entry below the backing mount; not a measured OEM hole.
 cut(plate,cyl('_parking_cable_entry_bore',4.5,18,(0,-sg*44,-65),hard,'X',48))
 # Central upper support, lower shoe anchor and pressed guide pads; welded
 # / pressed integral features within one backing plate asset.
 anchor=rounded_prism('rear_brake.'+side+'.integral_lower_shoe_anchor',[(-30,-80),(-18,-91),(18,-91),(30,-80),(20,-70),(-20,-70)],1,8,paint)
 pad=[]
 for y,z in [(-64,46),(64,46),(-79,0),(79,0),(-65,-45),(65,-45)]:
  # Hold-down pin hole in two central contact ledges.
  o=block('rear_brake.'+side+'.integral_shoe_guide_pad',(2.5,y,z),(4,12,10),paint,.7)
  if z==0:cut(o,cyl('_pad_pin_opening',2.9,15,(2.5,y,z),hard,'X',40))
  pad.append(o)
 save('backing-'+side,[plate,anchor,*pad])
# Rubber inspection plugs (two distinct catalog codes, snap lip).
for n,w,h in [('inspection-plug',14,8),('adjuster-plug',16,9)]:
 save(n,[block(n+'.moulded_retention_lip',(0,0,0),(3.5,w+4,h+4),rub,1.5),block(n+'.integral_snap_insert',(2,0,0),(3,w,h),rub,1)])
# Each shoe is one bonded service component, with web, rim and lining
# represented as different integral mesh/material regions. Original
# educational outer radius ~99.5 within the known 200-mm friction bore.
for n,sg in [('shoe-front',1),('shoe-rear',-1)]:
 mid=0 if sg>0 else pi
 a0=mid-math.radians(66);a1=mid+math.radians(66);L0=mid-math.radians(55);L1=mid+math.radians(56 if sg>0 else 60)
 rim=sector_x(n+'.integral_rolled_steel_rim',92.5,95.5,5.2,39,a0,a1,paint,100)
 lining=sector_x(n+'.bonded_friction_lining',95.5,99.5,5.6,38.6,L0,L1,fric,100)
 # Scalloped inner web: thinner radial midsection and reinforced ends.
 pts=[]
 for k in range(81):
  t=k/80;a=a0+(a1-a0)*t;pts.append((93*cos(a),93*sin(a)))
 for k in reversed(range(81)):
  t=k/80;a=a0+(a1-a0)*t;r=70.5+4.7*sin(pi*t)**2;pts.append((r*cos(a),r*sin(a)))
 web=rounded_prism(n+'.integral_curved_web',pts,18,21,paint)
 cut(web,cyl('_hold_down_pin_opening',3.0,18,(19.5,sg*79,0),hard,'X',56))
 for z in (-62,47):cut(web,cyl('_spring_lever_anchor_hole',3.0,18,(19.5,sg*(53 if z==-62 else 65),z),hard,'X',48))
 cut(web,cyl('_parking_lever_through_pivot',4.1,18,(19.5,sg*54,62),hard,'X',56))
 cut(web,cyl('_adjust_lever_through_pivot',3.9,18,(19.5,sg*55,51),hard,'X',56))
 # Reinforced shoe upper and lower end tabs join cylinder/anchor.
 tabs=[]
 for z,y in [(75,34),(-76,32)]:
  t=rounded_prism(n+'.integral_end_tongue',[(sg*(y-6),z-4),(sg*(y+16),z-3),(sg*(y+16),z+6),(sg*(y-6),z+5)],18,21,paint);tabs.append(t)
 post=cyl(n+'.integral_adjuster_lever_pivot',3.6,9,(23,sg*55,51),hard,'X',48)
 save(n,[rim,lining,web,*tabs,post])
# Wheel cylinder body is a physical part of side-specific catalog assembly.
# Bore nominal 17.46/17.5mm from supplier analogues; axial ports, piston
# shapes and material selection are illustrative and not service specs.
for side,sg in [('lh',-1),('rh',1)]:
 body=lathe('rear_cylinder.'+side+'.open_honed_bore',[(8.76,-27),(12.5,-27),(13.7,-23),(13.7,23),(12.5,27),(8.76,27)],cast,n=112,axis='Y')
 flange=block('rear_cylinder.'+side+'.integral_mount_plate',(-11,0,0),(6,54,22),cast,2)
 for y in (-18,18):cut(flange,cyl('_mount_screw_bore',3.2,18,(-11,y,0),hard,'X'))
 # Two real local ports on inboard side, distinct pressure and bleeding.
 for y,z,n in [(sg*6,0,'fluid'),(-sg*6,7,'bleed')]:
  boss=cyl('rear_cylinder.'+side+'.integral_'+n+'_boss',6,11,(-14,y,z),cast,'X',64)
  bore=cyl('_open_'+n+'_boss',3.6 if n=='fluid' else 2.0,18,(-14,y,z),hard,'X',48);cut(boss,bore)
  cut(body,cyl('_open_'+n+'_cylinder_channel',2.0,24,(-9,y,z),hard,'X',48))
  cut(flange,cyl('_open_'+n+'_flange_channel',2.0,22,(-11,y,z),hard,'X',48))
  if n=='fluid':objs=[body,flange,boss]
  else:objs.append(boss)
 save('cylinder-'+side,objs)
# Piston local Blender Y outward, cup seal separate, both sides mirrored.
piston=lathe('rear_cylinder.stepped_actuating_piston',[(.05,-7),(6.8,-7),(8.58,-4),(8.58,5),(6.5,9),(5.8,12),(.05,12)],hard,n=96,axis='Y')
cut(piston,block('_shoe_web_open_slot',(0,11,0),(3.8,8,13),hard,1))
save('piston',[piston])
save('piston-cup',[lathe('rear_cylinder.open_elastomer_piston_cup',[(3.0,-3),(8.5,-3),(8.75,-1),(8.75,2),(6.7,3),(5.2,2),(3,1)],rub,n=96,axis='Y')])
save('dust-boot',[lathe('rear_cylinder.open_concertina_boot',[(7.0,-6),(12.6,-6),(13.8,-3),(12.9,0),(13.3,3),(10.0,6),(7.0,6),(7.0,3),(8.2,2),(10.2,0),(10,-3),(7,-3)],rub,n=96,axis='Y')])
# Coils with truly helical wire. Local axial Y or Z; spring length/turn
# counts illustrative, not calibrated spring specifications.
def coil(n,length,R,wire,turns,axis='Y',hooks=False,m=spring_m):
 pts=[];end=length/2;core=end-(10 if hooks else 0)
 for j in range(361):
  t=j/360;a=t*2*pi*turns;u=-core+2*core*t
  pts.append((R*cos(a),u,R*sin(a)) if axis=='Y' else (R*cos(a),R*sin(a),u))
 if hooks:
  pts=[(0,-end,0),(R*.8,-end+3,0),(R,-core-3,0)]+pts+[(R,core+3,0),(-R*.5,end-3,0),(0,end,0)]
 return path(n,pts,wire,m)
save('cylinder-spring',[coil('rear_cylinder.individual_compression_spring',31,4.6,.7,9)])
# Threaded bleeder with open through bore and angled cross port.
bled=lathe('rear_cylinder.bleeder_hollow_body',[(1.15,-12),(2.6,-12),(3.5,-8),(3.5,0),(4.3,2),(3.2,5),(2.4,9),(1.15,9)],zinc,n=80,axis='X')
cut(bled,cyl('_bleeder_radial_opening',1.0,9,(-8,0,0),hard,'Y',40))
nut=cyl('rear_cylinder.bleeder_integral_hex',5.2,5,(0,0,0),zinc,'X',6);cut(nut,cyl('_bleeder_hex_lumen',1.15,12,(0,0,0),hard,'X'))
save('bleeder',[bled,nut])
save('bleeder-cap',[lathe('rear_cylinder.bleeder_protective_closed_cap',[(2.6,-5),(4.4,-5),(4.8,1),(4,5),(.05,6),(.05,4),(2.6,3)],rub,n=80,axis='X'),cyl('rear_cylinder.cap_integral_closed_tip',.9,2,(5,0,0),rub,'X',32)])
# Small pressure cylinder and backing plate attachment bolts.
def bolt(n,r,L):
 o=[cyl(n+'.shank',r*.83,L,(0,0,-L/2),zinc),cyl(n+'.flange_washer',r*1.8,2,(0,0,1),zinc),cyl(n+'.hex_head',r*1.6,5,(0,0,3.5),zinc,N=6),helix(n+'.visual_thread',r*.83,r,-L+.5,-2,1.25,zinc)]
 return o
save('cylinder-bolt',bolt('rear_cylinder.mounting_screw',3,14))
save('backing-bolt',[cyl('rear_backing_plate.mounting_bolt.shank',4.1,14,(0,0,-7),zinc),cyl('rear_backing_plate.mounting_bolt.flange_washer',7.2,1,(0,0,.5),zinc),cyl('rear_backing_plate.mounting_bolt.low_profile_hex_head',7,2.2,(0,0,2.1),zinc,N=6),helix('rear_backing_plate.mounting_bolt.visual_thread',4.1,5,-13,-2,1.25,zinc)])
# Adjuster fork/receiver and handed screw with star wheel, three members of
# catalogued strut set. Local axis Y, actual axial bore and fork opening.
fork=block('rear_adjuster.receiver_integral_fork',(0,-7,0),(12,15,13),brass,2)
cut(fork,block('_adjuster_receiver_open_fork',(0,-11,0),(5,9,17),hard))
receiver=lathe('rear_adjuster.hollow_receiver_body',[(3,-1),(5.8,-1),(6.2,3),(6.2,39),(3.0,39)],brass,n=88,axis='Y')
save('adjuster-receiver',[fork,receiver])
end=block('rear_adjuster.end_integral_fork',(0,8,0),(12,16,13),brass,2)
cut(end,block('_adjuster_end_open_fork',(0,12,0),(5,9,17),hard))
save('adjuster-end',[end,cyl('rear_adjuster.end_integral_shank',3.7,21,(0,-10,0),brass,'Y')])
for s,sg in [('lh',-1),('rh',1)]:
 rod=cyl('rear_adjuster.'+s+'.screw_shank',3.0,39,(0,0,0),brass,'Y')
 th=helix('rear_adjuster.'+s+'.visual_'+('left' if sg<0 else 'right')+'_thread',2.7,3.2,-17,15,1.1,brass);th.rotation_euler.x=sg*pi/2
 wheel=cyl('rear_adjuster.'+s+'.integral_star_wheel',8,4,(0,19,0),brass,'Y',72)
 stars=[wheel]
 for j in range(18):
  a=j*2*pi/18;o=block('rear_adjuster.'+s+'.star_tooth_'+str(j),(8.8*cos(a),19,8.8*sin(a)),(2.2,4,2.0),brass,.25);o.rotation_euler.y=-a;stars.append(o)
 save('adjuster-screw-'+s,[rod,th,*stars])
save('return-spring',[coil('rear_shoes.long_return_tension_spring',136,8.3,1.45,16,hooks=True)])
save('fixing-spring',[coil('rear_shoes.lower_fixating_tension_spring',76,4.6,1.15,15,hooks=True)])
save('adjust-lever-spring',[coil('rear_adjuster.short_lever_tension_spring',29,3.5,.9,9,hooks=True)])
# Hold down pin is a single stamped headed component; two seats and spring.
pin=[cyl('rear_shoe_hold_down.pin_shank',1.9,34,(0,0,0),zinc),cyl('rear_shoe_hold_down.integral_flat_head',5,1.8,(0,0,-17.5),zinc),block('rear_shoe_hold_down.integral_keyed_tip',(0,0,17),(6,2.6,2),zinc,.3)]
save('hold-pin',pin)
save('hold-spring',[coil('rear_shoe_hold_down.actual_helical_compression_spring',15,5.5,1.0,6,axis='Z')])
cup=lathe('rear_shoe_hold_down.dished_cup',[(2.1,-2),(7,-3),(9,-1),(9,1.5),(6,2.5),(2.1,1.5)],zinc,n=88)
cut(cup,block('_keyed_pin_slot',(0,0,0),(6.5,2.7,8),hard))
save('hold-cup',[cup])
# Handed parking brake lever and automatic adjust pawl as pressed steel.
for side,sg in [('lh',-1),('rh',1)]:
 y=-sg
 lev=rounded_prism('parking_brake.'+side+'.stamped_lever',[(y*47,66),(y*60,70),(y*65,59),(y*59,45),(y*51,25),(y*47,0),(y*50,-27),(y*47,-58),(y*42,-66),(y*36,-64),(y*40,-46),(y*41,-15),(y*42,20),(y*47,46)],-2,2,paint)
 cut(lev,cyl('_parking_lever_pivot_hole',4,15,(0,y*54,62),hard,'X',56))
 cut(lev,block('_parking_cable_open_hook',(0,y*44,-58),(12,7,10),hard,1))
 post=cyl('parking_brake.'+side+'.integral_pivot_pin',3.85,9,(5,y*54,62),hard,'X',56)
 save('park-lever-'+side,[lev,post])
 pa=rounded_prism('rear_adjuster.'+side+'.stamped_auto_adjust_pawl',[(y*52,57),(y*57,52),(y*52,45),(y*37,46),(y*17,48),(y*8,43),(y*12,37),(y*18,40),(y*37,39),(y*50,36),(y*62,45),(y*61,55)],-1.4,1.4,zinc)
 cut(pa,cyl('_adjust_lever_pivot_hole',3.8,11,(0,y*55,51),hard,'X'))
 save('auto-lever-'+side,[pa])
save('lever-shim',[ring('parking_brake.adjustment_shim',4.1,8.2,-.15,.15,zinc)])
# Open C washer; actual interrupted metal ring, not closed disk.
clip=sector_x('parking_brake.open_C_clip',3.1,6.2,-.6,.6,.5,2*pi-.5,zinc,64)
save('lever-clip',[clip])
# Wheel speed sensor, approximate molded sealed head, mounting tab and
# short harness as one physical unit. The ring is in the drum hub already.
for side,sg in [('lh',-1),('rh',1)]:
 tip=cyl('rear_abs.'+side+'.integral_sensor_metal_tip',5.2,7,(0,0,1),hard,'Z',64)
 body=block('rear_abs.'+side+'.moulded_sensor_body',(0,0,10),(13,13,15),rub,2.5)
 ear=block('rear_abs.'+side+'.integral_mount_ear',(-12,0,12),(13,15,5),rub,1.5);cut(ear,cyl('_speed_sensor_mount_bore',3.1,12,(-12,0,12),hard))
 cable=path('rear_abs.'+side+'.integral_wire_sheath',[(0,0,17),(-8,-sg*28,22),(-25,-sg*40,26),(-55,-sg*48,33),(-72,-sg*55,41)],2.6,rub)
 con=block('rear_abs.'+side+'.connector_body',(-75,-sg*55,42),(16,10,12),rub,1.5)
 save('abs-sensor-'+side,[tip,body,ear,cable,con])
save('sensor-bolt',bolt('rear_abs.sensor_mounting_bolt',3,12))
print('REAR_BRAKE_GEOMETRY_GENERATED')
