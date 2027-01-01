"""Original visual EXZ10 windshield washer system, Blender 4.x."""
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

# Based on EXZ10 EPC diagram 850498, photographs of 2000 reservoir and genuine
# front pump. All dimensions and routing are illustrative, not measured OEM CAD.
tankmat=mat('Translucent blow-moulded reservoir polyethylene',(.83,.86,.78),0,.52)
p=tankmat.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.26;tankmat.diffuse_color=(.83,.86,.78,.26);tankmat.surface_render_method='BLENDED'
seammat=mat('Blow mould seam',(.83,.85,.75),0,.52)
poly=mat('Black washer system polymer',(.035,.042,.047),.04,.52)
rub=mat('EPDM flexible hose',(.025,.029,.031),0,.68)
grom=mat('Rubber sealing grommet',(.04,.044,.048),0,.71)
nozmetal=mat('Jet ball inserts',(.43,.46,.49),.85,.31)
contactmat=mat('Electrical terminal metal',(.59,.49,.32),.81,.32)
jointmat=mat('Translucent cream hose connector',(.79,.80,.66),0,.48)
fluidmat=mat('Illustrative washer fluid',(.10,.47,.86),.05,.22)
p=fluidmat.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.65;fluidmat.diffuse_color=(.1,.47,.86,.65);fluidmat.surface_render_method='BLENDED'
spraymat=mat('Illustrative spray droplets',(.16,.58,.91),.03,.30)
brushmat=mat('Soft cleaning brush handle',(.25,.48,.49),0,.42)
bristles=mat('Soft nylon bristles',(.81,.76,.58),0,.7)
symbol=mat('Washer symbol relief',(.55,.57,.55),0,.55)
# Closed rounded two-lobed rectangular outline, central front indentation for pump.
outline=[(-98,-47),(-96,-59),(-65,-61),(-22,-60),(-12,-48),(15,-48),(25,-59),(82,-56),(97,-44),(99,36),(88,52),(35,58),(-25,57),(-78,53),(-98,38)]
def outline_at(i,n=144):
 t=i/n*len(outline);j=int(t);u=t-j
 a,b,c,d=[Vector(outline[(j+k)%len(outline)]) for k in [-1,0,1,2]]
 return tuple(.5*(2*b+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u))
def solid_rings(name,rings,m):
 n=144;v=[];f=[]
 for scale,z,offset in rings:
  for i in range(n):
   x,y=outline_at(i,n);x=x*scale+offset[0];y=y*scale+offset[1]
   # photo: shallow recess underneath central bridge. Smoothly blend upward.
   lift=11*max(0,1-abs(x)/24)**2 * max(0,1-z/35)
   v.append((x,y,z+lift))
 for j in range(len(rings)-1):
  for i in range(n):f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
 f.append(tuple(range(n-1,-1,-1)));f.append(tuple((len(rings)-1)*n+i for i in range(n)))
 return mesh(name,v,f,m)
tank=solid_rings('washer_tank.hollow_blow_mould_body',[(.89,0,(0,0)),(.97,4,(0,0)),(1,14,(0,0)),(1.01,42,(0,0)),(1,58,(0,0)),(.99,85,(0,0)),(.95,99,(0,0)),(.86,105,(0,0))],tankmat)
inner=solid_rings('_inner_cavity',[(.855,3.2,(0,0)),(.94,8,(0,0)),(.974,15,(0,0)),(.979,42,(0,0)),(.974,58,(0,0)),(.959,85,(0,0)),(.92,95,(0,0)),(.82,101,(0,0))],tankmat)
cut(tank,inner)
# Real neck and pump openings: bore exists through the tank wall and connects
# with the hollow cavity. Neck is curved mildly toward the right as in photo.
cut(tank,cylinder('_neck_through_hole',17.3,28,(65,7,101),tankmat,verts=96))
cut(tank,cylinder('_grommet_through_hole',9.3,40,(0,-51,27),tankmat,axis='Y',verts=72))
# tapered curved tube with hollow center; boundary is continuous and welded
# to the molded shoulder; inner lumen is open from neck to reservoir.
def tube(name,points,outer,inner,m,n=40):
 v=[];f=[];N=len(points)
 for inward in [False,True]:
  for j in range(N):
   p=Vector(points[j]);d=(Vector(points[min(j+1,N-1)])-Vector(points[max(j-1,0)])).normalized()
   ref=Vector((0,1,0));u=d.cross(ref).normalized();w=d.cross(u).normalized()
   r=(inner if inward else outer);r=r[j] if isinstance(r,(list,tuple)) else r
   for i in range(n):
    a=2*pi*i/n;v.append(tuple(p+r*(u*cos(a)+w*sin(a))))
 for layer in [0,1]:
  off=layer*N*n
  for j in range(N-1):
   for i in range(n):
    k=(i+1)%n;f.append((off+j*n+i,off+j*n+k,off+(j+1)*n+k,off+(j+1)*n+i))
 for j in [0,N-1]:
  for i in range(n):
   k=(i+1)%n;f.append((j*n+i,j*n+k,N*n+j*n+k,N*n+j*n+i))
 return mesh(name,v,f,m)
