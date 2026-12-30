"""Original illustrative EXZ10 fuel filter and in-tank pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import HOSE_PATH,BANJO_TOP,BANJO_RAIL,local_blender,smooth
OUT=Path(os.environ.get('FUEL_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('FUEL_ONLY','').split(',')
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
# Visual replacement filter external envelope: MANN WK614/24x, C56, D71, H122.
# Internal construction and metal forming are illustrative, not a repair,
# production, pressure, or flow specification.
black=mat('Black e-coated filter shell',(.032,.039,.045),.63,.38)
zinc=mat('Zinc plated steel hardware',(.56,.60,.63),.82,.28)
steel=mat('Machined plated steel',(.46,.49,.51),.83,.31)
rubber=mat('Fuel resistant elastomer appearance',(.036,.040,.043),.02,.62)
paper=mat('Pleated filter paper',(.76,.63,.35),.02,.73)
copper=mat('Copper sealing washer',(.65,.34,.15),.83,.34)
poly=mat('Molded dark fuel pump polymer',(.044,.049,.054),.02,.48)
meshmat=mat('Pale woven filter medium',(.67,.68,.57),.02,.78)
magnet=mat('Dark ferrite magnetic material',(.14,.15,.16),.3,.55)
winding=mat('Enamelled copper winding',(.63,.27,.08),.75,.36)
carbon=mat('Carbon motor brush',(.072,.075,.08),.18,.65)
def save(n,objs):return group('fuel_'+n.replace('-','_')+'_physical',objs,'fuel-'+n+'.glb')
def ring(n,r0,r1,w,y,m,axis='Z',centre=(0,0,0)):
 return lathe(n,[(r0,y-w/2),(r1,y-w/2),(r1,y+w/2),(r0,y+w/2)],m,n=96,axis=axis,centre=centre)
def sweep(n,pts,outer,inner,m,segments=48):
 # Open, hollow bent tube; use transported frame with nonparallel reference.
 vs=[];fs=[];N=len(pts)
 for i,p in enumerate(pts):
  tangent=(Vector(pts[min(i+1,N-1)])-Vector(pts[max(i-1,0)])).normalized()
  ref=Vector((0,0,1)) if abs(tangent.z)<.95 else Vector((0,1,0))
  u=tangent.cross(ref).normalized();v=tangent.cross(u).normalized()
  for r in [outer,inner]:
   for j in range(segments):
    q=Vector(p)+r*(cos(2*pi*j/segments)*u+sin(2*pi*j/segments)*v);vs.append(tuple(q))
 for i in range(N-1):
  for j in range(segments):
   k=(j+1)%segments
   a=2*segments*i;b=2*segments*(i+1)
   fs.extend([(a+j,a+k,b+k,b+j),(a+segments+j,b+segments+j,b+segments+k,a+segments+k)])
 for i in [0,N-1]:
  a=2*segments*i
  for j in range(segments):
   k=(j+1)%segments;fs.append((a+j,a+segments+j,a+segments+k,a+k))
 return mesh(n,vs,fs,m)
def bolt(n,r,length,head,washer,m=zinc):
 shaft=cylinder(n+'.shank',r*.82,length,(0,0,-length/2),m,verts=64)
 h=cylinder(n+'.hex_head',head,head*.72,(0,0,head*.36),m,verts=6)
 w=ring(n+'.captive_washer',r,washer,1.1,-.55,m)
 return [shaft,h,w,helix(n+'.visual_thread',r*.82,r,-length+.65,-1.3,1,m)]
def open_hex(n,outer,r,depth,z,m,axis='Z'):
 o=cylinder(n,outer,depth,(0,0,z) if axis=='Z' else (z,0,0),m,axis=axis,verts=6)
 cut(o,cylinder('_bore',r,depth+6,(0,0,z) if axis=='Z' else (z,0,0),m,axis=axis,verts=72));return o
def sectors(n,r0,r1,z0,z1,a0,a1,m,steps=44):
 vs=[];fs=[]
 for z in [z0,z1]:
  for r in [r0,r1]:
   for i in range(steps+1):
    a=a0+(a1-a0)*i/steps;vs.append((r*cos(a),r*sin(a),z))
 N=steps+1
 for j in range(steps):
  fs += [(j,j+1,N+j+1,N+j),(2*N+j,3*N+j,3*N+j+1,2*N+j+1),(j,2*N+j,2*N+j+1,j+1),(N+j,N+j+1,3*N+j+1,3*N+j)]
 fs += [(0,N,3*N,2*N),(N-1,2*N-1,4*N-1,3*N-1)]
 return mesh(n,vs,fs,m,False)
# Filter shell, lower crimped cap, upper outlet adapter, and retained media.
shell=lathe('filter.shell.open_stamped_cylinder',[(26.6,-40),(28,-40),(28,-29),(28,27),(27.5,35),(26,38),(22,40),(7.4,40),(7.4,38.2),(21.8,38.2),(24.5,35.8),(26.3,27),(26.6,-29)],black,n=144)
save('filter-shell',[shell])
lower=lathe('filter.base.lower_crimped_cap',[(7.0,-48),(16,-48),(28.5,-46),(35.5,-43),(35.5,-40),(33.5,-38.5),(27,-39),(25,-40.5),(15,-45.5),(7,-45.5)],black,n=144)
hexin=open_hex('filter.base.open_hex_inlet',9.5,5.7,12,-55,zinc)
save('filter-base',[lower,hexin,ring('filter.base.seal_face',5.7,9.5,1,-60.5,zinc)])
out=open_hex('filter.outlet.open_hex_adapter',10,5.1,9,44.5,black)
fl=ring('filter.outlet.banjo_seating_face',5.1,11,1.5,48.8,steel)
tab=block('filter.outlet.formed_anti_rotation_tab',(0,8.5,54.6),(24,3.2,12.8),black,1.8)
cut(tab,cylinder('_tab_notch',6,7,(0,8.5,61),black,'Y',64))
save('filter-outlet',[out,fl,tab])
# Individual pleated cylindrical media: actual folded 3D surfaces with edges.
N=128;vs=[];fs=[]
for z in [-32,32]:
 for thickness in [0,.55]:
  for i in range(N):
   a=2*pi*i/N;r=(24.5 if i%2==0 else 12)+thickness;vs.append((r*cos(a),r*sin(a),z))
for j in range(N):
 k=(j+1)%N
 fs.extend([(j,k,2*N+k,2*N+j),(N+j,3*N+j,3*N+k,N+k),(j,N+j,N+k,k),(2*N+j,2*N+k,3*N+k,3*N+j)])
save('filter-media',[mesh('filter.media.radial_pleated_paper',vs,fs,paper,False)])
# Open center tube with actual through perforations, represented by a grid
# of connected annular segments rather than painted dots.
R=10;H=31.5;n=48;rows=18;vs=[];fs=[]
for j in range(rows+1):
 z=-H+2*H*j/rows
 for r in [R,R-.8]:
  for i in range(n):
   a=2*pi*i/n;vs.append((r*cos(a),r*sin(a),z))
for j in range(rows):
 for i in range(n):
  k=(i+1)%n;a=j*2*n;b=(j+1)*2*n
  hole=0<j<rows-1 and j%2==1 and i%3==1
  if not hole:fs.extend([(a+i,a+k,b+k,b+i),(a+n+i,b+n+i,b+n+k,a+n+k)])
  else:fs.extend([(a+i,b+i,b+n+i,a+n+i),(a+k,a+n+k,b+n+k,b+k),(a+i,a+n+i,a+n+k,a+k),(b+i,b+k,b+n+k,b+n+i)])
for j in [0,rows]:
 a=j*2*n
 for i in range(n):
  k=(i+1)%n;fs.append((a+i,a+n+i,a+n+k,a+k))
save('filter-core',[mesh('filter.core.perforated_support_tube',vs,fs,zinc,False)])
save('filter-endplate',[ring('filter.media.crimped_end_disc',9.1,25.7,2,0,zinc)])
save('filter-element-seal',[ring('filter.element.elastomer_annulus',7.4,11.5,2.4,0,rubber)])
# Clamping band and attachment plate. Mounting locations remain illustrative.
band=sectors('filter.mount.open_band',28.2,30.2,-11,11,.17,2*pi-.17,zinc,96)
ears=[]
for y in [-5.3,5.3]:
 o=block('filter.mount.clamping_ear',(34,y,0),(13,3,18),zinc,1.5)
 cut(o,cylinder('_clamp_bore',3.3,10,(35,y,0),zinc,'Y',64));ears.append(o)
plate=block('filter.mount.body_side_foot',(-37,0,0),(22,56,4),zinc,2)
plate.rotation_euler.y=pi/2
for y in [-20,20]:
 cut(plate,cylinder('_mount_bore',3.6,14,(-37,y,0),zinc,'X',64))
save('filter-bracket',[band,*ears,plate,block('filter.mount.folded_anchor',(-31,0,0),(12,30,6),zinc,1.4)])
save('filter-mount-bolt',bolt('filter.mount.bolt',3,20,5.8,7))
save('filter-band-bolt',bolt('filter.band.bolt',3,16,5.8,6.8))
nut=open_hex('filter.band.open_nut',5.8,2.5,5.2,2.6,zinc)
save('filter-band-nut',[nut])
# Upper banjo union bolt with a real axial passage and opposed radial openings.
def union(n,r,length,head,inner,pitch):
 shaft=cylinder(n+'.hollow_shank',r*.94,length,(0,0,-length/2),zinc,verts=96)
 cut(shaft,cylinder('_axial_passage',inner,length+6,(0,0,-length/2),zinc,verts=80))
 cut(shaft,cylinder('_cross_passage',inner*.9,r*3,(0,0,-6),zinc,'X',64))
 h=cylinder(n+'.hex_head',head,head*.7,(0,0,head*.35),zinc,verts=6)
 return [shaft,h,helix(n+'.visual_thread',r*.84,r,-length+.5,-10,pitch,zinc)]
save('filter-union-bolt',union('filter.union',6,22,10,3.2,1.25))
save('filter-gasket',[ring('filter.copper_crush_ring',6.2,9.7,1.2,0,copper)])
save('rail-gasket',[ring('rail.copper_crush_ring',7.0,10.8,1.2,0,copper)])
# Crimped flexible hose with two actual hollow banjo eyes. The axes of
# the eyes sit on the matching filter and delivery rail illustration datums.
q0=local_blender(BANJO_TOP);q1=local_blender(BANJO_RAIL)
hose=sweep('filter.supply_hose.open_flexible_tube',[local_blender(q) for q in smooth(HOSE_PATH)],6.2,3.4,rubber,56)
eye0=ring('filter.supply_hose.filter_banjo_eye',6.4,11.1,8,0,steel,centre=q0)
eye1=ring('filter.supply_hose.rail_banjo_eye',7.1,12.0,8,0,steel,'X',q1)
# Bore through the fittings rather than a solid black decal.
f0=lathe('filter.supply_hose.first_crimp',[(3.4,7),(8,7),(8,17),(6.5,20),(3.4,20)],zinc,axis='X',centre=q0)
f1=lathe('filter.supply_hose.second_crimp',[(3.4,7),(8,7),(8,17),(6.5,20),(3.4,20)],zinc,axis='Y',centre=q1)
save('filter-supply-hose',[hose,eye0,eye1,f0,f1])
# Separate rigid return-line illustration, not yet claimed installed on the
# real vehicle. Local banjo bolt direction is +Y in glTF.
ret=sweep('fuel.return_pipe.open_formed_metal_tube',smooth([(0,0,0),(15,0,0),(24,9,0),(73,23,4),(180,28,8),(306,28,8),(333,18,3),(353,18,3)]),4,2.8,steel,48)
save('return-pipe',[ret,ring('fuel.return_pipe.open_banjo_eye',4.3,8.8,6,0,zinc,centre=(-6,0,0))])
save('return-union-bolt',union('return.union',4,15,6.5,2,1.0))
save('return-gasket',[ring('return.copper_crush_ring',4.15,7.2,1,0,copper)])
# In-tank pump: HKT GIP-502 representative cylindrical brushed motor,
# illustrated internals inspired by generic manufacturer cutaway. Dimensions
# and impeller type/number of slots are interpretive, not a factory pump design.
# Axis Z = outlet direction; cylinder roughly 38 mm OD.
save('pump-shell',[lathe('pump.shell.open_metal_sleeve',[(17.5,-43),(19,-43),(19,43),(17.5,43)],steel,n=128)])
# Pump inlet end: separate open circular suction foot with formed bore.
save('pump-inlet-cover',[lathe('pump.inlet.open_lower_end_cover',[(5,-52),(8,-52),(8,-46),(17.6,-43),(17.6,-37),(5,-37)],poly,n=112)])
pc=ring('pump.lower_pumping_chamber',4,17.4,5,-36,zinc)
# Generic curved peripheral channel indication; no hydraulic tolerances.
passage=sectors('_pump_channel_tool',13.1,15.8,-40,-32,.3,5.6,zinc,76);cut(pc,passage)
save('pump-chamber',[pc])
imp=ring('pump.impeller.hub_disc',2.6,14.2,2.4,-32.2,poly)
blades=[imp]
for i in range(24):
 a=2*pi*i/24
 pts=[(r*cos(a+.13*(r-10)/4),r*sin(a+.13*(r-10)/4),-31.1) for r in (10,12,14.6)]
 blades.append(path('pump.impeller.curved_vane',pts,.55,poly))
save('pump-impeller',blades)
save('pump-partition',[ring('pump.partition.open_motor_separation_plate',3.2,17.3,2.5,-28.7,zinc)])
save('pump-bushing',[ring('pump.motor.bushing',2.4,5.3,4,0,zinc)])
save('pump-shaft',[cylinder('pump.motor.rotor_shaft',2.35,71,(0,0,3),steel,verts=64)])
# Twin curved stator magnets inside casing, same physical mesh with rotation.
save('pump-magnet',[sectors('pump.stator.curved_ferrite_magnet',14.2,17.3,-26,26,.13,pi-.13,magnet,60)])
# One stack of laminations, one rotor winding bundle: separable material parts.
core=ring('pump.motor.laminated_rotor_core',2.45,12.2,47,0,steel)
for i in range(12):
 a=2*pi*i/12
 c=block('_armature_slot',(11.8*cos(a),11.8*sin(a),0),(4,3,51),steel,.2);c.rotation_euler.z=a;cut(core,c)
lam=[core]
for z in range(-22,24,3):
 lam.append(ring('pump.motor.lamination_edge',11.65,12.25,.18,z,magnet))
save('pump-rotor-core',lam)
coils=[]
for i in range(6):
 a=2*pi*i/6;r=8.7
 points=[]
 for j in range(75):
  t=2*pi*j/74;u=r+2.4*cos(t);v=2.2*cos(t+pi/2);z=25*sin(t)
  points.append((u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),z))
 for off in [-.65,0,.65]:
  coils.append(path('pump.motor.copper_winding_loop',[((x+off*cos(a)),(y+off*sin(a)),z) for x,y,z in points],.54,winding,True))
save('pump-windings',coils)
comm=[ring('pump.commutator.polymer_core',2.5,5.2,8,28,poly)]
for i in range(12):
 a=2*pi*i/12
 comm.append(sectors('pump.commutator.copper_segment',5.1,6.6,24,32,a+.032,a+2*pi/12-.032,winding,8))
save('pump-commutator',comm)
carrier=ring('pump.brush_carrier.open_molded_ring',7,17.3,3.5,34,poly)
holders=[carrier]
for s in [-1,1]:
 b=block('pump.brush_carrier.guide',(s*10.5,0,28),(8,6,7),poly,.7)
 cut(b,block('_carbon_brush_guide',(s*10.5,0,28),(10,3.9,4.8),poly,.3));holders.append(b)
save('pump-brush-carrier',holders)
save('pump-brush',[block('pump.brush.carbon_block',(0,0,0),(6,3.7,4.6),carbon,.25),path('pump.brush.flexible_pigtail',[(3,0,0),(5,1,1),(7,1.5,2)],.7,winding)])
# Springs represented by separate open helix; exact rate not claimed.
spring=[]
for j in range(161):
 a=2*pi*5*j/160;spring.append((1.8*cos(a),1.8*sin(a),-3+6*j/160))
save('pump-brush-spring',[path('pump.brush.compression_spring',spring,.36,zinc)])
save('pump-outlet-cover',[lathe('pump.outlet.open_upper_end_cover',[(3,38),(17.7,38),(19,42),(18,45),(8,47),(4.7,47),(4.7,43),(3,42)],poly,n=112),lathe('pump.outlet.open_hose_spigot',[(3,44),(4.8,44),(4.8,54),(5.6,55),(4.8,57),(4.8,60),(3,60)],poly,n=80),block('pump.outlet.connector_molded_base',(-7,4,48),(13,13,7),poly,1.8)])
save('pump-terminal',[block('pump.outlet.flat_electrical_contact',(0,0,0),(3,1.5,8),zinc,.25)])
save('pump-valve-seat',[ring('pump.outlet.check_valve_open_seat',1.8,4,1.5,0,poly)])
# The ball itself is separate, not a duplicate from the starter.
bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=.0022,location=(0,0,0));o=bpy.context.object;o.name='pump.outlet.nonreturn_ball';o.data.materials.append(steel);save('pump-valve-ball',[o])
spr=[(2.1*cos(2*pi*4*j/128),2.1*sin(2*pi*4*j/128),-2+4*j/128) for j in range(129)]
save('pump-valve-spring',[path('pump.outlet.nonreturn_spring',spr,.27,zinc)])
save('pump-seal',[ring('pump.end.elastomer_seal',15.1,17.5,1.8,0,rubber)])
# Mesh sock: tapering outline with stitched seam, thin woven surface and
# open neck. The textile texture comes from physically modeled grid ribs.
outline=[(-9,-10),(14,-13),(54,-9),(68,-3),(68,6),(55,13),(13,14),(-9,10)]
n=len(outline);vs=[(x,y,z) for z in [-2,2] for x,y in outline]
fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
sock=mesh('pump.strainer.tapered_mesh_body',vs,fs,meshmat,False)
cut(sock,cylinder('_strainer_neck_hole',4.2,10,(0,0,0),meshmat,verts=72))
sockparts=[sock,ring('pump.strainer.open_neck',4.2,8,7,4.5,poly)]
for x in range(12,66,4):
 y=11 if x<50 else max(3,12-(x-50)/2)
 for z in [-2.15,2.15]:sockparts.append(path('pump.strainer.woven_reinforcement',[(x,-y,z),(x,y,z)],.22,meshmat))
save('pump-strainer',sockparts)
save('pump-strainer-clip',[sectors('pump.strainer.open_retaining_clip',4.2,7.1,-.5,.5,.28,2*pi-.28,zinc,72)])
save('pump-cushion',[lathe('pump.cushion.open_rubber_support',[(7.9,-3),(16.8,-3),(18.5,-1),(19.5,3),(19.5,8),(17.5,8),(17.5,2),(7.9,2)],rubber,n=112)])
save('pump-hose',[sweep('pump.outlet.short_open_hose',[(0,0,0),(0,0,12),(0,0,32),(0,0,43)],6.6,4.75,rubber,56)])
save('pump-hose-clip',[sectors('pump.hose.open_spring_clip',6.5,8.2,-2,2,.22,2*pi-.22,zinc,60),block('pump.hose.clip_ear_1',(9.3,2,0),(4,2,6),zinc,.7),block('pump.hose.clip_ear_2',(9.3,-2,0),(4,2,6),zinc,.7)])
print('FUEL_SUPPLY_AND_PUMP_GEOMETRY_COMPLETE',flush=True)
