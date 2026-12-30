"""Original illustrative EXZ10 vacuum and sensors component meshes."""
import bpy, math, bmesh, os, sys
from mathutils import Vector
from pathlib import Path
from math import pi, sin, cos, sqrt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P))
from fuel_supply_datum import local_blender,smooth
OUT=Path(os.environ.get('VACUUM_OUTPUT_DIR', P.parent.parent/'public'/'parts'/'raum-5efe')); OUT.mkdir(parents=True,exist_ok=True)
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
 selected=os.environ.get('VACUUM_ONLY','').split(',')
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



steel=mat('Machined steel',(.52,.55,.56),.84,.32)
zinc=mat('Plated steel bracket',(.60,.61,.59),.8,.36)
plastic=mat('Dark moulded engineering polymer',(.033,.037,.041),.02,.5)
rubber=mat('Vacuum hose elastomer appearance',(.044,.047,.046),.01,.68)
brass=mat('Machined brass',(.66,.45,.19),.82,.34)
copper=mat('Copper winding and contacts',(.62,.30,.12),.74,.38)
ceramic=mat('Representative zirconia ceramic',(.84,.83,.76),0,.56)
charcoal=mat('Granular activated charcoal appearance',(.04,.039,.035),.02,.9)
foam=mat('Porous filter media appearance',(.48,.46,.39),0,.83)
pcv=mat('Light pink ventilation valve polymer',(.68,.38,.35),0,.5)
green=mat('Green temperature sensor connector polymer',(.05,.29,.17),.02,.5)
def save(n,objs):return group('vacuum_'+n.replace('-','_')+'_physical',objs,'vacuum-'+n+'.glb')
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

# Charcoal canister 77740-16270, cylindrical external envelope based on EXZ10
# OEM drawing. Generic teaching cross-section, not measured internal construction.
can=lathe('canister.open_cylindrical_body',[(42,-55),(46,-55),(47,-47),(46,54),(42,54),(42,-46),(40,-50),(40,-55)],plastic,n=128)
ribs=[]
for k in range(8):
 a=k*pi/4;o=block('canister.moulded_external_rib',(46*cos(a),46*sin(a),0),(3.8,5,86),plastic,1);o.rotation_euler.z=a;ribs.append(o)
save('canister-shell',[can,*ribs])
top=lathe('canister.top_open_lip',[(.1,49),(45,49),(48,53),(48,60),(43,63),(.1,63)],plastic,n=128)
for x,y,r in [(-16,-5,3.5),(16,7,3.5)]:cut(top,cylinder('_open_vapour_port',r,35,(x,y,56),plastic))
save('canister-top',[top,*[lathe('canister.open_vapour_nipple',[(3.5,62),(5.5,62),(6.5,67),(5.5,70),(5.5,80),(3.5,80)],plastic,centre=(x,y,0)) for x,y in [(-16,-5),(16,7)]]])
base=lathe('canister.bottom_moulded_endplate',[(4.2,-60),(47,-60),(47,-53),(43,-51),(4.2,-51)],plastic,n=128)
save('canister-bottom',[base,sweep('canister.fresh_air_hollow_outlet',smooth([(0,0,-55),(0,0,-66),(0,10,-74),(0,28,-74)],8),6.2,4.2,plastic)])
# Bulk charcoal as one physical consumable medium with visible many grains.
import random
random.seed(76)
vs=[];fs=[]
for y in range(-36,40,6):
 for ix in range(-7,8):
  for iz in range(-7,8):
   x=ix*5.3+random.uniform(-.7,.7);z=iz*5.3+random.uniform(-.7,.7)
   if x*x+z*z>37.5**2:continue
   r=random.uniform(2.0,2.7);a=len(vs)
   vs.extend([(x+r,z,y),(x-r,z,y),(x,z+r,y),(x,z-r,y),(x,z,y+r),(x,z,y-r)])
   fs.extend([(a,a+2,a+4),(a+2,a+1,a+4),(a+1,a+3,a+4),(a+3,a,a+4),(a,a+5,a+2),(a+2,a+5,a+1),(a+1,a+5,a+3),(a+3,a+5,a)])
