"""Original visual EXZ10 Toyoda Koki vane pump and reservoir."""
import bpy, math, bmesh, os
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
OUT=Path(os.environ.get('PS_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 bpy.context.view_layer.objects.active=e;bpy.ops.export_scene.gltf(filepath=str(OUT/file),export_format='GLB',use_selection=True,export_apply=True,export_yup=True);return e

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
# EPC fig 450544-C, EXZ10 Toyoda Koki 44320-16260, and Raum repair
# guide page 115. Geometry instructional and not factory tolerances.
# Common X datum: pulley centered at x=0; pump rear is negative X.
cast=mat('Clean cast grey pump housing',(.28,.29,.30),.66,.45)
steel=mat('Machined steel pump internals',(.54,.57,.59),.83,.29)
dark=mat('Dark painted stamped steel',(.095,.105,.115),.64,.40)
bronze=mat('Bronze shaft bushing',(.48,.34,.18),.66,.40)
elast=mat('Hydraulic elastomer',(.038,.041,.039),.02,.64)
bottle=mat('Pale molded reservoir polymer',(.78,.72,.48),.02,.40)
capmat=mat('Black molded reservoir cap',(.035,.039,.039),.05,.56)
def save(n,objs):return group('ps_'+n.replace('-','_')+'_physical',objs,'ps-'+n+'.glb')
def ring(name,r0,r1,w,at,m,axis='X',centre=(0,0,0)):
 b=min(.4,(r1-r0)*.25,w*.20)
 return lathe(name,[(r0,at-w/2),(r1-b,at-w/2),(r1,at-w/2+b),(r1,at+w/2-b),(r1-b,at+w/2),(r0,at+w/2)],m,n=96,axis=axis,centre=centre)
def prism(name,outline,width,m,at=0):
 n=len(outline);vs=[(x,y,z) for x in [at-width/2,at+width/2] for y,z in outline]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 return mesh(name,vs,fs,m,False)
def torus(name,r,t,m,axis='X'):
 profile=[(r+t*cos(2*pi*j/16),t*sin(2*pi*j/16)) for j in range(16)]
 return lathe(name,profile,m,n=100,axis=axis)
def cut_rotated_box(obj,name,centre,size,angle):
 o=block(name,centre,size,dark);o.rotation_euler.x=angle;cut(obj,o)
def split_ring(name,r0,r1,w,m,gap=.36):
 n=100;vs=[];fs=[]
 for j in range(n+1):
  a=gap/2+(2*pi-gap)*j/n
  for x,r in [(-w/2,r0),(-w/2,r1),(w/2,r1),(w/2,r0)]:vs.append((x,r*cos(a),r*sin(a)))
 for j in range(n):
  for k in range(4):fs.append((4*j+k,4*j+(k+1)%4,4*(j+1)+(k+1)%4,4*(j+1)+k))
 fs += [(3,2,1,0),(4*n,4*n+1,4*n+2,4*n+3)]
 return mesh(name,vs,fs,m)
def smooth(pts,count=16):
 out=[]
 for j in range(len(pts)-1):
  p0=Vector(pts[max(0,j-1)]);p1=Vector(pts[j]);p2=Vector(pts[j+1]);p3=Vector(pts[min(len(pts)-1,j+2)])
  for k in range(count):
   t=k/count;out.append(tuple(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3)))
 out.append(pts[-1]);return out
def tube(name,pts,ro,ri,m):
 # Open swept tube; inner and outer walls plus annular ends.
 pts=[Vector(p) for p in pts];vs=[];faces=[];N=40;last=None
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)]).normalized()
  if last is None:
   ref=Vector((1,0,0)) if abs(t.x)<.8 else Vector((0,0,1))
   u=(ref-t*ref.dot(t)).normalized()
  else:u=(last-t*last.dot(t)).normalized()
  v=t.cross(u);last=u
  for r in (ro,ri):
   for j in range(N):
    a=2*pi*j/N;vs.append(tuple(p+r*(u*cos(a)+v*sin(a))))
 for i in range(len(pts)-1):
  for j in range(N):
   k=(j+1)%N;a=i*2*N;b=(i+1)*2*N
   faces.extend([(a+j,a+k,b+k,b+j),(a+N+j,b+N+j,b+N+k,a+N+k)])
 for j in range(N):
  k=(j+1)%N;b=(len(pts)-1)*2*N
  faces.extend([(j,N+j,N+k,k),(b+j,b+k,b+N+k,b+N+j)])
 return mesh(name,vs,faces,m)
