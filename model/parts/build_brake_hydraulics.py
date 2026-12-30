"""Original educational EXZ10 tandem master cylinder and vacuum booster reconstruction."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=Path(os.environ.get('BRAKE_HYDRAULICS_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('BRAKE_HYDRAULICS_ONLY','').split(',')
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




# Local X points from firewall to the front of the car; Blender Z up.
cast=mat('Die-cast aluminium master cylinder',(.49,.52,.54),.76,.38)
mach=mat('Machined steel internal piston',(.62,.66,.69),.9,.25)
steel=mat('Zinc-plated fastener steel',(.58,.62,.65),.78,.35)
paint=mat('Black textured e-coated booster steel',(.052,.062,.073),.69,.4)
rub=mat('Black brake-fluid-compatible elastomer illustration',(.027,.031,.035),.03,.72)
spring=mat('Dark spring steel',(.26,.27,.3),.85,.38)
paper=mat('Grey fibre gasket',(.35,.33,.29),0,.85)
nylon=mat('Ivory translucent reservoir polymer',(.78,.76,.6),.0,.3)
p=nylon.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.78
nylon.diffuse_color=(.78,.76,.6,.78)
strainer=mat('White reservoir strainer polymer',(.84,.85,.78),.02,.5)
black=mat('Black molded electrical connector and cap',(.034,.037,.044),.02,.6)
gold=mat('Brass electrical terminals',(.67,.48,.19),.75,.32)
def save(n,objs):return group('brake_hydraulic_'+n.replace('-','_')+'_physical',objs,'brake-hydraulic-'+n+'.glb')
def cyl(n,r,d,p,m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m,axis='X',centre=(0,0,0),N=96):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=N,axis=axis,centre=centre)
def plate_yz(n,x0,x1,pts,m):
 N=len(pts);vs=[(x,y,z) for x in (x0,x1) for y,z in pts];fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return mesh(n,vs,fs,m,False)
def rounded(n,c,d,m,b=2):return block(n,c,d,m,b)
def coil_x(n,start,end,R,wire,turns,m=spring):
 pts=[]
 for j in range(361):
  t=j/360;a=math.tau*turns*t;pts.append((start+(end-start)*t,R*cos(a),R*sin(a)))
 return path(n,pts,wire,m)
def fastener(n,r,L,m=steel,head=1.6):
 return [cyl(n+'.shank',r*.82,L,(0,0,-L/2),m),cyl(n+'.integral_flange',r*1.6,1.5,(0,0,.75),m),cyl(n+'.hex',r*head,4,(0,0,3),m,N=6),helix(n+'.visual_thread',r*.82,r,-L+.5,-2,1.25,m)]
def nut(n,r,R,h):
 o=cyl(n+'.hex_body',R,h,(0,0,0),steel,N=6);cut(o,cyl('_through_thread',r,h+4,(0,0,0),mach));return [o]
def radial_gasket(n,x0,x1,shape,inner,holes,m):
 o=plate_yz(n,x0,x1,shape,m)
 cut(o,cyl('_central_through_opening',inner,x1-x0+8,((x0+x1)/2,0,0),steel,'X'))
 for y,z,r in holes:cut(o,cyl('_fastener_through_hole',r,x1-x0+8,((x0+x1)/2,y,z),steel,'X',56))
 return o
# Master casting, inner blind tandem bore from the mounting flange side.
# The actual model's nominal bore is not established; ~22mm is an illustrative envelope.
R=11
body=lathe('master.integral_cast_tandem_bore',[(R,0),(18,0),(22,8),(20,22),(17,36),(17,152),(17.5,163),(13,168),(.04,168),(.04,162),(R,162)],cast,n=128,axis='X')
shape=[(-40,-16),(-34,-23),(0,-24),(34,-23),(41,-16),(41,16),(34,23),(0,24),(-34,23),(-40,16)]
flange=radial_gasket('master.integral_two_bolt_mounting_flange',1,10,shape,12,[(-29,0,4.6),(29,0,4.6)],cast)
objs=[body,flange]
# Two molded reservoir ports communicate into each separate bore chamber.
for i,x in enumerate((59,113),1):
 boss=lathe('master.integral_reservoir_feed_boss_'+str(i),[(4,11),(11,11),(13,18),(13,30),(11,34),(4,34)],cast,n=96,centre=(x,0,0),axis='Z')
 cut(body,cyl('_fluid_inlet_bore',3.2,33,(x,0,17),mach,'Z'))
 objs.append(boss)
# Three photographed/manual-described pressure connections, each has a hole
# into the bore; positions and sizes merely illustrative, no hydraulic simulation.
for i,(x,y,z,axis) in enumerate([(150,0,22,'Z'),(31,-19,0,'Y'),(84,-19,0,'Y')],1):
 boss=cyl('master.integral_outlet_cast_boss_'+str(i),8,19,(x,y,z),cast,axis)
 cut(boss,cyl('_outlet_flare_socket',3.5,24,(x,y,z),mach,axis))
 pp=(x,0,11) if axis=='Z' else (x,-10,0)
 cut(body,cyl('_outlet_through_bore',3,32,pp,mach,axis))
 objs.append(boss)
# Stop bolt underneath, mounting tab for the reservoir retaining screw.
stop=cyl('master.integral_stop_bolt_boss',7,10,(91,0,-16),cast,'Z')
cut(stop,cyl('_stop_bolt_through_opening',3.1,16,(91,0,-16),mach))
cut(body,cyl('_internal_stop_bolt_bore',3.1,18,(91,0,-14),mach))
tab=rounded('master.integral_reservoir_retainer_ear',(113,16,36),(19,11,15),cast,2)
cut(tab,cyl('_retaining_screw_opening',2.2,17,(113,16,39),mach,'Y'))
# Nose bore closed at end (central tiny lathe transition capped).
end=cyl('master.integral_blind_end',4,6,(165,0,0),cast,'X')
save('master-body',[*objs,stop,tab,end])
# Tandem piston packs, springs and elastomer seals individually modelled.
# Local X axis from booster to nose; cup grooves are actually recessed.
for name,L in [('primary',40),('secondary',30)]:
 prof=[(.04,0),(6,0),(10.7,1),(10.7,5),(7.8,6),(7.8,10),(10.7,11),(10.7,15),(6.2,16),(6.2,L-10),(10.7,L-9),(10.7,L-7),(7.8,L-6),(7.8,L-3),(10.7,L-2),(7.5,L),(.04,L)]
 piston=lathe('master.'+name+'.machined_stepped_piston',prof,mach,n=112,axis='X')
 if name=='primary':cut(piston,cyl('_pushrod_recess',3.8,7,(0.8,0,0),steel,'X'))
 for k in (-1,1):
  cut(piston,cyl('_radial_compensation_port',1.1,11,(L-5,0,k*5),steel,'Z',40))
 save(name+'-piston',[piston])
save('piston-cup',[lathe('master.elastomer_pressure_cup',[(7.7,-2.7),(10.55,-2.7),(10.9,-1.2),(10.95,2.7),(9.1,2.7),(8.6,.7),(7.7,.2)],rub,n=96,axis='X')])
save('piston-secondary-seal',[lathe('master.piston_secondary_lip_seal',[(7.7,-2),(10.75,-2),(11.0,0),(10.7,2),(7.7,2)],rub,n=96,axis='X')])
for n,L,N in [('primary-spring',35,11),('secondary-spring',42,13)]:
 save(n,[coil_x('master.'+n+'.helical_wire',0,L,7.4,.85,N)])
# Pressed cupped retainer is distinct from spring and piston.
save('spring-seat',[lathe('master.open_cupped_spring_seat',[(3,-2),(9.5,-2),(10,0),(10,1.7),(7.8,3),(3,2)],mach,n=96,axis='X')])
# C-ring of the master bore; two plier eyes with real through holes.
a0=.32;a1=2*pi-.32;pts=[(12*cos(a0+(a1-a0)*j/90),12*sin(a0+(a1-a0)*j/90)) for j in range(91)]+[(9.9*cos(a0+(a1-a0)*j/90),9.9*sin(a0+(a1-a0)*j/90)) for j in range(90,-1,-1)]
c=plate_yz('master.open_retaining_snap_ring',-.7,.7,pts,spring)
eyes=[]
for z in (-3.2,3.2):
 o=cyl('master.integral_snap_ring_plier_eye',2.1,1.4,(0,10.4,z),spring,'X');cut(o,cyl('_plier_through_hole',.9,5,(0,10.4,z),steel,'X',32));eyes.append(o)
save('snap-ring',[c,*eyes])
save('stop-bolt',fastener('master.piston_stop_bolt',3,9))
save('stop-gasket',[ring('master.stop_bolt_crush_washer',3.2,6,-.5,.5,paper,'Z')])
save('reservoir-bolt',fastener('master.reservoir_retaining_bolt',2,10))
save('reservoir-grommet',[lathe('master.rubber_reservoir_grommet',[(4.9,-8),(9,-8),(10,-6),(9,-3),(11,0),(10.8,3),(6.3,4),(5,2)],rub,n=96,axis='Z')])
# Open shell with asymmetrical rounded rectangular outline and separated
# lower nipples, split molding seam. Original geometry, not a copied mesh.
def rr_pts(x0,x1,y0,y1,r,n=10):
 pts=[]
 for cx,cy,start in [(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180),(x1-r,y0+r,270)]:
  for j in range(n+1):
   a=math.radians(start+j*90/n);pts.append((cx+r*cos(a),cy+r*sin(a)))
 return pts
def closed_shell_loft(n,levels,m):
 # levels are closed loops in X,Y with varying heights, folded through the
 # wall and inner cavity; cap final inner ring against floor.
 vs=[];fs=[]
 for z,xy in levels:vs.extend([(x,y,z) for x,y in xy])
 N=len(levels[0][1])
 for j in range(len(levels)-1):
  for k in range(N):fs.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(levels)-1)*N,len(levels)*N))])
 return mesh(n,vs,fs,m,False)
# Reservoir lower wall and floor. One molded top lid with open filler neck,
# kept within same physical asset, for a true cavity.
res=closed_shell_loft('reservoir.integral_lower_open_molded_body',[(0,rr_pts(0,100,-25,25,10)),(3,rr_pts(-3,105,-28,28,12)),(32,rr_pts(-5,109,-30,30,13)),(36,rr_pts(-7,110,-31,31,13)),(36,rr_pts(-4,107,-28,28,12)),(5,rr_pts(1,101,-25,25,10))],nylon)
upper=closed_shell_loft('reservoir.integral_upper_molded_cover',[(34,rr_pts(-7,110,-31,31,13)),(38,rr_pts(-7,110,-31,31,13)),(52,rr_pts(-3,105,-28,28,12)),(55,rr_pts(2,99,-25,25,10))],nylon)
# Remove enclosed internal volume from cover; open real 36 mm filler aperture.
void=rounded('_cover_hollow_space',(51,0,35),(104,54,34),steel,8);cut(upper,void)
cut(upper,cyl('_reservoir_open_filler_neck',18,30,(89,0,55),steel,'Z'))
neck=lathe('reservoir.integral_open_filler_neck',[(18,48),(22,48),(22,65),(23.5,67),(23.5,70),(18,70)],nylon,n=96,centre=(89,0,0),axis='Z')
nipples=[]
for x in (29,83):
 cut(res,cyl('_open_reservoir_feed_hole',4.8,14,(x,0,0),steel,'Z'))
 nipples.append(lathe('reservoir.integral_lower_feed_nipple',[(4.8,-12),(6.0,-12),(6.9,-9),(6.9,0),(4.8,0)],nylon,n=80,centre=(x,0,0),axis='Z'))
# Integral level switch molded boss and terminal housing, cap is separate.
sensor=rounded('reservoir.integral_level_sensor_connector',(16,-34,15),(22,14,18),black,2)
cut(sensor,rounded('_electrical_latch_socket',(16,-40,15),(13,8,10),steel,1))
term=[rounded('reservoir.integral_contact_'+str(j),(12+8*j,-39,15),(2.5,4,4),gold,.3) for j in range(2)]
ear=rounded('reservoir.integral_retaining_ear',(83,23,-1),(16,8,9),nylon,2)
cut(ear,cyl('_retaining_through_hole',2.2,16,(83,23,-1),steel,'Y'))
save('reservoir',[res,upper,neck,*nipples,sensor,*term,ear])
# Filler cap with enclosed lid, skirt grip ribs and molded central boss.
cap=lathe('reservoir.cap_closed_moulded_lid',[(.05,9),(10,9),(11,5),(27,5),(28,3),(28,-6),(23.4,-6),(23.4,1),(2,1),(.05,2)],black,n=112,axis='Z')
ribs=[]
for j in range(36):
 a=math.tau*j/36;o=rounded('reservoir.cap_grip_rib_'+str(j),(28*cos(a),28*sin(a),-1),(2.0,2.7,5.5),black,.4);o.rotation_euler.z=a;ribs.append(o)
save('reservoir-cap',[cap,*ribs,cyl('reservoir.cap_integral_center',3,3,(0,0,8),black)])
save('reservoir-cap-seal',[ring('reservoir.cap_elastomer_sealing_washer',17.8,23.5,-.6,.6,rub,'Z')])
# Real open basket with slotted lattice, separate strainer element.
fil=[ring('reservoir.strainer_upper_rim',17,21,0,3,strainer,'Z'),ring('reservoir.strainer_lower_rim',14,15,-31,-28,strainer,'Z')]
for j in range(28):
 a=math.tau*j/28
 fil.append(path('reservoir.strainer_vertical_strut_'+str(j),[(14.5*cos(a),14.5*sin(a),-29),(17.7*cos(a),17.7*sin(a),1)],.63,strainer))
for z in (-25,-18,-11,-4):
 t=(z+29)/30;r=14.5+3.2*t;fil.append(ring('reservoir.strainer_basket_crossband',r-.35,r+.35,z-.5,z+.5,strainer,'Z',N=64))
for j in range(12):
 a=math.tau*j/12;fil.append(path('reservoir.strainer_bottom_radial_spoke_'+str(j),[(0,0,-30),(14*cos(a),14*sin(a),-30)],.55,strainer))
save('reservoir-strainer',fil)
# Master-to-booster gasket and two separate bracket pieces on the studs.
save('master-gasket',[radial_gasket('master.mounting_gasket',-1,1,shape,15,[(-29,0,4.6),(29,0,4.6)],paper)])
for n,L in [('master-long-bracket',58),('master-short-bracket',38)]:
 q=rounded(n+'.stamped_steel_strap',(0,0,L/2),(3,15,L),steel,1.3)
 for z in (6,L-6):cut(q,cyl('_attachment_bore',3.8,8,(0,0,z),mach,'X',48))
 save(n,[q])
save('master-mount-nut',nut('master.mounting_nut',4.1,7.5,6))
# Two pressed booster shells. Axis X; front x=0, back x=-94.
front_prof=[(13,-.5),(28,-.5),(48,-5),(65,-10),(88,-18),(104,-28),(109,-35),(109,-41),(106.5,-41),(106.5,-35),(102,-29),(86,-21),(63,-12),(45,-7),(27,-3),(13,-3)]
front=lathe('booster.front_pressed_steel_dome',front_prof,paint,n=160,axis='X')
# Front master mounting face and two integral studs.
face=ring('booster.front_integral_center_seat',13,35,-3,0,paint)
studs=[]
for y in (-29,29):
 studs.append(cyl('booster.integral_master_mount_stud',3.45,18,(9,y,0),steel,'X'))
 h=helix('booster.master_stud_visual_thread',3.3,4,3,17,1.25,steel);h.rotation_euler.y=pi/2;h.location=mm((0,y,0));studs.append(h)
# Off-axis vacuum fitting bore on front shell, axis X; actual grommet
# and check valve separate. Lower auxiliary unit is a closed representative
# integral outer shape from EPC; detailed mechanism undocumented.
port=( -18,-54,55 )
boss=ring('booster.integral_vacuum_port_boss',10,15,-9,4,paint,'X',port)
cut(front,cyl('_vacuum_check_valve_aperture',10,40,port,mach,'X'))
lower=lathe('booster.integral_lower_assist_module_outer_housing',[(0.04,-17),(12,-17),(22,-11),(23,2),(20,13),(12,20),(0.04,20)],paint,n=96,centre=(-16,-46,-69),axis='X')
lower_nipple=ring('booster.integral_auxiliary_air_nipple',3,6,-12,0,steel,'Z',(-16,-46,-90))
save('booster-front-shell',[front,face,*studs,boss,lower,lower_nipple])
rear_prof=[(18,-96),(31,-96),(55,-91),(77,-82),(96,-69),(107,-52),(109,-41),(106.5,-41),(104.5,-52),(94,-68),(75,-80),(53,-89),(30,-94),(18,-94)]
rear=lathe('booster.rear_pressed_steel_dome',rear_prof,paint,n=160,axis='X')
# Four firewall studs anchored on reinforced rear mounting lands,
# through the adjacent wall gasket (later body location illustrative).
base=rounded('booster.integral_firewall_mounting_plate',(-96,0,0),(4,103,104),paint,8)
cut(base,cyl('_pushrod_central_aperture',19,10,(-96,0,0),mach,'X'))
studs=[]
for y in (-37,37):
 for z in (-37,37):
  studs.append(cyl('booster.integral_firewall_mount_stud',3.45,24,(-110,y,z),steel,'X'))
  h=helix('booster.firewall_stud_visual_thread',3.3,4,-121,-101,1.25,steel);h.rotation_euler.y=pi/2;h.location=mm((0,y,z));studs.append(h)
save('booster-rear-shell',[rear,base,*studs])
save('booster-crimp-ring',[lathe('booster.crimped_shell_seam_ring',[(106,-44),(111,-44),(112,-41),(111,-38),(106,-38),(108,-41)],paint,n=160,axis='X')])
# Educational internal elements, generic diaphragm vacuum servo architecture
# not asserted to be exact internals of sealed OEM assembly.
diaph=lathe('booster.elastic_annular_diaphragm',[(23,-43),(58,-43),(89,-38),(101,-39),(106,-43),(106,-37),(103,-33),(95,-33),(85,-36),(58,-40),(23,-40)],rub,n=160,axis='X')
save('booster-diaphragm',[diaph])
disc=lathe('booster.stamped_power_piston_plate',[(22,-49),(34,-49),(61,-45),(83,-43),(99,-46),(101,-43),(98,-40),(81,-41),(60,-43),(33,-47),(22,-47)],mach,n=144,axis='X')
save('booster-power-plate',[disc])
save('booster-return-spring',[coil_x('booster.tapered_representative_return_spring',0,33,27,1.9,6)])
# Diaphragm hub/control body mounted inside; open axial bore, radial vents.
hub=lathe('booster.control_hub_open_bore',[(8,-39),(13,-39),(15,-30),(18,-20),(23,-12),(23,4),(17,11),(9,11),(8,5)],black,n=112,axis='X')
for a in range(4):
 th=math.tau*a/4;o=cyl('_radial_air_channel',2.2,38,(-5,0,0),steel,'Y',40);o.rotation_euler.x+=th;cut(hub,o)
save('booster-control-hub',[hub])
save('booster-reaction-disc',[cyl('booster.reaction_elastomer_disc',10,5,(0,0,0),rub,'X',96)])
save('booster-output-rod',[lathe('booster.output_pushrod',[(.03,-10),(7,-10),(7,-6),(4,-5),(4,17),(5,18),(5,21),(3,23),(.03,24)],mach,n=80,axis='X')])
save('booster-input-rod',[lathe('booster.input_linkage_rod',[(.03,-47),(4.1,-47),(4.1,-28),(5,-27),(5,13),(8,14),(9,20),(8,23),(.03,23)],mach,n=88,axis='X')])
save('booster-control-poppet',[lathe('booster.annular_air_vacuum_valve_poppet',[(5,-4),(10,-4),(15,-1),(15,3),(8,3),(5,1)],rub,n=88,axis='X')])
save('booster-valve-spring',[coil_x('booster.control_valve_return_spring',0,15,7.2,.75,7)])
save('booster-rear-bellows',[lathe('booster.rear_pushrod_bellows',[(7,-27),(12,-27),(16,-23),(11,-19),(17,-15),(12,-11),(19,-7),(15,-3),(20,0),(18,3),(8,3),(7,0)],rub,n=96,axis='X')])
# Firewall square fiber gasket with actual open central hole and four screws.
fw=[(-49,-48),(49,-48),(52,-44),(52,44),(49,48),(-49,48),(-52,44),(-52,-44)]
save('booster-firewall-gasket',[radial_gasket('booster.firewall_mounting_gasket',-1,1,fw,21,[(y,z,4.5) for y in (-37,37) for z in (-37,37)],paper)])
save('booster-firewall-nut',nut('booster.firewall_mounting_nut',4.1,7.4,7))
# Fork end and lock nut as shown in the EPC/diagram. Slot and pin holes.
fork=rounded('booster.pedal_clevis_forged_body',(0,0,0),(34,22,19),steel,2)
cut(fork,rounded('_clevis_yoke_open_slot',(-10,0,0),(25,11,21),mach,1))
cut(fork,cyl('_clevis_cross_pin_bore',4.1,28,(-9,0,0),mach,'Y',64))
cut(fork,cyl('_clevis_axial_thread_socket',4.6,18,(12,0,0),mach,'X',64))
save('booster-clevis',[fork])
save('booster-clevis-nut',nut('booster.pushrod_clevis_locknut',4.6,8.5,6))
# Separate rubber grommet and elbow-shaped one-way check valve; actual
# tube open ends, representative internal poppet and spring separately.
save('booster-valve-grommet',[lathe('booster.check_valve_sealing_grommet',[(6,-7),(9.8,-7),(10.0,-4),(9.0,-1),(12.5,0),(12.5,3),(7,4),(6,1)],rub,n=96,axis='X')])
def tube(n,pts,outer,inner,m,N=28):
 smooth=[]
 for j in range(len(pts)-1):
  a,b,c,d=[Vector(pts[k]) for k in (max(0,j-1),j,j+1,min(len(pts)-1,j+2))]
  for k in range(6):
   t=k/6;smooth.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
 smooth.append(pts[-1]);pts=smooth
 # Open wall with continuous centerline, transported simple circular frame.
 vs=[];fs=[];prev=None
 for i,p in enumerate(pts):
  t=Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)]);t.normalize()
  ref=Vector((0,0,1)) if abs(t.z)<.95 else Vector((0,1,0))
  u=t.cross(ref).normalized() if prev is None else (prev-t*prev.dot(t)).normalized();v=t.cross(u).normalized();prev=u
  for r in (outer,inner):
   for j in range(N):
    a=j*math.tau/N;vtx=Vector(p)+r*(u*cos(a)+v*sin(a));vs.append(tuple(vtx))
 for i in range(len(pts)-1):
  for j in range(N):
   for k in (0,N):a=i*2*N+k+j;b=i*2*N+k+(j+1)%N;fs.append((a,b,b+2*N,a+2*N))
 for i in (0,len(pts)-1):
  for j in range(N):
   a=i*2*N+j;b=i*2*N+(j+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(n,vs,fs,m)
elbow=tube('booster.check_valve_open_elbow',[(0,0,0),(10,0,0),(15,0,-2),(19,0,-6),(21,0,-11),(21,0,-25)],7,4,black,40)
valverim=ring('booster.check_valve_integral_flange',4,12,0,5,black,'X')
barbs=[ring('booster.check_valve_integral_hose_barb_'+str(j),4,8,-22+j*4,-20+j*4,black,'Z',(21,0,0)) for j in range(3)]
save('booster-check-valve',[elbow,valverim,*barbs])
save('booster-vacuum-hose',[tube('booster.moulded_open_vacuum_hose',[(0,0,0),(0,0,-13),(12,-20,-24),(48,-55,-16),(100,-103,10),(168,-158,46),(222,-196,71),(279,-244,73),(329,-261,71),(329,-261,45)],9.3,7.7,rub,40)])
def clamp(n,R,w):
 a=0.25;pts=[(R*cos(a+(math.tau-2*a)*j/96),R*sin(a+(math.tau-2*a)*j/96)) for j in range(97)]
 return [path(n+'.formed_open_spring_band',[(x,y,0) for x,y in pts],w,steel),rounded(n+'.integral_tab_a',(R+3.5,3,0),(8,3,5),steel,.5),rounded(n+'.integral_tab_b',(R+3.5,-3,0),(8,3,5),steel,.5)]
save('booster-hose-clip-a',clamp('booster.vacuum_hose_spring_clip',10.4,1.25))
print('BRAKE_HYDRAULICS_GEOMETRY_GENERATED')
