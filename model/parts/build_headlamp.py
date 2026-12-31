"""Original H4 and approximate EXZ10 left headlamp, Blender 4.x."""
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

# A structured rounded-rectangle grid gives a non-self-intersecting continuous
# stamped wall and a floor with longitudinally varying depth. Outer and inner
# surfaces share corresponding perimeters and are joined at the rim.
NX=56;NY=32
B=[(i,0) for i in range(NX+1)]+[(NX,j) for j in range(1,NY+1)]+[(i,NY) for i in range(NX-1,-1,-1)]+[(0,j) for j in range(NY-1,0,-1)]
def xy(i,j,w,h,r):
 y=(2*j/NY-1)*h;dy=max(0,abs(y)-(h-r));extent=w-r+sqrt(max(0,r*r-dy*dy));return (2*i/NX-1)*extent,y

def loft(name,outer_floor,inner_floor,rings,m):
 # floors: (w,h,r,point function), then ordered perimeter rings from outside to inside.
 vs=[];fs=[]
 def floor(desc,up):
  w,h,r,f=desc;off=len(vs)
  for j in range(NY+1):
   for i in range(NX+1):vs.append(f(*xy(i,j,w,h,r)))
  def k(i,j):return off+j*(NX+1)+i
  for j in range(NY):
   for i in range(NX):
    a=(k(i,j),k(i+1,j),k(i+1,j+1),k(i,j+1));fs.append(a if up else a[::-1])
  return [k(i,j) for i,j in B]
 def connect(a,b):
  for j in range(len(a)):
   k=(j+1)%len(a);fs.append((a[j],a[k],b[k],b[j]))
 last=floor(outer_floor,False)
 for w,h,r,f in rings:
  q=list(range(len(vs),len(vs)+len(B)));vs.extend(f(*xy(i,j,w,h,r)) for i,j in B);connect(last,q);last=q
 q=floor(inner_floor,True);connect(last,q)
 return mesh(name,vs,fs,m)

def rr_ring(name,profile,m):
 # profile entries: half-length, half-width, corner radius, height.
 vs=[];fs=[];n=len(B)
 for w,h,r,z in profile:vs.extend((*xy(i,j,w,h,r),z) for i,j in B)
 for l in range(len(profile)):
  k=(l+1)%len(profile)
  for j in range(n):fs.append((l*n+j,l*n+(j+1)%n,k*n+(j+1)%n,k*n+j))
 return mesh(name,vs,fs,m)

def smoothstep(a,b,x):
 t=max(0,min(1,(x-a)/(b-a)));return t*t*(3-2*t)