# Pulley 44311-10030: four lightening holes seen on the actual EXZ10,
# four physical PK grooves. Radius 45 illustrative; not a measured size.
profile=[(6.7,-8),(19,-8),(37,-8),(41,-10),(45,-8.8),(45,-7.12)]
for i in range(4):
 x=-7.12+i*3.56;profile += [(45,x+.35),(42,x+1.05),(42,x+2.51),(45,x+3.21),(45,x+3.56)]
profile += [(45,8.8),(42,10),(36,6),(19,4),(6.7,6)]
pulley=lathe('ps.pulley.pressed_four_groove_disc',profile,dark,n=144,axis='X')
for j in range(4):
 a=pi/4+j*pi/2;cut(pulley,cylinder('_lightening_window',7.5,40,(0,26*cos(a),26*sin(a)),dark,'X',80))
cut(pulley,block('_woodruff_keyway',(0,0,7.2),(28,5.1,3.6),dark))
save('pulley',[pulley])
nut=lathe('ps.pulley.flanged_nut_bore',[(5.4,-4),(11,-4),(11,-2),(9,-2),(9,5),(5.4,5)],steel,n=72,axis='X')
# Hex head as separately modelled geometry of the same nut.
hexnut=cylinder('ps.pulley.hex_nut',10,7,(2.5,0,0),steel,'X',6);cut(hexnut,cylinder('_nut_open_bore',5.4,20,(0,0,0),steel,'X',80));save('pulley-nut',[nut,hexnut])
# Nominal shape Woodruff key, slot in shaft and pulley.
key=cylinder('ps.shaft.woodruff_halfmoon',4.6,5,(0,0,0),steel,'Y',64)
cut(key,block('_key_flat',(0,0,4.6),(14,12,9.2),steel))
save('woodruff-key',[key])
# Shaft actual machined shoulders and axial spline teeth, local datum.
shaft=lathe('ps.shaft.stepped_journals',[(.1,-57),(5.9,-57),(6.6,-55),(6.6,-37),(8.8,-36),(8.8,-20),(6.6,-19),(6.6,9),(5.6,10),(5.6,16),(.1,16)],steel,n=96,axis='X')
cut(shaft,cylinder('_woodruff_circular_keyseat',4.7,5.1,(0,0,9),steel,'Y',72))
st=[shaft]
for j in range(12):
 a=2*pi*j/12;o=block('ps.shaft.visual_drive_spline',(-44.5,6.58*cos(a),6.58*sin(a)),(14.6,.9,1.05),steel,.13);o.rotation_euler.x=a;st.append(o)
