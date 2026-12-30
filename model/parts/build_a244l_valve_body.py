"""Original illustrative A244L torque converter and front pump component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('AT_VB_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('AT_VB_ONLY','').split(',')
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
# A244L upper/lower valve body and filter. Cast channel patterns are
# illustrative original geometry, expressly not a working hydraulic circuit.
# Local datum: X/Y in the cast plate plane; Z is vertical (glTF Y).
BODY=[(-94,-43),(-76,-59),(-48,-59),(-48,-67),(54,-67),(54,-55),(88,-55),(91,-29),(98,-29),(98,51),(75,62),(39,62),(31,54),(-53,54),(-64,47),(-94,47)]
BOLTS=[(-85,-35),(-70,-48),(-36,-56),(-8,-56),(26,-56),(64,-45),(83,-30),(86,23),(72,46),(35,48),(-5,45),(-42,43),(-80,36),(-63,-9),(-30,13),(6,-17),(35,15),(65,5)]
PORTS=[(-54,-30,6),(-29,-34,4.5),(-5,-26,5),(20,-36,4.4),(47,-25,6),(69,-10,4.2),(-57,10,4.2),(-20,28,5),(8,31,4.2),(43,30,5),(63,34,4.3),(15,-3,4),(31,-5,3.5),(-47,-6,4.5),(72,-35,4.2),(0,-44,3.5)]
# side bore entrances used as shared illustrative alignment next batch.
from a244l_valve_datum import UPPER as UPPER_SIDES, LOWER as LOWER_SIDES

def prism(n,poly,z0,z1,m):
 N=len(poly);v=[(x,y,z) for z in (z0,z1) for x,y in poly];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]
 f += [(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
 return mesh(n,v,f,m,False)
def inset(poly,k):
 cx=sum(v[0] for v in poly)/len(poly);cy=sum(v[1] for v in poly)/len(poly)
 return [(cx+(x-cx)*k,cy+(y-cy)*k) for x,y in poly]
def many_cut(o,objs):
 if not objs:return
 bpy.ops.object.select_all(action='DESELECT')
 for c in objs:c.select_set(True)
 bpy.context.view_layer.objects.active=objs[0]
 if len(objs)>1:bpy.ops.object.join()
 cut(o,bpy.context.object)
def zholes(n,holes,z,w,m):return [cylinder(n,r,w,(x,y,z),m,verts=48) for x,y,r in holes]
def liner(n,poly,z0,z1,m,holes):
 o=prism(n,poly,z0,z1,m)
 many_cut(o,zholes('_open_bore',holes,(z0+z1)/2,z1-z0+6,m))
 return o
# Assemble separate solid rib-like runs as true grooves cut through one face;
# locations deliberately schematic and independent from actual hydraulic data.
TOP_CH=[ [(-76,-27),(-42,-27),(-42,-10),(-16,-10),(-16,15),(-30,15),(-30,37)],
 [(-74,6),(-54,6),(-54,27),(-4,27),(-4,39)],
 [(-11,-42),(-11,-25),(13,-25),(13,-8),(53,-8),(53,14),(74,14)],
 [(25,-48),(25,-35),(48,-35),(48,-22),(78,-22)],
 [(29,36),(29,24),(57,24),(57,41)],
 [(-73,37),(-65,37),(-65,-15),(-58,-15)] ]
LOW_CH=[[(-78,-25),(-57,-25),(-57,-12),(-26,-12),(-26,8),(-5,8),(-5,37)],
 [(-45,-41),(-24,-41),(-24,-29),(4,-29),(4,-9),(42,-9),(42,14)],
 [(17,38),(17,19),(58,19),(58,38)],[(29,-42),(63,-42),(63,-24),(82,-24)],
 [(-78,22),(-63,22),(-63,36),(-39,36)]]
def grooved_body(n,poly,z0,z1,face,channels,side,m):
 o=prism(n+'.cast_housing',poly,z0,z1,m)
 # groove tools with actual geometric channels; separate cuts avoid union
 # artifacts where adjacent turns meet. Original pattern not an OEM map.
 for j,pts in enumerate(channels):
  c=path('_channel_tool',[(x,y,face) for x,y in pts],3.1+(j%2)*.5,m)
  cut(o,c)
 # approximate feed passages are through plate holes, not pressure calculations.
 many_cut(o,zholes('_mount_bore',[(x,y,3.4) for x,y in BOLTS],(z0+z1)/2,z1-z0+7,m))
 # Each of the side cylinders is genuinely open along X.
 side_parts=[]
 for j,(x,y) in enumerate(side):
  sign=1 if x>0 else -1
  z=(z0+z1)/2;r=5.0+(j%4)*.6
  depth=76 if n.endswith('upper') and j in (0,2) else 58
  if n.endswith('upper') and j==0:r=6.1
  cx=x-sign*(depth/2-7)
  cut(o,cylinder('_valve_side_bore',r,depth,(cx,y,z),m,'X',64))
  # Cast rim around bore, welded into one visual housing GLB.
  side_parts.append(axial_ring(n+f'.cast_port_rim_{j+1}',r,r+2.7,7,x-sign*1.5,m,(y,z)))
 if n.endswith('lower'):cut(o,cylinder('_strainer_outlet_socket',17.3,14,(47,-6,-23),m,verts=96))
 return [o,*side_parts]
save('vb-upper-body',grooved_body('valvebody.upper',BODY,0,24,0,TOP_CH,UPPER_SIDES,cast_dark))
save('vb-lower-body',grooved_body('valvebody.lower',BODY,-23,-3,-3,LOW_CH,LOWER_SIDES,cast_dark))
# Steel separator + upper/lower paper gaskets, true distinct surfaces.
holes=[(x,y,3.4) for x,y in BOLTS]+PORTS
save('vb-separator',[liner('valvebody.perforated_separator_plate',BODY,-1.95,-1.25,steel,holes)])
save('vb-gasket-upper',[liner('valvebody.upper_separator_gasket',BODY,-1.25,0,gasket,[(x,y,r+.3) for x,y,r in holes])])
save('vb-gasket-lower',[liner('valvebody.lower_separator_gasket',BODY,-3,-1.95,gasket,[(x,y,r+.3) for x,y,r in holes])])
# Separate cover and gasket; actual bolt openings matched to plate locations.
cover=liner('valvebody.upper_bolt_cover',inset(BODY,.94),25,28,steel,[(x,y,3.4) for x,y in BOLTS if abs(x)<80]+PORTS[:5])
cover_ribs=[]
for j,(x,y) in enumerate([(-49,-4),(-13,10),(19,12),(51,30),(-45,28),(32,-40)]):
 cover_ribs.append(path(f'valvebody.cover_cast_rib_{j+1}',[(x-9,y-8,28),(x+9,y-8,28),(x+9,y+8,28),(x-9,y+8,28)],.7,steel,True))
save('vb-upper-cover',[cover,*cover_ribs])
save('vb-upper-cover-gasket',[liner('valvebody.upper_cover_gasket',inset(BODY,.94),24,25,gasket,[(x,y,3.7) for x,y in BOLTS if abs(x)<80]+PORTS[:5])])
LC=[(-82,-38),(-36,-48),(55,-46),(82,-26),(75,39),(37,50),(-53,45),(-84,22)]
save('vb-lower-cover',[liner('valvebody.lower_cover_stamped_plate',LC,-25,-23,steel,[(x,y,3.3) for x,y in [(-63,-9),(-30,13),(6,-17),(35,15),(-5,45),(-42,43)]]+[(47,-6,18)])])
save('vb-body-bolt-short',bolt('valvebody.short_assembly_bolt',2.5,20,4.9,6.0))
save('vb-body-bolt-long',bolt('valvebody.long_assembly_bolt',3,43,5.6,7.2))
save('vb-cover-bolt',bolt('valvebody.cover_bolt',2.8,14,5.2,6.8))
cp=[(-31,-24),(25,-28),(34,-13),(34,21),(16,30),(-25,26),(-35,5)]
CPh=[(-22,-17,3.2),(23,-17,3.2),(24,17,3.2),(-21,17,3.2),(2,0,7.5)]
save('vb-case-plate-two',[liner('valvebody.transmission_case_plate_no2',cp,-1.5,0,steel,CPh)])
save('vb-case-plate-gasket',[liner('valvebody.case_plate_gasket',cp,-2.5,-1.5,gasket,[(x,y,r+.3) for x,y,r in CPh])])
save('vb-case-plate-bolt',bolt('valvebody.case_plate_bolt',3,14.5,5.5,7))
save('vb-case-plate-screw',[cylinder('valvebody.case_plate_screw_shank',2.5,12,(0,0,-6),zinc),cylinder('valvebody.case_plate_screw_head',4.7,2.4,(0,0,1.2),zinc)])
# Stamped filter for OE 35330-12020 has three visible mounting points,
# top round open outlet and bottom rectangular mesh window.
F=[(-69,-32),(-50,-47),(47,-46),(69,-25),(70,34),(49,48),(-49,48),(-71,29),(-81,27),(-82,17),(-69,14)]
FB=[(-75,22),(62,-22),(64,26)]
outlet=(47,-6)
top=prism('filter.stamped_upper_cover',F,-33,-29,steel)
cut(top,prism('_upper_shell_hollow',inset(F,.89),-36,-30.1,steel))
cut(top,cylinder('_round_outlet',17,14,(*outlet,-28),steel,verts=100))
for x,y in FB:cut(top,cylinder('_filter_bolt_hole',3.7,14,(x,y,-31),steel,verts=64))
def seam(n,poly,z,r):
 pts=[]
 for j,(x,y) in enumerate(poly):
  a,b=poly[(j+1)%len(poly)];N=max(2,math.ceil(math.hypot(a-x,b-y)))
  pts.extend([(x+(a-x)*k/N,y+(b-y)*k/N,z) for k in range(N)])
 pts.append(pts[0]);runs=[];r0=[]
 for p in pts:
  if min(math.hypot(p[0]-x,p[1]-y) for x,y in FB)>5.2:r0.append(p)
  elif len(r0)>1:runs.append(r0);r0=[]
  else:r0=[]
 if len(r0)>1:runs.append(r0)
 return [path(n+f'_{j+1}',pts,r,steel) for j,pts in enumerate(runs)]
emboss=seam('filter.stamped_perimeter_seam',inset(F,.94),-28.9,.55)
for j,(x,y,r) in enumerate([(-38,-18,10),(-15,-17,10),(5,-7,9),(-27,15,11)]):
 emboss.append(lathe(f'filter.shallow_pressed_dimple_{j+1}',[(r-3,-29.05),(r,-29.05),(r,-28.7),(r-1.4,-27.7),(r-3,-28.0)],steel,n=80,centre=(x,y,0),axis='Z'))
save('vb-strainer-top',[top,*emboss,ring('filter.upper_outlet_open_neck',17,20,7,-26,steel,centre=(*outlet,0))])
bot=prism('filter.stamped_lower_cover',F,-36,-33,steel)
cut(bot,block('_rectangular_mesh_window',(-13,9,-34),(60,29,9),steel,3.0))
for x,y in FB:cut(bot,cylinder('_filter_bolt_hole',3.7,9,(x,y,-34),steel,verts=64))
save('vb-strainer-bottom',[bot,*seam('filter.lower_stamped_perimeter',inset(F,.94),-36.1,.5)])
# Mesh panel actual crossed fine wires in the opening. Wire spacing
# is enlarged for viewing, not filter specification.
wires=[]
for j in range(44):
 x=-42+j*58/43;wires.append(path(f'filter.mesh_wire_x_{j+1}',[(x,-4,-33.4),(x,22,-33.4)],.15,steel))
for j in range(22):
 y=-4+j*26/21;wires.append(path(f'filter.mesh_wire_y_{j+1}',[(-42,y,-33.65),(16,y,-33.65)],.15,steel))
save('vb-strainer-mesh',wires)
save('vb-strainer-gasket',[ring('filter.cork_annular_outlet_gasket',17,22,2.2,0,gasket)])
save('vb-strainer-bolt',bolt('filter.mounting_bolt',3.1,14,5.7,7.4))
# Accumulator piston types. Each is a physical standalone piston and
# spring, seals are separate. Actual dimensions and hydraulic behaviour
# not available, so the form is representative.
def accumulator(n,r,h):
 return lathe(n,[(.05,0),(r-1,0),(r,h*.15),(r,h*.32),(r-1.3,h*.35),(r-1.3,h*.47),(r,h*.5),(r,h*.68),(r-2,h*.76),(r*.53,h*.8),(r*.53,h),(r*.25,h),(.05,h)],cast,n=112,axis='Z')
def vertical_spring(n,r,L,turns,m=spring_steel):
 o=spring(n,r,L,turns,m);o.rotation_euler.y=-pi/2;return o
for key,r,h,sr,L in [('b2',14.2,26,9.3,27),('c1',11.8,23,7.8,25),('c2',12.5,24,8.2,25),('c3',10.5,21,7.5,24),('b4',13.5,25,8.8,26)]:
 save('vb-acc-'+key+'-piston',[accumulator('accumulator.'+key+'_stepped_piston',r,h)])
 save('vb-acc-'+key+'-spring',[vertical_spring('accumulator.'+key+'_single_return_spring',sr,L,7)])
 save('vb-acc-'+key+'-seal',[ring('accumulator.'+key+'_piston_o_ring',r-1.1,r+.3,2.3,0,rubber)])
save('vb-acc-b2-second-seal',[ring('accumulator.b2_secondary_o_ring',11.6,13.3,2.0,0,rubber)])
save('vb-acc-b2-inner-spring',[vertical_spring('accumulator.b2_inner_compression_spring',5.0,19,6)])
# Four-pocket accumulator plate from EPC. The fifth piston is off to side.
AC=[(-64,-14),(54,-14),(70,-5),(70,25),(-69,25),(-70,5)]
AH=[(-51,0,10.5),(-17,0,9.5),(17,0,10.2),(51,0,8.7),(-60,20,3.4),(-4,20,3.4),(60,20,3.4)]
save('vb-acc-cover',[liner('accumulator.common_open_cover_plate',AC,-2,2,cast_dark,AH)])
save('vb-acc-cover-gasket',[liner('accumulator.cover_gasket',AC,-3,-2,gasket,[(x,y,r+.3) for x,y,r in AH])])
save('vb-acc-cover-bolt',bolt('accumulator.cover_bolt',3,19,5.5,7))
# Small mechanical linkage, detent leaf and retaining clip.
det=path('valvebody.manual_detent_leaf',[(-30,0,0),(-10,0,0),(5,0,2),(14,0,8),(25,0,7)],2.5,steel)
save('vb-detent-spring',[det])
save('vb-detent-cover',[block('valvebody.detent_leaf_cover',(0,0,0),(33,14,3),steel,1.2)])
save('vb-manual-rod',[path('valvebody.manual_valve_rod',[(-27,0,0),(-20,0,-9),(13,0,-9),(26,0,0)],1.8,steel)])
save('vb-manual-rod-clip',[split_ring('valvebody.manual_rod_e_clip',1.7,4.2,1,steel,1.5)])
# Small mesh strainers in separator plate: two different visual types.
for key,r,h in [('line-pressure',4.0,15),('throttle',3.2,12)]:
 o=[ring(key+'.strainer_base_rim',r-1,r+1.0,2,0,steel),ring(key+'.strainer_top_rim',r-1,r,1.1,h,steel)]
 for j in range(20):
  a=2*pi*j/20;o.append(path(key+f'.mesh_axial_wire_{j}',[(r*cos(a),r*sin(a),0),(r*cos(a),r*sin(a),h)],.13,steel))
 for j in range(9):
  o.append(ring(key+f'.mesh_hoop_{j}',r-.13,r+.13,.24,h*j/8,steel))
 save('vb-'+key+'-strainer',o)
print('A244L VALVE BODY CORE DRAFT GLBS COMPLETE')