# Original educational geometry from EXZ10 photographs, catalogue and H4 drawing.
# The lamp coordinates are millimetres; +Z towards the road, flange datum Z=0.
# Main housing/lens sizes, holder geometry and internal reflector curves are
# visually estimated. The model is NOT an optical design or fitment drawing.
glass=mat('Quartz glass - transparent',(.91,.96,1),0,.08)
p=glass.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.075;glass.diffuse_color=(.91,.96,1,.075);glass.surface_render_method='BLENDED'
lensmat=mat('Clear front lens',(.86,.93,1),0,.11)
p=lensmat.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.055;lensmat.diffuse_color=(.86,.93,1,.055);lensmat.surface_render_method='BLENDED'
silver=mat('Stamped P43t steel',(.57,.59,.61),.87,.25)
chrome=mat('Reflective vacuum metallized visual surface',(.79,.80,.82),.93,.14)
wire=mat('Tungsten filament',(.29,.27,.22),.9,.32)
contact=mat('Conductive spade terminals',(.76,.57,.29),.83,.28)
ceramic=mat('Dark high-temperature base insulator',(.07,.045,.022),0,.55)
tipmat=mat('Opaque bulb glare cap',(.035,.036,.039),.20,.28)
rubber=mat('Moulded dust boot rubber',(.035,.039,.042),0,.72)
housingmat=mat('Pale grey molded headlamp casing',(.40,.40,.38),.06,.56)
socketmat=mat('Heat-resistant H4 socket polymer',(.19,.16,.13),0,.57)
orange=mat('Retainer latch visual highlight',(.88,.31,.048),.1,.40)
red=mat('Illustrative red insulation',(.57,.055,.045),0,.43)
brown=mat('Illustrative brown insulation',(.36,.17,.08),0,.50)
blue=mat('Illustrative blue insulation',(.055,.15,.32),0,.44)
# Three contacts simultaneously visible; this is a mechanical geometry reference,
# not an electrical assignment. Glass/filament are not separately serviceable.
pins=[(-8,-4,pi/2),(8,-4,pi/2),(0,8,0)]
bulb=[]
bulb.append(lathe('h4.quartz_envelope',[(2.6,4),(7.8,9),(8.25,15),(8.25,45),(7.3,51),(4.4,54.5),(0.18,55),(0.18,54.2),(4.1,53.7),(6.6,50.6),(7.55,44.9),(7.55,15.2),(7.1,9.5),(2.6,5.3)],glass))
bulb.append(lathe('h4.glare_cap',[(8.26,44.5),(8.27,47),(7.35,51.6),(4.5,54.6),(.12,55),(.12,54.1),(4.0,53.8),(6.55,51),(7.52,46.8),(7.52,44.5)],tipmat))
bulb.append(lathe('h4.welded_steel_flange',[(8.3,-1.15),(21.5,-1.15),(21.5,.15),(19.5,.75),(9.2,.75),(8.3,.25)],silver))
bulb.append(lathe('h4.crimped_base',[(.1,-15.6),(11,-15.6),(12.9,-13),(13,-3.4),(10.7,-.4),(8.2,4.8),(4.1,4.8),(.1,4.8)],silver))
bulb.append(cylinder('h4.terminal_insulator',10.2,3,(0,0,-16.5),ceramic))
# The three indexing lugs intentionally have unequal widths. Arrangement based
# on the P43t form; tab sizes are not a substitute for a socket gauge.
for a,w in [(pi/2,10),(pi*7/6,7),(pi*11/6,7)]:
 o=block('h4.indexing_tab',(23*cos(a),23*sin(a),-.45),(5,w,1.4),silver,.48);o.rotation_euler.z=a;bulb.append(o)
for x,y,a in pins:
 o=block('h4.flat_spade_contact',(x,y,-22.3),(5.8,.9,9.4),contact,.2);o.rotation_euler.z=a;bulb.append(o)
# Two axial tungsten coils, their support wires, and the low beam shield.
for label,x,y,z,turns,length in [('high',0,-2.5,30,10,6.4),('low',0,2.5,37.7,11,6.0)]:
 pts=[]
 for j in range(220):
  t=j/219;a=2*pi*turns*t;pts.append((x+1.18*cos(a),y+1.18*sin(a),z-length/2+length*t))
 bulb.append(path('h4.'+label+'_beam_filament',pts,.19,wire))
 bulb.append(path('h4.'+label+'_support_a',[(x-2.2,y,5),(x-2.2,y,19),(x+1.18,y,z-length/2)],.36,wire))
 bulb.append(path('h4.'+label+'_support_b',[(x+2.3,y,5),(x+2.3,y,21),(x+2.3,y,z+length/2+2),(x+1.18,y,z+length/2)],.36,wire))
# A real open half-shield under the low filament, not a solid decorative block.
vs=[];fs=[];n=40
for z in [33,41.8]:
 for j in range(n+1):
  a=pi+j*pi/n;vs.append((2.9*cos(a),2.5+2.9*sin(a),z))
