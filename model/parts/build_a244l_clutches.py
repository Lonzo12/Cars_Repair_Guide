"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_CLUTCH_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_CLUTCH_ONLY','').split(',')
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
# Input shaft subassembly includes forward cup as drawn in EPC 350609A.
# Slender shaft passes inside modelled stator support's 10.5 mm bore.
shaft=lathe('inputshaft.stepped_shaft',[(.03,-62),(8.8,-62),(8.8,-87),(9.3,-87),(9.3,-171),(15,-173),(17,-182),(17,-211),(13,-215),(13,-239),(.03,-239)],steel,n=128,axis='X')
spl1=axial_tooth('inputshaft.turbine_engagement_splines',22,[(-74,8.8,10.3),(-63,8.8,10.3)],8.3,steel)
spl2=axial_tooth('inputshaft.rear_splines',22,[(-239,12.5,14.5),(-217,12.5,14.5)],12,steel)
drum=annular_drum('inputshaft.integral_forward_clutch_drum',-175,-217,89,85,17,steel)
save('clutch-input-shaft',[shaft,spl1,spl2,*drum])
save('clutch-input-seal',[split_ring('inputshaft.oil_seal_ring',8.7,10,1.6,rubber,.75)])
save('clutch-input-thrust-front',[axial_ring('inputshaft.front_thrust_race',12,31,2,0,steel)])
save('clutch-input-thrust-rear',[axial_ring('inputshaft.rear_thrust_race',13,28,2,0,steel)])
save('clutch-input-needle-cage',needle_cage('inputshaft.thrust_needle_cage',14,29))
save('clutch-input-needle-roller',[cylinder('inputshaft.single_thrust_needle_roller',1.15,10,(0,0,0),steel,'X',40)])
# Forward clutch: open piston, two seals, perforated spring retainer,
# separate springs, snap ring and alternating discs/plates.
save('clutch-forward-piston',[piston('forwardclutch.open_annular_piston',20,83,6,cast)])
save('clutch-forward-inner-seal',[axial_ring('forwardclutch.piston_inner_o_ring',20,23,2.1,0,rubber)])
save('clutch-forward-outer-seal',[axial_ring('forwardclutch.piston_outer_o_ring',81,84,2.3,0,rubber)])
save('clutch-forward-return-retainer',[spring_retainer('forwardclutch.return_spring_retainer',23,65,49,12,steel)])
save('clutch-forward-return-spring',[spring('forwardclutch.single_return_spring',3.2,6,5,spring_steel)])
save('clutch-forward-retainer-snap',[split_ring('forwardclutch.spring_shaft_snap_ring',21,25,1.8,spring_steel)])
save('clutch-forward-friction',friction_disc('forwardclutch.friction_disc',51,81,2.6))
save('clutch-forward-steel',[steel_plate('forwardclutch.outer_tab_steel_plate',54,81.8,86,1.6)])
save('clutch-forward-flange',[steel_plate('forwardclutch.selective_end_flange',55,81.8,86,2.8)])
save('clutch-forward-flange-snap',[split_ring('forwardclutch.flange_retaining_clip',83,87,1.6,spring_steel)])
# Direct drum, piston, spring pack and alternating plates. External
# cylindrical running surface carries the 2nd coast brake band.
save('clutch-direct-drum',annular_drum('directclutch.open_drum',0,-42,97,92,17,steel))
save('clutch-direct-piston',[piston('directclutch.open_piston',24,90,6,cast)])
save('clutch-direct-inner-seal',[axial_ring('directclutch.piston_inner_o_ring',24,27,2.1,0,rubber)])
save('clutch-direct-outer-seal',[axial_ring('directclutch.piston_outer_o_ring',88,91,2.3,0,rubber)])
save('clutch-direct-return-retainer',[spring_retainer('directclutch.spring_retainer',28,70,56,14,steel)])
save('clutch-direct-return-spring',[spring('directclutch.single_return_spring',3.3,6,5,spring_steel)])
save('clutch-direct-retainer-snap',[split_ring('directclutch.spring_shaft_snap',25,29,1.8,spring_steel)])
save('clutch-direct-friction',friction_disc('directclutch.friction_disc',56,89,2.6))
cushion=steel_plate('directclutch.waved_cushion_plate',59,89,93.2,1.3)
for v in cushion.data.vertices:v.co.x+=.00038*sin(4*math.atan2(v.co.z,v.co.y))
save('clutch-direct-cushion',[cushion])
save('clutch-direct-steel',[steel_plate('directclutch.outer_tab_steel_plate',59,89,93.2,1.65)])
save('clutch-direct-flange',[steel_plate('directclutch.selective_end_flange',60,89,93.2,2.8)])
save('clutch-direct-flange-snap',[split_ring('directclutch.end_flange_snap',90,94,1.7,spring_steel)])
save('clutch-direct-thrust',[axial_ring('directclutch.thrust_washer',18,36,2.1,0,bronze_dark)])
# Open brake band with friction lining and formed eye tabs. Gap points
# toward upper/front side; flange is one joined physical band assembly.
a0=math.radians(18);a1=2*pi-math.radians(18)
b=[sector_x('coastbrake.open_steel_band',98.5,101.4,-15,15,a0,a1,steel,144),
 sector_x('coastbrake.bonded_friction_lining',97.1,98.5,-14.7,14.7,a0+.04,a1-.04,disc_friction,144)]
for a in [a0,a1]:
 p=(0,104*cos(a),104*sin(a))
 o=block('coastbrake.end_eye',p,(23,11,9),steel,2);o.rotation_euler.x=a
 cut(o,ax_cyl('_band_eye_bore',3.6,26,0,p[1],p[2],steel,64));b.append(o)
