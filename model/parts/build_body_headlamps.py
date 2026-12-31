"""Original EXZ10 paired installed headlamps and individual subcomponents, Blender 4.x."""
import bpy, math, bmesh
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=P.parent.parent/'public'/'parts'/'raum-5efe'; R=P.parent.parent/'docs'/'parts'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system='METRIC'
S=.001

def mm(v):return tuple(x*S for x in v)
def mat(name,c,metal=0,rough=.35):
 m=bpy.data.materials.new(name);m.diffuse_color=(*c,1);m.use_nodes=True
 p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 return m
steel=mat('Black pressed and painted steel',(.035,.04,.045),.55,.27)
metal=mat('Machined drain boss',(.26,.28,.30),.82,.29)
plastic=mat('Moulded air cleaner polymer',(.027,.030,.035),.04,.49)
edge=mat('Reinforced plastic frame',(.045,.048,.053),.02,.46)
seal=mat('Elastomer sealing edge',(.016,.019,.022),0,.68)
paper=mat('Off-white pleated cellulose',(.81,.79,.70),0,.72)
clipmat=mat('Spring steel clips',(.34,.36,.39),.87,.31)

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
 bpy.context.view_layer.objects.active=e;bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True);return e


outline=[(-125,-73),(-137,-59),(-121,-20),(-97,23),(-52,57),(25,81),(102,92),(172,94),(190,78),(186,15),(175,-28),(150,-63),(100,-77),(10,-77),(-70,-77)]
def outline_at(i,n=120):
 t=i/n*len(outline);j=int(t);u=t-j
 p0,p1,p2,p3=(Vector(outline[(j+k)%len(outline)]) for k in [-1,0,1,2])
 return tuple(.5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u))
def shape_rings(name,rings,m):
 # Each ring has an arbitrary radius, offset and Z profile. Closed wall.
 n=120;v=[];f=[]
 for make in rings:
  for i in range(n):
   x,y=outline_at(i,n);a=2*pi*i/n;v.append(make(x,y,a))
 for j in range(len(rings)):
  k=(j+1)%len(rings)
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
 return mesh(name,v,f,m)
def rim(s,z,dx=0,dy=0):return lambda x,y,a:(x*s+dx,y*s+dy,z)
# To join the outline to a circular rear hole, use same contour polar angle,
# ensuring correspondence does not twist.
def circ(r,z):
 return lambda x,y,a:(r*x/sqrt(x*x+y*y),r*y/sqrt(x*x+y*y),z)

primary_outline=[(-111,-55),(-109,-35),(-88,-5),(-65,28),(-38,47),(3,58),(36,62),(66,55),(87,28),(90,-17),(77,-54),(49,-65),(-30,-66),(-83,-63)]
def ray_radius(a,polygon):
 dx,dy=cos(a),sin(a);hits=[]
 for i,(x,y) in enumerate(polygon):
  u,v=polygon[(i+1)%len(polygon)];ex,ey=u-x,v-y;det=dx*ey-dy*ex
  if abs(det)<1e-9:continue
  t=(x*ey-y*ex)/det;q=(x*dy-y*dx)/det
  if t>0 and 0<=q<=1:hits.append(t)
 return min(hits) if hits else 60
def bowl(name,cx,cy,rx,ry,z0,z1,r0,m,contour=None):
 n=120;v=[];f=[];rings=[]
 for back in [False,True]:
  for j in (range(20) if not back else range(19,-1,-1)):
   t=j/19;rX=r0+(rx-r0)*t;rY=r0+(ry-r0)*t;z=z0+(z1-z0)*t**1.15-(1.5 if back else 0)
   if contour:
    rings.append([(cx+(r0+(ray_radius(2*pi*i/n,contour)-r0)*t)*cos(2*pi*i/n),cy+(r0+(ray_radius(2*pi*i/n,contour)-r0)*t)*sin(2*pi*i/n),z) for i in range(n)])
   else:rings.append([(cx+rX*cos(2*pi*i/n),cy+rY*sin(2*pi*i/n),z) for i in range(n)])
 v=[p for row in rings for p in row]
 for j in range(len(rings)):
  k=(j+1)%len(rings)
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,k*n+(i+1)%n,k*n+i))
 return mesh(name,v,f,m)