for j in range(n):fs.append((j,j+1,n+2+j,n+1+j))
sh=mesh('h4.low_beam_cup_shield',vs,fs,silver);bpy.context.view_layer.objects.active=sh;b=sh.modifiers.new('Shield metal thickness','SOLIDIFY');b.thickness=.35*S;bpy.ops.object.modifier_apply(modifier=b.name);bulb.append(sh)
bulbroot=group('raum_h4_P43t_service_assembly',bulb,'headlamp-h4.glb')

# Genuine part photo has concentric rubber bellows, four inside fingers,
# two molded grip tabs. The boot is genuinely hollow, not a solid disc.
boot=[]
boot.append(lathe('headlamp_boot.open_concentric_bellows',[(13,-19),(15,-19),(18,-17),(19,-14),(22,-16),(26,-14),(27,-12),(30,-14),(34,-12),(35,-9),(38,-11),(43,-6),(47,-3),(49,2),(49,7),(46,8),(44,5),(44,2.3),(40,-5),(36,-6),(32,-9),(30,-9),(26,-10),(24,-11),(20,-13),(17,-13.5),(14,-15),(13,-16)],rubber))
for j in range(4):
 a=pi*j/2;o=block('headlamp_boot.inner_grip_finger',(14*cos(a),14*sin(a),-16.8),(4,7,4),rubber,.65);o.rotation_euler.z=a;boot.append(o)
for a in [0,pi]:
 o=block('headlamp_boot.pull_grip',(46*cos(a),46*sin(a),-7),(13,11,13),rubber,2);o.rotation_euler.z=a;boot.append(o)
# Molded up arrow at upper outer annulus (not precise factory marking).
boot.append(path('headlamp_boot.up_mark',[(0,37,-11),(0,43,-7)],.55,rubber))
boot.append(path('headlamp_boot.up_mark_arrow',[(-3,40,-9),(0,43,-7),(3,40,-9)],.55,rubber))
bootroot=group('raum_headlamp_boot_9007565002',boot,'headlamp-dust-boot.glb')

# Connector is a generic mechanical H4 socket with three real slotted cavities.
# Its open mating face is Z=0; the back is Z=-16. No wire pinout is implied.
sock=block('h4_socket.three_slotted_body',(0,0,-8),(29,27,16),socketmat,2.3)
for x,y,a in pins:
 c=block('_contact_slot',(x,y,-3.6),(6.6,2.2,10),silver,.3);c.rotation_euler.z=a;cut(sock,c)
socket=[sock]
for x,y,a in pins:
 for k in [-1,1]:
  o=block('h4_socket.visible_contact_liner',(x-.98*sin(a)*k,y+.98*cos(a)*k,-4),(6.5,.35,7),contact,.12);o.rotation_euler.z=a;socket.append(o)
for x,y,col,dx in [(-8,-4,red,-12),(8,-4,brown,12),(0,8,blue,4)]:
 socket.append(path('h4_socket.local_wire_stub',[(x,y,-16),(x,y,-23),(x+dx*.4,y-2,-29),(x+dx,y-9,-35)],1.9,col))
socketroot=group('generic_h4_mating_socket',socket,'headlamp-h4-connector.glb')

# Holder itself sits at bulb flange datum; open bore and indexed notch seats.
seat=[]
body=lathe('headlamp_holder.open_metal_seat',[(12,0.8),(32,0.8),(32,4),(29,6),(12,6)],silver)
# Tab slots are actual through cut-outs in metal seating plate.
for a,w in [(pi/2,10.6),(pi*7/6,7.6),(pi*11/6,7.6)]:
 c=block('_seat_indexing_cut',(23*cos(a),23*sin(a),3.5),(5.8,w,14),silver,.25);c.rotation_euler.z=a;cut(body,c)
seat.append(body)
# Local annular backing plate bridges the indexed seat to the housing throat.
# It stays with the holder; its size/thickness are explanatory estimates.
seat.append(lathe('headlamp_holder.annular_support',[(30,4),(33,3.6),(44,5.2),(45.5,6.5),(45.5,8.5),(43,8.5),(33,6),(30,6)],silver))
for y in [-11,11]:
 seat.append(block('headlamp_holder.retain_hinge',(-27,y,-1.0),(6,7,7),silver,.7))