save('clutch-band',b)
save('clutch-band-pin',[cylinder('coastbrake.anchor_pin',3.5,28,(0,0,0),steel,'X',64)])
guide=block('coastbrake.band_guide_plate',(0,0,0),(5,30,16),steel,1)
cut(guide,ax_cyl('_guide_hole',3.4,10,0,0,0,steel));save('clutch-band-guide',[guide])
save('clutch-band-guide-retainer',[split_ring('coastbrake.guide_retaining_ring',3.1,5.9,1.7,steel,1.6)])
# Servo plunger and coaxial springs, modelled on their own axis then
# positioned next to band; no hydraulic circuit or pressure specification.
save('clutch-band-servo-cover',[piston('coastbrake.servo_cap',2.2,25,8,cast)])
save('clutch-band-cover-seal',[axial_ring('coastbrake.servo_cover_o_ring',23,26,2,0,rubber)])
save('clutch-band-cover-snap',[split_ring('coastbrake.servo_cover_snap_ring',25,28,1.8,steel)])
save('clutch-band-servo-piston',[piston('coastbrake.servo_piston',4,22,11,cast)])
save('clutch-band-piston-seal',[axial_ring('coastbrake.servo_piston_o_ring',20,23,2.0,0,rubber)])
save('clutch-band-outer-spring',[spring('coastbrake.outer_compression_spring',13,22,6,spring_steel)])
save('clutch-band-inner-spring',[spring('coastbrake.inner_compression_spring',7,21,7,spring_steel)])
save('clutch-band-piston-washer',[axial_ring('coastbrake.servo_rod_washer',4.2,12,1.5,0,steel)])
save('clutch-band-servo-rod',[lathe('coastbrake.stepped_servo_rod',[(.02,-29),(4,-29),(5.5,-20),(5.5,22),(3.5,29),(.02,29)],steel,n=80,axis='X')])
save('clutch-band-rod-ring',[split_ring('coastbrake.servo_rod_e_ring',3.6,6.7,1.6,steel,2.8)])
# Center support with 2nd multi-disc brake; sun gear input drum and
# one-way clutch are split into their actual component types.
save('clutch-second-cylinder',annular_drum('secondbrake.fixed_cylinder',0,-30,104,99,35,cast))
save('clutch-second-piston',[piston('secondbrake.open_piston',39,97,5.5,cast)])
save('clutch-second-inner-seal',[axial_ring('secondbrake.inner_piston_o_ring',38,41,2,0,rubber)])
save('clutch-second-outer-seal',[axial_ring('secondbrake.outer_piston_o_ring',95,98,2,0,rubber)])
save('clutch-second-return-retainer',[spring_retainer('secondbrake.spring_retainer',42,81,68,16,steel)])
save('clutch-second-return-spring',[spring('secondbrake.single_return_spring',2.7,5.0,5,spring_steel)])
save('clutch-second-friction',friction_disc('secondbrake.friction_disc',65,95,2.45))
save('clutch-second-steel',[steel_plate('secondbrake.steel_plate',68,95.4,100,1.55)])
save('clutch-second-flange',[steel_plate('secondbrake.backing_flange',68,95.4,100,2.7)])
save('clutch-second-cylinder-snap',[split_ring('secondbrake.cylinder_retaining_ring',98,103,1.8,steel)])
save('clutch-second-cylinder-bolt',axial_bolt('secondbrake.cylinder_setting_bolt',3,15,5.6,7))
# The centre support sun gear fits upcoming dual planetary row, not a
# detailed exact tooth ratio; open axial sleeve and two real tooth bands.
sun=lathe('planetary.sun_gear_hollow_sleeve',[(14,-39),(23,-39),(23,-8),(20,-8),(20,7),(23,7),(23,34),(14,34)],steel,n=120,axis='X')
save('clutch-sun-gear',[sun,axial_tooth('planetary.sun_front_teeth',30,[(-13,23,26),(12,23,26)],22.8,steel,.04),axial_tooth('planetary.sun_rear_teeth',30,[(-38,23,26),(-17,23,26)],22.8,steel,-.04)])
save('clutch-sun-drum',[lathe('planetary.sun_input_open_drum',[(14,5),(65,5),(68,0),(68,-12),(62,-12),(62,-1),(14,-1)],steel,n=144,axis='X')])
save('clutch-sun-snap-small',[split_ring('planetary.sun_input_snap_small',15,19,1.7,steel)])
save('clutch-sun-snap-large',[split_ring('planetary.sun_input_snap_large',21,25,1.9,steel)])
save('clutch-sun-thrust',[axial_ring('planetary.sun_thrust_bearing_race',15,33,2,0,steel)])
save('clutch-sun-needle-cage',needle_cage('planetary.sun_thrust_needle_cage',16,32))
save('clutch-sun-needle-roller',[cylinder('planetary.sun_thrust_needle_roller',1.2,11,(0,0,0),steel,'X',40)])
save('clutch-second-oneway-inner',[axial_ring('secondbrake.oneway_clutch_inner_race',18,29,11,0,steel)])
save('clutch-second-oneway-outer',[axial_ring('secondbrake.oneway_clutch_outer_race',34,43,11,0,steel)])
save('clutch-second-oneway-sprag',[block('secondbrake.oneway_individual_sprag',(0,0,0),(9,5.6,3.5),steel,.7)])
print('A244L CLUTCHES DRAFT GLBS COMPLETE')