from mathutils import Matrix
housing=mat('Black moulded headlamp casing',(.08,.095,.105),.08,.53)
chrome=mat('Vacuum-metallised reflector (visual)',(.77,.80,.82),.94,.16)
silver=mat('Zinc plated fastener',(.58,.61,.63),.82,.31)
rubber=mat('EPDM lens sealing gasket',(.025,.03,.035),0,.76)
plastic=mat('High-temperature lamp socket polymer',(.045,.053,.065),.03,.61)
amber=mat('Amber signal bulb glass',(.91,.39,.035),0,.13)
clear=mat('Clear small bulb glass',(.90,.95,1),0,.13)
lensmat=mat('Clear polycarbonate contour',(.85,.93,.98),0,.14)
for material,alpha in [(amber,.72),(clear,.23),(lensmat,.17)]:
 material.diffuse_color=(*material.diffuse_color[:3],alpha)
 material.node_tree.nodes.get('Principled BSDF').inputs['Alpha'].default_value=alpha;material.surface_render_method='BLENDED'
wire=mat('Filament coil metal',(.34,.31,.24),.85,.34)
contact=mat('Copper/brass electrical terminal',(.70,.48,.20),.77,.35)
pos={}
# Existing shared H4 assets remain unchanged. Our LH/RH shell files are in the
# same optical local datum, Blender +Z -> glTF +Y; assembly uses Rx(+pi/2).
def export(n,objs,side=1,file=None):
 bpy.context.view_layer.update()
 M=Matrix.Diagonal((side,1,1,1))
 for o in objs:
  # Bake world transform plus left-side reflection; determinant correction
  # retains outward-facing real geometry and no negative node scale.
  T=M@o.matrix_world; o.data.transform(T)
  if T.determinant()<0:o.data.flip_normals()
  o.matrix_world=Matrix.Identity(4)
 group('raum_headlamp_'+n,objs,file or 'body-lamp-'+n+'.glb')
def sag(x):return .085*max(x,0)
def backz(x,y):
 v=10.5+.19*max(x,0)+4*(y/90)**2
 # Flatten the real local seats; leave a smooth transition to stamped wall.
 for cx,cy,r,z in [(0,0,55,10.5),(138,21,22,43),(64,-45,14,28)]:
  d=sqrt((x-cx)**2+(y-cy)**2);t=max(0,min(1,(d-r)/12));t=t*t*(3-2*t);v=z*(1-t)+v*t
 return v
def backring(s,add=0,edge=0):
 return lambda x,y,a:(x*s,y*s,backz(x*s,y*s)+add+edge)
def frontring(s,z):
 return lambda x,y,a:(x*s,y*s,z-sag(x*s)+1.8*sin(a))
def ring(n,r0,r1,z,depth,centre,mat):
 return lathe(n,[(r0,z),(r1,z),(r1,z+depth),(r0,z+depth)],mat,centre=(centre[0],centre[1],0))
def capped_shell(name,rings,m):
 n=160;v=[];f=[]
 for make in rings:
  for i in range(n):
   x,y=outline_at(i,n);v.append(make(x,y,2*pi*i/n))
 for j in range(len(rings)-1):
  for i in range(n):
   a=j*n+i;b=j*n+(i+1)%n;c=(j+1)*n+(i+1)%n;d=(j+1)*n+i
   f.extend([(a,b,c),(a,c,d)])
 for j in (0,len(rings)-1):
  ctr=len(v);v.append(tuple(sum(v[j*n+i][k] for i in range(n))/n for k in range(3)))
  for i in range(n):f.append((ctr,j*n+i,j*n+(i+1)%n))
 o=mesh(name,v,f,m)
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges),name;bm.free()
 return o
