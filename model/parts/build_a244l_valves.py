"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_VALVE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_VALVE_ONLY','').split(',')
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
# A244L multiple-disc clutch assembly and center/second brake.
# The common illustrative transmission datum is X; negative X toward rear.
# In this batch discs and springs are actual separate geometry, not painted rings.
disc_friction=mat('ATF soaked bonded friction lining',(.36,.215,.075),.3,.66)
spring_steel=mat('Tempered spring steel',(.24,.26,.29),.85,.32)
bronze_dark=mat('Copper bronze clutch bushing',(.55,.34,.13),.74,.46)
def split_ring(name,r0,r1,w,m,gap=2.8):
 o=axial_ring(name,r0,r1,w,0,m)
 cut(o,block('_split_gap',(0,r1,0),(w+4,r1-r0+8,gap),m))
 return o
def annular_drum(name,front,back,outer,inner,hub,m,teeth=12):
 # Open mouth points toward negative X; annular rear web and open bore.
 o=lathe(name+'.pressed_cup',[(hub,front),(outer-7,front),(outer,front-4),(outer,back),(inner,back),(inner,front-7),(hub,front-7)],m,n=160,axis='X')
 rs=[o]
 for j in range(teeth):
  a=2*pi*j/teeth+7*pi/48
  r=(inner+outer)/2
  rib=block(name+f'.inner_spline_{j+1}',((front+back)/2,r*cos(a),r*sin(a)),(abs(back-front)-10,outer-inner+2,4),m,1)
  rib.rotation_euler.x=a
  rs.append(rib)
 return rs
def piston(n,r0,r1,w,m):
 return lathe(n,[(r0,0),(r1-3,0),(r1-1,-1),(r1,-3),(r1,-w),(r1-4,-w),(r1-5,-3),(r0+3,-3),(r0+3,-w),(r0,-w)],m,n=144,axis='X')
def spring(n,r,L,turns,m):
 pts=[(L*t-L/2,r*cos(2*pi*turns*t),r*sin(2*pi*turns*t)) for t in [j/(turns*50) for j in range(turns*50+1)]]
 return path(n,pts,.7,m)
def spring_retainer(n,r0,r1,pr,c,m):
 o=axial_ring(n,r0,r1,2,0,m)
 cutters=[ax_cyl('_spring_retainer_hole',2.5,8,0,y,z,m,63) for y,z in ring_points(pr,c)]
 bpy.ops.object.select_all(action='DESELECT')
 for cutter in cutters:cutter.select_set(True)
 bpy.context.view_layer.objects.active=cutters[0];bpy.ops.object.join();cut(o,bpy.context.object)
 return o
def sector_x(n,inner,outer,x0,x1,a0,a1,m,steps=8):
 v=[];f=[]
 for x in [x0,x1]:
  for r in [inner,outer]:
   for j in range(steps+1):
    a=a0+(a1-a0)*j/steps;v.append((x,r*cos(a),r*sin(a)))
 N=steps+1
 for j in range(steps):
  f += [(j,j+1,N+j+1,N+j),(2*N+j,3*N+j,3*N+j+1,2*N+j+1),(j,2*N+j,2*N+j+1,j+1),(N+j,N+j+1,3*N+j+1,3*N+j)]
 f += [(0,N,3*N,2*N),(N-1,2*N-1,4*N-1,3*N-1)]
 return mesh(n,v,f,m,False)
def friction_disc(n,inner,outer,thick,teeth=24):
 o=[axial_tooth(n+'.steel_core_with_inner_splines',teeth,[(-.65,inner+3,inner),(.65,inner+3,inner)],outer,steel)]
 seg=16
 for side in [-1,1]:
  x0=side*.65;x1=side*thick/2
  for j in range(seg):
   a=j*2*pi/seg
   o.append(sector_x(n+f'.bonded_friction_pad_{side}_{j+1}',inner+8,outer-1,min(x0,x1),max(x0,x1),a+.012,a+2*pi/seg-.012,disc_friction))
 return o
def steel_plate(n,inner,root,tip,thick,teeth=12):
 return axial_tooth(n,teeth,[(-thick/2,root,tip),(thick/2,root,tip)],inner,steel)
def needle_cage(n,r0,r1):
 o=[axial_ring(n+'.inner_retaining_ring',r0,r0+2,1.5,0,steel),axial_ring(n+'.outer_retaining_ring',r1-2,r1,1.5,0,steel)]
 for j in range(18):
  a=2*pi*j/18
  o.append(path(n+f'.cage_spoke_{j+1}',[(0,(r0+1)*cos(a),(r0+1)*sin(a)),(0,(r1-1)*cos(a),(r1-1)*sin(a))],.45,steel))
 return o
