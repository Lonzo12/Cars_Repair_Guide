"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_CASE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_CASE_ONLY','').split(',')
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
# Main mating flange around converter; physical opening for starter nose
# retained in front lip (existing starter lies on negative Blender Y side).
BELL_BOLTS=[(-134,56),(-65,142),(48,148),(117,105),(151,59),(218,14),(237,-64),(182,-122),(89,-142),(-30,-150),(-122,-91)]
CASE_BOLTS=[(-119,52),(-57,117),(37,122),(112,82),(174,31),(232,-58),(175,-125),(86,-119),(-19,-128),(-107,-74)]
REAR_BOLTS=ring_points(110,9,pi/18)
bell=solid_outline('bellhousing.cast_shell_outer',[(x,silhouette(m,d)) for x,m,d in [(2,157,86),(-9,157,86),(-23,150,81),(-78,139,78),(-133,128,79),(-145,133,83)]],cast_dark)
cut(bell,bore_shape('_converter_cavity',[(7,142),(-10,142),(-35,133),(-100,122),(-148,120)],(0,0),cast_dark))
# Outer differential pocket is closed toward engine except axle bore;
# open toward main case with a genuine bearing shoulder.
cut(bell,bore_shape('_differential_cavity',[(-12,66),(-35,78),(-149,79)],D,cast_dark))
cut(bell,ax_cyl('_axle_passage',25,160,-66,*D,cast_dark))
cut(bell,ax_cyl('_starter_pocket',24,50,-10,-145,20,cast_dark))
# Reinforced annular fastener bosses (cast as integral surface), drill holes.
for j,(y,z) in enumerate(BELL_BOLTS):
 boss=ax_cyl(f'bellhousing.integral_engine_lug_{j+1}',10,11,-3,y,z,cast_dark,48)
 union(bell,boss)
radial_holes(bell,BELL_BOLTS,5.4,-3,14,cast_dark)
for j,(y,z) in enumerate(CASE_BOLTS):
 boss=ax_cyl(f'bellhousing.case_joint_boss_{j+1}',8.6,12,-139,y,z,cast_dark,48)
 union(bell,boss)
radial_holes(bell,CASE_BOLTS,4.5,-140,18,cast_dark)
# Eight individual cast ribs are part of one physical housing; no duplicate
# catalogue items for integral geometry. Follow axial taper.
ribs=[]
for j in range(8):
 a=2*pi*j/8+pi/8
 if cos(a)>.35 and sin(a)<.05:continue
 yz=lambda r:(r*cos(a),r*sin(a))
 vs=[(-12,*yz(153)),(-24,*yz(159)),(-105,*yz(143)),(-127,*yz(130))]
 # narrow side spacing rotated around axis
 w=3.6;dy=-sin(a)*w;dz=cos(a)*w
 v=[(x,y+s*dy,z+s*dz) for s in [-1,1] for x,y,z in vs]
 ribs.append(mesh(f'bellhousing.integral_axial_rib_{j+1}',v,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],cast_dark,False))
for j,a in enumerate([pi*.48,pi*.66,pi*.84,pi*1.02,pi*1.18]):
 ribs.append(path(f'bellhousing.cast_outer_front_rib_{j+1}',[(x,r*cos(a),r*sin(a)) for x,r in [(-13,154),(-23,150),(-70,140),(-128,130)]],3.9,cast_dark))
save('bellhousing',[bell,*ribs,axial_ring('bellhousing.integral_axle_boss',25,38,16,-5,cast_dark,D)])
# Main case: transverse barrel + differential lobe; actual open axial
# chamber and bottom service opening (not a closed solid placeholder).
case=solid_outline('transaxle.case_cast_outer',[(x,silhouette(m,d,c)) for x,m,d,c in [(-145,133,83,D),(-161,132,83,D),(-218,129,82,D),(-257,123,75,(132,-36)),(-310,119,61,(80,-25)),(-390,116,51,(40,-17)),(-402,118,51,(40,-17))]],cast_dark)
cut(case,bore_shape('_main_chamber',[(-140,120),(-178,118),(-220,109),(-350,105),(-407,104)],(0,0),cast_dark))
cut(case,bore_shape('_differential_chamber',[(-140,79),(-210,79),(-260,59),(-278,46)],D,cast_dark))
cut(case,ax_cyl('_right_axle_bore',23,300,-280,*D,cast_dark))
# Separate drive pinion pocket along the parallel shaft axis.
cut(case,ax_cyl('_final_drive_bearing_pocket',34,150,-211,*PIN,cast_dark))
for y,z in CASE_BOLTS:
 union(case,ax_cyl('_front_joint_lug',8.7,12,-151,y,z,cast_dark,48))
