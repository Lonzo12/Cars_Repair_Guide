"""Original local wiper parts of Toyota Raum EXZ10, Blender 4.x.
Conventional blade envelope 550/450 mm and hook type follow the manufacturer
application table. Frame link positions, arm geometry, adapter dimensions and
assembly positions are catalogue/photo-based educational estimates, not CAD.
The hook clip is a local 9x4-type example; actual adapter may differ.
"""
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

paint=mat('Black e-coated wiper steel',(.032,.036,.040),.58,.36)
metal=mat('Pivot pin and stainless rails',(.47,.50,.53),.86,.30)
bladeRubber=mat('Matte wiping rubber',(.018,.021,.024),0,.69)
poly=mat('Moulded adapter',(.047,.051,.057),.02,.52)
release=mat('Illustrative highlighted release tab',(.82,.29,.035),0,.45)
zinc=mat('Zinc plated nut and spline seat',(.50,.53,.56),.85,.32)
towelmat=mat('Protective folded cotton towel',(.75,.73,.62),0,.88)
glassmat=mat('Local windshield demonstration surface',(.09,.19,.24),.24,.24)

def channel(name,a,b,zfun,w,depth,t,m,steps=24):
 # Folded steel U-channel with real open underside. X along blade; Z vertical.
 cross=[(-w/2,0),(-w/2,-depth),(-w/2+t,-depth),(-w/2+t,-t),(w/2-t,-t),(w/2-t,-depth),(w/2,-depth),(w/2,0)]
 vs=[];fs=[];n=len(cross)
 for j in range(steps+1):
  x=a+(b-a)*j/steps;z=zfun(x)
  for y,dz in cross:vs.append((x,y,z+dz))
 for i in range(steps):
  for j in range(n):fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
 fs.extend([tuple(range(n-1,-1,-1)),tuple(steps*n+j for j in range(n))]);return mesh(name,vs,fs,m,False)

def strip(name,points,width,thick,m,widthEnd=None):
 # Solid stamped ribbon in XZ plane, with width across Y, following a curved path.
 vs=[];fs=[]
 for j,p in enumerate(points):
  x,y,z=p;q=Vector(points[min(j+1,len(points)-1)])-Vector(points[max(j-1,0)]);q.normalize()
  side=Vector((0,1,0));normal=q.cross(side).normalized();w=width if widthEnd is None else width+(widthEnd-width)*j/(len(points)-1)
  for a,b in [(-w/2,-thick/2),(w/2,-thick/2),(w/2,thick/2),(-w/2,thick/2)]:vs.append(tuple(Vector(p)+side*a+normal*b))
 for j in range(len(points)-1):
  for k in range(4):fs.append((4*j+k,4*(j+1)+k,4*(j+1)+(k+1)%4,4*j+(k+1)%4))
 fs.extend([(3,2,1,0),tuple((len(points)-1)*4+k for k in range(4))]);return mesh(name,vs,fs,m,True)

def extrude_profile(name,length,profile,m,arc):
 n=len(profile);steps=80;vs=[];fs=[]
 for i in range(steps+1):
  x=-length/2+length*i/steps
  for y,z in profile:vs.append((x,y,z+arc(x)))
 for i in range(steps):
  for j in range(n):fs.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
 fs.extend([tuple(range(n-1,-1,-1)),tuple(steps*n+j for j in range(n))]);return mesh(name,vs,fs,m,False)

def rivet(name,x,z,width):
 return [cylinder(name+'.pin',1.7,width+2,(x,0,z),metal,axis='Y',verts=40),cylinder(name+'.headL',2.65,.8,(x,-width/2-1,z),metal,axis='Y',verts=40),cylinder(name+'.headR',2.65,.8,(x,width/2+1,z),metal,axis='Y',verts=40)]