from a244l_valve_datum import SPOOLS,SPRINGS,PLUGS,SLEEVES,KEYS,PINS,TUBES
# Each catalogue valve uses an original stepped spool mesh. Shape and
# land dimensions are illustrative rather than a hydraulic specification.
def spool(n,L,R,k,variant):
 a=-L/2;b=L/2;step=L/(2*k+1)
 profile=[(.03,a),(R*.48,a),(R*.48,a+step*.55)]
 for j in range(k):
  xa=a+step*(2*j+.65);xb=a+step*(2*j+1.55)
  rr=R*(.89+.11*((j+variant)%3)/2)
  if j==0 or j==k-1:rr=R
  profile.extend([(R*.52,xa),(rr,xa),(rr,xb),(R*.53,xb)])
 profile.extend([(R*.43,b),( .03,b)])
 return lathe(n,profile,steel,n=96,axis='X')
def tiny_spring(n,L,r,turns,m=spring_steel):
 pts=[(L*t-L/2,r*cos(2*pi*turns*t),r*sin(2*pi*turns*t)) for t in [j/(40*turns) for j in range(40*turns+1)]]
 return path(n,pts,.34,m)
for j,(n,ru,en,oem,L,R,k) in enumerate(SPOOLS):
 save('valve-'+n,[spool('valvebody.spool_'+n.replace('-','_'),L,R,k,j)])
for n,ru,en,oem,L,r,t in SPRINGS:
 save('valve-spring-'+n,[tiny_spring('valvebody.helical_spring_'+n.replace('-','_'),L,r,t)])
for n,ru,en,oem,r,L in PLUGS:
 save('valve-plug-'+n,[lathe('valvebody.stepped_plug_'+n.replace('-','_'),[(.03,-L/2),(r-.4,-L/2),(r,-L/2+1),(r,1.0),(r*.82,1.2),(r*.82,L/2-1),(r,L/2-1),(r,L/2),(.03,L/2)],steel,n=80,axis='X')])
for n,ru,en,oem,ro,ri,L in SLEEVES:
 o=lathe('valvebody.open_ported_sleeve_'+n.replace('-','_'),[(ri,-L/2),(ro,-L/2),(ro,L/2),(ri,L/2)],steel,n=96,axis='X')
 # Transverse openings are model geometry only, not actual port timing.
 for x in [-L*.22,L*.23]:cut(o,cylinder('_transverse_bore',1.5,ro*2+6,(x,0,0),steel,'Y',48))
 save('valve-sleeve-'+n,[o])
for j,(n,ru,en,oem) in enumerate(KEYS):
 save('valve-key-'+n,[block('valvebody.straight_retaining_key_'+n.replace('-','_'),(0,0,0),(1.7,9.0+j*.8,4.2),steel,.45)])
for j,(n,ru,en,oem) in enumerate(PINS):
 save('valve-pin-'+n,[cylinder('valvebody.retaining_straight_pin_'+n,1.1+j*.1,12+j*1.3,(0,0,0),steel,'Z',48)])
def sphere(n,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*S,location=(0,0,0))
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
save('valve-check-ball',[sphere('valvebody.single_check_ball',2.6,steel)])
save('valve-pressure-washer',[axial_ring('valvebody.primary_pressure_regulator_washer',2.0,4.4,1.2,0,steel)])
save('valve-vibrating-stopper',[block('valvebody.vibrating_stopper',(0,0,0),(7.5,4.7,3.1),rubber,.7)])
save('valve-direct-seat',[axial_ring('valvebody.direct_modulator_plug_seat',2.8,4.3,3.2,0,bronze_dark)])
save('valve-throttle-e-ring',[split_ring('valvebody.throttle_valve_e_ring',2.6,5.5,1.5,steel,2.2)])
# Throttle cam external link components, true open pivot.
cam=block('valvebody.throttle_cam_arm',(0,9,0),(4.5,28,13),steel,2)
cut(cam,ax_cyl('_pivot',3.3,12,0,0,0,steel,64))
cut(cam,ax_cyl('_link_eye',2.2,12,0,19,0,steel,48))
save('valve-throttle-cam',[cam,axial_ring('valvebody.throttle_cam_pivot_boss',3.3,7,5,0,steel)])
save('valve-throttle-cam-spring',[path('valvebody.throttle_cam_torsion_spring',[(1.4*t,6*cos(2*pi*4*t),6*sin(2*pi*4*t)) for t in [j/200 for j in range(201)]],.6,spring_steel),
 path('valvebody.torsion_leg_A',[(0,6,0),(0,15,0)],.6,spring_steel),path('valvebody.torsion_leg_B',[(1.4,6,0),(1.4,6,-10)],.6,spring_steel)])
save('valve-throttle-cam-washer',[axial_ring('valvebody.throttle_cam_washer',3.2,6.5,1.1,0,steel)])
save('valve-throttle-cam-bolt',axial_bolt('valvebody.throttle_cam_bolt',3,13,5.4,6.9))
save('valve-throttle-cam-pin',[cylinder('valvebody.throttle_cam_pin',2.2,18,(0,0,0),steel,'X',64)])
# Bent metal apply tubes; open ends, representative routes, no claims
# about pressure or functional connection.
for n,ru,en,oem,pts in TUBES:
 save('valve-tube-'+n,[sweep('valvebody.open_tube_'+n.replace('-','_'),pts,3.0 if n not in ('governor-apply','governor-pressure') else 2.5,1.9 if n not in ('governor-apply','governor-pressure') else 1.5,steel,32)])