seat.append(path('headlamp_holder.hinge_pin',[(-29,-16,-3),(-29,16,-3)],1.25,wire))
seat.append(block('headlamp_holder.latch_bracket',(29,-7,-3),(7,6,8),silver,.7))
seat.append(block('headlamp_holder.latch_overhang',(26,-7,-6),(7,6,2),silver,.4))
seatroot=group('local_H4_indexed_holder',seat,'headlamp-bulb-holder.glb')

# Spring hinge origin is x=-29, z=-3 in assembled Blender coordinates.
# Shape opens about the hinge axis, passing rearward, with an open centre.
springpts=[(0,-12,0),(8,-18,0),(20,-18,0),(43,-18,0),(54,-12,0),(58,-7,0),(55,-4,0),(53,-7,0),(48,-9,0),(40,-13,0),(20,-13,0),(10,-13,0),(4,-10,0),(0,-12,0)]
# second upper wire path and push-release loop.
springpts2=[(0,12,0),(8,18,0),(21,18,0),(43,18,0),(54,12,0),(58,7,0),(58,-7,0)]
s1=path('headlamp_retainer.lower_wire',springpts,1.1,wire)
s2=path('headlamp_retainer.upper_wire',springpts2,1.1,wire)
s3=path('headlamp_retainer.hinge_loop',[(0,-12,0),(-2,-12,2),(-2,12,2),(0,12,0)],1.1,wire)
s4=path('headlamp_retainer.press_release_end',[(58,-7,0),(61,-7,-2),(61,-2,-2),(58,1,0)],1.35,orange)
springroot=group('local_pivotable_H4_retainer',[s1,s2,s3,s4],'headlamp-retaining-spring.glb')

# EXZ10 lamp profile interpreted from actual 2000 left-side lamp photos.
# Main lamp center (0,0), secondary chamber on outer/right side in front view.
# Catmull-Rom closed contour provides smooth irregular trapezoid.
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
caseobj=shape_rings('headlamp_case.moulded_open_housing',[circ(45,7),circ(50,7),circ(50,15),rim(.68,33,14,2),rim(.93,70),rim(1.01,80),rim(1.01,86),rim(.975,86),rim(.975,79),rim(.89,69),rim(.63,33,14,2),circ(46,16),circ(45,13)],housingmat)
case=[caseobj]
case.append(lathe('headlamp_case.rear_boot_seat',[(44,0),(48,0),(50,2),(50,7),(45,7),(44,4)],housingmat))
# ears approximate from catalogue photographs, with real fastener holes.
for x,y,z,a in [(-126,-60,70,-.5),(174,70,73,.1),(105,-77,70,.05)]:
 o=block('headlamp_case.mounting_ear',(x,y,z),(26,19,5),housingmat,3);o.rotation_euler.z=a
 cut(o,cylinder('_ear_bolt_hole',4.5,18,(x,y,z),silver,verts=48));case.append(o)
# Secondary rear socket opening represented in rear casing by circular hole,
# not an exact turn-signal bulb or connector; useful for separate visual service.
cutter=cylinder('_secondary_bulb_passage',14,80,(131,28,49),housingmat)
cut(caseobj,cutter)
caseroot=group('raum_EXZ10_left_headlamp_case_visual',case,'headlamp-housing-lh.glb')

# Reflector assembly: primary curved bowl with an open central H4 passage,
# secondary smaller reflector bowl. Curves are not optically calibrated.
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
refl=[bowl('headlamp_reflector.primary_H4_open_bowl',0,0,106,68,6,76,12.1,chrome,primary_outline),bowl('headlamp_reflector.secondary_open_bowl',138,21,36,51,58,77,13.5,chrome)]
refl.append(path('headlamp_reflector.chamber_divider',[(101,-59,76),(109,-22,76),(106,20,76),(99,66,76)],2.25,chrome))
reflectorroot=group('raum_EXZ10_left_reflectors_visual',refl,'headlamp-reflectors-lh.glb')

