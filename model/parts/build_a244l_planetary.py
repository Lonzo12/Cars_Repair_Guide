"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_PLANET_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_PLANET_ONLY','').split(',')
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
# A244L front and rear planetary rows, 1st/reverse brake, counter gears.
# Original illustrative tooth geometry: common solar gear has 30 teeth,
# each example planet 15 and internal ring 60. Not an asserted OEM ratio.
# Both rows share the already modelled sun gear, not a second duplicate.
def carrier_plate(n,width,lip=False):
 o=axial_ring(n+'.perforated_plate',24.1,49,width,0,steel)
 radial_holes(o,ring_points(37.5,3),5.8,0,width+5,steel)
 radial_holes(o,ring_points(38,3,pi/3),7.5,0,width+5,steel)
 if not lip:return [o]
 r=[o,axial_ring(n+'.hollow_central_hub',24.1,30,13,4,steel)]
 for j in range(3):
  a=pi/3+2*pi*j/3
  b=block(n+f'.integral_bridge_{j+1}',(12,43*cos(a),43*sin(a)),(26,9,9),steel,1.5)
  b.rotation_euler.x=a;r.append(b)
 return r
def planet_gear(n,w,twist):
 return axial_tooth(n,15,[(-w/2,11.3,13),(0,11.3,13),(w/2,11.3,13)],6.2,steel,twist)
def inner_ring(n,w):
 # Opposite boundary is outer cylindrical radius; tooth gaps present.
 return axial_tooth(n,60,[(-w/2,52.5,50),(0,52.5,50),(w/2,52.5,50)],62,steel,-.03)
def planet_cage(n,w):
 # Two true open thin annuli and axial separator bars around pin.
 p=[axial_ring(n+'.end_ring_front',5.4,6.3,1.0,-w/2,steel),axial_ring(n+'.end_ring_rear',5.4,6.3,1.0,w/2,steel)]
 for j in range(12):
  a=2*pi*j/12
  p.append(path(n+f'.axial_cage_bar_{j+1}',[(-w/2,5.8*cos(a),5.8*sin(a)),(w/2,5.8*cos(a),5.8*sin(a))],.22,steel))
 return p
def flange(n,front=True):
 r=62 if front else 61
 return lathe(n,[(24.1,4),(29,4),(34,2),(r-5,2),(r,0),(r,-6),(r-5,-6),(r-5,-2),(34,-2),(29,0),(24.1,0)],steel,n=144,axis='X')
# front carrier, separate physical pins, gears, needles, thrust washers.
for key,w,twist in [('front',24,.06),('rear',21,-.05)]:
 save('planet-'+key+'-carrier-front',carrier_plate(key+'.carrier_front',4,False))
 save('planet-'+key+'-carrier-rear',carrier_plate(key+'.carrier_rear',4,True))
 save('planet-'+key+'-pin',[cylinder(key+'.planet_pin_shaft',5.45,w+10,(0,0,0),steel,'X',96)])
 save('planet-'+key+'-gear',[planet_gear(key+'.single_planet_helical_gear',w,twist)])
 save('planet-'+key+'-needle-cage',planet_cage(key+'.planet_needle_cage',w-2.0))
 save('planet-'+key+'-needle-roller',[cylinder(key+'.single_planet_needle',.38,w-3,(0,0,0),steel,'X',32)])
 save('planet-'+key+'-thrust',[axial_ring(key+'.planet_pin_thrust_washer',5.6,10,1.2,0,bronze_dark)])
 ring_objs=[inner_ring(key+'.internal_ring_gear',w+4)]
 if key=='front':ring_objs.append(axial_tooth('front.annular_external_spline_ridges',30,[(-w/2-1,61.8,64),(w/2+1,61.8,64)],61.7,steel))
 else:ring_objs.extend([axial_ring('rear.annular_end_shoulder',61.5,63,2,-w/2,steel),axial_ring('rear.annular_end_shoulder_2',61.5,63,2,w/2,steel)])
 save('planet-'+key+'-ring-gear',ring_objs)
 save('planet-'+key+'-ring-flange',[flange(key+'.ring_flange',key=='front')])
 save('planet-'+key+'-ring-snap',[split_ring(key+'.ring_flange_snap',58,62,1.7,steel)])
# Additional surrounding thrust bearing washers/cage/needles at row interfaces.
for key,r0,r1,n in [('front-flange',24,39,18),('front-row',24,38,18),('rear-flange',24,40,18)]:
 save('planet-'+key+'-thrust-race',[axial_ring(key+'.thrust_bearing_race',r0,r1,2.0,0,steel)])
 save('planet-'+key+'-thrust-cage',needle_cage(key+'.thrust_needle_cage',r0+1,r1-1))
 save('planet-'+key+'-thrust-needle',[cylinder(key+'.individual_thrust_needle',1.0,r1-r0-6,(0,0,0),steel,'X',40)])
