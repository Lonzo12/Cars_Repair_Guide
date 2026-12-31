"""Original educational Toyota Raum EXZ10 road and spare wheels, not factory CAD.
Blender coordinates are native millimetres: X lateral, Y rearward, Z up.
Local X points outward along hub axis, Y/Z radial, mm.
"""
import bpy,bmesh,math,os,sys
from pathlib import Path
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt
P=Path(__file__).resolve().parent;OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
S=.001
bpy.ops.wm.read_factory_settings(use_empty=True)
def mm(v):return tuple(x*S for x in v)
def mat(n,c,m,r):
 a=bpy.data.materials.new(n);a.diffuse_color=(*c,1);a.use_nodes=True;p=a.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=m;p.inputs['Roughness'].default_value=r;return a
cast=mat('Cast aluminium wheel parts',(.45,.48,.51),.76,.45)
mach=mat('Ground wheel hardware steel',(.55,.59,.64),.91,.24)
steel=mat('Zinc phosphate hardware',(.39,.43,.46),.84,.38)
paint=mat('Black stamped steel bracket',(.08,.09,.104),.72,.43)
rub=mat('NBR pressure seal / bellows',(.027,.032,.038),.04,.72)
ptfe=mat('Filled PTFE guiding ring',(.69,.62,.41),.08,.46)
bronze=mat('Sintered bronze support',(.61,.37,.15),.76,.42)
springsteel=mat('Tempered dark spring steel',(.16,.18,.21),.84,.35)
def mesh(n,vs,fs,m,smooth=True):
 me=bpy.data.meshes.new(n);me.from_pydata([mm(v) for v in vs],[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=smooth
 return o
def cyl(n,r,h,p,m,axis='Z',N=64):
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r*S,depth=h*S,location=mm(p));o=bpy.context.object;o.name=n;o.data.materials.append(m)
 if axis=='X':o.rotation_euler.y=pi/2
 if axis=='Y':o.rotation_euler.x=pi/2
 return o
def box(n,p,s,m,bevel=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=mm(p));o=bpy.context.object;o.name=n;o.dimensions=mm(s);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if bevel:
  b=o.modifiers.new('Cast / pressed edge', 'BEVEL');b.width=bevel*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def boolean(o,c,oper='DIFFERENCE'):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Actual opening or casting union','BOOLEAN');b.operation=oper;b.object=c;b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def lathe(n,profile,m,axis='Z',centre=(0,0,0),N=96):
 vs=[];fs=[]
 for r,z in profile:
  for k in range(N):
   a=2*pi*k/N;x,y=r*cos(a),r*sin(a);v=(x,y,z) if axis=='Z' else (z,x,y) if axis=='X' else (x,z,y);vs.append(tuple(v[i]+centre[i] for i in range(3)))
 for i in range(len(profile)):
  j=(i+1)%len(profile)
  for k in range(N):l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(n,vs,fs,m)
def ring(n,inside,outside,width,m,axis='X',p=(0,0,0),N=96):
 return lathe(n,[(inside,-width/2),(outside,-width/2),(outside,width/2),(inside,width/2)],m,axis,p,N)
def path(n,pts,r,m):
 c=bpy.data.curves.new(n,'CURVE');c.dimensions='3D';c.bevel_depth=r*S;c.bevel_resolution=3;c.use_fill_caps=True;s=c.splines.new('POLY');s.points.add(len(pts)-1)
 for p,v in zip(s.points,pts):p.co=(*mm(v),1)
 o=bpy.data.objects.new(n,c);bpy.context.collection.objects.link(o);o.data.materials.append(m);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');return bpy.context.object
def torus(n,r,t,m,axis='X',centre=(0,0,0)):
 return lathe(n,[(r+t*cos(a*2*pi/24),t*sin(a*2*pi/24)) for a in range(24)],m,axis,centre)
def save(n,objs):
 root=bpy.data.objects.new('road_wheel.'+n,None);bpy.context.collection.objects.link(root);bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 if not os.environ.get('WHEEL_ONLY') or n in os.environ['WHEEL_ONLY'].split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('road-wheel-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def nut(n,r,R,h,m=steel):
 o=cyl(n+'.hex_body',R,h,(0,0,0),m,'Z',6);boolean(o,cyl('_thread_bore',r,h+3,(0,0,0),mach,'Z'));return [o]
def bolt(n,r,L,R=None):
 R=R or 1.8*r
 return [cyl(n+'.shank',r,L,(0,0,-L/2),steel),cyl(n+'.hex_head',R,r*1.25,(0,0,r*.625),steel,'Z',6),cyl(n+'.integral_washer',R*1.12,1.3,(0,0,-.65),steel)]
def spring(n,R,wire,L,turns):
 return path(n,[(R*cos(2*pi*turns*j/400),R*sin(2*pi*turns*j/400),-L/2+L*j/400) for j in range(401)],wire,springsteel)
def ball(n,r,p=(0,0,0)):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r*S,location=mm(p));o=bpy.context.object;o.name=n;o.data.materials.append(mach)
 for f in o.data.polygons:f.use_smooth=True
 return o
# 175/65R14 documented nominal section, 14x5.5J, PCD 100, DIA54.
# Tread and sidewall shapes are original estimates, not copied brand CAD.
tiremat=mat('Tyre dark vulcanised rubber',(.025,.029,.032),.0,.84)
treadmat=mat('Tread block rubber',(.033,.036,.039),.0,.9)
beadmat=mat('Reinforced tyre bead rubber',(.049,.052,.054),.01,.79)
wheelpaint=mat('Black pressed steel wheel finish',(.055,.064,.071),.72,.42)
alloy=mat('Machined light alloy wheel silver',(.66,.68,.71),.79,.33)
capmat=mat('Silver moulded wheel trim',(.57,.60,.63),.33,.52)
def tire(n,width,aspect,diameter,tread=True):
 bead=diameter*25.4/2;od=bead+width*aspect/100;h=width/2;b=(5.5 if tread else 4)*25.4/2
 # Hollow bead-to-bead sidewall/crown carcass. Sidewall profile approximates
 # nominal max section width, crown OD includes patterned tread blocks.
 outer=[(bead-1,-b+7),(bead+1,-b+4),(bead+8,-b-3),(bead+10,-b-8),(bead+34,-h),(od-29,-h*.96),(od-10,-h*.81),(od-5,-h*.68),(od-5,h*.68),(od-10,h*.81),(od-29,h*.96),(bead+34,h),(bead+10,b+8),(bead+8,b+3),(bead+1,b-4),(bead-1,b-7)]
 inner=[(bead+2,b-11),(bead+12,b-7),(bead+28,h*.86),(od-38,h*.81),(od-20,h*.60),(od-17,0),(od-20,-h*.60),(od-38,-h*.81),(bead+28,-h*.86),(bead+12,-b+7),(bead+2,-b+11)]
 carcass=lathe(n+'.open_hollow_carcass',outer+inner,tiremat,'X',N=144)
 blocks=[]
 # Patterned integral blocks, angular gaps and longitudinal grooves provide
 # true tread relief. Approximate symmetric touring pattern.
 cols=[(-h*.74,-h*.47),(-h*.43,-h*.16),(-h*.12,h*.12),(h*.16,h*.43),(h*.47,h*.74)]
 steps=60 if tread else 44
 for j,(a,b) in enumerate(cols):
  for k in range(steps):
   angle=k*2*pi/steps+(j%2)*pi/steps
   da=2*pi/steps*.42;skew=(.011 if (j<2) else -.011 if j>2 else 0)
   vs=[]
   for r in (od-5.4,od):
    for x,v in [(a,angle-da),(a,angle+da),(b,angle+da+skew),(b,angle-da+skew)]:vs.append((x,r*cos(v),r*sin(v)))
   blocks.append(mesh(n+'.integral_tread_block',vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],treadmat,False))
 # The pattern belongs to the single tyre asset, not separate service pieces.
 # Merge integral tread blocks into a single mesh to bound draw calls.
 bpy.ops.object.select_all(action='DESELECT')
 for o in blocks:o.select_set(True)
 bpy.context.view_layer.objects.active=blocks[0]
 bpy.ops.object.join()
 treadmesh=bpy.context.object;treadmesh.name=n+'.integral_tread_pattern'
 # Emboss only nominal size, without inventing brand or compliance marks.
 glyphs=[];label='175/65 R14' if tread else 'T115/70D14';radius=bead+36
 for j,ch in enumerate(label):
  if ch==' ':continue
  a=pi/2+(j-(len(label)-1)/2)*.055
  curve=bpy.data.curves.new(n+'.size_mark_'+str(j),'FONT');curve.body=ch;curve.align_x='CENTER';curve.align_y='CENTER';curve.size=(9 if tread else 7)*S;curve.extrude=.19*S
  o=bpy.data.objects.new(n+'.integral_nominal_size_mark',curve);bpy.context.collection.objects.link(o);curve.materials.append(beadmat)
  # Local glyph x is tangent, glyph y radial, normal outward along X.
  o.rotation_euler=Matrix(((0,0,1),(sin(a),cos(a),0),(-cos(a),sin(a),0))).to_euler()
  o.location=mm((h-.05,radius*cos(a),radius*sin(a)))
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');glyphs.append(bpy.context.object)
 if glyphs:
  bpy.ops.object.select_all(action='DESELECT')
  for o in glyphs:o.select_set(True)
  bpy.context.view_layer.objects.active=glyphs[0];bpy.ops.object.join()
  bpy.context.object.name=n+'.integral_nominal_size_mark';glyphs=[bpy.context.object]
 save(n,[carcass,treadmesh,*glyphs])