# Support shape without self-intersection, width narrows to top.
neckpts=[(65,7,101),(67,7,112),(69,7,127),(72,7,147),(70,7,173),(73,7,198),(75,7,220),(75,7,233)]
neckr=[20.7,22.5,20,18.5,16.8,16.2,16.4,18.6]
neck=tube('washer_tank.curved_open_inlet_neck',neckpts,neckr,[x-2.2 for x in neckr],tankmat,96)
neckrim=lathe('washer_tank.inlet_snap_lip',[(16.3,228),(19,228),(19.4,230),(19.4,233),(16.3,233)],seammat,centre=(75,7,0))
seam=[]
for j in range(145):
 x,y=outline_at(j%144);seam.append((x*1.004,y*1.004,57))
tankobjs=[tank,neck,neckrim,path('washer_tank.visible_mould_seam',seam,1.05,seammat,True)]
# Raised reinforcing bands on the tall neck, as visible in the original photo.
for z,rad,x in [(177,16.8,70.5),(209,16.6,74)]:
 tankobjs.append(lathe('washer_tank.moulded_neck_rib',[(rad-1.5,z-1.2),(rad+0.8,z-1.2),(rad+1.2,z),(rad+.8,z+1.2),(rad-1.5,z+1.2)],seammat,centre=(x,7,0)))
# Three molded mounting ears with fastener holes (approximate placement).
for i,(x,y,z) in enumerate([(-110,39,7),(110,34,12),(-55,67,103)]):
 # Extend each molded land inward to join the reservoir, while keeping
 # the genuine bolt bore outside the hollow liquid chamber.
 centre=(x-(6 if x>0 else -6),y,z) if i<2 else (x,y-7,z)
 size=(40,21,5.5) if i<2 else (26,35,5.5)
 ear=block('washer_tank.mounting_ear',centre,size,seammat,3);cut(ear,cylinder('_mount_hole',4.2,18,(x,y,z),poly,verts=48));tankobjs.append(ear)
# Boss around front port retains separate rubber bush.
tankobjs.append(lathe('washer_tank.open_pump_port_boss',[(9.3,-3),(14,-3),(14.4,0),(13.4,3),(9.3,3)],seammat,centre=(0,-48,27),axis='Y'))
tankroot=group('raum_washer_reservoir_8531546010',tankobjs,'washer-reservoir.glb')
# Black snap-on cap with real hollow lower lip and molded washer icon. Local
# datum at mouth, same axis as filler neck.
cap=lathe('washer_cap.hollow_snap_cover',[(19.05,-4),(20.2,-4),(20.9,-2),(21.3,1),(20.4,3.5),(15.5,4),(.1,4),(.1,1.6),(18.7,1.6),(19.65,.6),(19.65,-2.8),(19.05,-3.35)],poly)
capobjs=[cap,cylinder('washer_cap.closed_center',.5,2.4,(0,0,2.8),poly,verts=32),block('washer_cap.pull_tab',(22.5,0,.8),(7,12,3),poly,1.2)]
capobjs.append(path('washer_cap.windshield_symbol',[(-10,-5,4.1),(-7,6,4.1),(7,6,4.1),(10,-5,4.1),(-10,-5,4.1)],.42,symbol))
for xx in [-5,0,5]:
 capobjs.append(path('washer_cap.spray_relief',[(xx,-3,4.15),(xx*.5,0,4.15),(xx,3.2,4.15)],.39,symbol))