def make_blade(L,side):
 # Shape from conventional compound-link blade architecture in EXZ10 diagram.
 arc=lambda x:6.0*(2*x/L)**2
 frame=[]
 for sign in (-1,1):
  a,b=sorted((sign*22,sign*.26*L))
  frame.append(channel('frame.main_bridge',a,b,lambda x:-2-10*(abs(x)/(.26*L))**1.8+arc(x),16,4.4,1.4,paint))
 # Centre adapter clevis: two individual side plates with real transverse bores.
 for y in (-8.3,8.3):
  o=block('frame.adapter_clevis',(0,y,-1.6),(43,2.4,13),paint,1.8);cut(o,cylinder('_pivot_pin_bore',2.45,8,(0,y,0),metal,axis='Y'));frame.append(o)
 frame += rivet('frame.central_pivot',0,0,19)
 for center in (-.26*L,.26*L):
  frame.append(channel('frame.secondary_yoke',center-.135*L,center+.135*L,lambda x,c=center:-14-5*(abs(x-c)/(.135*L))**1.6+arc(x),12,3.6,1.25,paint))
  frame+=rivet('frame.secondary_pivot',center,-15.5+arc(center),14)
 for center in (-.39*L,-.13*L,.13*L,.39*L):
  frame.append(channel('frame.tertiary_yoke',center-.077*L,center+.077*L,lambda x,c=center:-20-5*(abs(x-c)/(.077*L))**1.5+arc(x),9,2.8,1.1,paint))
  frame+=rivet('frame.tertiary_pivot',center,-21+arc(center),11)
  for x in (center-.075*L,center+.075*L):
   z=-25+arc(x)
   # Claw cheeks and inward returns leave the centre rubber channel unobstructed.
   for y in (-5.1,5.1):
    frame.append(block('frame.rubber_claw_cheek',(x,y,z-1.0),(9,1.5,5),paint,.55))
    frame.append(block('frame.rubber_claw_return',(x,y*.76,z-3.1),(9,3.0,1.3),paint,.4))
 for x in (-.467*L,.467*L):frame.append(block('frame.end_lock',(x,0,-24.8+arc(x)),(8,8,3.5),paint,.5))
 fr=group('raum_wiper_frame_'+side,frame,'wiper-frame-'+side+'.glb')
 # Full nominal length of the wiping rubber from the fitment catalogue.
 profile=[(-4.25,-24.0),(4.25,-24.0),(4.25,-25.1),(2.1,-25.1),(2.1,-26.5),(4.0,-26.5),(4.0,-28.1),(1.25,-28.1),(1.15,-31),(2.4,-32.2),(1.1,-34.0),(.55,-38.0),(-.55,-38.0),(-1.1,-34.0),(-2.4,-32.2),(-1.15,-31),(-1.25,-28.1),(-4.0,-28.1),(-4.0,-26.5),(-2.1,-26.5),(-2.1,-25.1),(-4.25,-25.1)]
 ru=extrude_profile('wiper_rubber.full_lip_and_rail_grooves',L,profile,bladeRubber,arc)
 rr=group('raum_wiper_rubber_'+side,[ru],'wiper-rubber-'+side+'.glb')
 # Individual rail; reuse it on the two sides of the rubber profile. Its length
 # is visually estimated from the nominal blade length, not a factory measure.
 rail=extrude_profile('wiper_backing_rail.spring_steel',L-7,[(-1.0,-25.2),(1.0,-25.2),(1.0,-26.15),(-1.0,-26.15)],metal,arc)
 ra=group('raum_wiper_backing_rail_'+side,[rail],'wiper-rail-'+side+'.glb')
 return fr,rr,ra

# OEM variants are intentionally not conflated: corresponding RH/LH lengths
# per manufacturer's fit chart, visual link geometry scaled independently.
fRH,rRH,railRH=make_blade(550,'rh550');fLH,rLH,railLH=make_blade(450,'lh450')

# Hook clip adapter: central bearing fits a conventional visual 9x4-style open
# J-hook and the blade frame transverse pivot. Local ring at origin.
clip=[lathe('wiper_adapter.open_pivot_bore',[(2.5,-4.15),(5.9,-4.15),(5.9,4.15),(2.5,4.15)],poly,axis='Y'),block('wiper_adapter.inner_guide',(-10.5,0,0),(15,8.0,8.4),poly,1.4),block('wiper_adapter.locking_shoulder',(-13,0,-3.9),(7,8.2,2.9),poly,.8)]
cliproot=group('raum_hook_adaptor_visual',[*clip],'wiper-hook-adapter.glb')
tab=block('wiper_adapter.highlighted_release_tab',(-14.0,0,-6.5),(13,7.7,2.0),release,.55)
tabroot=group('raum_hook_release_tab_visual',[tab],'wiper-release-tab.glb')

# Separate local RH and LH arms. Hook is solid swept steel, curved around an
# open interior; approximate shoulder shape/length, no exact arm spline claim.
def make_arm(L,side,offset):
 hook=[(-54,0,8),(-26,0,8),(-6,0,8),(0,0,8)]
 for j in range(1,41):
  a=pi/2-pi*j/40;hook.append((8*cos(a),0,8*sin(a)))
 hook.extend([(-7,0,-8),(-16,0,-8)])
 objs=[strip('wiper_arm.j_hook',hook,9,4,paint)]
 pts=[]
 for j in range(61):
  t=j/60;pts.append((-L+(L-53)*t,offset*(1-smoothstep(.04,.85,t)),8+10*(1-smoothstep(.02,.77,t))))
 objs.append(strip('wiper_arm.pressed_shank',pts,22,3.9,paint,widthEnd=9.0))
 base=(-L,offset,12)
 collar=lathe('wiper_arm.base_spline_collar',[(7.1,-8),(16,-8),(17,-6),(17,5),(15,7),(7.1,7)],paint,centre=base)
 objs.append(collar)
 for j in range(24):
  a=2*pi*j/24;objs.append(block('wiper_arm.visual_spline_tooth',(base[0]+7.4*cos(a),base[1]+7.4*sin(a),base[2]),(1.6,1.5,9.5),metal,.2))
 # Hinge with visible transverse pin and local extension spring (no dynamic
 # spring simulation; the real arm must ALWAYS be held when blade is removed).
 objs.append(block('wiper_arm.hinge_housing',(-L+23,offset,14),(39,22,12),paint,2))
 for part in rivet('wiper_arm.hinge_pin',-L+24,14,21):
  part.location.y+=offset*S;objs.append(part)
 spring=[]
 for j in range(181):
  t=j/180;ang=2*pi*13*t;spring.append((-L+38+52*t,offset+4.1*cos(ang),11+4.1*sin(ang)))
 objs.append(path('wiper_arm.visible_extension_spring',spring,1.05,metal))
 return group('raum_wiper_arm_'+side,objs,'wiper-arm-'+side+'.glb')