for j in range(4):
 r=3.4+j*.2
 a=sector_x(f'valvebody.apply_tube_open_clamp_{j+1}',r,r+1.2,-3,3,-pi*.75,pi*.75,steel,36)
 b=block('valvebody.tube_clamp_flat_ear',(0,0,-9),(6,13,2),steel,1)
 cut(b,cylinder('_clamp_bolt_hole',2.7,7,(0,0,-9),steel,'Z',48))
 save(f'valve-tube-clamp-{j+1}',[a,b])
br=block('valvebody.accumulator_tube_support_plate',(0,0,0),(5,45,18),steel,2)
for y in [-16,16]:cut(br,ax_cyl('_support_bolt_hole',3.1,12,0,y,0,steel,48))
save('valve-tube-bracket',[br])
save('valve-tube-clamp-bolt',axial_bolt('valvebody.apply_tube_clamp_bolt',3,13,5.4,7.0))
# A244L EPC lists one transmission solenoid 85420-20180. Internal
# coil, plunger and return spring shown as separate teaching pieces.
copper=mat('Copper enamel coil appearance',(.63,.25,.085),.75,.42)
plastic=mat('Dark moulded solenoid connector',(.09,.13,.11),.03,.55)
save('valve-solenoid-shell',[lathe('solenoid.open_metal_cup',[(5.8,-12),(12,-12),(12,10),(10,10),(10,-9),(5.8,-9)],steel,n=120,axis='X')])
save('valve-solenoid-core',[lathe('solenoid.open_pole_piece',[(3.8,-14),(6,-14),(6,8),(3.8,8)],steel,n=96,axis='X')])
save('valve-solenoid-coil',[axial_ring('solenoid.coil_bobbin',6.2,9.3,15,0,plastic),
 path('solenoid.representative_copper_winding',[(15*t-7.5,8.3*cos(2*pi*24*t),8.3*sin(2*pi*24*t)) for t in [j/840 for j in range(841)]],.22,copper)])
save('valve-solenoid-plunger',[lathe('solenoid.stepped_plunger',[(.03,-15),(3.5,-15),(3.5,-7),(3.1,-6),(3.1,5),(2.4,9),(2.4,15),(.03,15)],steel,n=96,axis='X')])
save('valve-solenoid-spring',[tiny_spring('solenoid.plunger_return_spring',9,2.4,6)])
save('valve-solenoid-nozzle',[lathe('solenoid.hollow_nozzle_port',[(2.1,-9),(4.5,-9),(4.5,-5),(5.8,-5),(5.8,4),(2.1,4)],steel,n=96,axis='X')])
save('valve-solenoid-o-ring',[axial_ring('solenoid.external_port_o_ring',3.1,4.8,2.0,0,rubber)])
cap=block('solenoid.electrical_cap',(0,0,0),(12,16,14),plastic,2)
cut(cap,block('_connector_socket',(5,0,0),(10,10,7),plastic,1.0))
save('valve-solenoid-cap',[cap,cylinder('solenoid.pin_A',.75,6,(5,2.5,0),zinc,'X',48),cylinder('solenoid.pin_B',.75,6,(5,-2.5,0),zinc,'X',48)])
mount=block('solenoid.integral_mount_ear',(0,0,0),(3,26,12),steel,2)
cut(mount,ax_cyl('_mount_eye',3.4,9,0,8,0,steel,64));save('valve-solenoid-bracket',[mount])
# Harness from EPC, separate connector and seal/retainer.
save('valve-wire',[path('transmission.wire_insulated_lead',[(77,30,31),(87,44,40),(102,49,49),(119,35,55),(126,14,57)],1.5,rubber)])
conn=block('transmission.harness_connector',(0,0,0),(15,12,11),plastic,1.4)
cut(conn,block('_open_connector',(-5,0,0),(12,8,6),plastic,.7))
save('valve-wire-connector',[conn,cylinder('transmission.connector_pin1',.8,6,(-4,2,0),zinc,'X',32),cylinder('transmission.connector_pin2',.8,6,(-4,-2,0),zinc,'X',32)])
save('valve-wire-grommet',[lathe('transmission.harness_through_grommet',[(2, -5),(6,-5),(8,-3),(6,0),(8,3),(6,5),(2,5)],rubber,n=96,axis='X')])
save('valve-wire-retainer',[sector_x('transmission.harness_plate_lock',5.5,9,-1.8,1.8,-pi*.8,pi*.8,steel,40)])
save('valve-wire-seal',[axial_ring('transmission.harness_o_ring',6,8,2,0,rubber)])
save('valve-wire-bolt',axial_bolt('transmission.wire_lock_bolt',3,14,5.4,7))
print('A244L VALVE SPOOLS AND TUBES DRAFT GLBS COMPLETE')