caproot=group('raum_washer_inlet_cap_8531633050',capobjs,'washer-reservoir-cap.glb')
# Grommet seated in cylindrical opening along Y; genuine rubber part visual.
bush=lathe('washer_grommet.open_sealing_bore',[(6.0,-4.5),(11.2,-4.5),(11.6,-2.8),(9.2,-1.6),(9.2,2.5),(10.7,3.8),(10.7,5.1),(6.0,5.1)],grom,axis='Y')
bushroot=group('raum_washer_tank_grommet_9006832002',[bush],'washer-pump-grommet.glb')
# Toyota genuine 85330-10280 photo: vertical round black motor, horizontal
# suction inlet at bottom, small side outlet, raised rectangular electrical plug.
# Inlet insertion tip local origin Y=0. Body stands above and behind it.
pump=[]
body=cylinder('washer_pump.motor_body',13.8,48,(0,-24,23),poly,verts=88)
pump.append(body)
pump.append(lathe('washer_pump.lower_housing_seam',[(.1,-4),(12,-4),(14,-2),(14.6,0),(13.8,3),(.1,3)],poly,centre=(0,-24,0)))
pump.append(lathe('washer_pump.upper_crimp',[(13.1,42),(14.1,42),(15,44),(15,47),(14,48),(13.1,48)],poly,centre=(0,-24,0)))
# Genuine photo shows round wide intake protrusion, not exact bore diameter.
inlet=lathe('washer_pump.open_suction_inlet',[(5.0,-26),(9,-26),(9,-16),(8,-13),(7.1,-8),(6.3,-4),(6.3,0),(4.6,0),(4.6,-26)],poly,axis='Y')
pump.append(inlet)
# Drill into visually sealed lower inlet chamber, without exposing motor coils.
cut(body,cylinder('_inlet_passage',4.6,24,(0,-18,0),poly,axis='Y'))
outlet=lathe('washer_pump.open_delivery_barb',[(1.55,10),(3.1,10),(3.1,14),(3.0,17),(3.4,19),(3.2,22),(2.8,24),(1.55,24)],poly,centre=(0,-24,4),axis='X')
pump.append(outlet)
# Actual upper terminal cavity, shown without pin assignment or wiring.
plug=block('washer_pump.electrical_socket',(0,-24,53),(21,15,17),poly,2)
cut(plug,block('_socket_open_cavity',(0,-24,58),(15.5,10.8,13),poly,1.2))
pump.append(plug)
for x in [-4,4]:pump.append(block('washer_pump.socket_contact',(x,-24,56),(2.8,.7,6.6),contactmat,.12))
pump.append(block('washer_pump.connector_latch',(0,-32,50),(10,4,5),poly,.8))
for a in [0,pi/2,pi,3*pi/2]:
 o=block('washer_pump.moulded_rib',(12.9*cos(a),-24+12.9*sin(a),20),(3,3.2,27),poly,.7);o.rotation_euler.z=a;pump.append(o)
pumproot=group('raum_front_washer_pump_8533010280',pump,'washer-front-pump.glb')

# Real hollow pipe sections. Local main line starts at pump outlet barb, route
# drawn compactly for education only; actual hose must follow factory routing.
def bezier(p0,p1,p2,p3,n=41):
 return [tuple((1-t)**3*Vector(p0)+3*(1-t)**2*t*Vector(p1)+3*(1-t)*t*t*Vector(p2)+t**3*Vector(p3)) for t in [j/(n-1) for j in range(n)]]
def join_curves(*ss):return ss[0]+sum((s[1:] for s in ss[1:]),[])
def hose(name,pts,file):
 return group(name,[tube(name+'.open_hollow_rubber',pts,4.0,2.8,rub,24)],file)