save('shaft',st)
save('shaft-seal',[lathe('ps.shaft.double_lip_seal',[(8.8,-4),(13,-4),(14,-3),(14,3),(13,4),(8.8,4),(9.7,.7),(8.9,0),(9.7,-.7)],elast,n=112,axis='X')])
save('shaft-bush',[ring('ps.shaft.front_bush',8.9,14.0,11,0,bronze)])
# Main front casting: rear cavity open, spindle bore, side suction and
# raised pressure-valve tower. Two photographed mounting ears and lugs.
body=lathe('ps.housing.front_open_shell',[(9.1,-17),(18,-17),(21,-22),(21,-27),(35,-31),(36,-33),(39,-38),(39,-68),(31.2,-68),(31.2,-31.5),(9.1,-31.5)],cast,n=132,axis='X')
cut(body,cylinder('_front_bush_seat',14.1,11.4,(-27,0,0),cast,'X',96))
cut(body,cylinder('_front_seal_counterbore',14.1,8.4,(-18,0,0),cast,'X',96))
cut(body,cylinder('_snap_ring_recess',31.8,2.0,(-67.1,0,0),cast,'X',100))
for z in [-26.5,26.5]:cut(body,cylinder('_front_locating_pin_socket',2.2,13,(-30,0,z),cast,'X',64))
cut(body,cylinder('_suction_open_port',6.6,35,(-45,-35,-8),cast,'Y',80))
cut(body,cylinder('_pressure_to_chamber',8.3,48,(-39,23,30),cast,'Z',80))
tower=cylinder('ps.housing.pressure_valve_tower',15,29,(-39,23,31.5),cast,'Z',96)
cut(tower,cylinder('_pressure_valve_bore',11.3,42,(-39,23,31.5),cast,'Z',80))
flange=block('ps.housing.suction_mount_pad',(-45,-37,-8),(34,8,24),cast,3)
cut(flange,cylinder('_suction_inlet',6.6,25,(-45,-37,-8),cast,'Y',80))
for x in [-57,-33]:cut(flange,cylinder('_suction_bolt_hole',4.2,25,(x,-37,-8),cast,'Y',72))
objs=[body,tower,flange]
# A local locating-pin boss extends the front casting to the long pin.
objs.append(ring('ps.housing.long_pin_front_boss',2.1,6.4,13,-27.8,cast,centre=(0,0,-26.5)))
# An upper clevis (two coaxial bores) and lower mounting lug, coarse cast.
for x in [-26,-60]:
 ear=prism('ps.housing.upper_pivot_ear',[(-10,15),(-40,24),(-35,48),(-27,52),(-19,46),(-10,30)],12,cast,x)
 cut(ear,cylinder('_pivot_bore',5.5,40,(x,-29,43),cast,'X',80));objs.append(ear)
lower=prism('ps.housing.lower_mount_ear',[(18,-25),(37,-19),(47,-28),(42,-41),(29,-43),(20,-33)],13,cast,-49)
cut(lower,cylinder('_lower_mount_bore',4.6,40,(-49,37,-31),cast,'X',80));objs.append(lower)
for j in range(4):
 a=j*pi/2+.4;o=block('ps.housing.cast_external_rib',(-47,36*cos(a),36*sin(a)),(29,7,5),cast,1);o.rotation_euler.x=a;objs.append(o)
save('front-housing',objs)
# Kidney ports are actual open sectors in a plate, not decals.
def sector(name,r0,r1,a0,a1,x,w,m):
 pts=[(r1*cos(a0+(a1-a0)*j/36),r1*sin(a0+(a1-a0)*j/36)) for j in range(37)]
 pts +=[(r0*cos(a0+(a1-a0)*j/36),r0*sin(a0+(a1-a0)*j/36)) for j in range(36,-1,-1)]
 return prism(name,pts,w,m,x)
def side_plate(n,centre,phase):
 o=cylinder('ps.'+n+'.machined_port_plate',29.0,5,(centre,0,0),steel,'X',120)
 cut(o,cylinder('_shaft_bore',9.1 if n.startswith('front') else 9.5,18,(centre,0,0),steel,'X',80))
 for j in range(2):
  a=phase+j*pi;cut(o,sector('_open_kidney_window',16.0,23.0,a-.52,a+.52,centre,15,steel))
 for z in [-26.5,26.5]:cut(o,cylinder('_locating_pin_bore',2.1,18,(centre,0,z),steel,'X',64))
 save(n,[o])
side_plate('front-side-plate',-34.5,.0);side_plate('rear-side-plate',-54.5,pi/2)
save('front-inner-ring',[torus('ps.front_plate.inner_o_ring',12.5,1.3,elast)])
save('housing-ring',[torus('ps.housing.shared_outer_o_ring',26.7,1.35,elast)])
save('rear-side-ring',[torus('ps.rear_plate.outer_o_ring',26.9,1.4,elast)])
# Representative unmarked rotor, cam and vane group; alternatives MARK
# 1–4 exist, no VIN grade selection. Vane nominal axial 14.997mm per EPC.
rotor=cylinder('ps.rotor.ten_radial_slots',20.0,15.0,(-44.5,0,0),steel,'X',144)
cut(rotor,cylinder('_shaft_spline_bore',7.25,30,(-44.5,0,0),steel,'X',96))
for j in range(12):
 a=2*pi*j/12;cut_rotated_box(rotor,'_spline_keyseat',(-44.5,7.0*cos(a),7.0*sin(a)),(26,2.0,1.15),a)