armRH=make_arm(365,'rh',16);armLH=make_arm(310,'lh',-12)
# Separate arm fastener and hollow protective cap, visible via individual selection.
nut=cylinder('wiper_arm_nut.hex',7.5,7.5,(0,0,4.8),zinc,verts=6);cut(nut,cylinder('_shaft_through_bore',4.1,20,(0,0,4.8),zinc));nutring=lathe('wiper_arm_nut.flange',[(4.1,0),(9.8,0),(10.1,.7),(9.8,2),(4.1,2)],zinc)
nutroot=group('raum_wiper_arm_nut_9017908113',[nut,nutring],'wiper-arm-nut.glb')
basecap=lathe('wiper_arm_cap.hollow_inner_lip',[(14.5,0),(17.8,0),(18.0,1.1),(17.6,7),(16.4,13),(12,16),(.15,16),(.15,13.8),(11.5,13.8),(14.8,10.8),(14.5,0.8)],poly)
caproot=group('raum_wiper_arm_cover_visual',[basecap,cylinder('wiper_arm_cap.closed_crown',.5,2.2,(0,0,14.9),poly,verts=32)],'wiper-arm-cap.glb')

# Protective towel on a local demonstration glass patch; NOT a car part, nor
# the complete Toyota windscreen. Static safe raised-arm context only.
ctx=[]
ctx.append(block('wiper_context.local_glass_surface',(-45,0,-3),(690,295,6),glassmat,4))
# A folded cotton cloth with gently curved folds, solid offset layers and seams.
for n in range(3):
 v=[];f=[];nx=35;ny=22
 for j in range(ny+1):
  for i in range(nx+1):
   x=-187+374*i/nx;y=-86+172*j/ny;z=3.0+4.8*n+1.8*sin(i*.42+n*.7)*cos(j*.23)+.7*sin(j*.46+n)
   v.append((x+4*n,y-2*n,z))
 for j in range(ny):
  for i in range(nx):a=j*(nx+1)+i;f.append((a,a+1,a+nx+2,a+nx+1))
 o=mesh('wiper_context.folded_towel_layer',v,f,towelmat);mod=o.modifiers.new('Cloth thickness','SOLIDIFY');mod.thickness=3.8*S;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=mod.name);ctx.append(o)
contextroot=group('windshield_towel_educational_context',ctx,'wiper-protection-context.glb')

# Verification renders with all parts at local original origins until export.
roots=(fRH,rRH,railRH,fLH,rLH,railLH,cliproot,tabroot,armRH,armLH,nutroot,caproot,contextroot)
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
active([fRH,rRH,fLH,rLH,cliproot,tabroot]);fRH.location.y=-.055;rRH.location.y=-.055;fLH.location.y=.055;rLH.location.y=.055;cliproot.location.y=-.055;tabroot.location.y=-.055
# Preview-only second clip/tab instance; separate GLBs already written.
bpy.context.view_layer.update();copies=[]
for root in (cliproot,tabroot):
 for obj in root.children_recursive:
  if obj.type=='MESH':
   o=obj.copy();bpy.context.collection.objects.link(o);o.parent=None;o.matrix_world=obj.matrix_world.copy();o.location.y+=.110;copies.append(o)
render('18-wiper-blades.jpg',(260,-570,340),(0,0,-12),640)
for o in copies:bpy.data.objects.remove(o,do_unlink=True)
cliproot.location.y=tabroot.location.y=0
fRH.location.y=rRH.location.y=0;active([armRH,fRH,rRH,cliproot,tabroot]);render('19-wiper-hook-closeup.jpg',(105,-135,112),(-5,0,-5),106)
active([armRH,armLH]);armRH.location.y=-.05;armLH.location.y=.05;render('20-wiper-arms.jpg',(-140,-460,440),(-174,0,8),500)
active([rRH,railRH]);rRH.location=(0,0,0);railRH.location=mm((0,-11,0));render('21-wiper-rubber-rail.jpg',(390,-170,125),(265,0,-30),66)
print('WIPER_ASSETS_COMPLETE',flush=True)