# All route GLBs use shared datum (mm, pump origin = tank coordinate):
# pump seated at (0,-50,27), outlet barb x=24,y=-74,z=31;
# main hose ends over the left branch of T at (136,-74,146).
mainpts=join_curves(bezier((18,-74,31),(55,-74,31),(96,-74,31),(105,-74,77)),bezier((105,-74,77),(114,-74,122),(112,-74,146),(136,-74,146)))
mainroot=hose('washer_hose_main',mainpts,'washer-hose-main.glb')
# T joint at x=148,z=146; connector branch exits +Z.
def joint_barb(name,length,axis,centre,m=jointmat,inner=1.9):
 return lathe(name,[(inner,-length/2),(3.0,-length/2),(3.45,-length/2+2),(3.1,-length/2+4),(4.1,-length/2+5),(4.1,length/2-5),(3.1,length/2-4),(3.45,length/2-2),(3.0,length/2),(inner,length/2)],m,axis=axis,centre=centre,n=48)
tmain=joint_barb('washer_tee.horizontal_barbed_bore',26,'X',(0,0,0))
# T body as genuine connected passage: union the branch cylinder with horizontal
# main body then subtract both intersecting bores. Individual barbs already open.
tcenter=block('washer_tee.branch_manifold',(0,0,2),(9,9,12),jointmat,1.6)
cut(tcenter,cylinder('_tee_x_bore',1.9,18,(0,0,0),jointmat,axis='X',verts=36))
cut(tcenter,cylinder('_tee_z_bore',1.9,16,(0,0,5),jointmat,verts=36))
tbranch=lathe('washer_tee.vertical_barbed_bore',[(1.9,3),(3.4,3),(3.4,9),(3.0,10),(3.45,12),(3.0,15),(1.9,15)],jointmat,n=48)
# Cross-bore in horizontal body opens actual branch passage.
cut(tmain,cylinder('_tee_branch_opening',1.9,16,(0,0,5),jointmat,verts=36))
teeroot=group('washer_T_connector_visual',[tmain,tcenter,tbranch],'washer-tee.glb')
# Branch 1 runs to two separate local segments via a straight coupling at x=205.
a1=hose('washer_hose_branch1_a',bezier((158,-74,146),(172,-74,146),(190,-74,146),(197,-74,146)),'washer-hose-branch1-a.glb')
straight=joint_barb('washer_inline_connector.open_through_bore',24,'X',(0,0,0))
straightroot=group('washer_straight_joint_8534989122_visual',[straight],'washer-inline-joint.glb')
# Short connector line to nozzle A; first center at x=205, outlet reaches 217.
a2=hose('washer_hose_branch1_b',bezier((215,-74,146),(232,-74,146),(238,-74,168),(247,-74,168)),'washer-hose-branch1-b.glb')
# Branch 2 toward elbow, then nozzle B. Local elbow tube is actually open.
b1=hose('washer_hose_branch2_a',bezier((148,-74,157),(148,-74,174),(148,-74,195),(148,-74,212)),'washer-hose-branch2-a.glb')
elbowpts=join_curves(bezier((0,0,-10),(0,0,-3),(0,0,7),(11,0,7)),bezier((11,0,7),(15,0,7),(18,0,7),(20,0,7)))
elbow=tube('washer_elbow.open_curved_passage',elbowpts,3.4,1.9,jointmat,40)
elbowroot=group('washer_elbow_joint_visual',[elbow],'washer-elbow.glb')
b2=hose('washer_hose_branch2_b',bezier((166,-74,227),(198,-74,227),(220,-74,227),(247,-74,227)),'washer-hose-branch2-b.glb')

# Nozzle photo and catalogue show a compact black round head with two metal
# jet inserts and a right-angle hose stem. Same part GLB can be used twice.
noz=[]
stempts=join_curves(bezier((0,0,0),(3,0,0),(8,0,0),(13,0,0)),bezier((13,0,0),(17,0,0),(17,0,4),(17,0,10)))
noz.append(tube('washer_nozzle.open_elbow_stem',stempts,3.3,1.8,poly,44))
noz.append(lathe('washer_nozzle.hose_barb',[(1.8,0),(3.25,0),(3.4,2),(3.0,3.4),(3.3,5.5),(1.8,5.5)],poly,axis='X',n=48))
head=block('washer_nozzle.rounded_twin_jet_head',(17,0,13.5),(17,12.5,11),poly,4)
# two actual passages towards windshield; local illustrative geometry only.
for x in [13,21]:
 cut(head,cylinder('_spray_port_through',1.6,15,(x,-1.5,15),poly,axis='Y',verts=48))
