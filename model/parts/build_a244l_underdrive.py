"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_UD_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_UD_ONLY','').split(',')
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
# Additional planetary row on the A240-family countershaft (Toyota
# training Course 262, p68). All models have local X as the shaft axis.
# Whole module is later transposed onto the secondary axis yB=82,zB=14.
# Geometry and gear counts are illustrative rather than an OEM ratio.
def ud_carrier(n,back=False):
 p=axial_ring(n+'.carrier_flange',18,38,3.6,0,steel)
 radial_holes(p,ring_points(29,3),4.25,0,8,steel)
 radial_holes(p,ring_points(28,3,pi/3),5.2,0,8,steel)
 if not back:return [p]
 out=[p,axial_ring(n+'.carrier_hollow_hub',18,22.5,11,4,steel)]
 for j in range(3):
  a=pi/3+2*pi*j/3;o=block(n+f'.carrier_bridge_{j+1}',(11,34*cos(a),34*sin(a)),(22,7,7),steel,1.3);o.rotation_euler.x=a;out.append(o)
 return out
def ud_needle_cage(n,r,w,count):
 o=[axial_ring(n+'.cage_front',r-.5,r+.5,1.4,-w/2,steel),axial_ring(n+'.cage_rear',r-.5,r+.5,1.4,w/2,steel)]
 for j in range(count):
  a=2*pi*j/count
  o.append(path(n+f'.separator_{j+1}',[(-w/2,r*cos(a),r*sin(a)),(w/2,r*cos(a),r*sin(a))],.28 if r<7 else .55,steel))
 return o
# Countershaft input unit has a round flange seen in OEM exploded view.
shaft=lathe('underdrive.input_stepped_shaft',[(.03,-65),(10,-65),(12,-59),(12,-38),(12.3,-35),(12.3,-25),(12.3,-21),(13,-10),(13,9),(13,27),(11,32),(11,61),(.03,61)],steel,n=112,axis='X')
save('ud-input-shaft',[shaft,axial_ring('underdrive.input_shaft_integral_flange',12,45,5,-24,steel),
 axial_tooth('underdrive.input_front_splines',22,[(-60,10,12),(-40,10,12)],9.7,steel),axial_tooth('underdrive.input_rear_splines',21,[(38,10.9,12.2),(61,10.9,12.2)],10.8,steel)])
save('ud-sun-gear',[lathe('underdrive.open_sun_shaft',[(12.7,-20),(18,-20),(18,-5),(19,-5),(19,12),(15,21),(12.7,21)],steel,n=100,axis='X'),
 axial_tooth('underdrive.actual_sun_teeth',24,[(-11,18,20.5),(13,18,20.5)],17.9,steel,.045)])
save('ud-sun-snap',[split_ring('underdrive.sun_gear_snap',15,19,1.5,steel)])
save('ud-carrier-front',ud_carrier('underdrive.front',False))
save('ud-carrier-rear',ud_carrier('underdrive.rear',True))
save('ud-planet-pinion',[axial_tooth('underdrive.single_planet_pinion',14,[(-10,8.4,10.2),(10,8.4,10.2)],4.8,steel,-.05)])
save('ud-planet-pin',[cylinder('underdrive.planetary_pin_shaft',4.1,29,(0,0,0),steel,'X',72)])
save('ud-planet-cage',ud_needle_cage('underdrive.planet_needles',4.45,18,10))
save('ud-planet-needle',[cylinder('underdrive.single_planet_needle_roller',.32,17,(0,0,0),steel,'X',32)])
save('ud-planet-washer',[axial_ring('underdrive.planet_pinion_thrust',4.2,8.5,1.2,0,bronze_dark)])
save('ud-ring-gear',[axial_tooth('underdrive.internal_ring_gear',52,[(-12,40.5,38.4),(12,40.5,38.4)],47,steel,.035),
 axial_tooth('underdrive.external_lugs',20,[(-12,46.5,49),(12,46.5,49)],46.3,steel)])