save('canister-charcoal',[mesh('canister.granular_charcoal_bed',vs,fs,charcoal,False)])
screen=cylinder('canister.perforated_retainer_plate',40.8,1.6,(0,0,0),zinc,verts=112)
for x in range(-32,33,8):
 for y in range(-32,33,8):
  if x*x+y*y>35**2:continue
  cut(screen,cylinder('_screen_hole',2.45,6,(x,y,0),zinc,verts=16))
save('canister-screen',[screen])
save('canister-foam',[cylinder('canister.porous_end_filter',40.0,4,(0,0,0),foam,verts=112)])
save('canister-retainer-spring',[path('canister.large_compression_spring',[(33*cos(t*2*pi*3),33*sin(t*2*pi*3),-5+t*10) for t in [j/360 for j in range(361)]],.9,steel)])
band=sectors('canister.mount.open_cylindrical_band',47.5,49.2,-12,12,.12,2*pi-.12,zinc,96)
for sy in [-1,1]:
 o=block('canister.mount.folded_ear',(53,sy*4,0),(17,3,24),zinc,1);cut(o,cylinder('_band_bore',3.1,10,(55,sy*4,0),zinc,'Y'))
 if sy==-1:be=[]
 be.append(o)
foot=block('canister.mount.body_foot',(-55,0,0),(7,66,28),zinc,2)
for y in [-23,23]:cut(foot,cylinder('_body_bore',3.5,14,(-55,y,0),zinc,'X'))
save('canister-bracket',[band,*be,foot])
save('canister-bolt',bolt('canister.mount_bolt',3,18,5.6,7))
save('canister-band-bolt',bolt('canister.band_bolt',3,17,5.6,7))
save('canister-band-nut',[open_hex('canister.band_open_hex_nut',5.8,2.5,5,2.5,zinc)])
# Purge vacuum switching valve (25860-11320) open pneumatic ports and generic
# solenoid parts. Exact internal valve and electrical parameters unmeasured.
body=block('vsv.moulded_lower_valve_body',(0,0,-10),(34,25,15),plastic,3)
cut(body,cylinder('_open_plunger_chamber',5.8,18,(0,0,-6),plastic,verts=64))
for x in [-9,9]:cut(body,cylinder('_open_pneumatic_port',2.4,19,(x,-9,-10),plastic,'Y'))
cut(body,cylinder('_internal_cross_passage',2.4,24,(0,-6,-10),plastic,'X'))
save('vsv-body',[body,*[lathe('vsv.open_barbed_port',[(2.4,-24),(4,-24),(4.8,-20),(4,-17),(4,-10),(2.4,-10)],plastic,axis='Y',centre=(x,0,-10)) for x in [-9,9]]])
shell=lathe('vsv.open_metal_solenoid_casing',[(11,-8),(13,-8),(14,8),(13,14),(11,14)],steel,n=96)
save('vsv-solenoid-shell',[shell])
save('vsv-coil',[lathe('vsv.copper_winding',[(6,-6),(11,-6),(11,12),(6,12)],copper,n=96),
                 ring('vsv.coil_upper_insulator',6,11.2,1,12.5,plastic),ring('vsv.coil_lower_insulator',6,11.2,1,-6.5,plastic)])
