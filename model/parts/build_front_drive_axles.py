"""Original illustrative front axle shafts and homokinetic joints for EXZ10."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AXLE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AXLE_ONLY','').split(',')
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
def save(n,objs):return group('front_axle_'+n.replace('-','_')+'_physical',objs,'front-axle-'+n+'.glb')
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

dark=mat('Black surface treated shaft steel',(.18,.20,.21),.8,.42)
polished=mat('Polished joint track steel',(.56,.58,.60),.9,.26)
boot=mat('Flexible molded black rubber CV gaiter',(.035,.037,.04),.02,.62)
boot_band=mat('Bright stainless CV clamp band',(.61,.64,.65),.9,.27)
grease=mat('Dark gray lubricated needle cage',(.24,.25,.26),.7,.45)
# X axis points from differential toward hub. Source assets use an unmeasured
# illustrative axial datum. Separate small hardware is modeled at its centre.
def axprofile(n,profile,m,N=112):return lathe(n,profile,m,n=N,axis='X')
def lobe_tube(n,outer,inner,m,N=144):
 # A ring loft with shaped cross sections. Closed surface connects outer,
 # open inner and end walls. Each radius function receives an angle.
 vv=[];ff=[]
 for x,r in outer+list(reversed(inner)):
  for j in range(N):
   a=2*pi*j/N;rr=r(a) if callable(r) else r
   vv.append((x,-rr*sin(a),rr*cos(a)))
 M=len(outer)+len(inner)
 for k in range(M):
  for j in range(N):ff.append((k*N+j,k*N+(j+1)%N,((k+1)%M)*N+(j+1)%N,((k+1)%M)*N+j))
 return mesh(n,vv,ff,m)
def ridged_rod(n,x0,x1,r,teeth,m,N=4):
 # Straight spline peaks/valleys; no manufacturing dimensions asserted.
 points=[];fs=[];count=teeth*N
 for x in (x0,x0+1,x1-1,x1):
  for j in range(count):
   a=2*pi*j/count
   rho=r*(.87 if j%N in (0,N-1) else 1)
   if x in (x0,x1):rho*=.94
   points.append((x,rho*cos(a),rho*sin(a)))
 for k in range(3):
  for j in range(count):fs.append((k*count+j,k*count+(j+1)%count,(k+1)*count+(j+1)%count,(k+1)*count+j))
 fs.extend([tuple(reversed(range(count))),tuple(range(3*count,4*count))])
 return mesh(n,points,fs,m,True)
def lobes(base,amp,count):return lambda a:base+amp*(.5+.5*cos(count*a))**2
# Tulip cup: open toward positive X; tracks are actual recessed lobes.
inner_cup=lobe_tube('tripod.tulip_three_recessed_tracks',[(0,17),(8,lobes(30,8,3)),(16,lobes(34,7,3)),(58,lobes(34,7,3)),(63,lobes(31,7,3))],[(0,.08),(9,18),(13,lobes(21,12.5,3)),(59,lobes(21,12.5,3)),(63,lobes(23,12.5,3))],dark)
# A bored small opening at rear is an illustrative shaft join. Stub part is
# permanently integral to cup, so the lobed housing and splined stub are one GLB.
save('inner-tulip',[inner_cup,axprofile('tripod.integral_differential_stub',[(.08,-38),(11,-38),(12,-34),(12,-12),(16,-10),(16,-1),(17,2),(.08,2)],steel),ridged_rod('tripod.differential_splines',-35,-15,13,23,polished)])
save('inner-dust-cover',[axprofile('pressed_dust_deflector',[(13,-3),(19,-3),(24,1),(32,4),(32,2),(24,-1),(19,-5),(13,-5)],stamped)])
save('inner-diff-snap',[sectors('split_differential_snap_ring',10.9,13.5,-1,1,.30,2*pi-.30,dark,96)])
# Tripod spider with real central spline-like bore and 3 integral trunnions.
star=axprofile('tripod.spider_hub_open_bore',[(10,-11),(18,-11),(19,-7),(19,7),(18,11),(10,11)],polished)
sp=[star]
for j in range(3):
 a=2*pi*j/3;u=Vector((0,-sin(a),cos(a)))
 o=cylinder('tripod.radial_trunnion_'+str(j+1),6.8,21,tuple(u*18),polished,verts=48)
 o.rotation_euler=Vector((0,0,1)).rotation_difference(u).to_euler()
 sp.append(o)
save('tripod-star',sp)
save('tripod-roller',[lathe('tripod.crowned_hollow_roller',[(10.2,-7),(11.9,-7),(13.2,-4),(13.8,0),(13.2,4),(11.9,7),(10.2,7)],polished,n=80)])
save('tripod-needle-cage',[lathe('tripod.open_needle_cage',[(7.7,-6.75),(10,-6.75),(10,-5.5),(8.6,-5.5),(8.6,5.5),(10,5.5),(10,6.75),(7.7,6.75)],grease,n=72)])
save('tripod-needle',[cylinder('tripod.individual_needle',.9,10.7,(0,0,0),polished,verts=16)])
save('tripod-roller-thrust',[ring('tripod.roller_end_washer',7.1,11,1.25,0,zinc)])
save('shaft-snap',[sectors('tripod.shaft_C_retainer',10,12.65,-1,1,.27,2*pi-.27,dark,96)])
# Outer Rzeppa-style joint. Six lobed recesses in the internal bowl, with
# rounded external form. Housing, sealing land, and spindle are integral.
bowl=lobe_tube('outer_cv.six_groove_hollow_bowl',[(-33,34),(-26,40),(-13,43),(5,42),(19,33),(28,19)],[(-33,lobes(27,8,6)),(-24,lobes(26,7,6)),(-10,lobes(24,8,6)),(6,lobes(24,7,6)),(17,lobes(19,6,6)),(28,.1)],polished)
stub=axprofile('outer_cv.integral_hub_spindle',[(.05,22),(18,22),(19,31),(16.6,35),(15.1,37),(15.1,62),(12,64),(12,79),(10,82),(.05,82)],steel)
cut(stub,cylinder('_axle_cotter_pin_cross_bore',1.65,35,(79,0,0),steel,'Y',48))
thread=helix('outer_cv.hub_spindle_visual_thread',12,12.8,64,76,1.5,polished);thread.rotation_euler.y=pi/2
save('outer-housing',[bowl,stub,ridged_rod('outer_cv.hub_spindle_splines',37,63,15.5,26,polished),thread])
# Spherical cage with six open windows, made by real booleans. Rounded ring
# profile leaves open axial path for shaft.
ca=axprofile('outer_cv.spherical_cage',[(23,-15),(27,-15),(30,-8),(31,-1),(30,8),(27,15),(23,15),(25,8),(26,0),(25,-8)],steel)
for j in range(6):
 a=2*pi*j/6;u=Vector((0,-sin(a),cos(a)))
 tool=block('_cage_window',tuple(u*27),(15,17,20),steel,1.6)
 tool.rotation_euler.x=a
 cut(ca,tool)
save('outer-cage',[ca])
def inner_star_r(base,amp):return lambda a:base+amp*(.5-.5*cos(6*a))**2
save('outer-star',[lobe_tube('outer_cv.inner_star_six_ball_tracks',[(-10,inner_star_r(16.5,5)),(-6,inner_star_r(17,5.8)),(6,inner_star_r(17,5.8)),(10,inner_star_r(16.5,5))],[(-10,11.5),(10,11.5)],polished)])
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=.007,location=(0,0,0));ball=bpy.context.object;ball.name='outer_cv.individual_hardened_ball';ball.data.materials.append(polished)
for p in ball.data.polygons:p.use_smooth=True
save('outer-ball',[ball])
save('outer-snap',[sectors('outer_cv.shaft_snap_ring',10.2,13,-1,1,.30,2*pi-.30,dark,96)])
# Different centre shafts; dimensions approximate from the model assembly
# rather than a measured physical half-shaft. Origin at tripod centre.
for side,L in [('short',218),('long',718)]:
 save('shaft-'+side,[axprofile('drive_shaft.'+side+'.stepped_core',[(.04,-16),(10.2,-16),(10.2,14),(12.3,18),(12.3,29),(13.0,36),(13.0,L-45),(12.2,L-34),(12.2,L-22),(11.0,L-18),(11.0,L+12),(.04,L+12)],dark),
 ridged_rod('drive_shaft.'+side+'.inboard_splines',-15,14,10.9,22,polished),ridged_rod('drive_shaft.'+side+'.outboard_splines',L-16,L+12,12,24,polished)])
# Bellows with actual wall thickness and unobstructed openings. Inner boot
# starts at the tulip flange; outer boot points inward from its cup flange.
def bellows(n,stations,m):
 outer=[(r,x) for x,r in stations]; inner=[(r-2.5,x) for x,r in reversed(stations)]
 return axprofile(n,outer+inner,m,96)
save('inner-boot',[bellows('inner_cv.rubber_bellows',[(54,35),(59,35),(62,32),(68,39),(75,39),(80,27),(85,33),(92,33),(97,22),(103,27),(110,27),(118,15),(125,15)],boot)])
save('outer-boot',[bellows('outer_cv.rubber_bellows',[(-97,15),(-90,15),(-85,23),(-78,26),(-74,20),(-68,31),(-62,34),(-57,26),(-51,39),(-45,40),(-40,34),(-34,38),(-28,38)],boot)])
def clamp(n,R,width):
 band=axprofile(n+'.metal_band',[(R-0.1,-width/2),(R+.8,-width/2),(R+.8,width/2),(R-0.1,width/2)],boot_band,96)
 buckle=block(n+'.crimp_buckle',(0,0,R+2),(width+1,8,3.3),boot_band,.55)
 return [band,buckle]
save('inner-boot-large-clamp',clamp('inner_boot.large_clamp',35,7))
save('inner-boot-small-clamp',clamp('inner_boot.small_clamp',15,6))
save('outer-boot-large-clamp',clamp('outer_boot.large_clamp',38,8))
save('outer-boot-small-clamp',clamp('outer_boot.small_clamp',15,6))
save('dynamic-damper',[axprofile('right_drive_shaft.rubber_damper',[(13,-19),(18,-19),(25,-14),(27,-9),(27,9),(25,14),(18,19),(13,19)],boot)])
save('dynamic-damper-clamp',clamp('right_drive_shaft.damper_clamp',18,7))
print('FRONT_AXLES_GEOMETRY_GENERATED')