def bolt_hole(o,x,y,z,r):cut(o,cylinder('_true_passage',r,95,(x,y,z),silver))
# The two main reflectors are genuine open bowls. Separate lower auxiliary
# light cup remains a visual optical insert, not calibrated photometry.
for side,sg in [('lh',-1),('rh',1)]:
 # A full hollow shell broad enough at the back for separate lamp apertures.
 # Outer and inner surfaces connect at a shaped lens seat.
 radial=[.008,.08,.16,.24,.32,.40,.48,.56,.64,.72,.80,.87,.90]
 case=capped_shell('headlamp.'+side+'.moulded_hollow_case',
  [backring(t,0,7*max(0,(t-.80)/.10)) for t in radial]+
  [frontring(.94,64),frontring(1.0,79),frontring(1.0,81),frontring(.976,81),frontring(.976,78),frontring(.917,64)]+
  [backring(t,3.0,7*max(0,(t-.80)/.10)) for t in reversed(radial)],housing)
 # Three physically pierced bulb apertures (nominal geometry, not exact fit).
 for x,y,z,r in [(0,0,12,49.7),(138,21,44,16.9),(64,-45,27,10.7)]:
  bolt_hole(case,x,y,z,r)
  assert len(case.data.polygons)>2500 and case.dimensions.x>.30,('failed case aperture',side,x,len(case.data.polygons),case.dimensions.x)
 objs=[case]
 # Main rear flange mates with the already modelled H4 boot and metal holder.
 objs.append(ring('headlamp.'+side+'.rear_boot_socket',49.7,52.2,1,9,(0,0),housing))
 objs.append(ring('headlamp.'+side+'.integral_H4_support_step',45.7,52.2,9.1,2.5,(0,0),housing))
 # Circular socket rim, genuine openings and local plug seating surfaces.
 objs.append(ring('headlamp.'+side+'.turn_socket_collar',16.9,19.4,39.2,7,(138,21),housing))
 objs.append(ring('headlamp.'+side+'.position_socket_collar',10.7,13.2,24.5,7,(64,-45),housing))
 # Three mounting ears extend the perimeter with real screw holes.
 # Bottom/upper tab positions follow the original part illustration; all are
 # explicitly approximate and re-use single side-specific casing.
 for x,y,z in [(-132,-82,63),(170,-78,54),(165,108,52)]:
  o=block('headlamp.'+side+'.integral_mount_ear',(x,y,z),(27,18,5),housing,3);bolt_hole(o,x,y,z,4.8);objs.append(o)
  # Integral connecting rib towards shell; visible continuous wall.
  dx=-9 if x>0 else 10;dy=-15 if y>0 else 15
  neck=block('headlamp.'+side+'.integral_tab_neck',(x+dx*.65,y+dy*(1.05 if x==170 else .95),z),(16,29 if x==170 else 25,6),housing,1.5);bolt_hole(neck,x,y,z,5.1);objs.append(neck)
 export('case-'+side,objs,sg,'headlamp-housing-'+side+'.glb')
 # Reuse one side-specific reflector carrier, no extra H4 bulb duplication.
 refl=[bowl('headlamp.'+side+'.primary_open_bowl',0,0,106,68,10,75,12.3,chrome,primary_outline),
       bowl('headlamp.'+side+'.turn_indicator_open_bowl',138,21,33,43,54,77,17.1,chrome)]
 # Position cup below the primary: a small geometric ring, not a second H4.
 refl.append(bowl('headlamp.'+side+'.position_lamp_open_cup',64,-45,13,12,34.1,47,10.8,chrome))
 for o in refl:
  for v in o.data.vertices:
   x=v.co.x/S;z=v.co.z/S
   # Wrap optical bowl front toward wheel, but preserve rear throat.
   f=max(0,min(1,(z-52)/23));v.co.z-=sag(x)*f*S
 # Divider is integral to reflector carrier, located between two bowls.
 refl.append(path('headlamp.'+side+'.chamber_dividing_rib',[(98,-51,67),(105,-12,67),(103,32,67),(96,62,67)],1.5,chrome))
 export('reflectors-'+side,refl,sg,'headlamp-reflectors-'+side+'.glb')
 # Continuous curved clear lens with physical thickness and sealing edge.
 lens=capped_shell('headlamp.'+side+'.translucent_wraparound_lens',
  [frontring(.005,99),frontring(.35,97.5),frontring(.70,94.5),frontring(.93,89),
   frontring(.997,85),frontring(.997,83.3),frontring(.978,83.3),frontring(.978,85.3),
   frontring(.91,87.1),frontring(.68,92.6),frontring(.33,95.4),frontring(.005,97.0)],lensmat)
 export('lens-'+side,[lens],sg,'headlamp-lens-'+side+'.glb')
 # Separate narrow outer lens gasket, not the existing hood cover seal.
 gasket=shape_rings('headlamp.'+side+'.lens_perimeter_gasket',[
  frontring(.982,81.45),frontring(.994,81.45),frontring(.994,83.05),frontring(.982,83.05)],rubber)
 export('lens-gasket-'+side,[gasket],sg)
# Original amber S25-type 21 W bulb, open cavity not electrically simulated.
bulb=[lathe('turn.amber_glass_envelope',[(6.6,0),(9,4),(12,12),(12.5,18),(10.7,24),(5,29),(.15,30),(.15,29),(4.8,28),(9.8,23),(11.6,18),(11.3,12),(8.4,4),(6.1,1)],amber),
      lathe('turn.bayonet_metal_base',[(.1,-12),(7.5,-12),(7.5,-1),(6.6,0),(5.8,0),(5.8,-11),(.1,-11)],silver),
      cylinder('turn.insulated_base',6,2,(0,0,-13),plastic),cylinder('turn.contact',2.7,1.5,(0,0,-14.3),contact)]
for a,z in [(0,-5),(pi*.75,-8)]:
 x=7.6*cos(a);y=7.6*sin(a);o=cylinder('turn.bayonet_pin',1.3,2.2,(x,y,z),silver,axis='X');o.rotation_euler.z=a;bulb.append(o)