save('ud-ring-snap',[split_ring('underdrive.ring_gear_snap',45,49,1.8,steel)])
# Two main packs: in the EPC called underdrive clutch No.1 and No.2;
# separate visible friction and steel rings for the direct clutch and brake.
save('ud-clutch-drum',annular_drum('underdrive.open_clutch_drum',0,-36,61,56,15,steel))
save('ud-clutch-piston',[piston('underdrive.annular_clutch_piston',17,55,5.2,cast)])
save('ud-clutch-inner-seal',[axial_ring('underdrive.piston_inner_o_ring',17,19.2,2.2,0,rubber)])
save('ud-clutch-outer-seal',[axial_ring('underdrive.piston_outer_o_ring',53.2,55.8,2.1,0,rubber)])
save('ud-clutch-return-retainer',[spring_retainer('underdrive.clutch_return_spring_plate',20,46,34,12,steel)])
save('ud-clutch-return-spring',[spring('underdrive.individual_clutch_return_spring',2.6,5.2,5,spring_steel)])
save('ud-clutch-return-snap',[split_ring('underdrive.return_spring_shaft_snap',18,22,1.7,steel)])
save('ud-clutch-disc-one',friction_disc('underdrive.clutch_no1_friction_disc',31,53,2.3,22))
save('ud-clutch-plate-one',[steel_plate('underdrive.clutch_no1_steel_plate',34,53.6,57,1.5,12)])
save('ud-clutch-flange-one',[steel_plate('underdrive.clutch_no1_selective_flange',34,53.6,57,2.5,12)])
save('ud-clutch-flange-snap',[split_ring('underdrive.clutch_no1_flange_snap',55.5,60,1.6,steel)])
save('ud-brake-piston',[piston('underdrive.brake_annular_piston',22,62,5.2,cast)])
save('ud-brake-inner-seal',[axial_ring('underdrive.brake_piston_inner_o_ring',22,24.2,2.1,0,rubber)])
save('ud-brake-outer-seal',[axial_ring('underdrive.brake_piston_outer_o_ring',60,62.5,2.1,0,rubber)])
save('ud-brake-return-retainer',[spring_retainer('underdrive.brake_return_retainer',26,56,43,14,steel)])
save('ud-brake-return-spring',[spring('underdrive.single_brake_return_spring',2.5,5.2,5,spring_steel)])
save('ud-clutch-disc-two',friction_disc('underdrive.clutch_no2_friction_disc',37,59,2.3,22))
save('ud-clutch-plate-two',[steel_plate('underdrive.clutch_no2_steel_plate',40,59.2,63,1.5,12)])
save('ud-clutch-flange-two',[steel_plate('underdrive.clutch_no2_backing_flange',40,59.2,63,2.5,12)])
save('ud-clutch-thrust',[axial_ring('underdrive.clutch_drum_thrust_washer',15,32,2.1,0,bronze_dark)])
save('ud-oneway-inner',[axial_ring('underdrive.oneway_inner_race',19,27,13,0,steel)])
save('ud-oneway-outer',[axial_tooth('underdrive.oneway_outer_tooth_race',24,[(-6.5,37,40),(6.5,37,40)],32,steel)])
save('ud-oneway-sprag',[block('underdrive.oneway_single_sprag',(0,0,0),(10,5.3,3.5),steel,.7)])
save('ud-oneway-cage',[axial_ring('underdrive.oneway_cage_end1',28,31,1.6,-5,steel),axial_ring('underdrive.oneway_cage_end2',28,31,1.6,5,steel)])
save('ud-oneway-retainer',[split_ring('underdrive.oneway_retainer',37,41,1.6,steel)])
# Cylindrical roller bearings shown separately with repeatable rollers.
for key,r0,r1,rr,L,count in [('bearing-one',15,30,22.5,13,16),('bearing-two',12,25,18.5,12,14)]:
 save('ud-'+key+'-inner',[axial_ring('underdrive.'+key+'_inner_race',r0,rr-2,L,0,steel)])
 save('ud-'+key+'-outer',[axial_ring('underdrive.'+key+'_outer_race',rr+2,r1,L,0,steel)])
 save('ud-'+key+'-cage',ud_needle_cage('underdrive.'+key+'_cage',rr,L-2,count))
 save('ud-'+key+'-roller',[cylinder('underdrive.'+key+'_single_roller',1.9,L-2,(0,0,0),steel,'X',48)])
