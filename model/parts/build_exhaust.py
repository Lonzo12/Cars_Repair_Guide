"""Original illustrative EXZ10 exhaust physical component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from exhaust_datum import *
OUT=Path(os.environ.get('EXHAUST_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('EXHAUST_ONLY','').split(',')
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

steel=mat('Heat-cycled stainless exhaust steel',(.43,.39,.34),.82,.42)
zinc=mat('Plated exhaust fastener',(.53,.55,.56),.8,.35)
dark=mat('Graphite sealing material',(.13,.12,.11),.18,.72)
oxide=mat('Oxide darkened exhaust steel',(.22,.20,.18),.68,.55)
rubber=mat('Heat resistant rubber appearance',(.055,.05,.047),.02,.73)
ceramic=mat('Porous honeycomb ceramic',(.69,.59,.43),0,.8)
matting=mat('Insulating mount mat',(.73,.70,.61),0,.81)
shield=mat('Stamped aluminized steel shield',(.66,.67,.64),.77,.39)
def save(n,objs):return group('exhaust_'+n.replace('-','_')+'_physical',objs,'exhaust-'+n+'.glb')
def ring(n,r0,r1,w,y,m,axis='Z',centre=(0,0,0)):
 return lathe(n,[(r0,y-w/2),(r1,y-w/2),(r1,y+w/2),(r0,y+w/2)],m,n=96,axis=axis,centre=centre)
def sweep(n,pts,outer,inner,m,segments=48):
 # Open, hollow bent tube; use transported frame with nonparallel reference.
 vs=[];fs=[];N=len(pts)
 for i,p in enumerate(pts):
  tangent=(Vector(pts[min(i+1,N-1)])-Vector(pts[max(i-1,0)])).normalized()
  ref=Vector((0,0,1)) if abs(tangent.z)<.95 else Vector((0,1,0))
  u=tangent.cross(ref).normalized();v=tangent.cross(u).normalized()
  for r in [outer,inner]:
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

def tube(n,points,outer=22,inner=20.2):
 return sweep(n,[local_blender(v) for v in smooth(points,12)],outer,inner,steel,64)
flange=block('downpipe.flange.formed_two_bolt_joint',(0,0,0),(85,68,8),steel,6)
for x,r in [(0,23.05),(-33,5.5),(31,5.5)]:
 cut(flange,cylinder('_bore',r,18,(x,0,0),steel))
save('front-flange',[flange])
save('front-gasket',[lathe('front_gasket.graphite_donut',[(23.05,-8.5),(27,-8.5),(30.85,-4),(30.85,4),(27,8.5),(23.05,8.5)],dark)])
save('front-downpipe',[tube('downpipe.open_bent_tube',DOWNPIPE),lathe('downpipe.flared_neck',[(20.2,73),(22,73),(23.05,78),(20.2,78)],steel,centre=(12,-197,0))])
# Real coil, not stacked washers.
save('spring',[path('front_joint.helical_spring',[(9*cos(t*2*pi*5),9*sin(t*2*pi*5),-12+t*24) for t in [j/300 for j in range(301)]],1.55,oxide)])
save('spring-bolt',bolt('front_joint.spring_bolt',5,53,8.5,10.2))
# Front support clamp: split band with two turned ears and a true bolt bore.
def clamp(n,outer,inner,width):
 b=sectors(n+'.formed_band',inner,outer,-width/2,width/2,.15,2*pi-.15,zinc,96)
 ears=[]
 for y in [-4,4]:
  e=block(n+'.ear',(outer+5,y,0),(15,3,width),zinc,1.2);cut(e,cylinder('_bore',3.5,12,(outer+7,y,0),zinc,'Y'));ears.append(e)
 return [b,*ears]
save('front-clamp',clamp('front_support',24.5,22.2,20))
save('front-clamp-bolt',bolt('front_support.bolt',3,18,5.7,7))
# Corrugated flex casing, liner, two ferrules, all with open passage.
profile=[]
for i in range(61):
 z=-65+130*i/60;r=24+4*(.5-.5*cos(2*pi*i/6));profile.append((r,z))
save('flex-bellows',[lathe('flex.corrugated_outer_bellows',profile+[(r-1.2,z) for r,z in reversed(profile)],steel,n=96,axis='Y')])
save('flex-liner',[ring('flex.open_inner_liner',19.8,21.3,156,0,oxide,'Y')])
save('flex-ferrule',[ring('flex.crimped_ferrule',21.5,28.5,15,0,zinc,'Y')])
save('front-midpipe',[tube('midpipe.open_bend',MID)])
# Catalyst: separate stamped body, conical ends, mat and genuine hexagonal channels.
save('catalyst-shell',[ring('catalyst.open_body',52,54,176,0,steel,'Y')])
def cone(n):
 return lathe(n,[(20.2,-21),(22,-21),(54,21),(52,21)],steel,axis='Y')
save('catalyst-cone',[cone('catalyst.open_transition_cone')])
save('catalyst-mat',[ring('catalyst.insulating_wrap',47.5,51.9,162,0,matting,'Y')])
# Each cell has open inlet and outlet; bordering hexagons share only contact.
# Approximate cell pitch is not an OEM flow or substrate specification.
vs=[];fs=[];r=3.0;ri=2.65
for q in range(-10,11):
 for h in range(-10,11):
  x=1.5*r*q; z=sqrt(3)*r*(h+q/2)
  if x*x+z*z>(47-r)**2:continue
  base=len(vs)
  for y in [-79,79]:
   for R in [r,ri]:
    for k in range(6):
     a=pi*k/3;vs.append((x+R*cos(a),y,z+R*sin(a)))
  for k in range(6):
   l=(k+1)%6;a=base
   fs.extend([(a+k,a+l,a+12+l,a+12+k),(a+6+k,a+18+k,a+18+l,a+6+l),(a+k,a+6+k,a+6+l,a+l),(a+12+k,a+12+l,a+18+l,a+18+k)])
save('catalyst-core',[mesh('catalyst.open_hexagonal_cells',vs,fs,ceramic,False)])
# Lower heat protector: open curved sheet, pressed ridges and four perforated tabs.
vs=[];fs=[];n=40
for y in [-91,-82,-60,-42,-20,0,20,42,60,82,91]:
 for r in [59+(2.4 if abs(y) in (42,82) else 0),60.3+(2.4 if abs(y) in (42,82) else 0)]:
  for k in range(n+1):
   a=pi+pi*k/n;vs.append((r*cos(a),y,r*sin(a)))
N=n+1
for j in range(10):
 for k in range(n):
  a=2*N*j;b=a+2*N
  fs.extend([(a+k,a+k+1,b+k+1,b+k),(a+N+k,b+N+k,b+N+k+1,a+N+k+1)])
 for k in [0,n]:fs.append((a+k,b+k,b+N+k,a+N+k))
for j in [0,10]:
 a=2*N*j
 for k in range(n):fs.append((a+k,a+N+k,a+N+k+1,a+k+1))
tabs=[]
for x in [-64,64]:
 for y in [-66,66]:
  p=block('catalyst.shield.mount_tab',(x,y,-1),(19,22,1.6),shield,1);cut(p,cylinder('_bore',3.3,7,(x,y,-1),shield));tabs.append(p)
save('catalyst-shield',[mesh('catalyst.lower_pressed_shield',vs,fs,shield),*tabs])
save('shield-bolt',bolt('catalyst.shield_bolt',3,15,5.6,7))
save('shield-nut',[open_hex('catalyst.shield_nut',5.8,2.65,5,2.5,zinc)])
save('bridge-pipe',[tube('catalyst_to_resonator.open_pipe',BRIDGE,21,19.2)])
# Longitudinal component geometry runs on Blender Y (glTF -Z).
def oval(n,rx,rz,ix,iz,L,m,raised=False):
 pts=[];faces=[];N=96
 ys=[-L/2,-L/2+7,-L*.32,-L*.29,-L*.25,-L*.22,0,L*.22,L*.25,L*.29,L*.32,L/2-7,L/2]
 for y in ys:
  ridge=2 if raised and round(abs(y/L),2) in (.25,.29) else 0
  for a,b in [(rx+ridge,rz+ridge),(ix+ridge,iz+ridge)]:
   for k in range(N):
    t=2*pi*k/N;pts.append((a*cos(t),y,b*sin(t)))
 for j in range(len(ys)-1):
  for k in range(N):
   l=(k+1)%N;a=2*N*j;b=a+2*N
   faces.extend([(a+k,a+l,b+l,b+k),(a+N+k,b+N+k,b+N+l,a+N+l)])
 for j in [0,len(ys)-1]:
  a=2*N*j
  for k in range(N):
   l=(k+1)%N;faces.append((a+k,a+N+k,a+N+l,a+l))
 return mesh(n,pts,faces,m)
def endplate(n,rx,rz,thick,rad,m):
 N=96;vs=[];fs=[]
 for y in [-thick/2,thick/2]:
  for a,b in [(rx,rz),(rad,rad)]:
   for k in range(N):
    t=2*pi*k/N;vs.append((a*cos(t),y,b*sin(t)))
 for k in range(N):
  l=(k+1)%N;fs.extend([(k,l,N+l,N+k),(2*N+k,3*N+k,3*N+l,2*N+l),(k,2*N+k,2*N+l,l),(N+k,N+l,3*N+l,3*N+k)])
 return mesh(n,vs,fs,m)
def perforated(n,L,r):
 N=48;rows=24;v=[];f=[]
 for j in range(rows+1):
  y=-L/2+L*j/rows
  for R in [r,r-1.4]:
   for k in range(N):
    a=2*pi*k/N;v.append((R*cos(a),y,R*sin(a)))
 for j in range(rows):
  for k in range(N):
   l=(k+1)%N;a=j*2*N;b=a+2*N
   if j%2==1 and k%3==1 and j<rows-1:
    f.extend([(a+k,b+k,b+N+k,a+N+k),(a+l,a+N+l,b+N+l,b+l),(a+k,a+N+k,a+N+l,a+l),(b+k,b+l,b+N+l,b+N+k)])
   else:f.extend([(a+k,a+l,b+l,b+k),(a+N+k,b+N+k,b+N+l,a+N+l)])
 for j in [0,rows]:
  a=j*2*N
  for k in range(N):
   l=(k+1)%N;f.append((a+k,a+N+k,a+N+l,a+l))
 return mesh(n,v,f,oxide,False)
save('resonator-shell',[oval('resonator.rolled_body',49,40,47.5,38.5,250,steel,True)])
save('resonator-endplate',[endplate('resonator.open_end_plate',49,40,2,21.2,steel)])
save('resonator-core',[perforated('resonator.perforated_centre_tube',250,21)])
save('resonator-packing',[oval('resonator.illustrative_absorbing_fill',47,38,22,22,236,matting)])
save('centre-pipe',[tube('centre_pipe.long_formed_route',CENTRE,21,19.2)])
save('centre-gasket',[ring('centre_joint.flat_gasket',20.2,23.5,5,0,dark,'Y')])
save('tail-clamp',clamp('tail_joint',25.5,23.6,34))
save('tail-clamp-bolt',bolt('tail_joint.bolt',4,26,7.2,9))
save('tail-inlet',[tube('tailpipe.open_inlet_bend',TAIL_IN,21,19.2)])
save('muffler-shell',[oval('rear_muffler.ribbed_oval_body',100,55,98.2,53.2,400,steel,True)])
save('muffler-endplate',[endplate('rear_muffler.open_endplate',100,55,2.5,21.2,steel)])
save('muffler-core',[perforated('rear_muffler.perforated_core',400,21)])
save('muffler-baffle',[endplate('rear_muffler.open_internal_baffle',98,53,1.6,21.5,oxide)])
save('muffler-packing',[oval('rear_muffler.representative_absorption_fill',97,52,25,25,140,matting)])
save('tail-outlet',[tube('tailpipe.open_outlet',TAIL_OUT,21,19.2)])
# Rubber mounts with two genuinely open passages, and formed welded rod hooks.
def hanger(n,spacing):
 p=block(n+'.rubber_isolator',(0,0,0),(36,18,spacing+30),rubber,7)
 for z in [-spacing/2,spacing/2]:cut(p,cylinder('_pin_hole',6,32,(0,0,z),rubber,'Y'))
 return p
save('hanger-front',[hanger('hanger.17565',35)])
save('hanger-rear',[hanger('hanger.17566',45)])
save('hanger-hook',[path('hanger.welded_formed_hook',smooth([(0,-30,-30),(0,-18,-23),(0,-9,-4),(0,12,0),(0,24,0)],8),5,steel)])
print('EXHAUST ASSETS GENERATED')