noz.append(head)
noz.append(block('washer_nozzle.mounting_flange',(17,0,7),(19,15,2.0),poly,2))
for x in [13,21]:
 # Metal inserts are separate nodes with open centers, not plain dots.
 noz.append(lathe('washer_nozzle.open_jet_insert',[(.7,-1.7),(2.0,-1.7),(2.1,-.8),(2.0,.7),(.7,.7)],nozmetal,centre=(x,-6.4,15),axis='Y',n=48))
for y in [-5,5]:noz.append(block('washer_nozzle.flexible_mounting_tab',(17,y,5),(6,2.6,5),poly,.5))
nozzleroot=group('washer_nozzle_twin_jet_visual',noz,'washer-nozzle.glb')
# The repair close-up uses a short hose with an actual open lumen; both hose
# pieces reuse the same GLB. Origin at free end, extends toward negative X.
repairroot=hose('washer_repair_hose_section',[(-54,0,0),(-35,0,0),(-16,0,0),(0,0,0)],'washer-repair-hose.glb')
# Diagram shows a molded harness/hose clamp. Local clip shape and mounting
# stem are indicative, not an exact factory dimension.
clipobjs=[]
# Ring around hose aligned X, with actual circular bore and small open jaw.
cl=lathe('washer_route_clip.open_hose_ring',[(4.25,-3.0),(6.5,-3),(6.8,-2),(6.8,2),(6.5,3),(4.25,3)],poly,axis='X',n=56)
cut(cl,block('_clip_open_jaw',(0,0,6.4),(8,3.4,6),poly,.2));clipobjs.append(cl)
clipobjs.append(block('washer_route_clip.mount_plate',(0,0,-8.1),(12,10,3.4),poly,1.2))
clipobjs.append(lathe('washer_route_clip.push_mount_stem',[(.15,-15.5),(2.9,-15.5),(4.1,-13.5),(3.2,-12),(3.3,-9.1),(.15,-9.1)],poly,n=48))
cliproot=group('washer_route_clip_visual',clipobjs,'washer-route-clip.glb')
# Contexts are not car parts. Fluid level is illustrative, not volume/capacity.
fluid=solid_rings('washer_context.illustrative_fluid_surface',[(.84,6,(0,0)),(.91,11,(0,0)),(.92,40,(0,0)),(.92,55,(0,0))],fluidmat)
fluidroot=group('washer_fluid_level_context',[fluid],'washer-fluid-context.glb')
# Soft hand brush, a user-supplied tool; no rigid pin to adjust jet.
brush=[block('washer_brush.handle',(-51,0,0),(73,10,6),brushmat,2.5),block('washer_brush.head',(-8,0,0),(26,12,7),brushmat,2.6)]
for i in range(7):
 for j in range(3):
  x=-18+i*3.6;y=-3.6+j*3.6
  brush.append(path('washer_brush.soft_nylon_tuft',[(x,y,-2),(x,y,-7),(x+.45*sin(i),y+.35*cos(j),-12)],.5,bristles))
brushroot=group('washer_soft_brush_teaching_context',brush,'washer-brush-context.glb')
# Local windshield and spray illustration. Water curves indicate reach only
# and do NOT represent actual flow/pressure/trajectory or nozzle aiming.
ctxmat=mat('Local windshield educational surface',(.10,.22,.28),.19,.27)
patch=block('washer_spray.local_windshield',(0,-75,51),(200,4,93),ctxmat,5)
patch.rotation_euler.x=-.47
patchroot=group('washer_spray_windshield_context',[patch],'washer-spray-glass-context.glb')
jets=[]
# local nozzle positions below and offset, spray rises toward glass in -Y.
for x in [-55,55]:
 for off in [-4,4]:
  pts=bezier((x+off,-6,15),(x+off,-22,35),(x+off*2,-48,62),(x+off*3,-77,63),25)
  for j in [1,4,7,10,13,16,19,22]:
   p0=pts[j];p1=pts[min(j+1,24)];jets.append(path('washer_context.illustrative_droplet_segment',[p0,p1],.65,spraymat))
