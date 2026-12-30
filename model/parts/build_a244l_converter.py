"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_ONLY','').split(',')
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




steel=mat('Machined hardened steel appearance',(.48,.50,.52),.85,.32)
zinc=mat('Plated transmission fastener',(.62,.63,.61),.82,.32)
stamped=mat('Dark stamped steel converter shell',(.31,.29,.27),.8,.4)
cast=mat('Cast aluminium front pump housing',(.50,.52,.54),.66,.45)
bronze=mat('Bronze thrust washer appearance',(.66,.46,.23),.82,.33)
friction=mat('Lock-up clutch friction material',(.27,.18,.095),.12,.75)
rubber=mat('ATF resistant seal appearance',(.045,.04,.038),.01,.65)
def save(n,objs):return group('a244l_'+n.replace('-','_')+'_physical',objs,'a244l-'+n+'.glb')
def ring(n,r0,r1,w,y,m,axis='Z',centre=(0,0,0)):
 return lathe(n,[(r0,y-w/2),(r1,y-w/2),(r1,y+w/2),(r0,y+w/2)],m,n=96,axis=axis,centre=centre)
def sweep(n,pts,outer,inner,m,segments=48):
 # Open, hollow bent tube; use transported frame with nonparallel reference.
 vs=[];fs=[];N=len(pts);last_u=None
 for i,p in enumerate(pts):
  tangent=(Vector(pts[min(i+1,N-1)])-Vector(pts[max(i-1,0)])).normalized()
  if last_u is None:
   ref=Vector((0,0,1)) if abs(tangent.z)<.95 else Vector((0,1,0));u=tangent.cross(ref).normalized()
  else:u=(last_u-tangent*last_u.dot(tangent)).normalized()
  last_u=u;v=tangent.cross(u).normalized()
  for r in [outer(i,N) if callable(outer) else outer,inner(i,N) if callable(inner) else inner]:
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

# X is crank axis; negative X toward the transaxle. Local X=0 at rear
# crank flange face (world -204.5 mm). No measured OEM geometry asserted.
def axis_ring(n,inner,outer,width,x,m):
 return lathe(n,[(inner,x-width/2),(outer,x-width/2),(outer,x+width/2),(inner,x+width/2)],m,n=144,axis='X')
def drill_pattern(o,r,pr,count,x,m,phase=0):
 for j in range(count):
  a=phase+2*pi*j/count
  cut(o,cylinder('_through_bore',r,30,(x,pr*cos(a),pr*sin(a)),m,'X',64))
def axial_bolt(n,r,L,head,washer):
 # Same local bolt datum (+ glTF Y head) as prior catalogue; assemblies rotate.
 return bolt(n,r,L,head,washer)
# OE 32101-16021 welded drive plate and starter ring. Six lightening
# holes and six mounting holes modelled from EPC drawing; tooth count visual.
plate=lathe('driveplate.pressed_open_steel_disc',[(12.2,-4),(45,-4),(54,-5.8),(110,-8),(130,-8),(130,-4.8),(110,-4.8),(54,-2.6),(45,-1),(12.2,-1)],stamped,n=176,axis='X')
drill_pattern(plate,4.3,31,6,-3,stamped)
drill_pattern(plate,21,76,6,-6,stamped,pi/6)
drill_pattern(plate,4.4,106,6,-6,stamped,pi/6)
save('drive-plate',[plate])
# Solid annulus with separate trapezoidal starter teeth, actual open centre.
def toothed_ring(n,teeth,root,tip,inner,x0,x1,m,internal=False):
 N=teeth*4;v=[];f=[]
 for x in [x0,x1]:
  for k in range(N):
   a=(k+.0)*2*pi/N
   r=(tip if k%4 in [1,2] else root)
   # for internal teeth, 'inner' is actually outer circular boundary
   v.extend([(x,r*cos(a),r*sin(a)),(x,inner*cos(a),inner*sin(a))])
 for k in range(N):
  l=(k+1)%N;a=2*k;b=2*l;c=2*N
  f.extend([(a,b,b+c,a+c),(a+1,a+1+c,b+1+c,b+1),(a,a+1,b+1,b),(a+c,b+c,b+1+c,a+1+c)])
 return mesh(n,v,f,m,False)
save('starter-ring-gear',[toothed_ring('driveplate.open_starter_ring_gear',108,132.0,136.2,128.5,-9,-1,steel)])
def spacer(n,thick):
 z=axis_ring(n,12.2,45,thick,0,steel);drill_pattern(z,4.3,31,6,0,steel);return z