save('ud-input-needle-cage',ud_needle_cage('underdrive.input_needle_cage',13.4,14,16))
save('ud-input-needle',[cylinder('underdrive.input_shaft_needle',.55,12,(0,0,0),steel,'X',40)])
save('ud-sun-needle-cage',ud_needle_cage('underdrive.sun_support_radial_needle_cage',13.4,15,16))
save('ud-sun-needle',[cylinder('underdrive.sun_support_needle',.55,13,(0,0,0),steel,'X',40)])
save('ud-bearing-retainer',[sector_x('underdrive.bearing_retainer_arc',26,35,-2,2,-pi*.35,pi*.35,steel,36)])
save('ud-bearing-retainer-bolt',axial_bolt('underdrive.bearing_retainer_bolt',4,16,7.2,8.8))
save('ud-input-nut',[open_hex('underdrive.input_retaining_nut',17,13,9,0,steel,'X')])
save('ud-case-seal',[split_ring('underdrive.case_oil_seal_ring',14,16,1.8,rubber,.9)])
save('ud-input-thrust',[axial_ring('underdrive.input_thrust_race',14,29,2.2,0,steel)])
# Governor, EPC 350614-A. Outer cover is genuinely hollow and adapter has
# an axial bore. Body internal weights/spool are generic visual sections
# (sealed subassembly; not hydraulic dimensions or speed calibration).
save('gov-cover',[lathe('governor.hollow_circular_cover',[(.05,9),(28,9),(34,5),(34,-7),(29,-7),(29,3),(25,5),(.05,5)],cast_dark,n=120,axis='X')])
save('gov-cover-seal',[axial_ring('governor.cover_o_ring',29,33,2.4,0,rubber)])
a=axial_ring('governor.adapter_flange',7.7,26,5,0,cast_dark)
radial_holes(a,ring_points(20,3),3.2,0,10,cast_dark)
save('gov-adapter',[a,lathe('governor.adapter_hollow_boss',[(7.7,-26),(12,-26),(13,-20),(13,0),(7.7,0)],cast_dark,n=96,axis='X')])
g=axial_ring('governor.adapter_gasket',8,26,1.2,0,gasket)
radial_holes(g,ring_points(20,3),3.4,0,8,gasket)
save('gov-gasket',[g])
save('gov-cover-bracket',[sector_x('governor.retaining_cover_bracket',30,38,-2,2,-pi*.45,pi*.45,steel,32)])
save('gov-cover-bolt',axial_bolt('governor.cover_bracket_bolt',3.1,14,5.4,7))
save('gov-adapter-bolt',axial_bolt('governor.adapter_mounting_bolt',3.2,16,5.5,7.1))
save('gov-thrust-washer',[axial_ring('governor.thrust_washer',6.5,13.5,1.8,0,bronze_dark)])
body=lathe('governor.stepped_hollow_spindle',[(2.8,-28),(6.8,-28),(8,-24),(8,-8),(11,-6),(11,7),(7,10),(2.8,10)],steel,n=100,axis='X')
for j in range(2):
 a=pi*j;cut(body,ax_cyl('_spindle_port',2.0,14,0,5*cos(a),5*sin(a),steel,48))
save('gov-body',[body,axial_ring('governor.integral_weight_guide_ring',8,19,4,6,steel)])
weight=block('governor.representative_flyweight',(0,0,0),(19,11,9),steel,2.0)
cut(weight,cylinder('_weight_pivot_bore',2.1,14,(4,0,0),steel,'Y',48))
save('gov-weight',[weight])
save('gov-weight-pin',[cylinder('governor.flyweight_pivot_pin',1.9,12,(0,0,0),steel,'Y',64)])
save('gov-weight-spring',[spring('governor.weight_return_spring',2.5,10,6,spring_steel)])
save('gov-spool',[lathe('governor.sliding_spool_valve',[(.03,-15),(2.6,-15),(2.6,-10),(1.6,-10),(1.6,-5),(2.5,-5),(2.5,1),(1.6,1),(1.6,8),(2.6,8),(2.6,14),(.03,14)],steel,n=80,axis='X')])
save('gov-spool-spring',[spring('governor.spool_return_spring',1.8,8,6,spring_steel)])
save('gov-driven-gear',[axial_tooth('governor.driven_gear_open_splines',24,[(-5,16,19),(5,16,19)],7,black,-.04),axial_ring('governor.gear_hub',7,12,12,0,black)])
print('A244L UNDERDRIVE AND GOVERNOR DRAFT GLBS COMPLETE')