save('vsv-plunger',[lathe('vsv.steel_moving_plunger',[(.1,-18),(3.5,-18),(4.9,-10),(5,-2),(4,8),(.1,8)],steel)])
save('vsv-valve-seat',[lathe('vsv.open_elastomer_valve_seat',[(2.2,-1),(5.5,-1),(5.5,2),(2.2,2)],rubber)])
save('vsv-spring',[path('vsv.helical_return_spring',[(3.7*cos(t*2*pi*6),3.7*sin(t*2*pi*6),t*13) for t in [j/320 for j in range(321)]],.65,steel)])
lid=block('vsv.connector_end_cap',(0,0,16),(30,25,7),plastic,2)
sock=block('vsv.hollow_two_pin_connector',(0,17,18),(22,20,15),plastic,2.2)
cut(sock,block('_connector_cavity',(0,23,18),(15,15,9),plastic,1.2))
save('vsv-endcap',[lid,sock,*[block('vsv.connector_flat_pin',(x,22,18),(1.8,8,1.3),brass,.2) for x in [-3.5,3.5]]])
br=block('vsv.stamped_mounting_foot',(20,0,-10),(25,23,2.6),zinc,2)
cut(br,cylinder('_vsv_mount_hole',3.3,12,(27,0,-10),zinc))
save('vsv-bracket',[br,block('vsv.bent_mounting_leg',(9,0,-4),(3,20,12),zinc,1)])
save('vsv-mount-bolt',bolt('vsv.mount_bolt',3,16,5.6,7))
# Inline gas/vacuum filter: two opened hose ports, body and media.
save('gas-filter-shell',[lathe('gas_filter.open_casing',[(8,-9),(10,-9),(10,9),(8,9)],plastic)])
save('gas-filter-end',[lathe('gas_filter.open_stepped_nipple',[(2,-14),(3.5,-14),(4,-9),(3.5,-6),(8,-6),(8,0),(2,0)],plastic)])
save('gas-filter-media',[cylinder('gas_filter.porous_element',7.8,12,(0,0,0),foam)])
# Air control valve, lower threaded brass body and twin open upper nozzles.
h=open_hex('air_control.open_brass_hex',11,5.1,8,-3,brass)
save('air-control-base',[h,lathe('air_control.open_threaded_stem',[(4,-17),(6.3,-17),(6.3,-6),(4,-6)],brass),
                        helix('air_control.visual_thread',6.3,7,-16,-7,1.25,brass)])
save('air-control-gasket',[ring('air_control.sealing_ring',7,10,1.6,0,rubber)])
save('air-control-body',[lathe('air_control.open_moulded_cup',[(7,0),(13,0),(13,13),(10,16),(7,16)],pcv),
                         *[lathe('air_control.open_hose_port',[(2.5,13),(4.5,13),(5,17),(4.5,22),(2.5,22)],pcv,centre=(x,0,0)) for x in [-5,5]]])
save('air-control-pintle',[lathe('air_control.internal_pintle',[(.1,-6),(4,-6),(5.5,0),(3.5,8),(.1,8)],steel)])
save('air-control-spring',[path('air_control.return_helix',[(4.8*cos(t*2*pi*5),4.8*sin(t*2*pi*5),t*12) for t in [j/300 for j in range(301)]],.7,steel)])
# PCV valve external form: 12204-11040, 45x22x13 mm analogue listing;
# internal parts generic. Lower plug and elbow are genuinely hollow.
save('pcv-body',[lathe('pcv.open_vertical_body',[(3.3,-10),(5.7,-10),(5.7,1),(7.2,4),(7.2,16),(4.6,16),(4.6,5),(3.3,1)],pcv)])
save('pcv-elbow',[sweep('pcv.hollow_elbow',smooth([(0,0,15),(0,0,22),(0,5,28),(0,12,28),(0,22,28)],10),5.2,3.3,pcv)])
save('pcv-pintle',[lathe('pcv.tapered_internal_pintle',[(.1,-4),(2.7,-4),(4,-1),(3.5,2),(2,9),(.1,9)],steel)])
save('pcv-spring',[path('pcv.return_compression_spring',[(3.9*cos(t*2*pi*6),3.9*sin(t*2*pi*6),t*12) for t in [j/330 for j in range(331)]],.48,steel)])
save('pcv-grommet',[lathe('pcv.rubber_grommet_open',[(5.7,-6),(9.3,-6),(9.3,-3),(7.9,-2),(7.9,2),(10.8,3),(10.8,6),(5.7,6)],rubber)])
# Straight and bent vacuum hoses: measured catalogue lengths only where explicit.
def tube(n,p,r=4.2,bore=2.5,m=rubber):
 return sweep(n,[local_blender(v) for v in smooth(p,12)],r,bore,m,48)