pts=[(1.25*cos(2*pi*j/18),1.25*sin(2*pi*j/18),11+7*j/144) for j in range(145)]
bulb.append(path('turn.tungsten_filament',pts,.18,wire));bulb.extend([path('turn.support_wire',[(0,2,0),(0,2,11),(1.25,0,11)],.28,wire),path('turn.support_wire',[(-2,0,0),(-2,0,18),(1.25,0,18)],.28,wire)])
export('turn-bulb',bulb)
# Twist-lock socket with real centre bore and two separate keying tabs.
sock=[ring('turn.socket_open_body',8.0,13.7,-15,15,(0,0),plastic),ring('turn.socket_retaining_flange',8.0,17,-3,2,(0,0),plastic),ring('turn.socket_sealing_ring',14.2,15.8,-1.5,2,(0,0),rubber)]
for a in (0,pi):
 o=block('turn.socket_key',(14*cos(a),14*sin(a),1),(5,6,3),plastic,.7);o.rotation_euler.z=a;sock.append(o)
for a,z in [(0,-5),(pi*.75,-8)]:
 q=block('_bayonet_pin_channel',(8.6*cos(a),8.6*sin(a),z),(5,3.2,8),plastic,.4);q.rotation_euler.z=a;cut(sock[0],q)
export('turn-socket',sock)
# Small T10 wedge bulb, independent wire contacts and not a duplicate H4.
tiny=[lathe('position.glass_envelope',[(3.6,0),(4.7,5),(5,10),(4.2,14),(.12,16),(.12,15.4),(3.7,13.7),(4.5,10),(4.2,5),(3.2,.5)],clear),
      block('position.glass_wedge_base',(0,0,-4),(6.5,3.4,8),clear,.7)]
for sg in (-1,1):tiny.append(path('position.wedge_contact',[(sg*2.1,1.8,-8),(sg*2.1,1.8,-2),(sg*2.1,0,2)],.25,contact))
tiny.append(path('position.filament',[(1.1*cos(2*pi*j/12),1.1*sin(2*pi*j/12),4+5*j/84) for j in range(85)],.15,wire))
export('position-bulb',tiny)
small=block('position.socket_open_wedge',(0,0,-6),(13.6,13.6,12),plastic,2);cut(small,block('_actual_wedge_opening',(0,0,-3.6),(7.3,4.8,10),silver,.6))
cut(small,cylinder('_bulb_envelope_clearance',5.5,6,(0,0,.3),silver));export('position-socket',[small,ring('position.socket_flange',7.1,10.3,-1,2.4,(0,0),plastic),ring('position.socket_sealing_ring',8.6,9.7,1.5,1.8,(0,0),rubber)])
# Supporting bracket is a separate representative pressed mount. Front ear is
# pierced; long folded leg connects backward/lower toward radiator frame.
for side,sg in [('lh',-1),('rh',1)]:
 q=block('mount.'+side+'.pierced_front_flange',(-132,-82,58),(30,20,3.5),silver,2);bolt_hole(q,-132,-82,58,4.8)
 # The #53271 bracket is asymmetric in the approximate vehicle envelope.
 # Folded continous rectangular strip joins the pierced lamp tab to the
 # approximate existing radiator-side support, selected per handed side.
 footx,footy,footz=(-132,-104,-25.5) if sg>0 else (-252,-81,-38.3)
 stations=[(-132,-91,58),(-132,-99,46),(-132,-104,20),(footx,footy,footz)]
 v=[(x+dx,y+dy,z) for x,y,z in stations for dx,dy in [(-7.5,-1.5),(7.5,-1.5),(7.5,1.5),(-7.5,1.5)]]
 f=[(0,1,2,3),(12,15,14,13)]
 for j in range(3):
  for k in range(4):f.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 arm=mesh('mount.'+side+'.integral_folded_leg',v,f,silver,False);cut(arm,cylinder('_rear_mount_screw_clearance',6.2,24,(footx,footy,footz+5),silver))
 base=block('mount.'+side+'.integral_rear_foot',(footx,footy,footz),(26,15,3),silver,2);bolt_hole(base,footx,footy,footz,4.5)
 export('mount-'+side,[q,arm,base],sg)
grom=[ring('mount.screw_grommet_open_bore',3.0,4.5,-5,7,(0,0),plastic),ring('mount.screw_grommet_flange',3.0,6.2,2,1.8,(0,0),plastic)]
export('mount-grommet',grom)
screw=[cylinder('mount.screw_shank',2.5,13,(0,0,-6.5),silver),cylinder('mount.screw_washer',5.5,1.5,(0,0,.75),silver),cylinder('mount.screw_head',4.7,3,(0,0,3),silver,verts=24)]
cut(screw[-1],block('_driver_slot',(0,0,4),(8,1.0,2),plastic,.15))
export('mount-screw',screw)
print('BODY_HEADLAMPS_ASSETS_COMPLETE')