for j in range(10):
 a=2*pi*j/10;cut_rotated_box(rotor,'_radial_vane_slot',(-44.5,16.2*cos(a),16.2*sin(a)),(21,9.0,2.15),a)
save('rotor',[rotor])
save('vane',[block('ps.rotor.individual_sliding_vane',(0,0,0),(14.997,8.6,1.88),steel,.23)])
# Balanced, lobed cam ring with mathematically smooth double-lobe inner
# profile. Shape and slot count are representative, not measured.
vs=[];faces=[];N=180
for j in range(N):
 a=2*pi*j/N;ri=22.4+1.8*cos(2*a)
 for x,r in [(-52,ri),(-52,29),(-37,29),(-37,ri)]:vs.append((x,r*cos(a),r*sin(a)))
for j in range(N):
 k=(j+1)%N
 for q in range(4):faces.append((4*j+q,4*k+q,4*k+(q+1)%4,4*j+(q+1)%4))
cam=mesh('ps.cam_ring.correct_open_double_lobe',vs,faces,steel)
for z in [-26.5,26.5]:cut(cam,cylinder('_pin_bore',2.1,26,(-44.5,0,z),steel,'X',64))
save('cam-ring',[cam])
save('pin-short',[cylinder('ps.cam_ring.short_pin_4x28',2,28,(0,0,0),steel,'X',64)])
save('pin-long',[cylinder('ps.cam_ring.long_pin_4x43',2,43,(0,0,0),steel,'X',64)])
save('snap-shaft',[split_ring('ps.shaft.open_snap_ring',6.3,9.2,1.25,steel)])
# Wave washer is a genuinely undulating ring, not a flat disk.
v=[];f=[];N=120
for j in range(N):
 a=2*pi*j/N;w=.95*cos(3*a)
 for x,r in [(w-.38,14),(w-.38,25),(w+.38,25),(w+.38,14)]:v.append((x,r*cos(a),r*sin(a)))
for j in range(N):
 k=(j+1)%N
 for q in range(4):f.append((j*4+q,k*4+q,k*4+(q+1)%4,j*4+(q+1)%4))
save('wave-washer',[mesh('ps.rear.wave_spring_washer',v,f,steel)])
cover=cylinder('ps.rear_cover.closed_pressure_cap',30.5,5.5,(-62.5,0,0),cast,'X',120)
cut(cover,cylinder('_rear_long_pin_blind_socket',2.15,5,(-61.0,0,-26.5),cast,'X',64))
save('rear-cover',[cover,ring('ps.rear_cover.raised_concentric_rim',21,28,2,-66,cast)])
save('snap-cover',[split_ring('ps.rear_cover.internal_split_ring',28.8,31.6,1.35,steel,.32)])
# Pressure flow control parts: visual spool and real open union through-hole,
# not a specification of hydraulic pressure or calibration.
pu=lathe('ps.pressure_union.hollow_axial_body',[(4.8,-12),(10,-12),(10.5,-10),(10.5,-4),(13,-4),(13,4),(10,4),(10,14),(4.8,14)],steel,n=96,axis='Z')
ph=cylinder('ps.pressure_union.hex_flats',13,10,(0,0,6),steel,'Z',6);cut(ph,cylinder('_open_axial_hole',4.8,30,(0,0,0),steel,'Z',80));save('pressure-union',[pu,ph])
# EPC ID=19.2, OD=22.3 for 90301-19013/19018.
save('pressure-seal',[torus('ps.pressure_union.o_ring_19_2_22_3',10.375,.775,elast,'Z')])
spool=lathe('ps.flow_control.spool_lands',[(.15,-11),(6.0,-11),(6.8,-10),(6.8,-7),(4.4,-6),(4.4,0),(6.8,1),(6.8,5),(4.5,6),(4.5,10),(.15,10)],steel,n=96,axis='Z')
for j in range(2):
 a=j*pi/2;c=cylinder('_spool_cross_port',1.4,18,(0,0,-2),steel,'X',56);c.rotation_euler.z=a;cut(spool,c)
