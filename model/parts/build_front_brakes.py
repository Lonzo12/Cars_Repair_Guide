"""Original educational floating front brake caliper and component meshes EXZ10."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('BRAKE_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('BRAKE_ONLY','').split(',')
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
def save(n,objs):return group('front_brake_'+n.replace('-','_')+'_physical',objs,'front-brake-'+n+'.glb')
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

calmat=mat('Dark cast brake caliper body',(.35,.37,.38),.65,.48)
clearmat=mat('Clean machined piston / guide steel',(.57,.60,.62),.87,.26)
padmat=mat('Dark textured friction lining',(.18,.15,.125),.1,.82)
plate=mat('Painted brake pad backing plate',(.12,.13,.14),.53,.56)
shim=mat('Anti squeal coated spring steel',(.37,.38,.40),.72,.48)
seal=mat('Flexible EPDM brake cylinder seal',(.045,.046,.047),.02,.7)
coat=mat('Stamped dust shield protective coating',(.13,.14,.15),.58,.5)
def axial(n,p,m,N=112):return lathe(n,p,m,n=N,axis='X')
def xring(n,r0,r1,x0,x1,m,centre=(0,0,0)):return lathe(n,[(r0,x0),(r1,x0),(r1,x1),(r0,x1)],m,n=80,axis='X',centre=centre)
def axial_cyl(n,r,d,x,y,z,m,N=64):return cylinder(n,r,d,(x,y,z),m,'X',N)
def axial_thread(n,r0,r1,x0,x1,p,m):
 o=helix(n,r0,r1,x0,x1,p,m);o.rotation_euler.y=pi/2;return o
def xprism(n,outline,x0,x1,m,bevel=0):
 N=len(outline);v=[(x,y,z) for x in (x0,x1) for y,z in outline];f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 o=mesh(n,v,f,m,False)
 if bevel:
  bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Rounded stamped/cast edge','BEVEL');b.width=bevel*S;b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def flatten_x(o):
 for p in o.data.polygons:
  if abs(p.normal.x)>.96:p.use_smooth=False
# Local X along spindle outward. Y is tangential; Z radial outward from pad
# centre. Rotor friction planes lie at X +/-9; radius of pad centre ~100.
# Single-piston floating caliper, integral bridge and two ears. Handed body
# places the bleeder on the upper tangential side when installed.
for side,sg in [('rh',1),('lh',-1)]:
 # Cast cylinder is physically hollow and closed on the hydraulic side.
 barrel=axial('caliper.'+side+'.open_51mm_piston_cylinder',[(.05,-80),(27,-80),(33,-74),(34,-66),(34,-34),(31,-25),(25.8,-25),(25.8,-29),(27,-31),(27,-36),(25.8,-37),(25.8,-73),(.05,-73)],calmat)
 # Open port on body toward upper side. Position and thread layout estimated.
 port=block('caliper.'+side+'.integral_bleeder_boss',(-70,sg*22,25),(18,17,16),calmat,3)
 cut(port,cylinder('_bleeder_boss_open_bore',4.1,35,(-70,sg*22,25),steel,'Z',48))
 cut(barrel,cylinder('_bleeder_visual_connecting_bore',3.1,36,(-70,sg*22,17),steel,'Z',48))
 # Separate pressure inlet and banjo seating boss; approximate.
 inlet=axial_cyl('caliper.'+side+'.integral_pressure_banjo_seat',11,8,-83,sg*10,-10,calmat,64)
 cut(inlet,axial_cyl('_pressure_banjo_seat_bore',5.1,18,-83,sg*10,-10,steel,64))
 cut(barrel,axial_cyl('_pressure_port_visual_thread_recess',4.85,14,-81,sg*10,-10,steel,64))
 cut(barrel,axial_cyl('_open_pressure_port_channel',3.2,28,-78,sg*10,-10,steel,64))
 # Cast bridge above friction path: two curved flanks and open central window.
 bridge=[]
 for y in (-27,27):
  o=block('caliper.'+side+'.integral_bridge_rail',(-15,y,39),(94,24,16),calmat,5)
  bridge.append(o)
  finger=block('caliper.'+side+'.integral_outboard_clamping_finger',(29,y,18),(14,28,43),calmat,5);bridge.append(finger)
 ribs=[block('caliper.'+side+'.integral_bridge_reinforcement',(1,0,45),(60,11,8),calmat,2)]
 ears=[]
 for j,y in enumerate((-62,62),1):
  ear=axial_cyl('caliper.'+side+'.integral_slide_ear_'+str(j),11,24,-44,y,3,calmat,64)
  cut(ear,axial_cyl('_slide_bore',4.9,30,-44,y,3,steel,48));ears.append(ear)
  ears.append(block('caliper.'+side+'.integral_ear_web_'+str(j),(-44,y*.74,16),(26,26,24),calmat,4))
 floor=axial_cyl('caliper.'+side+'.integral_cylinder_floor_core',1.0,7,-76.5,0,0,calmat,32)
 save('body-'+side,[barrel,floor,port,inlet,*bridge,*ribs,*ears])
# Piston D51 is represented by an open steel cup, with closed hydraulic end.
# Height 45 mm is educational estimate informed by related catalog figures.
piston=axial('front_caliper.hollow_steel_piston',[(.05,-22.5),(23,-22.5),(25.5,-20),(25.5,17),(24.8,18.5),(24.8,20.5),(25.5,21),(25.5,22.5),(20.5,22.5),(20.5,-17.5),(.05,-17.5)],clearmat)
flatten_x(piston);floor=axial_cyl('piston.integral_closed_floor_core',1,5,-20,0,0,clearmat,32);save('piston',[piston,floor])
save('piston-pressure-seal',[axial('caliper.square_section_elastomer_seal',[(25.1,-2.1),(28,-2.1),(28,2.1),(25.1,2.1)],seal)])
save('piston-dust-boot',[axial('caliper.hollow_flexible_boot',[(24.5,-2),(27,-2),(29,-5),(33,-5),(33,-2),(30.5,0),(28,2),(27,6),(25.2,6),(24.5,4)],seal)])
r=sectors('caliper.open_piston_boot_retaining_ring',31.4,33.4,-.8,.8,.16,2*pi-.16,shim,112);r.rotation_euler.y=pi/2
save('piston-boot-ring',[r])
# Carrier: integral inboard mount base and two end arms around pad edges.
# Two real mounting bores near the previous knuckle positions.
base=xprism('carrier.integral_mounting_base',[(-43,-30),(-39,-59),(-15,-66),(16,-66),(41,-59),(45,-30),(57,-21),(60,-4),(48,13),(34,2),(26,-22),(-26,-22),(-34,2),(-48,13),(-60,-4),(-57,-21)],-36,-23,calmat,1.9)
for y in (-25,25):cut(base,axial_cyl('_knuckle_mount_bore',6.4,28,-29,y,-52,steel,56))
car=[base]
for j,y in enumerate((-59,59),1):
 # long support covers pad ears on both sides of the rotor.
 support=block('carrier.integral_pad_support_'+str(j),(0,y,4),(64,14,22),calmat,2.5)
 cut(support,block('_pad_ear_channel',(0,y-3*(1 if y>0 else -1),4),(50,12,11),steel,.7))
 car.append(support)
 boss=axial_cyl('carrier.integral_guide_boss_'+str(j),10.5,28,-30,y+(3 if y>0 else -3),3,calmat,64)
 cut(boss,axial_cyl('_guide_sleeve_bore',6.1,36,-30,y+(3 if y>0 else -3),3,steel,48));car.append(boss)
save('carrier',car)
# Pad backing stamped ears, and bonded friction lining with actual central
# groove. Approx width 120 height ~47, thickness 15 (unmeasured shape).
outline=[(-60,-7),(-60,7),(-54,9),(-49,18),(-35,22),(0,25),(35,22),(49,18),(54,9),(60,7),(60,-7),(53,-7),(48,-20),(30,-22),(0,-22),(-30,-22),(-48,-20),(-53,-7)]
fric=[(-49,-12),(-48,10),(-36,18),(0,21),(36,18),(48,10),(49,-12),(42,-19),(0,-20),(-42,-19)]
back=xprism('pad.bonded_steel_backing',outline,-7.5,-2.5,plate,.65)
lining=xprism('pad.bonded_friction_lining',fric,-2.5,7.5,padmat,.9)
cut(lining,block('_real_center_relief_groove',(5.7,0,0),(6,3.2,55),steel,.15))
save('pad',[back,lining])
# Anti-squeal shims are physical formed sheets separate from the pad.
s1=xprism('shim.inner_facing_sheet',outline,-.55,.55,shim,.1)
for y in (-37,37):
 cut(s1,axial_cyl('_shim_recess',4.0,5,0,y,1,steel,32))
save('shim-flat',[s1])
s2=xprism('shim.outer_spring_sheet',[(-52,-16),(-47,13),(-30,20),(0,22),(30,20),(47,13),(52,-16),(36,-20),(-36,-20)],-.45,.45,shim,.1)
for j,y in enumerate((-27,0,27),1):
 cut(s2,block('_shim_slot',(0,y,0),(3,8,27),steel,.55))
save('shim-slotted',[s2])
# Pressed pad support plates with an open U-channel and bend detail.
for key,delta in [('one',0),('two',2)]:
 pts=[(-12,-7),(-12,7),(-8,7),(-8,-3),(8,-3),(8,7),(12,7),(12,-7)]
 o=xprism('pad_support.'+key+'.formed_channel',pts,-10,10,shim,.3)
 tab=block('pad_support.'+key+'.formed_tab',(0,0,-8-delta),(15,7,1.2),shim,.2)
 save('pad-support-'+key,[o,tab])
save('pad-wear-indicator',[path('wear_indicator.simple_spring_contact',[(-4,-9,0),(-2,-9,6),(0,-7,12),(0,-2,15),(0,5,14),(0,9,7),(0,9,0)],1.35,shim)])
# Two slide sleeves and two bolt variants. Hollow sleeves and separate
# bellows. Geometric thread detail is visual only.
for key,L in [('one',37),('two',33)]:
 save('slide-bush-'+key,[axial('guide.'+key+'.open_steel_sleeve',[(4.7,-L/2),(6.5,-L/2),(6.5,L/2),(4.7,L/2)],clearmat)])
 B=45 if key=='one' else 40
 save('slide-bolt-'+key,[axial('guide.'+key+'.bolt_shank',[(.05,-B),(4.1,-B),(4.4,-B+2),(4.4,0),(6.8,0),(6.8,2),(.05,2)],zinc),axial_cyl('guide.'+key+'.bolt_hex',8,7,4,0,0,zinc,6),axial_thread('guide.'+key+'.visual_thread',4.1,4.6,-B+1,-B+16,1.25,zinc)])
save('slide-dust-boot',[axial('guide.hollow_rubber_bellows',[(5.5,-10),(8.2,-10),(8.2,-7),(11,-5),(11,-2),(8.5,0),(11,3),(11,6),(8.2,8),(8.2,10),(5.5,10),(6.5,6),(7.7,3),(6.5,0),(7.7,-4),(6.5,-7)],seal)])
save('mount-bolt',[axial('caliper_carrier_to_knuckle_bolt',[(.05,-32),(5.5,-32),(5.5,0),(9,0),(9,2),(.05,2)],zinc),axial_cyl('mounting_hex_head',10.2,8,5,0,0,zinc,6),axial_thread('mounting_visual_thread',5.2,6,-31,-6,1.5,zinc)])
# Hollow bleeder with open axial bore and side opening (visual only).
bleed=lathe('bleeder.hollow_conical_nipple',[(1.15,-11),(2,-11),(3.8,-7),(3.8,0),(4.6,1),(4.6,7),(2.8,8),(2.8,13),(3.5,14),(3.5,17),(1.15,17)],clearmat,n=80)
hexhead=open_hex('bleeder.wrench_flats',5.8,3.9,7,3,clearmat)
cut(bleed,cylinder('_bleeder_side_opening',1.1,10,(0,0,-6),steel,'Y',40))
save('bleeder',[bleed,hexhead,helix('bleeder.visual_thread',3.8,4.15,-6,0,1.0,clearmat)])
save('bleeder-cap',[lathe('bleeder.rubber_cap_with_open_bottom',[(3.1,-6),(5,-6),(5,4),(4,7),(.05,7),(.05,4),(3.1,4)],seal)])
# Handed thin pressed dust shields. 240 degree annular sector with an
# unobstructed opening at the caliper and three actual mounting holes.
def shield_obj(side):
 start=1.00;end=2*pi-1.00;N=135
 # Profile X/r; curved edge lips and rolled shallow inner step.
 profile=[(-1,44),(-1,116),(-4,126),(-1,128),(2,126),(2,116),(1,44)]
 vs=[];fs=[]
 for x,r in profile:
  for j in range(N+1):
   a=start+(end-start)*j/N;vs.append((x,r*sin(a),r*cos(a)))
 W=N+1
 for i in range(len(profile)):
  k=(i+1)%len(profile)
  for j in range(N):fs.append((i*W+j,i*W+j+1,k*W+j+1,k*W+j))
 fs.append(tuple(i*W for i in reversed(range(len(profile)))))
 fs.append(tuple(i*W+N for i in range(len(profile))))
 ob=mesh('dust_shield.'+side+'.pressed_open_sector',vs,fs,coat)
 for a in (1.4,pi,4.88):cut(ob,axial_cyl('_shield_bolt_bore',3.3,14,0,49*sin(a),49*cos(a),steel,48))
 return ob
for side in ('lh','rh'):save('dust-shield-'+side,[shield_obj(side)])
save('dust-shield-bolt',[axial('shield_small_bolt',[(.05,-12),(2.7,-12),(2.7,0),(5,0),(5,1),(.05,1)],zinc),axial_cyl('shield_small_hex_head',5.7,4,3,0,0,zinc,6)])
print('FRONT_BRAKE_GEOMETRY_GENERATED')