tire('tyre-175-65r14',175,65,14)
tire('spare-tyre-t115-70d14',115,70,14,False)
# 14-inch rim steel hoop, offset estimated ET45 for GF-EXZ10 2000, manual lists ET39; X=0 is mounting face.
def rim_hoop(n,width,offset,m):
 b=width*25.4/2;c=-offset
 prof=[(177.8,c-b),(184,c-b-5),(185,c-b-8),(182.5,c-b-11),(177.8,c-b-11),(171.8,c-b-6),(170.2,c-b+12),(167.3,c-b+27),(158.5,c-b+42),(158.5,c+b-42),(167.3,c+b-27),(170.2,c+b-12),(171.8,c+b+6),(177.8,c+b+11),(182.5,c+b+11),(185,c+b+8),(184,c+b+5),(177.8,c+b),(176,c+b-5),(175,c+b-15),(172,c+b-28),(162,c+b-43),(162,c-b+43),(172,c-b+28),(175,c-b+15),(176,c-b+5)]
 return lathe(n+'.integral_open_rim_hoop',prof,m,'X',N=144)
def valve_bore(hoop,width,offset):
 x=-offset+width*25.4/2-(22 if width>4.5 else 15)
 o=cyl('_angled_valve_opening',5.7,64,(x,167.5,0),mach,'X',64)
 o.rotation_euler=(0,pi/2,-pi/6)
 boolean(hoop,o)