save('planet-carrier-washer-two',[axial_ring('planetary.carrier_thrust_washer_no2',24,38,2.2,0,bronze_dark)])
save('planet-carrier-washer-three',[axial_ring('planetary.carrier_thrust_washer_no3',24,40,2.6,0,bronze_dark)])
save('planet-intermediate-seal',[split_ring('planetary.intermediate_shaft_seal_ring',14,16,1.7,rubber,1.1)])
# No.2 one way clutch separately catalogued, illustrated split into races
# and independent elements. External toothed race engages brake plates.
save('planet-oneway-two-inner',[axial_ring('planetary.no2_oneway_inner_race',25,37,15,0,steel)])
save('planet-oneway-two-outer',[axial_tooth('planetary.no2_oneway_outer_race',20,[(-7.5,57,60),(7.5,57,60)],43,steel)])
save('planet-oneway-two-sprag',[block('planetary.no2_oneway_sprag',(0,0,0),(12,6.7,4.2),steel,.8)])
save('planet-oneway-two-cage',[axial_ring('planetary.no2_oneway_cage_end_ring',39,42,1.5,-5.5,steel),axial_ring('planetary.no2_oneway_cage_end_ring_2',39,42,1.5,5.5,steel)])
save('planet-oneway-two-snap',[split_ring('planetary.no2_oneway_snap',59,63,1.8,steel)])
save('planet-oneway-outer-snap',[split_ring('planetary.oneway_outer_race_snap',61,65,1.8,steel)])
# First/reverse brake with annular piston, separate seals, return springs
# and actual plate/disc alternation. Backing flange shared 35676-12030
# already exists as clutch-second-flange; no duplicate GLB generated.
save('planet-reverse-piston',[piston('reversebrake.annular_piston',40,97,6,cast)])
save('planet-reverse-inner-seal',[axial_ring('reversebrake.inner_piston_o_ring',39,42,2.1,0,rubber)])
save('planet-reverse-outer-seal',[axial_ring('reversebrake.outer_piston_o_ring',95,98,2.1,0,rubber)])
save('planet-reverse-return-retainer',[spring_retainer('reversebrake.spring_retainer',43,82,68,18,steel)])
save('planet-reverse-return-spring',[spring('reversebrake.single_return_spring',2.7,5.6,5,spring_steel)])
save('planet-reverse-snap',[split_ring('reversebrake.return_spring_snap_ring',78,83,1.8,steel)])
save('planet-reverse-friction',friction_disc('reversebrake.friction_disc',65,95,2.35))
save('planet-reverse-steel',[steel_plate('reversebrake.steel_plate',68,95,99.8,1.5)])
# Counter gear kit: a physically open driven gear and drive shaft/gear.
# These positions are shown as illustrative within the transaxle, not
# a verified power path or ratio. Both teeth and bearings are geometric.
shaft=lathe('countergear.integral_stepped_drive_shaft',[(.03,-58),(12,-58),(15,-52),(15,-20),(19,-17),(19,20),(15,24),(15,45),(12,51),(.03,51)],steel,n=112,axis='X')
gear=axial_tooth('countergear.integral_helical_drive_gear',42,[(-10,49,52),(0,49,52),(10,49,52)],19,steel,.07)
save('planet-counter-drive-shaft',[shaft,gear])
save('planet-counter-driven-gear',[axial_tooth('countergear.driven_geared_wheel',26,[(-10,29,32),(0,29,32),(10,29,32)],15,steel,-.08),axial_ring('countergear.driven_hub',15,23,26,0,steel)])
save('planet-counter-nut',[open_hex('countergear.driven_retaining_nut',16,10,9,0,steel,'X')])
save('planet-counter-bearing-inner',[axial_ring('countergear.ball_bearing_inner_race',15,21,14,0,steel)])
save('planet-counter-bearing-outer',[axial_ring('countergear.ball_bearing_outer_race',25,36,14,0,steel)])
# Replace preliminary primitive above with true spherical bearing ball.
def sphere(n,r,m):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*S,location=(0,0,0))
 o=bpy.context.object;o.name=n;o.data.materials.append(m)
 for f in o.data.polygons:f.use_smooth=True
 return o
save('planet-counter-ball',[sphere('countergear.actual_single_ball',2.7,steel)])
save('planet-counter-ball-cage',[axial_ring('countergear.ball_guard_left',21,25,1.2,-3,steel),axial_ring('countergear.ball_guard_right',21,25,1.2,3,steel)])
save('planet-counter-bearing-snap',[split_ring('countergear.ball_bearing_retaining_snap',35,38,1.8,steel)])
save('planet-counter-roller-cup',[axial_ring('countergear.roller_bearing_outer_cup',23,32,13,0,steel)])
save('planet-counter-roller-cone',[axial_ring('countergear.roller_bearing_inner_ring',15,19,13,0,steel)])
save('planet-counter-roller',[cylinder('countergear.individual_cylindrical_roller',2,11,(0,0,0),steel,'X',48)])
c=[axial_ring('countergear.roller_cage_front',19.5,23.5,1.3,-5.5,steel),axial_ring('countergear.roller_cage_rear',19.5,23.5,1.3,5.5,steel)]
for j in range(16):
 a=2*pi*j/16;c.append(path(f'countergear.roller_cage_bar_{j+1}',[(-5.5,21*cos(a),21*sin(a)),(5.5,21*cos(a),21*sin(a))],.55,steel))
save('planet-counter-roller-cage',c)
save('planet-counter-thrust-race',[axial_ring('countergear.thrust_bearing_race',16,30,2,0,steel)])
save('planet-counter-thrust-cage',needle_cage('countergear.thrust_needle_cage',17,29))
save('planet-counter-thrust-needle',[cylinder('countergear.individual_thrust_needle',.95,7,(0,0,0),steel,'X',40)])
print('A244L PLANETARY DRAFT GLBS COMPLETE')
