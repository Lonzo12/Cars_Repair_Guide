"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_DIFF_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_DIFF_ONLY','').split(',')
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

# A244L-01A approximate cast housing; same X axis and interface datum as
# converter. Blender transverse axes Y rear (glTF -Z), Z up (glTF +Y).
# Actual cast outline reference: EXZ10 EPC 350603B, 430152A and photos.
D=(155,-46) # differential centre in transverse plane
PIN=(82,14) # approximate final drive pinion centre; not a gear design
cast_dark=mat('Rough grey oxidized aluminium casting',(.45,.47,.48),.55,.61)
panmat=mat('Stamped painted steel ATF sump',(.16,.17,.17),.65,.42)
gasket=mat('ATF gasket dark composite',(.17,.125,.09),.04,.83)
black=mat('Black plastic oil level grip',(.055,.06,.065),.06,.52)
def union(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Joined casting feature','BOOLEAN');b.object=c;b.operation='UNION';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def solid_outline(name,stations,m):
 # Each station is X and a consistently ordered cross section of (Y,Z).
 n=len(stations[0][1]);vs=[(x,y,z) for x,q in stations for y,z in q];fs=[]
 for j in range(len(stations)-1):
  for k in range(n):fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
 fs.append(tuple(reversed(range(n))));fs.append(tuple((len(stations)-1)*n+k for k in range(n)))
 return mesh(name,vs,fs,m,False)
def circle(r,c=(0,0),n=120):return [(c[0]+r*cos(2*pi*k/n),c[1]+r*sin(2*pi*k/n)) for k in range(n)]
def silhouette(main,diff,centre=D,n=144):
 # A continuous two-lobe outline; fuse casting regions along outer envelope.
 C=(60,-17);ret=[]
 for j in range(n):
  a=2*pi*j/n;u=(cos(a),sin(a));radii=[]
  for (cx,cz),r in [((0,0),main),(centre,diff)]:
   dx,dz=cx-C[0],cz-C[1];p=dx*u[0]+dz*u[1];d=r*r-dx*dx-dz*dz+p*p
   if d>=0:radii.append(p+sqrt(d))
  ret.append((C[0]+max(radii)*u[0],C[1]+max(radii)*u[1]))
 return ret
def bore_shape(name,stations,c,m):
 return solid_outline(name,[(x,circle(r,c)) for x,r in stations],m)
def ax_cyl(name,r,w,x,y,z,m,verts=80):return cylinder(name,r,w,(x,y,z),m,'X',verts)
def axial_ring(name,r0,r1,w,x,m,c=(0,0)):
 return lathe(name,[(r0,x-w/2),(r1,x-w/2),(r1,x+w/2),(r0,x+w/2)],m,144,(0,*c),'X')
def radial_holes(o,points,r,x,w,m):
 for y,z in points:cut(o,ax_cyl('_bolt_hole',r,w,x,y,z,m,64))
def ring_points(r,count,phase=0,c=(0,0)):
 return [(c[0]+r*cos(phase+2*pi*k/count),c[1]+r*sin(phase+2*pi*k/count)) for k in range(count)]
# Front differential A244L EXZ10. Local asset centres at origin;
# placed as one physical set in the transmission assembly.
def axial_tooth(n,teeth,sections,inner,m,twist=0):
 # Sections (x,root,tip); tooth flanks and axial helix visual only.
 N=teeth*4;v=[];f=[]
 for j,(x,root,tip) in enumerate(sections):
  p=twist*j/(len(sections)-1)
  for k in range(N):
   a=k*2*pi/N;r=tip if k%4 in (1,2) else root
   v.extend([(x,r*cos(a+p),r*sin(a+p)),(x,inner*cos(a),inner*sin(a))])
 for j in range(len(sections)-1):
  for k in range(N):
   l=(k+1)%N;a=2*(j*N+k);b=2*(j*N+l);c=2*N
   f.extend([(a,b,b+c,a+c),(a+1,a+1+c,b+1+c,b+1)])
 for j in [0,len(sections)-1]:
  for k in range(N):
   l=(k+1)%N;a=2*(j*N+k);b=2*(j*N+l)
   f.append((a,a+1,b+1,b) if j==0 else (a,b,b+1,a+1))
 return mesh(n,v,f,m,False)
# 41301-17021 open casting with real axle bores and internal access windows.
cage=lathe('differential.hollow_carrier_cage',[(17,-53),(27,-53),(31,-37),(42,-30),(45,-14),(43,15),(39,29),(28,36),(27,53),(17,53),(17,32),(25,28),(32,18),(34,-17),(30,-27),(17,-35)],cast,n=144,axis='X')
for k in range(2):
 a=pi/2*k
 src=cylinder('_cross_window',19,108,(0,0,0),cast,axis='Y' if k==0 else 'Z',verts=96)
 cut(cage,src)
flange=axial_ring('differential.ring_gear_mounting_flange',30,62,9,-20,cast)
radial_holes(flange,ring_points(52,8,pi/8),5.5,-20,16,cast)
# A continuous cage and machined bolt flange are one physical casting.
save('diff-carrier',[cage,flange])
gear=axial_tooth('differential.helical_ring_gear',55,[(-12,70,75),(0,70,75),(12,70,75)],41,steel,.035)
radial_holes(gear,ring_points(52,8,pi/8),5.5,0,30,steel)
save('diff-ring-gear',[gear])
save('diff-ring-bolt',axial_bolt('differential.ring_gear_bolt',5.5,28,9.5,11))
# One lock plate serves two adjacent bolts, estimated bent flange.
lock=block('differential.two_bolt_lock_plate',(0,0,0),(2,52,14),steel,1.2)
for y in [-19.9,19.9]:cut(lock,ax_cyl('_bolt_passage',5.7,7,0,y,0,steel,72))
save('diff-lock-plate',[lock])
# Two side gears with actual central openings and bevelled outer teeth.
side=axial_tooth('differential.side_gear_bevel_teeth',16,[(-8,23,28),(1,22,26),(7,15,19)],11.5,steel,.0)
save('diff-side-gear',[side,axial_ring('differential.side_gear_hollow_spline_hub',11.5,17,8,-7,steel),axial_tooth('differential.representative_spline_ridges',20,[(-11,11.5,13.5),(6,11.5,13.5)],14.5,steel)])
# Model pinion/spider gear along its own axis X; assembly rotates to cross
# shaft. Conical tooth profile is a visual approximation.
spider=axial_tooth('differential.spider_bevel_gear',12,[(-7,17,21),(0,15,19),(7,10,14)],6.5,steel)
save('diff-spider-gear',[spider])
save('diff-side-thrust',[axial_ring('differential.side_gear_thrust_washer',12,29,2.3,0,bronze)])
save('diff-spider-thrust',[axial_ring('differential.pinion_thrust_washer',6.6,20,2,0,bronze)])
save('diff-cross-shaft',[cylinder('differential.cross_pinion_shaft',6.5,80,(0,0,0),steel,'X',96)])
save('diff-cross-retainer',[cylinder('differential.cross_shaft_straight_retaining_pin',3,22,(0,0,0),steel,'X',64)])
# Two tapered differential bearings, separate outer cup, inner cone, cage
# and individual roller. Repeat physical instances rather than duplicate GLBs.
save('diff-bearing-cup',[lathe('differential.taper_roller_outer_cup',[(31,-10),(37,-10),(38,-8),(38,10),(34,10),(28,-8)],steel,n=120,axis='X')])
save('diff-bearing-cone',[lathe('differential.taper_roller_inner_cone',[(19,-11),(26,-11),(30,-8),(25,9),(24,11),(19,11)],steel,n=120,axis='X')])
# Thin end rings linked by small cage bars, separate whole cage asset.
c=[axial_ring('differential.cage_wide_ring',29,32,2,-8,steel),axial_ring('differential.cage_narrow_ring',25,28,2,8,steel)]
for j in range(18):
 a=2*pi*j/18
 c.append(path(f'differential.cage_bar_{j+1}',[(-8,30*cos(a),30*sin(a)),(8,26.5*cos(a),26.5*sin(a))],.65,steel))
save('diff-bearing-cage',c)
save('diff-bearing-roller',[lathe('differential.single_tapered_roller',[(.05,-8),(3.4,-8),(3.1,-5),(2.5,6),(2.4,8),(.05,8)],steel,n=64,axis='X')])
save('diff-bearing-shim',[axial_ring('differential.selective_shim',20.4,34,1.8,0,steel)])
# Parallel final-drive pinion and its two tapered bearing assemblies.
pinion=axial_tooth('finaldrive.helical_pinioned_teeth',17,[(-14,19,23),(0,19,23),(14,19,23)],8.8,steel,-.11)
shaft=lathe('finaldrive.stepped_drive_pinion_shaft',[(.05,-53),(13,-53),(15,-44),(15,-23),(17,-19),(17,-14),(10,-12),(10,16),(15,19),(15,39),(12,41),(12,54),(.05,54)],steel,n=112,axis='X')
save('diff-drive-pinion',[pinion,shaft])
save('diff-pinion-bearing-cup',[lathe('finaldrive.outer_tapered_cup',[(22,-8),(28,-8),(29,-6),(29,8),(26,8),(20,-6)],steel,n=112,axis='X')])
save('diff-pinion-bearing-cone',[lathe('finaldrive.inner_tapered_cone',[(15,-9),(19,-9),(21,-6),(18,7),(15,9)],steel,n=112,axis='X')])
save('diff-pinion-bearing-roller',[lathe('finaldrive.single_tapered_roller',[(.05,-6),(2.8,-6),(2.6,-4),(2.0,5),(2,6),(.05,6)],steel,n=56,axis='X')])
c=[axial_ring('finaldrive.cage_wide_ring',21,24,1.8,-6,steel),axial_ring('finaldrive.cage_narrow_ring',18.5,21.5,1.8,6,steel)]
for j in range(15):
 a=2*pi*j/15
 c.append(path(f'finaldrive.cage_bridge_{j+1}',[(-6,23*cos(a),23*sin(a)),(6,20*cos(a),20*sin(a))],.6,steel))
save('diff-pinion-bearing-cage',c)
save('diff-pinion-spacer',[axial_ring('finaldrive.bearing_spacer',15,20,15,0,steel)])
print('A244L DIFFERENTIAL DRAFT GLBS COMPLETE')