def steel_wheel(n,width,offset,m):
 hoop=rim_hoop(n,width,offset,m)
 # Pressed centre dish and the centre/PCD bores. Outer flange of the dish
 # welded into hoop; separate mesh regions of same physical wheel.
 c=lathe(n+'.integral_stamped_wheel_centre',[(27.5,8),(35,7.8),(65,5),(76,8),(100,20),(125,27),(153,9),(160,0),(163,-7),(163,-12),(158,-12),(150,-1),(125,20),(100,13),(76,2),(65,.2),(36.0,.2),(30,5.2)],m,'X',N=144)
 for j in range(4):
  a=2*pi*j/4;boolean(c,cyl('_pcd_100_bore',7.1,28,(0,50*cos(a),50*sin(a)),mach,'X',56));boolean(c,cyl('_lug_seat_relief',7.8,2,(5.2,50*cos(a),50*sin(a)),mach,'X',56))
 for j in range(14 if width>4.5 else 8):
  a=2*pi*j/(14 if width>4.5 else 8);boolean(c,cyl('_pressed_ventilation_aperture',9.7 if width>4.5 else 7,58,(0,130*cos(a),130*sin(a)),mach,'X',48))
 # Valve hole through outer bead seat, represented by genuine opening.
 valve_bore(hoop,width,offset)
 if width<4.5:valve_bore(c,width,offset)
 save(n,[hoop,c])
steel_wheel('steel-wheel-14x55',5.5,45,wheelpaint)
steel_wheel('spare-steel-wheel-14x4',4.0,39,wheelpaint)

# Original alternative alloy geometry: cast-in tapered spokes and four through bores.
# Nominal rim and centre dimensions shared; visual spoke/fillet shapes estimated.
def spoke(n,a,dense=False):
 r0=63;r1=163;w0=13 if dense else 22;w1=7 if dense else 16
 vs=[]
 for x in (5,17):
  for r,w,q in [(r0,-w0,0),(r0,w0,0),(r1,w1,.12 if dense else 0),(r1,-w1,.12 if dense else 0)]:
   A=a+q*(1 if int(round(a/(2*pi/16)))%2==0 else -1);vs.append((x+(r-r0)*.045,r*cos(A)-w*sin(A),r*sin(A)+w*cos(A)))
 return mesh(n,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],alloy,False)