# Convex translucent molded lens with stepped peripheral sealing lip. The
# glass surface does not simulate optical beam or actual molded lens prisms.
lensobj=shape_rings('headlamp_lens.translucent_contoured_cover',
 [rim(.005,99),rim(.38,98),rim(.7,95),rim(.94,90),rim(1.008,86),rim(1.008,82),rim(.98,82),rim(.98,87),rim(.91,88.6),rim(.68,93.5),rim(.36,96.5),rim(.005,97.3)],lensmat)
lensroot=group('raum_EXZ10_left_lens_visual',[lensobj],'headlamp-lens-lh.glb')

roots=(bulbroot,bootroot,socketroot,seatroot,springroot,caseroot,reflectorroot,lensroot)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=820;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.35,.40,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65;scene.view_settings.view_transform='AgX'
def active(rs):
 for rt in roots:
  for o in rt.children_recursive:o.hide_render=rt not in rs
lights=[]
def render(file,pos,target,scale,screen_up=None):
 for o in lights:bpy.data.objects.remove(o,do_unlink=True)
 lights.clear()
 if scene.camera:bpy.data.objects.remove(scene.camera,do_unlink=True)
 bpy.ops.object.camera_add(location=mm(pos));o=bpy.context.object;o.rotation_euler=(Vector(mm(target))-o.location).to_track_quat('-Z','Y').to_euler();
 if screen_up:
  from mathutils import Matrix
  f=(Vector(mm(target))-o.location).normalized();r=f.cross(Vector(screen_up)).normalized();u=r.cross(f).normalized();o.rotation_euler=Matrix((r,u,-f)).transposed().to_euler()
 o.data.type='ORTHO';o.data.ortho_scale=scale*S;o.data.clip_start=.0001;scene.camera=o
 for name,dx,dy,dz,power in [('Key',-1,-1.5,2,1),('Fill',1.5,-.5,.8,.7),('Rim',.5,1.5,-.9,1.1)]:
  bpy.ops.object.light_add(type='AREA',location=mm((target[0]+dx*scale,target[1]+dy*scale,target[2]+dz*scale)));a=bpy.context.object;a.name=name;a.data.energy=power*scale**2*.00013;a.data.shape='DISK';a.data.size=scale*.85*S;a.rotation_euler=(Vector(mm(target))-a.location).to_track_quat('-Z','Y').to_euler();lights.append(a)
 scene.render.filepath=str(R/file);bpy.ops.render.render(write_still=True)

active([bulbroot]);render('22-headlamp-h4.jpg',(115,-155,160),(0,0,12),130)
active([caseroot,reflectorroot,lensroot,seatroot,bulbroot]);render('23-headlamp-front.jpg',(70,70,550),(28,5,48),390,(0,1,0))
springroot.location=mm((-29,0,-3));bootroot.location=mm((0,0,0));socketroot.location=mm((0,0,-18))
active([caseroot,seatroot,springroot,bulbroot,bootroot,socketroot]);render('24-headlamp-rear.jpg',(90,-75,-550),(26,4,20),405,(0,1,0))
active([seatroot,bulbroot,springroot,bootroot,socketroot]);bootroot.location.z=-.07;socketroot.location.z=-.12;render('25-headlamp-rear-exploded.jpg',(180,-220,-160),(0,0,-42),345)
print('HEADLAMP_SERVICE_ASSETS_COMPLETE',flush=True)
# Current installed LH/RH geometry supersedes the earlier visual shell.
import runpy
runpy.run_path(str(P/'build_body_headlamps.py'),run_name='__main__')