sprayroot=group('washer_spray_visual_context',jets,'washer-spray-context.glb')

roots=(tankroot,caproot,bushroot,pumproot,mainroot,teeroot,a1,straightroot,a2,b1,elbowroot,b2,nozzleroot,repairroot,cliproot,fluidroot,brushroot,patchroot,sprayroot)
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=820;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=90
scene.world=bpy.data.worlds.new('Studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.32,.35,.40,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.65;scene.view_settings.view_transform='AgX'
def active(rs):
 for rt in roots:
  for o in rt.children_recursive:o.hide_render=rt not in rs
lights=[]
def render(file,pos,target,scale):
 for o in lights:bpy.data.objects.remove(o,do_unlink=True)
 lights.clear()
 if scene.camera:bpy.data.objects.remove(scene.camera,do_unlink=True)
 bpy.ops.object.camera_add(location=mm(pos));o=bpy.context.object;o.rotation_euler=(Vector(mm(target))-o.location).to_track_quat('-Z','Y').to_euler();o.data.type='ORTHO';o.data.ortho_scale=scale*S;o.data.clip_start=.0001;scene.camera=o
 for name,dx,dy,dz,power in [('Key',-1,-1.5,2,1),('Fill',1.5,-.5,.8,.7),('Rim',.5,1.5,-.9,1.1)]:
  bpy.ops.object.light_add(type='AREA',location=mm((target[0]+dx*scale,target[1]+dy*scale,target[2]+dz*scale)));a=bpy.context.object;a.name=name;a.data.energy=power*scale**2*.00013;a.data.shape='DISK';a.data.size=scale*.85*S;a.rotation_euler=(Vector(mm(target))-a.location).to_track_quat('-Z','Y').to_euler();lights.append(a)
 scene.render.filepath=str(R/file);bpy.ops.render.render(write_still=True)

# Studio views are generated directly from the same exported geometry.
caproot.location=mm((75,7,233));bushroot.location=mm((0,-48,27));pumproot.location=mm((0,-50,27))
active([tankroot,caproot,bushroot,pumproot,fluidroot]);render('26-washer-reservoir.jpg',(340,-510,295),(8,-10,118),410)
active([pumproot,bushroot]);pumproot.location=mm((0,-20,0));bushroot.location=mm((0,15,0));render('27-washer-pump-grommet.jpg',(100,-130,100),(0,-15,25),132)
pumproot.location=mm((0,-50,27));bushroot.location=mm((0,-48,27));teeroot.location=mm((148,-74,146));straightroot.location=mm((205,-74,146));elbowroot.location=mm((148,-74,220));nozzleroot.location=mm((242,-74,168))
cliproot.location=mm((52,-74,32));active([tankroot,caproot,pumproot,bushroot,mainroot,teeroot,a1,straightroot,a2,b1,elbowroot,b2,nozzleroot,fluidroot,cliproot])
bpy.context.view_layer.update()
copies=[]
for obj in nozzleroot.children_recursive:
 if obj.type=='MESH':
  o=obj.copy();bpy.context.collection.objects.link(o);o.parent=None;o.matrix_world=obj.matrix_world.copy();o.location.z+=.059;copies.append(o)
render('28-washer-local-system.jpg',(200,-620,350),(74,-35,106),445)
for o in copies:bpy.data.objects.remove(o,do_unlink=True)
active([straightroot,repairroot,nozzleroot]);straightroot.location=(0,0,0);repairroot.location=mm((-22,0,0));nozzleroot.location=mm((38,0,0));render('29-washer-hose-coupler.jpg',(28,-170,135),(-8,0,0),173)
active([nozzleroot,brushroot]);nozzleroot.location=(0,0,0);brushroot.location=mm((43,-12,27));render('30-washer-nozzle-brush.jpg',(90,-110,90),(5,-4,12),100)
print('WASHER_ASSETS_COMPLETE',flush=True)
