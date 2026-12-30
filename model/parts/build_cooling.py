"""Original educational EXZ10 5E-FE cooling system geometry with visual estimates."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('COOLING_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True); R=P.parent.parent/'docs'/'parts'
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
# Original visual interpretation of service parts and their subcomponents.
# X-axis datum on pump shaft, millimetres in Blender; Y-up on export.
cast=mat('Cast aluminium water pump',(.40,.43,.45),.72,.43)
mach=mat('Machined aluminium mating face',(.63,.66,.68),.82,.25)
steel=mat('Hardened steel',(.43,.46,.49),.85,.29)
polished=mat('Polished steel shaft',(.68,.71,.72),.90,.2)
dark=mat('Black pressed pulley steel',(.045,.052,.058),.73,.33)
rubber=mat('EPDM coolant hose and seal',(.028,.035,.031),.03,.67)
paper=mat('Fibre gasket',(.45,.27,.13),.04,.75)
brass=mat('Thermostat brass wax element',(.62,.43,.16),.74,.28)
ceramic=mat('White ceramic seal seat',(.80,.82,.80),.12,.32)
carbon=mat('Carbon mechanical seal',(.095,.10,.10),.21,.5)
zinc=mat('Zinc plated fasteners',(.60,.63,.65),.82,.31)
def join(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Casting union','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def save(name,objs): return group('cooling_'+name.replace('-','_')+'_physical',objs,'cooling-'+name+'.glb')
def tube(name,pts,ro,ri,m,n=64):
 v=[];f=[]
 for j,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(j+1,len(pts)-1)])-Vector(pts[max(j-1,0)])).normalized()
  a=Vector((0,0,1));a=(a-t*a.dot(t))
  if a.length<.1:a=Vector((0,1,0));a=(a-t*a.dot(t))
  a.normalize();b=t.cross(a)
  for r in [ro,ri]:
   for k in range(n):
    ang=k*math.tau/n;v.append(tuple(p+r*(cos(ang)*a+sin(ang)*b)))
 for j in range(len(pts)-1):
  for bank in range(2):
   for k in range(n):
    a=j*2*n+bank*n+k;b=j*2*n+bank*n+(k+1)%n;f.append((a,b,b+2*n,a+2*n))
 for j in [0,len(pts)-1]:
  for k in range(n):
   a=j*2*n+k;b=j*2*n+(k+1)%n;f.append((a,b,b+n,a+n))
 return mesh(name,v,f,m)
def ring_file(name,r,wire,m=rubber,axis='X'):
 pts=[(0,r*cos(a),r*sin(a)) if axis=='X' else (r*cos(a),r*sin(a),0) for a in [j*math.tau/128 for j in range(128)]]
 return save(name,[path('cooling.'+name+'.continuous_ring',pts,wire,m,True)])
def spring_file(name,r,wire,length,turns,m=steel,axis='X'):
 pts=[]
 for j in range(turns*48+1):
  t=j/(turns*48);a=math.tau*turns*t
  pts.append((length*t,r*cos(a),r*sin(a)) if axis=='X' else (r*cos(a),r*sin(a),length*t))
 return save(name,[path('cooling.'+name+'.open_helical_spring',pts,wire,m)])
# Pump rear coupling: actual hollow volute, open inlet, integral mounting ears.
# Front flange face X=0, impeller pocket rearwards. Port sizes estimated.
mounts=[(-48,-25),(-47,30),(12,47),(48,15),(35,-38)]
def flange(name,x,depth,r,m,holes,inner=0):
 o=cylinder(name,r,depth,(x,0,0),m,'X',112)
 for y,z in holes:join(o,cylinder('_casting_ear',13,depth,(x,y,z),m,'X',64))
 if inner:cut(o,cylinder('_large_open_port',inner,depth+10,(x,0,0),m,'X',112))
 for y,z in holes:cut(o,cylinder('_mounting_bore',4.35,depth+10,(x,y,z),m,'X',48))
 return o
volute=flange('cooling.pump.coupling_hollow_volute',-20,39,46,cast,mounts)
# Cut impeller pocket open through front and inlet bore from back.
cut(volute,cylinder('_impeller_chamber',34.5,31,(-9,0,0),mach,'X',112))
cut(volute,cylinder('_rear_inlet',15.5,48,(-38,0,0),mach,'X',80))
# Integral outlet boss opens radially into chamber.
join(volute,cylinder('_discharge_neck_outer',20,36,(-20,0,48),cast,'Z',72))
cut(volute,cylinder('_discharge_open_channel',14.5,57,(-20,0,48),mach,'Z',80))
for y,z in mounts:cut(volute,cylinder('_mounting_bore_extended',4.35,65,(-20,y,z),mach,'X',56))
outlet=lathe('cooling.pump.coupling_hose_bead',[(14.5,63),(19.5,63),(20.5,65),(19.5,67),(14.5,67)],mach,n=88,centre=(-20,0,0))
inlet=lathe('cooling.pump.coupling_inlet_machined_rim',[(15.5,-42),(23,-42),(23,-39.5),(15.5,-39.5)],mach,n=96,axis='X')
save('pump-coupling',[volute,outlet,inlet])
# Separate front casting with shaft-bearing tower and true through-bore.
front=flange('cooling.pump.front_casting',3,7,44,cast,mounts)
join(front,cylinder('_bearing_tower',24,37,(21,0,0),cast,'X',96))
cut(front,cylinder('_bearing_socket',15.2,53,(16,0,0),mach,'X',100))
# Counterbore for the mechanical seal seat behind the bearing socket.
cut(front,cylinder('_seal_seat',20,9,(-1,0,0),mach,'X',96))
objs=[front,lathe('cooling.pump.machined_nose',[(15.2,38),(22,38),(22,41),(15.2,41)],mach,n=88,axis='X')]
# Stiffening webs, joining central tower and flange.
for a in [0,pi/2,pi,1.5*pi]:
 o=block('cooling.pump.cast_web',(12,32*cos(a),32*sin(a)),(16,20,6),cast,1.6);o.rotation_euler.x=a;objs.append(o)
save('pump-front',objs)
gasket=flange('cooling.pump.open_fibre_gasket',0,1.3,44,paper,mounts,34.5)
save('pump-gasket',[gasket])
# Steel impeller: seven curved raised vanes, backplate and central bore.
plate=lathe('cooling.pump.impeller.backplate_and_open_hub',[(7,-3),(31.8,-3),(33,0),(30.5,1.2),(13,1.2),(11,5),(7,5)],steel,n=112,axis='X')
vs=[];fs=[];n=20
for i in range(7):
 base=i*math.tau/7;offset=len(vs)
 for j in range(n+1):
  t=j/n;r=12.5+19*t;a=base+.60*t
  # curved blade thickness and lower height at outer radius.
  for x,ang in [(-2,a-.055),(-2,a+.055),(-12.4+4*t,a+.055),(-12.4+4*t,a-.055)]:vs.append((x,r*cos(ang),r*sin(ang)))
 for j in range(n):
  for k in range(4):fs.append((offset+j*4+k,offset+j*4+(k+1)%4,offset+(j+1)*4+(k+1)%4,offset+(j+1)*4+k))
 fs.extend([tuple(offset+k for k in [3,2,1,0]),tuple(offset+4*n+k for k in range(4))])
vanes=mesh('cooling.pump.impeller.seven_curved_vanes',vs,fs,steel)
save('pump-impeller',[plate,vanes])
# Unit bearing and shaft, represented as individual physical components of
# the assembled service bearing; ball count is illustrative, not an OEM spec.
shaft=lathe('cooling.pump.shaft.stepped_journals',[(.05,-33),(6.9,-33),(7,-30),(7,-12),(9,-12),(9,40),(9,48),(11,48),(11,58),(.05,58)],polished,n=112,axis='X')
save('pump-shaft',[shaft])
outer=lathe('cooling.pump.bearing.outer_race',[(12.9,0),(15,0),(15,28),(12.9,28),(12.1,20),(12.1,8)],steel,n=96,axis='X')
save('pump-bearing-race',[outer])
inner=lathe('cooling.pump.bearing.inner_race',[(9,0),(11.7,0),(11.7,4),(10.6,8),(10.6,20),(11.7,24),(11.7,28),(9,28)],polished,n=96,axis='X')
save('pump-bearing-inner',[inner])
bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=.00135);o=bpy.context.object;o.name='cooling.pump.bearing.steel_ball';o.data.materials.append(polished);save('pump-bearing-ball',[o])
# Seal kit: actual ceramic ring, carbon runner, spring and rubber cup.
save('pump-seal-ceramic',[lathe('cooling.pump.seal.ceramic_open_ring',[(7.2,-2),(15,-2),(15,2),(7.2,2)],ceramic,n=96,axis='X')])
save('pump-seal-carbon',[lathe('cooling.pump.seal.carbon_open_runner',[(7.1,-2.5),(14.5,-2.5),(14.5,1.8),(10,2.5),(7.1,2.5)],carbon,n=96,axis='X')])
save('pump-seal-cup',[lathe('cooling.pump.seal.rubber_cup',[(7.0,-4),(16.7,-4),(18,-2),(18,4),(15,4),(15,0),(9.5,0),(7,-1)],rubber,n=96,axis='X')])
spring_file('pump-seal-spring',11.1,1,10,5)
ring_file('pump-bearing-seal',12.2,1.05)
# Pressed pulley hub and grooved pulley. Holes align with three studs.
hub=cylinder('cooling.pump.pressed_hub',29,8,(0,0,0),steel,'X',96)
cut(hub,cylinder('_shaft_opening',11.1,20,(0,0,0),mach,'X',80))
for i in range(3):
 a=math.tau*i/3;cut(hub,cylinder('_stud_opening',4.05,20,(0,21*cos(a),21*sin(a)),mach,'X',56))
save('pump-hub',[hub])
profile=[(13,-9),(31,-9),(43,-5),(50,-11),(55,-9),(55,-7.12)]
for i in range(4):
 x=-7.12+i*3.56
 profile.extend([(55,x+.35),(52,x+1.05),(52,x+2.51),(55,x+3.21),(55,x+3.56)])
profile.extend([(55,9),(51,11),(44,8),(35,2),(13,3)])
pulley=lathe('cooling.pump.pulley.pressed_grooved_rim',profile,dark,n=128,axis='X')
for i in range(3):
 a=math.tau*i/3;cut(pulley,cylinder('_stud_bore',4.3,42,(0,21*cos(a),21*sin(a)),mach,'X',64))
save('pump-pulley',[pulley])
def stud(name,r,L,pitch=1.25):
 objs=[cylinder('cooling.'+name+'.shank',r,L,(0,0,0),steel)]
 objs += [helix('cooling.'+name+'.thread',r,r+.35,z0,z1,pitch,zinc) for z0,z1 in [(-L/2+.2,-L/2+8),(L/2-9,L/2-.2)]]
 save(name,objs)
def bolt(name,r,L,head,depth,thread,pitch=1):
 save(name,[cylinder('cooling.'+name+'.hex_head',head,depth,(0,0,depth/2),zinc,verts=6),cylinder('cooling.'+name+'.shank',r,L,(0,0,-L/2),steel),helix('cooling.'+name+'.thread',r,r+.35,-L+.25,-L+thread,pitch,zinc)])
stud('pump-stud',3.65,28)
bolt('pump-mount-bolt',3.65,33,6.7,5.2,17,1.25)
bolt('pump-cover-bolt',3.65,20,6.5,5.0,17,1.25)
nut=cylinder('cooling.pump.hex_pulley_nut',7.1,7,(0,0,3.5),zinc,verts=6)
cut(nut,cylinder('_nut_bore',3.7,15,(0,0,3.5),steel,verts=72))
save('pump-nut',[nut])
# Thermostat on common axis X; 48 mm nominal equivalent flange, other
# dimensions inferred. Individual physical pieces rather than kit duplicates.
# Housing rear flange with an open recess and actual pipe outlet.
housing=flange('cooling.thermostat.housing_casting',-17,34,33,cast,[(-33,0),(33,0)])
cut(housing,cylinder('_thermostat_recess',25,21,(-5,0,0),cast,'X',100))
cut(housing,cylinder('_rear_coolant_passage',17,40,(-27,0,0),cast,'X',96))
save('thermostat-housing',[housing,lathe('cooling.thermostat.housing.rear_mating_lip',[(17,-36),(22,-36),(22,-34),(17,-34)],mach,n=96,axis='X')])
cover=flange('cooling.thermostat.inlet_cast_flange',3,7,32,cast,[(-33,0),(33,0)])
join(cover,cylinder('_inlet_pipe_outer',20,32,(19,0,0),cast,'X',96))
cut(cover,cylinder('_inlet_open_bore',16.5,46,(14,0,0),mach,'X',96))
cut(cover,cylinder('_thermostat_flange_recess',24.3,3,(.2,0,0),mach,'X',96))
save('thermostat-inlet',[cover,lathe('cooling.thermostat.inlet_retention_bead',[(16.5,33),(20,33),(21.5,35),(20,37),(16.5,37)],mach,n=96,axis='X')])
save('thermostat-gasket',[flange('cooling.thermostat.open_fibre_gasket',0,1.1,32,paper,[(-33,0),(33,0)],25)])
# Valve frame and spring bridge, open windows. Flange OD 48mm equivalent.
frame=lathe('cooling.thermostat.frame_flange_48mm',[(17.5,-1),(24,-1),(24,1),(17.5,1)],polished,n=112,axis='X')
supports=[frame]
for s in [-1,1]:
 supports.append(block('cooling.thermostat.frame_axial_strut',(-15,s*18.8,0),(28,3.5,5),steel,1))
bridge=lathe('cooling.thermostat.frame_spring_bridge',[(4,-31),(16,-31),(17,-28),(16,-26),(4,-26)],steel,n=100,axis='X')
supports.append(bridge)
save('thermostat-frame',supports)
poppet=lathe('cooling.thermostat.valve_poppet',[(4,-1.3),(18.3,-1.3),(19,-.4),(19,.7),(17.5,1.4),(4,1.4)],polished,n=112,axis='X')
save('thermostat-poppet',[poppet])
capsule=lathe('cooling.thermostat.wax_capsule',[(.05,-22),(6,-22),(8,-19),(8,-4),(6,-1),(4,1),(4,5),(.05,5)],brass,n=96,axis='X')
save('thermostat-wax-capsule',[capsule])
pin=lathe('cooling.thermostat.actuator_pin',[(.05,0),(2.35,0),(2.35,14),(.05,14)],polished,n=72,axis='X')
save('thermostat-pin',[pin])
spring_file('thermostat-spring',13.8,1.35,23,8)
ring_file('thermostat-seal',23,1.1)
# Inlet steel pipe with open lumen and separate O-ring, plus moulded hose.
# Pipe shape approximate, no guarantee of actual bends or length.
pts=[(0,0,0),(18,0,0),(38,0,-3),(54,0,-14),(62,0,-29),(74,0,-73),(93,0,-89),(129,0,-94),(161,0,-94)]
pipe=tube('cooling.inlet_pipe.open_bent_steel_pipe',pts,14,11.5,steel)
bead1=lathe('cooling.inlet_pipe.sealing_lip',[(11.5,0),(15,0),(15,4),(14,6),(11.5,6)],mach,n=80,axis='X')
bead2=lathe('cooling.inlet_pipe.hose_bead',[(11.5,156),(14,156),(15.5,158),(15.5,162),(11.5,162)],mach,n=80,centre=(0,0,-94),axis='X')
tab=block('cooling.inlet_pipe.mount_ear',(89,0,-110),(27,4,24),steel,3)
cut(tab,cylinder('_pipe_tab_bore',3.3,13,(89,0,-116),steel,'Y',48))
save('inlet-pipe',[pipe,bead1,bead2,tab])
ring_file('inlet-pipe-oring',14,1.65)
hose=tube('cooling.bypass_hose.open_moulded_hose',[(0,0,0),(22,0,0),(40,0,4),(52,0,16),(59,0,39),(59,0,61)],9,6.1,rubber)
save('bypass-hose',[hose])
# Spring clamp with two formed ears, actual open band.
def clamp(name,r,w):
 a0=.08;a1=math.tau-.08;pts=[]
 # curved metal strap with open ends and stamped tabs
 vs=[];fs=[];n=96
 for j in range(n+1):
  a=a0+(a1-a0)*j/n
  for x,v in [(-w/2,r),(-w/2,r+1.1),(w/2,r+1.1),(w/2,r)]:vs.append((x,v*cos(a),v*sin(a)))
 for j in range(n):
  for k in range(4):fs.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 fs.extend([(3,2,1,0),tuple(4*n+k for k in range(4))])
 objs=[mesh('cooling.'+name+'.open_spring_band',vs,fs,zinc)]
 for s in [-1,1]:
  ear=block('cooling.'+name+'.plier_ear',(0,r+4,s*3),(w,8,2.4),zinc,1)
  objs.append(ear)
 save(name,objs)
clamp('bypass-clamp',9,7)
clamp('inlet-pipe-clamp',16,10)
bolt('thermostat-bolt',3.65,26,6.5,5,18,1.25)
bolt('inlet-pipe-bolt',2.85,16,5.6,4,13)
print('COOLING_ALL_COMPONENTS_GENERATED',flush=True)
