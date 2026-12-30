"""Original illustrative Toyota Raum EXZ10 brake tube fittings and pressure regulator."""
import bpy, math, bmesh, os, sys
from mathutils import Vector, Matrix
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
OUT=Path(os.environ.get('BRAKE_LINES_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('BRAKE_LINES_ONLY','').split(',')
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




# Local X points from firewall to the front of the car; Blender Z up.
cast=mat('Die-cast aluminium master cylinder',(.49,.52,.54),.76,.38)
mach=mat('Machined steel internal piston',(.62,.66,.69),.9,.25)
steel=mat('Zinc-plated fastener steel',(.58,.62,.65),.78,.35)
paint=mat('Black textured e-coated booster steel',(.052,.062,.073),.69,.4)
rub=mat('Black brake-fluid-compatible elastomer illustration',(.027,.031,.035),.03,.72)
spring=mat('Dark spring steel',(.26,.27,.3),.85,.38)
paper=mat('Grey fibre gasket',(.35,.33,.29),0,.85)
nylon=mat('Ivory translucent reservoir polymer',(.78,.76,.6),.0,.3)
p=nylon.node_tree.nodes.get('Principled BSDF');p.inputs['Alpha'].default_value=.78
nylon.diffuse_color=(.78,.76,.6,.78)
strainer=mat('White reservoir strainer polymer',(.84,.85,.78),.02,.5)
black=mat('Black molded electrical connector and cap',(.034,.037,.044),.02,.6)
gold=mat('Brass electrical terminals',(.67,.48,.19),.75,.32)
def save(n,objs):return group('brake_lines_'+n.replace('-','_')+'_physical',objs,'brake-lines-'+n+'.glb')
def cyl(n,r,d,p,m,axis='Z',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m,axis='X',centre=(0,0,0),N=96):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=N,axis=axis,centre=centre)
def plate_yz(n,x0,x1,pts,m):
 N=len(pts);vs=[(x,y,z) for x in (x0,x1) for y,z in pts];fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return mesh(n,vs,fs,m,False)
def rounded(n,c,d,m,b=2):return block(n,c,d,m,b)
def coil_x(n,start,end,R,wire,turns,m=spring):
 pts=[]
 for j in range(361):
  t=j/360;a=math.tau*turns*t;pts.append((start+(end-start)*t,R*cos(a),R*sin(a)))
 return path(n,pts,wire,m)
def fastener(n,r,L,m=steel,head=1.6):
 return [cyl(n+'.shank',r*.82,L,(0,0,-L/2),m),cyl(n+'.integral_flange',r*1.6,1.5,(0,0,.75),m),cyl(n+'.hex',r*head,4,(0,0,3),m,N=6),helix(n+'.visual_thread',r*.82,r,-L+.5,-2,1.25,m)]
def nut(n,r,R,h):
 o=cyl(n+'.hex_body',R,h,(0,0,0),steel,N=6);cut(o,cyl('_through_thread',r,h+4,(0,0,0),mach));return [o]
def radial_gasket(n,x0,x1,shape,inner,holes,m):
 o=plate_yz(n,x0,x1,shape,m)
 cut(o,cyl('_central_through_opening',inner,x1-x0+8,((x0+x1)/2,0,0),steel,'X'))
 for y,z,r in holes:cut(o,cyl('_fastener_through_hole',r,x1-x0+8,((x0+x1)/2,y,z),steel,'X',56))
 return o
# Four-port proportioning valve 47150-33020; visual model, not functional.
alu=mat('Brake valve machined aluminum',(.50,.53,.55),.74,.38)
pipe=mat('Corrosion protected steel brake tubing',(.45,.47,.49),.76,.33)
copper=mat('Copper brake hose crush washer',(.72,.37,.16),.78,.34)
body=rounded('brake.pvalve.cast_central_body',(0,0,0),(39,42,34),alu,3.5)
lobes=[]
for j,y in enumerate((-12,12),1):
 o=cyl('brake.pvalve.integral_upper_port_'+str(j),9,12,(0,y,18),alu,'Z',64);cut(o,cyl('_upper_connection_socket',4,17,(0,y,18),mach,'Z',64))
 cut(body,cyl('_upper_blind_socket',4,14,(0,y,14),mach,'Z',64));lobes.append(o)
for j,sg in enumerate((-1,1),1):
 o=cyl('brake.pvalve.integral_end_port_'+str(j),9,12,(sg*20,0,-4),alu,'X',64);cut(o,cyl('_end_connection_socket',4,17,(sg*20,0,-4),mach,'X',64))
 cut(body,cyl('_end_blind_socket',4,14,(sg*15,0,-4),mach,'X',64));lobes.append(o)
ears=[]
for y in (-28,28):
 o=rounded('brake.pvalve.integral_mounting_ear',(0,y,-4),(30,19,9),alu,2);cut(o,cyl('_bracket_bolt_opening',3.3,14,(0,y,-4),mach));ears.append(o)
save('pressure-valve',[body,*lobes,*ears])
save('pressure-valve-bolt',fastener('brake.pvalve.mounting_bolt',3,26))
save('flare-nut',[lathe('brake.lines.flare_nut_hollow_body',[(2.6,-6),(4.8,-6),(5.1,-3),(5.1,3),(4.4,6),(2.6,6)],steel,n=80,axis='X'),ring('brake.lines.flare_nut_hex',2.6,6,-4,4,steel,'X',N=6)])
bolt=cyl('front.brake.banjo.open_axial_shank',4.6,23,(0,0,-11.5),steel,'Z',80)
cut(bolt,cyl('_fluid_axial_opening',1.7,23,(0,0,-14),mach,'Z',56));cut(bolt,cyl('_fluid_cross_drilled_port',1.6,15,(0,0,-9),mach,'X',56))
head=cyl('front.brake.banjo.integral_hex_head',8,5,(0,0,2.5),steel,'Z',6)
save('banjo-bolt',[bolt,head,cyl('front.brake.banjo.integral_flange',7,1.3,(0,0,.2),steel)])
save('banjo-washer',[ring('front.brake.copper_crush_washer',5.1,9,-.7,.7,copper,'Z')])
for n,span in [('front-union-1',24),('front-union-2',20)]:
 o=lathe('brake.'+n+'.through_union',[(2.8,-12),(5.8,-12),(6,-8),(6,8),(5.8,12),(2.8,12)],steel,n=80,axis='X')
 tab=rounded('brake.'+n+'.integral_mounting_tab',(0,0,-span*.65),(6,20,span),steel,1.3);cut(tab,cyl('_mounting_tab_hole',3.3,12,(0,0,-span),mach,'X'))
 save(n,[o,tab])
for name,holes in [('clip-double',[-13.5,13.5]),('clip-triple',[-9,0,9]),('clip-single',[0])]:
 b=rounded('brake.'+name+'.moulded_tube_support',(0,0,0),(max(holes)-min(holes)+16,13,10),black,1.5)
 for x in holes:
  cut(b,cyl('_tube_passage',2.9,18,(x,0,1),mach,'Y',48));cut(b,rounded('_clip_open_entry',(x,0,6),(3.1,18,8),mach,.6))
 if name=='clip-double':cut(b,cyl('_clip_mounting_through_hole',3.3,18,(0,0,0),mach,'Z',48))
 save(name,[b])
clip=rounded('brake.hose.stamped_retaining_fork',(0,0,0),(22,17,1.8),steel,.7)
cut(clip,cyl('_hose_ferrule_opening',5.5,7,(0,0,0),mach,'Z',64));cut(clip,rounded('_fork_entry_slot',(0,-9,0),(10,12,7),mach,.5));save('hose-retaining-clip',[clip])
save('tube-support-bolt',fastener('brake.tube.support_bolt',3,14))
from brake_line_datum import FRONT_ROUTES,REAR_ROUTES,FRONT_HOSES,REAR_HOSE_LOCAL,I
from front_arm_datum import mat as transform_mat
def scene_bl(v):return (v[0],-v[2],v[1])
def smooth_line(pts,N=7):
 pts=list(map(Vector,pts));out=[]
 for j in range(len(pts)-1):
  a,b,c,d=[pts[k] for k in (max(0,j-1),j,j+1,min(len(pts)-1,j+2))]
  for k in range(N):
   t=k/N;out.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
 out.append(tuple(pts[-1]));return out
def hollow_tube(n,pts,ro,ri,m,N=32):
 pts=smooth_line(pts);vs=[];fs=[];prev=None
 for i,p in enumerate(pts):
  t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized()
  ref=Vector((0,0,1)) if abs(t.z)<.95 else Vector((0,1,0))
  u=t.cross(ref).normalized() if prev is None else (prev-t*prev.dot(t)).normalized()
  v=t.cross(u).normalized();prev=u
  start=i==0 or i==len(pts)-1
  for r in ((ro+1 if start and ro<3 else ro),ri):
   for j in range(N):
    a=j*math.tau/N;vs.append(tuple(Vector(p)+r*(u*cos(a)+v*sin(a))))
 for i in range(len(pts)-1):
  for j in range(N):
   for k in (0,N):a=i*2*N+k+j;b=i*2*N+k+(j+1)%N;fs.append((a,b,b+2*N,a+2*N))
 for i in (0,len(pts)-1):
  for j in range(N):
   a=i*2*N+j;b=i*2*N+(j+1)%N;fs.append((a,b,b+N,a+N))
 return mesh(n,vs,fs,m)
def local(points):
 base=Vector(points[0])
 return [scene_bl(tuple(Vector(p)-base)) for p in points]
def ferrule(n,A,B,R,m):
 p=Vector(A);q=Vector(B);t=(q-p).normalized();o=lathe(n,[(2.2,-8),(R,-8),(R,8),(2.2,8)],m,n=64,axis='Z')
 o.rotation_mode='QUATERNION';o.rotation_quaternion=t.to_track_quat('Z','Y');o.location=mm(p+t*7);return o
for n,points in {**FRONT_ROUTES,**REAR_ROUTES}.items():save(n,[hollow_tube('brake.'+n+'.open_formed_steel_pipe',local(points),2.45,1.6,pipe)])
for n,points in FRONT_HOSES.items():
 side=n[-2:];loc=local(points);hose=hollow_tube('brake.'+side+'.open_flexible_front_hose',loc,6.0,2.2,rub,40)
 end=ferrule('brake.'+side+'.integral_threaded_hose_ferrule',loc[0],loc[1],7.1,steel)
 R=transform_mat(I['frontbrakes/'+side+'/body']['rotation']);axis=Vector(scene_bl((R[0][0],R[1][0],R[2][0])))
 eye=ring('brake.'+side+'.integral_banjo_eye',5.1,10,-3.5,3.5,steel,'Z',N=96)
 eye.rotation_mode='QUATERNION';eye.rotation_quaternion=axis.to_track_quat('Z','Y');eye.location=mm(loc[-1])
 save(n,[hose,end,eye,ferrule('brake.'+side+'.integral_banjo_crimp',loc[-1],loc[-2],7.8,steel)])
loc=local(REAR_HOSE_LOCAL)
save('rear-hose',[hollow_tube('brake.rear.open_flexible_hose',loc,5.8,2.0,rub,40),ferrule('brake.rear.integral_upper_ferrule',loc[0],loc[1],7.0,steel),ferrule('brake.rear.integral_lower_ferrule',loc[-1],loc[-2],7.0,steel)])
print('BRAKE_LINE_ROUTE_GEOMETRY_GENERATED')