save('flow-valve',[spool])
save('flow-spring',[path('ps.flow_control.open_compression_spring',[(5.7*cos(2*pi*5*j/300),5.7*sin(2*pi*5*j/300),-6+12*j/300) for j in range(301)],.65,steel)])
# Suction pipe (metal, shaped bend and open lumen) with two-flange holes.
sfl=block('ps.suction_union.machined_flange',(-45,-42,-8),(34,4,23),steel,2.2)
cut(sfl,cylinder('_open_suction_port',5.9,15,(-45,-42,-8),steel,'Y',80))
for x in [-57,-33]:cut(sfl,cylinder('_flange_bolt_bore',4.1,15,(x,-42,-8),steel,'Y',64))
su=tube('ps.suction_union.bent_open_nipple',smooth([(-45,-40,-8),(-45,-48,-8),(-45,-53,2),(-45,-51,20),(-45,-50,39)]),6.4,4.9,steel)
save('suction-union',[sfl,su])
save('suction-ring',[torus('ps.suction_union.o_ring',6.2,1.0,elast,'Y')])
save('mount-spacer',[ring('ps.pump.pivot_spacer',5.2,8.0,10,0,steel)])
# Stainless/cast fasteners, visual thread only (not torque/thread specs).
def bolt(n,r,L,h,head,pitch=1.25,flange=False):
 objs=[cylinder(n+'.hex_head',h,head,(0,0,head/2),steel,verts=6),cylinder(n+'.shank',r,L,(0,0,-L/2),steel),helix(n+'.visual_thread',r,r+.32,-L+.2,-L+min(20,L-1),pitch,steel)]
 if flange:objs.append(cylinder(n+'.integral_flange',h+1.4,2,(0,0,1),steel))
 save(n,objs)
bolt('bolt-suction',3.7,19,6.7,5,flange=True)
# Reservoir local upright datum. Cream aged plastic visual, two open
# molded pipe nipples and black scalloped cap; the cap seal is a
# constituent without independent OEM number.
tank=lathe('ps.reservoir.open_molded_wall',[(10,-33),(25,-33),(31,-25),(36,-10),(36,15),(33,29),(25,35),(21,37),(21,47),(17.5,47),(17.5,35),(24,31),(30,25),(33.5,13),(33.5,-10),(28.5,-24),(23,-30),(10,-30)],bottle,n=112,axis='Z')
base=cylinder('ps.reservoir.bottom_with_suction_hole',12,3,(0,0,-31.5),bottle,'Z',100)
cut(base,cylinder('_bottom_open_lumen',5.8,18,(0,0,-31.5),bottle,'Z',80))
cut(tank,cylinder('_return_open_lumen',4.6,35,(0,28,-21),bottle,'Y',80))
bodies=[tank,base,ring('ps.reservoir.molded_seam',34,37,3,-14,bottle,'Z'),
 tube('ps.reservoir.bottom_molded_pipe',[(0,0,-31.5),(0,0,-53)],6.8,5.8,bottle),
 tube('ps.reservoir.return_molded_pipe',[(0,27,-21),(0,39,-22),(0,50,-23)],5.7,4.6,bottle)]
# Exterior two pairs of shallow level-indicating raised marks.
for h in [-1,9,15,23]:
 bodies.append(block('ps.reservoir.raised_level_line',(0,-35.0,h),(20,.9,.65),bottle,.15))
save('reservoir',bodies)
cap=lathe('ps.reservoir.open_cap',[(19,-6),(25,-6),(27,-3),(27,5),(24,7),(2,7),(2,4),(22,4),(22,-6)],capmat,n=100,axis='Z')
top=cylinder('ps.reservoir.cap_top_disc',4.2,3,(0,0,5.5),capmat,'Z',64)
capobjs=[cap,top]
for j in range(12):
 a=2*pi*j/12;o=block('ps.reservoir.cap_grip_scallop',(24*cos(a),24*sin(a),0),(8,8,10),capmat,2);o.rotation_euler.z=a;capobjs.append(o)
