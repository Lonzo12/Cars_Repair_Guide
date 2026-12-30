"""Original educational EXZ10 non-driven rear drum and tapered wheel bearing parts."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from rear_hub_datum import *
OUT=Path(os.environ.get('REAR_HUB_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('REAR_HUB_ONLY','').split(',')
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




cast=mat('Dark cast iron brake drum',(.18,.19,.20),.75,.48)
mach=mat('Machined brake bearing surface',(.50,.52,.55),.86,.30)
hard=mat('Polished hardened bearing steel',(.66,.69,.71),.93,.23)
zinc=mat('Zinc plated rear axle hardware',(.61,.63,.65),.80,.33)
stamp=mat('Pressed steel cage / grease cup',(.35,.38,.40),.73,.4)
rub=mat('Radial oil seal elastomer',(.032,.036,.04),.03,.65)
ox=mat('Dark speed rotor steel',(.28,.29,.30),.8,.4)
def save(n,objs):return group('rear_hub_'+n.replace('-','_')+'_physical',objs,'rear-hub-'+n+'.glb')
def cyl(n,r,d,p,m,axis='X',N=64):return cylinder(n,r,d,p,m,axis,N)
def ring(n,r0,r1,a,b,m):return lathe(n,[(r0,a),(r1,a),(r1,b),(r0,b)],m,n=112,axis='X')
# Integral drum/hub (one service part), inward-open 200 mm friction bore.
# Stepped central open seats for both tapered bearing outer races.
prof=[(26.1,8),(26.1,15),(25.3,16),(25.3,34),(21.2,35),(21.2,42),(20.02,43),(20.02,57.5),(25.6,58),(25.6,61.5),(27.4,61.5),(35.5,54),(108,54),(112.0,49),(112.0,4),(109.5,1),(100,1),(100,43),(34,43),(34,8)]
drum=lathe('rear_drum.integral_cast_hub_and_open_friction_bowl',prof,cast,n=160,axis='X')
# Friction lining surface is a geometric thin integral zone of the same cast
# drum, not a separately counted replaceable component.
surface=ring('rear_drum.integral_machined_200mm_friction_surface',100,100.25,3,42,mach)
# Four real stud holes on a 100mm bolt circle; geometry illustrative.
for k in range(4):
 a=k*math.tau/4+pi/4;Y=PCD/2*cos(a);Z=PCD/2*sin(a)
 cut(drum,cyl('_wheel_stud_clearance_bore',6.25,28,(48,Y,Z),hard,'X',64))
# Small opposed integral puller/service holes, clearly visual and not measured.
for a in (0,pi):cut(drum,cyl('_drum_service_access',3.8,23,(48,69*cos(a),69*sin(a)),hard,'X',48))
# Flat machining faces stay genuinely flat after boolean triangulation;
# cylindrical sides retain smooth shading.
for f in drum.data.polygons:f.use_smooth=abs(f.normal.x)<.85
rim=ring('rear_drum.integral_rolled_outer_edge',109.5,113.0,1,6,cast)
save('drum',[drum,surface,rim])
# Four pressed wheel studs: cylindrical head with actual knurl and thread.
shank=cyl('rear_wheel_stud.shank',5.6,34,(13,0,0),zinc,'X',80)
head=cyl('rear_wheel_stud.integral_head',10,4,(-4,0,0),zinc,'X',80)
knurl=cyl('rear_wheel_stud.integral_knurled_collar',6.0,10,(2,0,0),hard,'X',80)
ng=[shank,head,knurl]
for j in range(24):
 a=j*math.tau/24;o=block('rear_wheel_stud.knurl_peak_'+str(j),(2,6.05*cos(a),6.05*sin(a)),(9,1.25,1),hard,.2);o.rotation_euler.x=a;ng.append(o)
t=helix('rear_wheel_stud.visual_thread',5.3,6,10,32,1.5,zinc);t.rotation_euler.y=pi/2;ng.append(t)
save('wheel-stud',ng)
# Bonded seal physically separate (38x52x7 nominal catalogue envelope).
save('oil-seal',[ring('rear_hub_seal.integral_metal_case',24.4,26,-3.5,3.5,stamp),lathe('rear_hub_seal.moulded_radial_lip',[(19,-2.4),(19.4,1.7),(22.1,2.7),(24.4,3),(24.4,-3),(22.0,-2.8)],rub,n=112,axis='X')])
# Opposed tapered bearings. Actual reference envelopes, unmeasured cone
# angle, race geometry, roller dimensions and count for visual education.
def bearing(key,ID,OD,W,N,sg):
 half=W/2;ri=ID/2+.035;ro=OD/2
 if key=='inner':race0,race1=18.15,19.5;cup0,cup1=21.6,23.05;rm=(race0+cup0+race1+cup1)/4;rr0,rr1=1.60,1.75
 else:race0,race1=11.65,12.65;cup0,cup1=16.5,17.45;rm=(race0+cup0+race1+cup1)/4;rr0,rr1=2.20,2.35
 def ax(x):return sg*x
 cone=lathe('rear_bearing.'+key+'.machined_cone_inner_race',[(ri,ax(-half)),(race0,ax(-half)),(race0,ax(-half+1)),(race1,ax(half-1)),(race1+1.0,ax(half)),(ri,ax(half))],hard,n=112,axis='X')
 cup=lathe('rear_bearing.'+key+'.machined_cup_outer_race',[(cup0,ax(-half)),(ro,ax(-half)),(ro,ax(half)),(cup1,ax(half))],hard,n=112,axis='X')
 save(key+'-cone',[cone]);save(key+'-cup',[cup])
 # Cage rings at tapered pitch diameters, actual open centre and windows.
 rsm=(race0+cup0)/2;rlg=(race1+cup1)/2;tilt=math.atan2(rlg-rsm,W)
 def rail(n,r,x0,x1):return ring(n,r-.9,r+.9,min(ax(x0),ax(x1)),max(ax(x0),ax(x1)),stamp)
 cage=[rail('rear_bearing.'+key+'.cage_small_end_rail',rsm,-half,-half+1.1),rail('rear_bearing.'+key+'.cage_large_end_rail',rlg,half-1.1,half)]
 for k in range(N):
  a=(k+.5)*math.tau/N
  o=block('rear_bearing.'+key+'.integral_cage_bridge_'+str(k),(0,rm*cos(a),rm*sin(a)),(W-1.5,.8,1.15),stamp,.13);o.rotation_euler=(a,0,tilt if sg>0 else pi-tilt);cage.append(o)
 save(key+'-cage',cage)
 L=W-2.8;roller=lathe('rear_bearing.'+key+'.single_tapered_roller',[(.02,-L/2),(rr0,-L/2),(rr0,-L/2+.4),(rr1,L/2-.4),(rr1,L/2),(.02,L/2)],hard,n=40,axis='X')
 save(key+'-roller',[roller])
bearing('inner',INNER_DIAMETER,INNER_OD,INNER_WIDTH,16,-1)
bearing('outer',OUTER_DIAMETER,OUTER_OD,OUTER_WIDTH,14,1)
# Pressed toothed sensor rotor (bundled with drum; count illustrative).
gear=[ring('rear_abs_rotor.hollow_steel_ring',34.2,41.0,-4,4,ox)]
for j in range(48):
 a=j*math.tau/48;o=block('rear_abs_rotor.integral_tooth_'+str(j),(0,42.3*cos(a),42.3*sin(a)),(8,3.1,2.6),ox,.3);o.rotation_euler.x=a;gear.append(o)
save('abs-rotor',gear)
washer=ring('rear_hub.keyed_stop_washer',8.25,15,-1.5,1.5,zinc)
tab=block('rear_hub.integral_anti_rotation_tab',(0,0,7.55),(3,2.8,2.2),zinc)
save('claw-washer',[washer,tab])
nut=cyl('rear_hub.locknut_hex',14.5,9,(0,0,0),zinc,'X',6)
cut(nut,cyl('_locknut_thread_bore',7.8,17,(0,0,0),hard,'X',64))
save('locknut',[nut])
cap=ring('rear_hub.castellated_lock_cap_open_base',14.7,16,-4,2,zinc)
cs=[cap]
for j in range(6):
 a=j*math.tau/6;o=block('rear_hub.lock_cap_integral_castellated_tab',(5,15.2*cos(a),15.2*sin(a)),(7,4,5),zinc,.3);o.rotation_euler.x=a;cs.append(o)
save('lock-cap',cs)
# Split pin along local Y matching the modeled cross hole of the axle tip.
save('cotter-pin',[path('rear_hub.split_cotter_pin',[(0,-12,0),(0,-15,2),(0,-17,0),(0,-15,-2),(0,-12,0),(0,12,0),(2,15,3),(-2,17,3)],1.15,zinc)])
# Closed dome grease cup with real open inboard lip and hollow cavity.
save('grease-cap',[lathe('rear_hub.hollow_pressed_grease_cup',[(23.6,0),(25.5,0),(26,3),(25.8,13),(22.5,20),(11,26),(.05,27),(.05,25),(10,24),(20.8,19),(23.6,12)],stamp,n=112,axis='X'),cyl('rear_hub.integral_closed_grease_crown',1,2,(26,0,0),stamp,'X',48)])
print('REAR_HUB_GEOMETRY_GENERATED')