save('drive-front-spacer',[spacer('driveplate.front_spacer_six_holes',1.5)])
save('drive-rear-spacer',[spacer('driveplate.rear_spacer_six_holes',1.8)])
save('drive-crank-bolt',axial_bolt('driveplate.crank_bolt',5,19,8.7,10.5))
save('converter-mount-bolt',axial_bolt('driveplate.converter_mount_bolt',4,12,7.2,8.5))
# Converter exterior is two welded bowl forms with pilot aperture and neck.
front=lathe('converter.closed_front_cover_open_pilot',[(12.3,-14),(23,-14),(60,-16),(90,-21),(106,-31),(116,-45),(116,-51),(112.8,-51),(112.8,-45),(103,-33),(88,-24),(59,-19),(23,-17),(12.3,-17)],stamped,n=176,axis='X')
save('converter-front-cover',[front,lathe('converter.pilot_hollow_recess',[(12.3,-22),(18,-22),(18,-10),(12.3,-10)],steel,n=96,axis='X')])
back=lathe('converter.rear_welded_impeller_shell',[(20,-116),(32,-116),(65,-113),(93,-104),(109,-89),(116,-70),(116,-51),(112.8,-51),(112.8,-70),(106,-87),(91,-101),(63,-110),(32,-113),(20,-113)],stamped,n=176,axis='X')
save('converter-rear-cover',[back])
pad=block('converter.welded_mounting_pad',(-18,0,0),(20,22,26),steel,4)
cut(pad,cylinder('_through_mounting_hole',3.6,36,(-18,0,0),steel,'X',72))
save('converter-pad',[pad])
save('converter-pump-hub',[lathe('converter.open_pump_drive_hub',[(15.5,-159),(19,-159),(19,-114),(27,-114),(27,-109),(15.5,-109)],steel,n=128,axis='X')])
# Actual splined central turbine sleeve; teeth are illustrative, no tooth
# count or torque specification is claimed.
save('converter-turbine-hub',[lathe('converter.hollow_turbine_sleeve',[(10.5,-78),(18,-78),(18,-56),(24,-53),(24,-49),(10.5,-49)],steel,n=112,axis='X'),
 toothed_ring('converter.internal_visual_spline',22,12.0,10.5,15.5,-75,-53,steel,True)])
# Pump, turbine and stator each have real curved sheet vanes, independently
# instanced in the assembly; representative blade counts, not design data.
def vane(n,x0,x1,r0,r1,arc,m,reverse=False,end_slope=(0,0)):
 vs=[];fs=[];A=14;B=6
 for side in [-1,1]:
  for j in range(A+1):
   t=j/A;r=r0+(r1-r0)*t
   for k in range(B+1):
    u=k/B
    a0=x0+end_slope[0]*t*t; a1=x1+end_slope[1]*t*t
    x=a0+(a1-a0)*u + 3*sin(pi*t)*sin(pi*u)
    theta=arc*(.25*t+.75*t*t+(.25 if reverse else -.25)*u*sin(pi*t))
    d=side*.65/r
    vs.append((x,r*cos(theta+d),r*sin(theta+d)))
 N=(A+1)*(B+1)
 for j in range(A):
  for k in range(B):
   q=j*(B+1)+k;w=q+B+1
   fs.extend([(q,q+1,w+1,w),(q+N,w+N,w+1+N,q+1+N)])
 for j in [0,A]:
  for k in range(B):
   q=j*(B+1)+k;fs.append((q,q+N,q+1+N,q+1))
 for k in [0,B]:
  for j in range(A):
   q=j*(B+1)+k;w=q+B+1;fs.append((q,w,w+N,q+N))
 return mesh(n,vs,fs,m,False)
# Pump inner torus hub + outer pressed bowl (one physical backing plate),
# blades register between both annular outlines.
save('impeller-backplate',[lathe('converter.pump_toroidal_backplate',[(32,-106),(54,-106),(83,-99),(102,-86),(108,-72),(105,-71),(100,-83),(81,-96),(54,-103),(32,-103)],stamped,n=160,axis='X')])
save('impeller-inner-ring',[lathe('converter.pump_inner_flow_ring',[(43,-101),(54,-101),(75,-89),(85,-78),(83,-76),(72,-87),(53,-98),(43,-98)],steel,n=144,axis='X')])
save('impeller-vane',[vane('converter.pump_single_curved_vane',-73,-103,55,105,.19,steel,end_slope=(-1,21))])
save('turbine-shell',[lathe('converter.turbine_pressed_bowl',[(18,-48),(32,-48),(60,-43),(87,-44),(106,-54),(110,-65),(106,-67),(102,-56),(85,-47),(60,-46),(32,-51),(18,-51)],stamped,n=160,axis='X')])
save('turbine-inner-ring',[lathe('converter.turbine_inner_flow_ring',[(43,-54),(53,-51),(75,-55),(87,-64),(84,-67),(73,-58),(53,-54),(43,-57)],steel,n=144,axis='X')])
save('turbine-vane',[vane('converter.turbine_single_curved_vane',-52,-78,52,105,-.20,steel,True,end_slope=(-8,4))])
save('stator-hub',[axis_ring('converter.stator.open_center_hub',19,34,17,-77,cast)])
save('stator-outer-ring',[axis_ring('converter.stator.outer_flow_ring',62,67,9,-77,cast)])
save('stator-vane',[vane('converter.stator_single_curved_vane',-72,-82,33,63,.30,cast)])
save('stator-oneway-outer',[axis_ring('converter.stator_one_way_outer_race',21,30,13,0,steel)])
save('stator-oneway-inner',[axis_ring('converter.stator_one_way_inner_race',15.7,20,13,0,steel)])
save('stator-oneway-sprag',[block('converter.stator_oneway_sprag_lobe',(0,0,0),(11,3.4,4.2),steel,.8)])
save('stator-thrust-washer',[axis_ring('converter.open_stator_thrust_washer',17,30,2,0,bronze)])
# Lock-up clutch piston and damper parts, only generic teaching section.
save('lockup-piston',[lathe('converter.lockup.open_annular_piston',[(16,-29),(40,-29),(55,-31),(94,-30),(106,-26),(106,-23),(95,-26),(55,-28),(40,-26),(16,-26)],stamped,n=176,axis='X')])
save('lockup-friction',[axis_ring('converter.lockup.friction_annulus',91,105.5,1.5,-24,friction)])
damper=axis_ring('converter.lockup.damper_open_plate',18,82,3,-34,steel)
for k in range(4):
 a=pi/2*k; window=block('_spring_window',(-34,61*cos(a),61*sin(a)),(10,26,12),steel,2);window.rotation_euler.x=a+pi/2;cut(damper,window)