save('reservoir-cap',capobjs)
save('cap-seal',[torus('ps.reservoir.cap_gasket',19,1.2,elast,'Z')])
# Reservoir bracket: bent steel strip wrapping bottle and stamped
# chassis flange with three rubber-isolated attachment points.
band=lathe('ps.reservoir.bracket_clamping_band',[(36, -3),(38,-3),(38,3),(36,3)],dark,n=112,axis='Z')
# Upper stamped mounting extension toward +X, three bolt holes.
foot=block('ps.reservoir.bracket_stamped_flange',(48,0,-8),(33,43,4.5),dark,4)
for y in [-14,0,14]:cut(foot,cylinder('_reservoir_bracket_hole',4.4,18,(58,y,-8),dark,'Z',64))
bridge=block('ps.reservoir.bracket_offset_bridge',(39,0,-5),(20,23,4.5),dark,2)
save('reservoir-bracket',[band,foot,bridge])
save('reservoir-cushion',[lathe('ps.reservoir.rubber_isolation_grommet',[(3.7,-4),(8,-4),(8,-2),(6,-2),(6,2),(8,2),(8,4),(3.7,4)],elast,n=80,axis='Z')])
save('reservoir-spacer',[ring('ps.reservoir.open_spacer',3.4,5.0,8,0,steel,'Z')])
bolt('bolt-reservoir',2.8,20,5.2,4,1.0,True)
# Illustrative laid-out hose between reservoir and pump, not factory routing.
hosepts=[(-115,-115,49),(-115,-115,31),(-105,-95,23),(-77,-68,28),(-60,-50,59),(-45,-50,58),(-45,-50,39)]
save('suction-hose',[tube('ps.reservoir_to_pump.open_elastomer_hose',smooth(hosepts),8,6.7,elast)])
# Hose spring clips, actual opening, tabs.
cl=split_ring('ps.suction_hose.open_spring_clip',7.9,9.0,5,steel,.44)
save('hose-clip',[cl,block('ps.suction_hose.clip_tab_a',(0,9.4,2.6),(6,5,1.8),steel,.3),block('ps.suction_hose.clip_tab_b',(0,9.4,-2.6),(6,5,1.8),steel,.3)])
# Pump mounting bracket and adjuster strut per EPC 450545-D. Visual
# fit near the actual ears only; chassis/engine positions not guaranteed.
mount=prism('ps.mount.cast_bracket',[(-14,8),(-43,36),(-38,54),(-25,50),(-8,23),(26,4),(45,-24),(45,-43),(27,-43),(16,-26),(3,-15)],10,cast,-72)
for y,z,r in [(-29,43,5.5),(37,-31,4.6)]:cut(mount,cylinder('_bracket_bore',r,35,(-72,y,z),cast,'X',80))
save('pump-bracket',[mount,ring('ps.mount.pivot_boss',5.5,10.0,10,-72,cast,centre=(0,-29,43))])
adj=prism('ps.adjuster.slot_strut',[(28,-42),(39,-44),(66,-19),(72,14),(63,34),(52,30),(55,11),(47,-9)],6,steel,-47)
cut(adj,cylinder('_adjuster_lower_bore',4.8,22,(-47,37,-31),steel,'X',72))
for j in range(13):
 t=j/12;cut(adj,cylinder('_closed_adjuster_slot',4.4,22,(-47,58+5*sin(pi*t),-4+27*t),steel,'X',60))
save('adjusting-strut',[adj])
bolt('bolt-adjust',3.7,55,6.7,5)
bolt('bolt-pivot',4.6,72,8.2,6.5,1.5)
bolt('bolt-mount',4.6,36,8,6,1.5,True)
bolt('bolt-strut',3.7,22,6.7,5)
bolt('bolt-pump-bracket',4.6,30,8,6,1.5,True)
an=cylinder('ps.adjuster.regular_hex_nut',7.1,7,(0,0,0),steel,'Z',6)
cut(an,cylinder('_nut_bore',4.1,18,(0,0,0),steel,'Z',64));save('adjust-nut',[an])
# Independent hex body for the separate counter nut.
hx=cylinder('ps.adjuster.lock_nut_hex',7.3,7,(0,0,0),steel,'Z',6);cut(hx,cylinder('_nut_bore',4.1,18,(0,0,0),steel,'Z',64));save('lock-nut',[hx])
print('EXZ10_POWER_STEERING_COMPONENTS_GENERATED',flush=True)