save('purge-hose-200',[tube('purge.intake_side_hollow_hose',[(0,0,0),(0,0,28),(-25,0,64),(-65,15,87),(-110,20,87),(-145,20,80)])])
save('purge-hose-180',[tube('purge.canister_side_hollow_hose',[(0,0,0),(0,0,25),(24,31,47),(48,31,74),(77,2,85),(77,-36,85)])])
save('map-hose',[tube('map.manifold_hollow_hose',[(0,0,0),(0,30,0),(-22,65,12),(-50,88,38),(-82,90,55)])])
save('gas-filter-hose',[tube('map.short_hollow_filter_hose',[(0,0,0),(0,10,0),(0,16,-20),(0,22,-40),(0,32,-40)])])
save('air-control-hose',[tube('air_control.hollow_feed_one',[(0,0,0),(0,22,12),(35,35,32),(68,48,46),(118,52,43)],5.9,4.4),tube('air_control.hollow_feed_two',[(-10,0,0),(-10,22,12),(25,35,32),(58,48,54),(108,52,57)],5.9,4.4)])
save('vacuum-hose-clamp',[sectors('vacuum.open_spring_clamp',4.3,5.8,-2,2,.22,2*pi-.22,zinc,64),block('vacuum.clip_ear',(6.4,2,0),(3,2,6),zinc,.5)])
# Shared PCV elbow / manifold take-off fit, glTF millimetres relative
# to elbow mouth [160,417,-71]. Larger moulded end fits existing nipple.
PCV_HOSE_PATH=[(0,0,0),(0,0,-18),(-12,15,-38),(-40,40,-75),(-75,56,-105),(-90,45,-127),(-90,27,-127)]
def last_cuff(a,b):
 return lambda i,N:a+(b-a)*max(0,min(1,(i/(N-1)-.78)/.20))
save('pcv-hose-two',[sweep('pcv.hollow_tapered_elbow_to_manifold_hose',[local_blender(q) for q in smooth(PCV_HOSE_PATH,14)],last_cuff(6.4,7.8),last_cuff(5.0,6.1),rubber,64)])
save('ventilation-hose',[tube('pcv.main_breather_hollow_hose',[(0,0,0),(0,22,0),(-52,34,-16),(-120,33,-55),(-178,34,-74),(-205,34,-74)],7.6,6.2)])
save('ventilation-pipe',[tube('pcv.open_metal_breather_pipe',[(0,0,0),(-18,0,0),(-36,0,-8),(-57,0,-8)],6.3,4.7,zinc)])
save('ventilation-clamp',[sectors('pcv.open_spring_clip',6.5,8.1,-2,2,.22,2*pi-.22,zinc,72),block('pcv.spring_clip_ear',(9,2,0),(3,2,6),zinc,.7)])
# MAP sensor with an open sensing port, independent cap, circuit and mounting bracket.
mp=block('map.moulded_housing',(0,0,0),(47,32,17),plastic,3)
cut(mp,block('_circuit_recess',(0,0,7),(37,24,14),plastic,1.2))
cut(mp,cylinder('_vacuum_port_through',2.2,20,(0,0,-8),plastic))
save('map-housing',[mp,lathe('map.open_vacuum_nipple',[(2.2,-25),(4,-25),(4.7,-20),(4,-16),(4,-7),(2.2,-7)],plastic)])
save('map-cover',[block('map.sealed_upper_cover',(0,0,0),(47,32,3.5),plastic,2)])
save('map-board',[block('map.representative_circuit_board',(0,0,0),(34,21,1.2),mat('Green epoxy PCB',(.07,.24,.12),.05,.55),1),
                 block('map.representative_sensor_chip',(0,0,1.3),(10,10,2),ceramic,.6),
                 *[block('map.surface_mount_component',(x,7,1.2),(3,2,1.3),plastic,.3) for x in [-10,-5,5,10]]])
