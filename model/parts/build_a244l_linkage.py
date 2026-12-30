"""Original illustrative A244L parking linkage, throttle cable, cooler tubes and fasteners."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_LINK_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_LINK_ONLY','').split(',')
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
def axial_bolt(n,r,L,head,washer):return bolt(n,r,L,head,washer)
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

from linkage_datum import COOLER_ROUTES, throttle_path, park_rod_path
black=mat('Cable sheath polymer',(.055,.058,.061),.03,.62)
brass=mat('Brass hydraulic fittings',(.58,.42,.19),.82,.36)
spring=mat('Heat treated spring steel',(.24,.26,.29),.82,.34)
def zplate(n,outline,z0,z1,m):
 N=len(outline);v=[(x,y,z) for z in (z0,z1) for x,y in outline];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
 f += [(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
 return mesh(n,v,f,m,False)
def hole(o,x,y,r,z=0,dep=30):cut(o,cylinder('_hole',r,dep,(x,y,z),steel,verts=72))
def eye_plate(n,outline,holes,thick,m):
 o=zplate(n,outline,-thick/2,thick/2,m)
 for x,y,r in holes:hole(o,x,y,r)
 return o
def torus_path(n,R,wire,m,z=0,a0=0,a1=2*pi,cyc=True):
 return path(n,[(R*cos(a0+(a1-a0)*k/96),R*sin(a0+(a1-a0)*k/96),z) for k in range(96 if cyc else 97)],wire,m,cyc)
def torsion_coil(n,R,wire,pitch,turns,m):
 pts=[(R*cos(2*pi*turns*k/240),R*sin(2*pi*turns*k/240),pitch*turns*k/240) for k in range(241)]
 pts=[(R+20,0,-3),(R,0,0)]+pts[1:]+[(R,-12,pitch*turns),(R-10,-18,pitch*turns)]
 return path(n,pts,wire,m)
def solid_rod(n,pts,radii,m):
 return path(n,pts,radii,m)
# Selector shaft and parking rod/cam. Local axis Z for short hardware.
save('link-manual-shaft',[lathe('selector.stepped_shaft',[(.01,-12),(4,-12),(4,-7),(6,-7),(6,9),(5.9,10),(5.9,85),(8,85),(8,91),(5,91),(5,98),(.01,98)],steel),
 helix('selector.external_thread',4,4.7,-11,-2,1.1,zinc)])
# Lever lower edge contains stepped detent profile; two open holes.
lever=eye_plate('selector.manual_valve_detent_lever',[(-9,-10),(7,-11),(17,-7),(26,0),(29,11),(27,18),(33,22),(30,29),(22,24),(19,30),(12,26),(8,30),(2,25),(-6,26),(-13,18),(-15,3)],[(0,0,6),(18,9,3.5)],5,steel)
save('link-manual-lever',[lever])
save('link-lever-pin',[sectors('selector.roll_pin',1.15,2, -7,7,.14,2*pi-.14,spring,96)])
save('link-shaft-seal',[ring('selector.seal_housing',5.8,11,5,0,rubber),lathe('selector.radial_lip',[(5.65,-2.7),(7.8,-2.7),(7,1.8),(5.75,.9)],rubber)])
save('link-shaft-spacer',[ring('selector.hollow_spacing_collar',6.05,10,8,0,steel)])
save('link-shaft-retainer',[torus_path('selector.open_wire_retaining_clip',6.3,1.1,spring,a0=.4,a1=2*pi-.4,cyc=False)])
save('link-shaft-washer',[ring('selector.flat_thrust_washer',6.1,11,1.5,0,zinc)])
ext=eye_plate('selector.external_control_lever',[(-10,-10),(8,-10),(14,-5),(17,10),(47,17),(52,22),(51,34),(41,39),(30,36),(4,15),(-9,9)],[(0,0,5.8),(42,28,4.0)],4.5,zinc)
save('link-external-lever',[ext])
save('link-external-nut',[open_hex('selector.shaft_nut',8,4.6,7,0,zinc)])
save('link-external-washer',[ring('selector.nut_lock_washer',4.8,8.5,1.5,0,spring)])
# Spring-loaded parking rod is supplier assembly; virtual spring/cam portions.
save('link-parking-rod',[path('parking.form_bent_rod',park_rod_path,3.3,steel)])
save('link-rod-cam',[lathe('parking.rod.sliding_taper_cam',[(3.5,-12),(7.2,-12),(10,-7),(10,7),(6,13),(3.5,13)],steel)])
save('link-rod-spring',[path('parking.rod.coil_spring',[(5.5*cos(k*2*pi/40),5.5*sin(k*2*pi/40),-11+k*22/240) for k in range(241)],.95,spring)])
save('link-rod-retainer',[ring('parking.rod.end_collar',3.5,7,2.5,0,zinc)])
# Forged pawl with pivot bore and hooked working tip; no exact contact geometry.
pawl=eye_plate('parking.forged_hook_pawl',[(-11,-10),(4,-13),(15,-6),(22,3),(39,3),(56,-1),(66,2),(70,8),(65,14),(53,14),(45,10),(32,11),(20,17),(10,19),(-5,14),(-13,5)],[(0,0,7.25)],10,steel)
save('link-pawl',[pawl])
save('link-pawl-shaft',[lathe('parking.pawl_pivot',[(.01,-18),(6.8,-18),(7.1,-14),(7.1,15),(6.1,15),(6.1,18),(7.1,18),(7.1,20),(.01,20)],steel)])
save('link-pawl-spring',[torsion_coil('parking.pawl_return_torsion_spring',8.7,1.45,3.1,4,spring)])
save('link-pawl-shaft-clamp',[eye_plate('parking.pivot_shaft_lock_plate',[(-8,-9),(9,-9),(17,-4),(17,10),(9,15),(2,8),(-8,4)],[(5,0,4)],3,zinc)])
save('link-pawl-clamp-bolt',bolt('parking.shaft_clamp_bolt',3,12,5.6,7))
stop=eye_plate('parking.stamped_stopper_plate',[(-15,-13),(15,-13),(21,-4),(20,19),(8,23),(-3,17),(-18,20),(-21,6)],[(0,0,9),(-13,-6,4.2),(13,14,4.2)],4,zinc)
save('link-pawl-stopper',[stop])
save('link-pawl-stopper-bolt',bolt('parking.stopper_plate_bolt',4,22,7,9))
save('link-cam-guide',[lathe('parking.hollow_cam_guide',[(9.8,-11),(13,-11),(13,-7),(11.6,-6),(11.6,12),(9.8,12)],steel)])
save('link-spring-guide',[lathe('parking.hollow_spring_guide',[(6.7,-9),(11,-9),(11,-5),(9,-5),(9,10),(6.7,10)],steel)])
save('link-parking-lock-sleeve',[lathe('parking.lock_sleeve',[(7,-8),(10,-8),(11,-3),(11,5),(9,9),(7,9)],steel)])
# Throttle cable sheath and wire, separated to show the physical innards.
save('link-throttle-sheath',[sweep('throttle_cable.open_bowden_inner_tube',throttle_path,3.7,1.7,black,32)])
save('link-throttle-wire',[path('throttle_cable.sliding_core',throttle_path,1.15,steel)])
save('link-throttle-end',[lathe('throttle.adjustable_threaded_ferrule',[(1.5,-15),(4.4,-15),(4.4,8),(7,8),(7,13),(4,13),(4,17),(1.5,17)],zinc),helix('throttle.adjuster_thread',4.4,5,-13,6,1.25,zinc)])
save('link-throttle-boot',[lathe('throttle.rubber_bellows',[(2,-16),(4,-16)]+[(r,-14+j*2.1) for j,r in enumerate([5,7,5,7,5,7,5,7,5,7,5,4])]+[(2,11)],rubber)])
save('link-throttle-clamp',[eye_plate('throttle.cable_support_clip',[(-15,-7),(1,-7),(6,-3),(6,-1),(2,0),(2,8),(7,8),(8,2),(13,0),(15,6),(15,11),(-15,11)], [(-8,2,3.3)],2.3,zinc)])
# ATF circuit: two distinct bent rigid metal tubes, two separate rubber hoses.
for key,route in COOLER_ROUTES.items():
 save('cooler-'+key+'-tube',[sweep('atf.'+key+'.formed_steel_tube',route['tube'],5.0,3.5,zinc,40)])
 save('cooler-'+key+'-hose',[sweep('atf.'+key+'.rubber_hose_with_open_lumen',route['hose'],8.4,5.15,rubber,40)])
def union_hardware(n,r,dep,hexrad):
 return [lathe(n+'.bored_core',[(4.6,-dep),(r,-dep),(r,-4),(r+1,-3),(r+1,6),(5.2,7),(5.2,14),(3.8,14),(3.8,-dep)],brass),
 open_hex(n+'.hex_flats',hexrad,r-.2,8,0,brass),helix(n+'.thread',r,r+.48,-dep+1,-4,1.25,brass)]
save('cooler-union-in',union_hardware('atf.inlet_union',7.1,16,11.5))
save('cooler-union-out',union_hardware('atf.outlet_union',7.2,14,12))
save('cooler-union-oring',[torus_path('atf.union_oring',7.7,1.5,rubber)])
for n,R in [('hose-clamp-one',9),('hose-clamp-two',9.4)]:
 save('cooler-'+n,[sectors('atf.spring_band',R-1,R+1.4,-5,5,.12,2*pi-.22,spring,96),block('atf.clamp_end_tab_one',(R+4,2,0),(8,2.8,10),spring,1),block('atf.clamp_end_tab_two',(R+4,-3,0),(8,2.8,10),spring,1)])
# One bent clamp with true open tube channels and rubber isolation cushions.
c=eye_plate('atf.two_tube_support_bracket',[(-15,-14),(17,-14),(20,-8),(20,46),(-16,46),(-20,42),(-20,-9)],[(0,-7,3.4),(0,5,7.3),(0,39.05,7.3)],3,zinc)
save('cooler-tube-clamp',[c])
save('cooler-tube-cushion',[sectors('atf.split_rubber_isolator',5.1,7.3,-5,5,.06,2*pi-.06,rubber,96)])
save('cooler-clamp-bolt',bolt('atf.tube_bracket_mounting_bolt',3,14,5.7,7.5))
print('A244L_LINKAGE_GENERATED')
