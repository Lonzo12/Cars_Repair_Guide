"""Original illustrative EXZ10 underbody fuel and vapour pipe component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from vehicle_system_datum import *
OUT=Path(os.environ.get('FUEL_LINES_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('FUEL_LINES_ONLY','').split(',')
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




steel=mat('Coated drawn fuel tube steel',(.34,.39,.38),.7,.42)
zinc=mat('Zinc plated fuel pipe fasteners',(.60,.62,.59),.8,.34)
plastic=mat('Moulded fuel line support polymer',(.035,.043,.041),0,.55)
rubber=mat('Fuel resistant flexible hose appearance',(.052,.049,.047),0,.67)
shield=mat('Pressed steel line protector',(.21,.23,.23),.65,.48)
def save(n,objs):return group('fuel_lines_'+n.replace('-','_')+'_physical',objs,'fuel-lines-'+n+'.glb')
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

# Tube curves in shared engine datum mm; all ends are genuinely open.
def tube(n,p,r,bore,m):
 return sweep(n,[local_blender(v) for v in smooth(p,12)],r,bore,m,64)
save('main-tube',[tube('main.open_long_fuel_supply_tube',MAIN_LINE,4.6,3.3,steel)])
save('return-tube',[tube('return.open_long_fuel_return_tube',RETURN_LINE,4.0,2.7,steel)])
save('vapour-tube',[tube('vapour.open_long_evap_tube',VENT_LINE,4.0,2.7,steel)])
save('main-rear-hose',[tube('main.open_rear_flexible_hose',MAIN_REAR_HOSE,6.8,4.7,rubber)])
save('main-front-hose',[tube('main.open_front_flexible_hose',MAIN_FRONT_HOSE,6.8,5.0,rubber)])
save('return-rear-hose',[tube('return.open_rear_loop_hose',RETURN_REAR_HOSE,5.9,4.1,rubber)])
save('return-front-hose',[tube('return.open_front_formed_hose',RETURN_FRONT_HOSE,5.9,4.1,rubber)])
def cuff(a,b,start=False):
 return lambda j,n:a+(b-a)*max(0,min(1,(.18-j/(n-1))/.18)) if start else a+(b-a)*max(0,min(1,(j/(n-1)-.82)/.18))
save('vapour-rear-hose',[sweep('vapour.open_rear_hose',[local_blender(v) for v in smooth(VENT_REAR_HOSE,12)],cuff(6.2,6.9,True),cuff(4.1,5.1,True),rubber,64)])
save('vapour-front-hose',[sweep('vapour.open_front_canister_hose',[local_blender(v) for v in smooth(VENT_FRONT_HOSE,12)],cuff(6.2,7.5),cuff(4.1,5.6),rubber,64)])
# Visual threaded lower fuel filter inlet adaptor, not a separately verified
# factory part number, open axial passage and matching hose insertion.
hx=open_hex('filter_inlet.open_hex_adapter',8.7,3.3,7,-3.5,zinc)
save('filter-inlet-adapter',[hx,lathe('filter_inlet.open_lower_nipple',[(3.3,-18),(5.0,-18),(5.5,-13),(5,-10),(5,-7),(3.3,-7)],zinc),
                            lathe('filter_inlet.open_threaded_end',[(3.3,0),(5.2,0),(5.2,10),(3.3,10)],zinc),
                            helix('filter_inlet.visual_thread',5.2,5.6,1,9,1.0,zinc)])
# Pair of genuine open spring clamps. Three line hose families have two
# nominal hose envelopes in this educational layout.
def clamp(n,r,outer):
 band=sectors(n+'.split_open_band',r,outer,-2.5,2.5,.15,2*pi-.15,zinc,80)
 ears=[]
 for y in [-2.3,2.3]:ears.append(block(n+'.formed_ear',(outer+1.2,y,0),(4,2,7),zinc,.7))
 return [band,*ears]
save('hose-clamp-main',clamp('fuel_supply.main_hose_clamp',6.7,8.2))
save('hose-clamp-small',clamp('fuel_return.small_hose_clamp',5.9,7.3))
# Protective U-channel: open top, folded edges and shallow corrugation.
def guard(n,L):
 # axial Blender Y, cross-section in X-Z. Closed thin stamped sheet
 # perimeter with outer and inner profile, no solid filler.
 profile=[(-38,13),(-35,13),(-35,-12),(-30,-19),(30,-19),(35,-12),(35,13),(38,13),(38,-12),(33,-22),(-33,-22),(-38,-12)]
 vs=[];fs=[];ys=[-L/2,-L/2+12,-L/4,0,L/4,L/2-12,L/2]
 for j,y in enumerate(ys):
  for x,z in profile:vs.append((x,y,z-(2 if j%2==1 and z<0 else 0)))
 N=len(profile)
 for j in range(len(ys)-1):
  for i in range(N):
   k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(range(N-1,-1,-1)),tuple((len(ys)-1)*N+i for i in range(N))])
 shell=mesh(n+'.pressed_open_underfloor_channel',vs,fs,shield,False)
 ears=[]
 for y in [-L/2+45,0,L/2-45]:
  for x in [-47,47]:
   o=block(n+'.formed_mount_ear',(x,y,12),(20,24,2),shield,2)
   cut(o,cylinder('_guard_bolt_hole',3.4,10,(x,y,12),shield,verts=48));ears.append(o)
 return [shell,*ears]
save('protector-one',guard('fuel_lines.protector_no1',700))
save('protector-two',guard('fuel_lines.protector_no2',500))
# Individual triple clips with true longitudinal bores and open snap slots.
def holder(n,halfwidth,depth,height,material):
 o=block(n,(0,0,0),(halfwidth*2,depth,height),material,2)
 for x,r in [(-19,5.1),(0,4.6),(19,4.6)]:
  cut(o,cylinder('_line_through',r,depth+6,(x,0,0),material,'Y',64))
  cut(o,block('_open_snap_slot',(x,0,height/2),(r*1.15,depth+6,height/2+3),material,.6))
 return o
save('holder-three',[holder('fuel_lines.triple_open_pipe_holder_no3',29,13,16,plastic)])
save('grommet-small',[holder('fuel_lines.elastomer_three_pipe_grommet',29,10,15,rubber)])
save('grommet-wide',[holder('fuel_lines.wide_elastomer_pipe_grommet',31,18,17,rubber)])
save('clip-three',[holder('fuel_lines.moulded_three_pipe_clip',28,7,14,plastic)])
# Detached support bracket with two true holes, and guard push clip.
b=block('fuel_lines.stamped_support_plate',(0,0,11),(77,22,2.5),zinc,2)
for x in [-32,32]:cut(b,cylinder('_support_bolt_bore',3.3,12,(x,0,11),zinc))
save('support-plate',[b,block('fuel_lines.folded_attachment_web',(0,0,8),(54,12,3),zinc,1)])
save('protector-bolt',bolt('fuel_lines.protector_mount_bolt',3,16,5.8,7.3))
save('protector-clip',[lathe('fuel_lines.push_rivet_body',[(.1,-12),(3.5,-12),(4.5,-7),(3.8,-5),(3.8,0),(7,0),(7,2.5),(.1,2.5)],plastic)])
save('support-clip',[lathe('fuel_lines.open_support_retainer',[(2.5,-8),(5,-8),(5,0),(2.5,0)],plastic)])
print('FUEL LINES PHYSICAL GLBS GENERATED')