conn=block('map.three_pin_hollow_connector',(0,0,0),(21,22,15),plastic,2)
cut(conn,block('_connector_recess',(0,5,0),(15,15,9),plastic,1.3))
save('map-connector',[conn,*[block('map.flat_terminal',(x,4,0),(1.6,10,1.4),brass,.2) for x in [-4,0,4]]])
b=block('map.mount.stamped_plate',(0,0,0),(68,24,2.5),zinc,2)
for x in [-26,26]:cut(b,cylinder('_map_mount_bore',3.5,12,(x,0,0),zinc))
save('map-bracket',[b])
save('map-bolt',bolt('map.mount_bolt',3,16,5.6,7))
# Oxygen sensor NTK application 89465-10060; typical heated thimble-type
# section from manufacturer documentation. Sensor datum at seating washer.
hexbody=open_hex('oxygen.hex_open_body',12.7,5.2,9,7.5,steel)
save('oxygen-body',[hexbody,lathe('oxygen.open_threaded_shell',[(5.2,-13),(8.2,-13),(8.2,3),(5.2,3)],steel),
                    helix('oxygen.visual_M18_thread',8.2,9,-12.5,1.2,1.5,steel)])
save('oxygen-gasket',[ring('oxygen.metal_seating_ring',9.1,12.4,2.1,0,zinc)])
# Perforated protective tip, closed dome with radial holes.
tip=lathe('oxygen.protector_tube_closed_tip',[(.05,-32),(4.7,-32),(6.3,-29),(6.3,-13),(5.2,-13),(5.2,-28),(4.2,-30),(.05,-30)],steel,n=96)
for z in [-20,-26]:
 for a in [0,pi/2,pi,3*pi/2]:
  c=cylinder('_protector_open_slot',1.8,18,(0,0,z),steel,'X' if a in (0,pi) else 'Y',verts=32)
  # one through bore forms two opposed holes
  if a in (0,pi/2):cut(tip,c)
  else:bpy.data.objects.remove(c,do_unlink=True)
save('oxygen-tip',[tip])
save('oxygen-zirconia',[lathe('oxygen.ceramic_closed_sensing_thimble',[(.05,-27),(3.5,-27),(4.5,-24),(4.5,-2),(2.3,-2),(2.3,-22),(1.4,-24),(.05,-24)],ceramic,n=96)])
save('oxygen-heater',[lathe('oxygen.representative_rod_heater',[(.05,-22),(1.8,-22),(2.1,-19),(2.1,14),(.05,14)],ceramic,n=64)])
save('oxygen-terminal-insulator',[lathe('oxygen.ceramic_terminal_support',[(2.0,6),(6,6),(6,20),(2,20)],ceramic)])
save('oxygen-upper-shell',[lathe('oxygen.upper_crimped_steel_body',[(5,12),(9,12),(9,22),(7.5,29),(5,29),(5,26),(7,26),(7.7,21),(7.7,14),(5,14)],steel)])
save('oxygen-wire-grommet',[ring('oxygen.wire_exit_grommet',3,5.5,7,0,rubber)])
# Cable path and connector represent the four-terminal replacement family,
# not a verified Toyota pinout or precise harness length.
save('oxygen-cable',[tube('oxygen.flexible_insulated_lead',[(0,30,0),(0,40,0),(0,52,-10),(15,67,-22),(45,90,-14),(90,112,0),(160,110,18)],3.8,2.8)])
o=block('oxygen.four_terminal_connector',(0,0,0),(26,19,22),plastic,2.5)
cut(o,block('_four_terminal_open_socket',(0,0,5),(19,13,16),plastic,1.7))
save('oxygen-connector',[o,*[block('oxygen.connector_flat_terminal',(x,y,5),(1.6,1,9),brass,.2) for x in [-4,4] for y in [-3,3]]])
# EFI coolant temperature sensor and air intake temperature sensor appear
# in the engine room drawing. Leave separate until actual mounting is verified.
save('coolant-temp-body',[open_hex('ect.open_brass_hex',10.5,3.3,7,3.5,brass),
 lathe('ect.threaded_open_housing',[(3.3,-13),(5.4,-13),(5.6,0),(3.3,0)],brass),helix('ect.visual_thread',5.6,6.0,-12,-1,1.25,brass),
 lathe('ect.thin_closed_probe',[(.05,-25),(3.2,-25),(4.5,-21),(4.5,-12),(3.3,-12),(3.3,-21),(2.4,-23),(.05,-23)],brass)])