radial_holes(case,CASE_BOLTS,4.5,-151,20,cast_dark)
for y,z in REAR_BOLTS:union(case,ax_cyl('_rear_cover_lug',9,12,-397,y,z,cast_dark,48))
radial_holes(case,REAR_BOLTS,4.5,-398,22,cast_dark)
# Bottom flange and large sump chamber opening; local bottom Z=-123.
PAN=[(-392,-83),(-202,-88),(-155,-55),(-151,68),(-183,114),(-358,114),(-393,78)]
def poly_prism(n,outline,z0,z1,m):
 N=len(outline);v=[(x,y,z) for z in (z0,z1) for x,y in outline];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
 f += [(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
 return mesh(n,v,f,m,False)
def inset(poly,k):
 cx=sum(v[0] for v in poly)/len(poly);cy=sum(v[1] for v in poly)/len(poly)
 return [(cx+(x-cx)*k,cy+(y-cy)*k) for x,y in poly]
def perimeter_points(poly,counts):
 q=[]
 for i,count in enumerate(counts):
  a=poly[i];b=poly[(i+1)%len(poly)]
  for k in range(count):q.append((a[0]+(b[0]-a[0])*k/count,a[1]+(b[1]-a[1])*k/count))
 return q
PAN_BOLTS=perimeter_points(inset(PAN,.93),[4,2,3,2,3,2,2])
flange=poly_prism('transaxle.integral_sump_flange',PAN,-127,-118,cast_dark)
union(case,flange)
cut(case,poly_prism('_bottom_valve_body_access',inset(PAN,.84),-165,-72,cast_dark))
for x,y in PAN_BOLTS:cut(case,cylinder('_sump_bolt_bore',3.1,23,(x,y,-123),cast_dark,verts=48))
# Outer ribs, flange and axle neck in one GLB.
rs=[]
for j in range(10):
 a=2*pi*j/10+pi/20;u=(cos(a),sin(a));pts=[(-163,132*u[0],132*u[1]),(-225,129*u[0],129*u[1]),(-286,122*u[0],122*u[1]),(-388,116*u[0],116*u[1])]
 if sin(a)<-.56:continue # don't obstruct bottom pan
 rs.append(path(f'transaxle.integral_axial_cast_rib_{j+1}',pts,4.5,cast_dark))
# Transverse stiffening ribs visible on the exterior top/front, embedded into casting.
for j,(x,r,a0,a1) in enumerate([(-195,130,pi*.34,pi*1.12),(-253,123,pi*.34,pi*1.12),(-324,119,pi*.33,pi*1.12),(-372,116,pi*.33,pi*1.12)]):
 rs.append(path(f'transaxle.integral_transverse_rib_{j+1}',[(x,r*cos(a0+(a1-a0)*k/48),r*sin(a0+(a1-a0)*k/48)) for k in range(49)],3.2,cast_dark))
# Two exterior bosses are integral supports rather than duplicate hardware.
for x,z in [(-240,128),(-310,121)]:
 rs.append(cylinder('transaxle.integral_shift_cable_boss',10,10,(x,-12,z),cast_dark,verts=48))
save('case-body',[case,*rs,axial_ring('transaxle.right_axle_bearing_neck',23,36,14,-296,cast_dark,D)])
# Rear cover with slightly domed casting and separate shaped flange bores.
cover=lathe('transaxle.rear_cover_dished',[(.05,-430),(44,-430),(82,-425),(106,-413),(116,-408),(116,-402),(104,-402),(100,-408),(80,-420),(43,-425),(.05,-425)],cast_dark,n=144,axis='X')
for y,z in REAR_BOLTS:union(cover,ax_cyl('_cover_lug',9,7,-405,y,z,cast_dark,48))
radial_holes(cover,REAR_BOLTS,4.4,-405,18,cast_dark)
save('case-rear-cover',[cover])
save('case-joint-bolt',axial_bolt('case.bellhousing_joint_bolt',4,28,7.3,9))
save('case-engine-bolt',axial_bolt('case.engine_gearbox_bolt',5,38,8.8,11))
save('case-engine-bolt-long',axial_bolt('case.engine_long_bolt',6,48,10.1,12))
save('case-rear-bolt',axial_bolt('case.rear_cover_bolt',4,25,7.3,9))
save('case-dowel',[cylinder('case.straight_dowel',5,15,(0,0,0),steel,axis='X')])
save('case-dowel-large',[cylinder('case.straight_large_dowel',5.5,16,(0,0,0),steel,axis='X')])
save('case-shield',[poly_prism('case.stamped_shield', [(-205,-116),(-145,-122),(-130,-91),(-158,-77),(-208,-89)],-26,-23,panmat)])
brace=block('case.stiffener_forged_body',(0,0,0),(16,86,15),cast_dark,4)
for y in [-32,32]:cut(brace,cylinder('_mounting_hole',5.4,22,(0,y,0),cast_dark,'X',64))
save('case-stiffener',[brace])
save('case-shield-bolt',axial_bolt('case.shield_bolt',4,17,7,9))
# Stamped pan with genuine hollow interior, gasket and external drain.
def pan_loft(n,stations,m):
 N=len(PAN);v=[(x,y,z) for z,k in stations for x,y in inset(PAN,k)];f=[]
 for j in range(len(stations)-1):
  for k in range(N):f.append((j*N+k,j*N+(k+1)%N,(j+1)*N+(k+1)%N,(j+1)*N+k))
 f.extend([tuple(reversed(range(N))),tuple((len(stations)-1)*N+k for k in range(N))])
 return mesh(n,v,f,m,False)
pan=pan_loft('oilpan.stamped_outer_deep_sump',[(-161,.86),(-156,.89),(-135,.9),(-130,1),(-127,1)],panmat)
cut(pan,pan_loft('_pan_cavity',[(-157,.82),(-135,.86),(-129,.885),(-115,.885)],panmat))
for x,y in PAN_BOLTS:cut(pan,cylinder('_pan_through_hole',3.4,10,(x,y,-129),panmat,verts=48))
DRAIN=(-337,61)
cut(pan,cylinder('_drain_hole',5.2,22,(*DRAIN,-160),panmat,verts=72))
save('case-oil-pan',[pan])
gp=poly_prism('oilpan.perimeter_gasket',PAN,-127,-125.6,gasket);cut(gp,poly_prism('_gasket_internal_opening',inset(PAN,.85),-132,-121,gasket))
for x,y in PAN_BOLTS:cut(gp,cylinder('_hole',3.4,12,(x,y,-127),gasket,verts=48))
save('case-pan-gasket',[gp])
save('case-pan-bolt',axial_bolt('oilpan.flange_bolt',3,16,5.4,7.2))
save('case-drain-plug',bolt('oilpan.drain_plug',5,11,8.7,10.2))
save('case-drain-gasket',[ring('oilpan.drain_seal',5.2,9,1.6,0,bronze)])
save('case-pan-magnet',[ring('oilpan.magnet_rounded_ring',5,20,5,0,stamped)])
# Dipstick/filler tube referenced to visible upper/front side of transaxle;
# exact bent route to be confirmed in common bay.
FILL=[(-185,-78,-63),(-184,-98,-24),(-179,-117,38),(-170,-122,115),(-150,-113,180),(-135,-109,216)]
save('case-filler-tube',[sweep('case.open_filler_tube',FILL,8.5,6.4,steel),
 block('case.welded_filler_support',(-170,-108,117),(28,5,18),steel,2)])
save('case-filler-o-ring',[ring('case.filler_lower_o_ring',5.2,8.1,3,0,rubber)])
save('case-dipstick',[path('case.dipstick_flexible_metal_strip',FILL,1.6,steel),ring('case.dipstick_grip_loop',10,18,5,0,black,centre=FILL[-1],axis='Y')])
save('case-breather',[lathe('case.vent_open_nipple',[(2.5,0),(6,0),(6,8),(5,8),(5,16),(4,18),(2.5,18)],steel,n=72)])
save('case-breather-hose',[sweep('case.breather_open_hose',[(-270,22,126),(-270,22,163),(-255,32,183),(-206,40,183),(-193,40,168)],5.5,3.7,rubber)])
save('case-breather-clip',[ring('case.breather_spring_clip',5.4,6.9,5,0,steel)])
save('case-port-plug',bolt('case.small_port_threaded_plug',4,8,6.5,7.5))
save('case-port-o-ring',[ring('case.small_port_o_ring',3,5,1.8,0,rubber)])
save('case-speedo-cover',[lathe('case.speedometer_blanking_plug',[(.05,-8),(15,-8),(15,0),(19,0),(19,6),(.05,6)],cast_dark,n=100)])
save('case-speedo-o-ring',[ring('case.speedometer_cover_o_ring',13,16,2.8,0,rubber)])
# Axle oil seals: physical open lips, placed at opposite housing walls.
save('case-axle-seal',[lathe('case.output_axle_radial_lip',[(17,-5),(24,-5),(27,-3),(27,3),(24,5),(17,5),(17.6,1)],rubber,n=120,axis='X')])
print('A244L CASE DRAFT GLBS COMPLETE')