def alloy_wheel(n,dense=False):
 hoop=rim_hoop(n,5.5,45,alloy)
 c=lathe(n+'.integral_centre',[(27.1,18),(65,18),(69,14),(69,4),(65,0),(36,0),(27.1,5.2)],alloy,'X',N=144)
 for j in range(4):
  a=j*pi/2;boolean(c,cyl('_bolt_bore',7.5,36,(9,50*cos(a),50*sin(a)),mach,'X',56))
  boolean(c,cyl('_lug_recess',12.8,16,(18,50*cos(a),50*sin(a)),mach,'X',56))
 # Integral spokes of same physical casting, not separate counted pieces.
 count=16 if dense else 6
 spokes=[spoke(n+'.integral_spoke',2*pi*j/count,dense) for j in range(count)]
 hoop2=ring(n+'.integral_outer_spoke_support',158,166,15,alloy,'X',(12,0,0),144)
 valve_bore(hoop,5.5,45);valve_bore(hoop2,5.5,45)
 for obj in spokes:valve_bore(obj,5.5,45)
 save(n,[hoop,c,hoop2,*spokes])
alloy_wheel('alloy-wheel-six-spoke')
alloy_wheel('alloy-wheel-mesh',True)
# Wheel nut open threaded hole and conical seat; shape estimated from EPC.
n=lathe('wheel_nut.integral_tapered_seat',[(6.25,0),(7.0,0),(10.4,5.0),(10.4,7),(6.25,7)],steel,'X',N=72)
h=cyl('wheel_nut.integral_hex',12.3,15,(14.5,0,0),steel,'X',6)
boolean(h,cyl('_thread_bore',6.25,18,(14.5,0,0),mach,'X',64))
save('lug-nut',[n,h])
# Snap-in valve, axial +X toward the exposed cap. Actual hollow core channel.
v=lathe('valve_stem.moulded_snap_in_body',[(2.3,-17),(7.6,-17),(7.6,-14),(5.35,-12),(5.1,4),(4.7,13),(4.2,21),(2.3,21)],rub,'X',N=72)
t=lathe('valve_stem.integral_brass_neck',[(2.05,13),(4.25,13),(4.25,25),(2.05,25)],bronze,'X',N=72)
save('valve-stem',[v,t])
core=lathe('valve_core.hollow_threaded_body',[(.75,0),(1.85,0),(1.85,10),(1.55,12),(.75,12)],bronze,'X',N=48)
pin=cyl('valve_core.integral_inert_pin',.65,14,(6.5,0,0),mach,'X',32)
save('valve-core',[core,pin])
cap=lathe('valve_cap.closed_moulded_body',[(4.45,0),(5.15,0),(5.15,9),(4.15,11),(.1,11),(.1,9),(4.45,9)],rub,'X',N=48)
# Longitudinal ribs are moulded integral; no material claim about actual cap.
ribs=[]
for j in range(12):
 a=j*pi/6;o=box('valve_cap.integral_rib',(4.5,5.04*cos(a),5.04*sin(a)),(7,.8,.7),rub,.15);o.rotation_euler.x=a;ribs.append(o)
save('valve-cap',[cap,*ribs])
# Clip-on balance weight, with clip a genuinely separate removable physical
# component only as part of weight asset; actual correction quantity unknown.
w=box('balance_weight.cast_mass',(0,0,0),(21,10,7),steel,1.2)
clip=path('balance_weight.integral_spring_clip',[(0,-4,3),(-5,-4,5),(-8,-3,4),(-8,2,1),(-6,3,-3)],1.0,springsteel)
save('balance-weight',[w,clip])
# Full decorative trim with real open vents, back ring and integral retaining
# claws. Illustrative design, exact colour and OEM spoke pattern unverified.
cap=lathe('wheel_trim.open_moulded_shell',[(1,43),(31,43),(57,42),(84,38),(118,36),(146,33),(165,31),(173,26),(175,24),(175,19),(172,19),(170,24),(164,27),(145,29),(118,32),(84,34),(57,38),(31,39),(1,39)],capmat,'X',N=144)
for j in range(12):
 a=j*pi/6
 cut=box('_vent', (33,128*cos(a),128*sin(a)), (26,58,19),mach,5);cut.rotation_euler.x=a
 boolean(cap,cut)
claws=[]
for j in range(8):
 a=(j+.5)*pi/4;o=box('wheel_trim.integral_retaining_claw',(22,164*cos(a),164*sin(a)),(8,3,10),capmat,1);o.rotation_euler.x=a;claws.append(o)
save('full-wheel-cap',[cap,*claws])
# Small separate alloy centre ornament; retaining snap tangs integral.
orn=lathe('centre_ornament.moulded_cap',[(.1,5),(24,5),(27,4),(27,-4),(24,-4),(24,2),(.1,2)],capmat,'X',N=80)
save('centre-ornament',[orn])