save('coolant-temp-gasket',[ring('ect.copper_seating_ring',6.2,9.6,1.5,0,copper)])
save('coolant-temp-thermistor',[lathe('ect.representative_thermistor_element',[(.05,-21),(2.2,-21),(2.5,-18),(2.5,0),(.05,0)],ceramic)])
o=block('ect.green_connector',(0,0,15),(18,17,18),green,3)
cut(o,block('_ect_terminal_socket',(0,0,21),(12,11,14),green,1.4))
save('coolant-temp-connector',[o,*[block('ect.terminal',(x,0,21),(1.3,2,8),brass,.2) for x in [-3.2,3.2]]])
# Air temperature sensor has protected exposed thermistor tip and insulating body.
s=lathe('iat.moulded_mounting_shoulder',[(3.3,-8),(6.7,-8),(7.5,-4),(10.4,-3),(10.4,2),(6,8),(3.3,8)],plastic)
cage=[]
for a in [0,pi/2,pi,3*pi/2]:
 cage.append(path('iat.open_protection_cage',[(5*cos(a),5*sin(a),-7),(5*cos(a),5*sin(a),-18),(3*cos(a),3*sin(a),-22)],1.25,plastic))
save('air-temp-body',[s,*cage,ring('iat.cage_lower_open_ring',2.7,4.5,1.8,-22,plastic)])
save('air-temp-element',[path('iat.exposed_sensor_element_and_lead',[(-2,0,0),(-2,0,-12),(0,0,-15),(2,0,-12),(2,0,0)],.65,copper),
                         cylinder('iat.representative_thermistor_bead',1.8,3,(0,0,-15),ceramic)])
o=block('iat.hollow_two_pin_connector',(0,0,13),(18,16,14),plastic,2.3)
cut(o,block('_iat_socket',(0,0,17),(12,10,11),plastic,1.3))
save('air-temp-connector',[o,*[block('iat.flat_terminal',(x,0,17),(1.4,2,7),brass,.2) for x in [-3,3]]])
save('air-temp-grommet',[lathe('iat.open_rubber_mounting_grommet',[(6.7,-3),(9,-3),(9,-1),(7.5,0),(9,1),(9,3),(6.7,3)],rubber)])
# 89615-52010: OEM Toyota photo shows wrench hex, integrated male thread,
# red perimeter seal, hollow axial electrical connector (not a ring/bolt type).
k=open_hex('knock.open_hex_sensor_shell',15,10.2,15,9.5,steel)
save('knock-body',[k,lathe('knock.threaded_integral_mount',[(.1,-13),(5.6,-13),(6,-11),(6,0),(12,0),(12,3),(10.2,3),(10.2,6),(.1,6)],steel),
                   helix('knock.mount_visual_thread',6,6.7,-11.5,-1,1.25,steel)])
save('knock-piezo',[ring('knock.representative_piezoelectric_ring',4.6,9.8,2.6,0,ceramic)])
save('knock-mass',[ring('knock.inertial_annular_mass',4.6,10,4,0,steel)])
save('knock-seal',[ring('knock.red_perimeter_seal',10.5,13.5,2.4,0,mat('Red elastomer seal',(.61,.07,.055),0,.65))])
o=block('knock.open_axial_connector',(0,0,25),(18,17,17),plastic,3.3)
cut(o,block('_knock_connector_socket',(0,0,30),(13,11,15),plastic,2.2))
save('knock-cover',[lathe('knock.connector_base',[(.1,15),(10.5,15),(11,17),(10.5,19),(.1,19)],plastic),o,block('knock.representative_contact',(0,0,27),(2,1.2,8),brass,.2)])
print('VACUUM AND SENSOR DRAFT GLBS COMPLETE')