save('lockup-damper',[damper])
save('lockup-spring',[path('converter.damper_helical_spring',[(5.2*cos(2*pi*6*t),5.2*sin(2*pi*6*t),t*23-11.5) for t in [j/360 for j in range(361)]],1.0,steel)])
save('lockup-retainer-rivet',[cylinder('converter.lockup.rivet_head',3.2,2,(0,0,1),steel),cylinder('converter.lockup.rivet_shank',2.1,5,(0,0,-2.5),steel)])
# Transmission front pump: cover plane around X=-150, hollow chamber and
# eccentric inner/outer gears. Tooth count and operational geometry illustrative.
pump=lathe('front_pump.open_cast_body',[(19,-164),(112,-164),(115,-159),(115,-147),(105,-144),(55,-144),(55,-159),(19,-159)],cast,n=176,axis='X')
# Seven through fastener bores in outer flange.
drill_pattern(pump,4.5,100,7,-154,cast)
crescent=cylinder('front_pump.integrated_crescent',32,13.5,(-152.75,6,0),cast,'X',144)
cut(crescent,cylinder('_crescent_drive_clearance',29,18,(-152.75,0,0),cast,'X',144))
save('front-pump-body',[pump,crescent,axis_ring('front_pump.open_steel_bushing',19,24,6,-160,bronze)])
save('front-pump-o-ring',[axis_ring('front_pump.external_o_ring',112.2,115.5,3,-151,rubber)])
save('front-pump-seal',[lathe('front_pump.front_radial_lip_seal',[(19,-3),(26,-3),(27,-2),(27,2),(25,3),(19,3),(19.5,1)],rubber,n=144,axis='X')])
save('front-pump-drive-gear',[toothed_ring('front_pump.internal_drive_gear',12,25,28,19,-158,-146,steel)])
save('front-pump-driven-gear',[toothed_ring('front_pump.outer_internal_gear',13,38,34,46,-158,-146,steel,True)])
# Separate stator shaft / rear pump cover with actual axial passages.
stator=axis_ring('front_pump.stator_support_radial_plate',12,106,6,-166,cast)
drill_pattern(stator,3.2,89,8,-166,cast)
save('front-pump-stator-shaft',[stator,lathe('front_pump.open_stator_support_shaft',[(10.5,-181),(14,-181),(15,-158),(15,-135),(15,-81),(14,-67),(10.5,-67)],steel,n=112,axis='X'),
 toothed_ring('front_pump.stator_outer_visual_spline',24,14,15.5,10.5,-87,-70,steel)])
save('front-pump-stator-bolt',axial_bolt('front_pump.stator_support_bolt',3,14,5.5,6.8))
save('front-pump-mount-bolt',axial_bolt('front_pump.mount_bolt',4,25,7.2,9))
save('front-pump-thrust-race',[axis_ring('front_pump.open_thrust_bearing_race',15.7,29,2,0,steel)])
save('front-pump-thrust-washer',[axis_ring('front_pump.stator_clutch_drum_thrust_washer',15.5,25,1.8,0,bronze)])
seal_ring=axis_ring('front_pump.clutch_drum_open_seal_ring',13.5,15.6,1.8,0,rubber)
cut(seal_ring,block('_split_gap',(0,16,0),(4,8,.9),rubber))
save('front-pump-seal-ring',[seal_ring])
print('A244L CONVERTER AND PUMP DRAFT GLBS COMPLETE')
