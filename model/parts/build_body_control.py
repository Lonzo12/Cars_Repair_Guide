"""EXZ10 bonnet support and release control, original educational mechanisms.
The geometry illustrates separate parts, not functional or factory CAD."""
import bpy,bmesh,math,json
from math import sin,cos,pi
from mathutils import Vector
from pathlib import Path
P=Path(__file__).resolve().parent;OUT=P.parent.parent/'public'/'parts'/'raum-5efe'
bpy.ops.wm.read_factory_settings(use_empty=True)
S=.001
def B(p):return (p[0]*S,-p[2]*S,p[1]*S)
def material(name,color,metal,rough):
 m=bpy.data.materials.new(name);m.diffuse_color=color;m.use_nodes=True;b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=color;b.inputs['Metallic'].default_value=metal;b.inputs['Roughness'].default_value=rough;b.inputs['Alpha'].default_value=color[3];return m
metal=material('Galvanized cowl steel',(.47,.52,.55,1),.7,.43)
dark=material('Matte charcoal moulded grille',(.055,.065,.073,1),.06,.73)
rubber=material('EPDM weather strip',(.029,.035,.041,1),.02,.8)
zinc=material('Zinc plated fastener',(.65,.68,.7,1),.8,.32)
glass=material('Laminated clear blue-green glass',(.40,.68,.70,.32),.05,.15)
def mesh(n,vs,fs,mat,smooth=False):
 m=bpy.data.meshes.new(n);m.from_pydata([B(p) for p in vs],[],fs);m.update()
 b=bmesh.new();b.from_mesh(m);bmesh.ops.recalc_face_normals(b,faces=list(b.faces));b.to_mesh(m);b.free()
 o=bpy.data.objects.new(n,m);bpy.context.collection.objects.link(o);m.materials.append(mat)
 for f in m.polygons:f.use_smooth=smooth
 return o
def sheet(n,fn,nu,nv,thick,mat,smooth=True):
 vs=[]
 for l in (0,1):
  for j in range(nv+1):
   for i in range(nu+1):
    p=fn(i/nu,j/nv);vs.append(tuple(a+l*b for a,b in zip(p,thick)))
 N=(nu+1)*(nv+1);fs=[]
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;b=a+nu+1;fs.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
 edge=list(range(nu+1))+[(j+1)*(nu+1)+nu for j in range(nv)]+[nv*(nu+1)+i for i in range(nu-1,-1,-1)]+[j*(nu+1) for j in range(nv-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];fs.append((a,b,b+N,a+N))
 return mesh(n,vs,fs,mat,smooth)
def box(n,p,d,mat,b=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=B(p));o=bpy.context.object;o.name=n;o.dimensions=(d[0]*S,d[2]*S,d[1]*S);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(mat)
 if b:
  mod=o.modifiers.new('Radius','BEVEL');mod.width=b*S;mod.segments=3;bpy.ops.object.modifier_apply(modifier=mod.name)
 return o
def cyl(n,r,h,p,mat,N=48,axis='Y'):
 bpy.ops.mesh.primitive_cylinder_add(vertices=N,radius=r*S,depth=h*S,location=B(p));o=bpy.context.object;o.name=n;o.data.materials.append(mat)
 if axis=='Z':o.rotation_euler.x=pi/2
 return o
def cut(o,c):
 bpy.context.view_layer.objects.active=o;mod=o.modifiers.new('Pierced opening','BOOLEAN');mod.object=c;mod.operation='DIFFERENCE';mod.solver='EXACT';bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(c,do_unlink=True)
def tube(n,points,r,mat,closed=False,N=16):
 # Circular extrusion around real curved centerline, with sealed ends (if open).
 vs=[];fs=[];pts=[Vector(p) for p in points]
 for i,p in enumerate(pts):
  a=pts[(i+1)%len(pts)]-pts[(i-1)%len(pts)] if closed else pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]
  a.normalize();v=a.cross(Vector((0,1,0)))
  if v.length<.01:v=a.cross(Vector((1,0,0)))
  v.normalize();w=a.cross(v).normalized()
  vs += [tuple(p+r*(cos(2*pi*j/N)*v+sin(2*pi*j/N)*w)) for j in range(N)]
 for i in range(len(pts) if closed else len(pts)-1):
  k=(i+1)%len(pts)
  for j in range(N):l=(j+1)%N;fs.append((i*N+j,i*N+l,k*N+l,k*N+j))
 if not closed:fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 return mesh(n,vs,fs,mat,True)
pos={}
def save(n,objs,origin=None):
 bpy.context.view_layer.update()
 if origin is None:
  v=[o.matrix_world@Vector(p) for o in objs for p in o.bound_box];c=[1000*(min(q[k] for q in v)+max(q[k] for q in v))/2 for k in range(3)];origin=(c[0],c[2],-c[1])
 shift=Vector(B(origin));root=bpy.data.objects.new('hood-control.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-control-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
steel=material('Hood prop zinc plated steel',(.56,.59,.61,1),.75,.39)
darksteel=material('Black lacquered latch mounting steel',(.13,.16,.18,1),.65,.45)
plastic=material('Moulded black nylon retaining clip',(.045,.052,.06,1),.01,.71)
gold=material('Plated cable ferrule',(.64,.60,.45,1),.8,.34)
rub=material('EPDM Bowden cable jacket',(.025,.03,.034,1),.01,.82)
bright=material('Bright drawn steel wire',(.67,.70,.73,1),.84,.29)
def cx(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N=N);o.rotation_euler.y=pi/2;return o
def ring(n,centre,r0,r1,length,axis,mat):
 f=cx if axis=='X' else (lambda n,r,h,p,m,N=64:cyl(n,r,h,p,m,N=N,axis=axis))
 q=f(n,r1,length,centre,mat);cut(q,f('_open_lumen',r0,length+5,centre,bright));return q
def smooth(points,n=10):
 pts=[Vector(p) for p in points];out=[]
 for k in range(len(pts)-1):
  a,b,c,d=pts[max(0,k-1)],pts[k],pts[k+1],pts[min(len(pts)-1,k+2)]
  for i in range(n):
   t=i/n;out.append(tuple(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3)))
 return out+[tuple(pts[-1])]
def hose(n,points,ro,ri,mat,N=20):
 # Actual through bore, tapered direction along smoothed common-datum path.
 pts=[Vector(p) for p in points];vs=[];fs=[]
 for r in (ro,ri):
  for i,p in enumerate(pts):
   a=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)];a.normalize()
   v=a.cross(Vector((0,1,0)))
   if v.length<.01:v=a.cross(Vector((1,0,0)))
   v.normalize();w=a.cross(v).normalized()
   vs.extend([tuple(p+r*(cos(2*pi*j/N)*v+sin(2*pi*j/N)*w)) for j in range(N)])
 M=len(pts)*N
 for i in range(len(pts)-1):
  for j in range(N):
   l=(j+1)%N;a=i*N+j;b=i*N+l;c=(i+1)*N+l;d=(i+1)*N+j;fs.extend([(a,b,c,d),(M+d,M+c,M+b,M+a)])
 for i in (0,len(pts)-1):
  for j in range(N):
   a=i*N+j;b=i*N+(j+1)%N;fs.append((a,b,M+b,M+a))
 return mesh(n,vs,fs,mat,True)
# Sample only the already-modelled canonical attachment meshes. This is a
# visual fit between our own reconstructed parts, not measured factory geometry.
from mathutils.bvhtree import BVHTree
def body_bvhs(asset,origin):
 before=set(bpy.context.scene.objects)
 bpy.ops.import_scene.gltf(filepath=str(OUT/asset))
 after=[o for o in bpy.context.scene.objects if o not in before]
 bvhs=[];shift=Vector(B([1000*x for x in origin]))
 for o in after:
  if o.type=='MESH':
   v=[o.matrix_world@q.co+shift for q in o.data.vertices]
   f=[tuple(q.vertices) for q in o.data.polygons]
   bvhs.append(BVHTree.FromPolygons(v,f))
 for o in after:bpy.data.objects.remove(o,do_unlink=True)
 return bvhs
hoodorigin=json.loads((P/'body_hood_positions.json').read_text())['panel']
hood_bvh=body_bvhs('body-hood-panel.glb',hoodorigin)
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
supportorigin=next(i['position'] for g in car['groups'] for i in g['instances'] if i['id']=='body-front/radiator-upper-support')
support_bvh=body_bvhs('body-front-radiator-upper-support.glb',supportorigin)
def seat_y(bvhs,x,z,lower=True):
 start=Vector(B((x,0 if lower else 800,z)));d=Vector((0,0,1 if lower else -1))
 hits=[b.ray_cast(start,d,1.5) for b in bvhs]
 ys=[v.z*1000 for v,n,i,d in hits if v is not None]
 assert ys,('no visual support surface',x,z)
 return min(ys) if lower else max(ys)
def hood_mount(n,x,z,w,l,mat):
 def fn(u,v):
  xx=x+(u-.5)*w;zz=z+(v-.5)*l
  return (xx,seat_y(hood_bvh,xx,zz)-.48,zz)
 return sheet(n,fn,12,10,(0,-2,0),mat,False)
def hood_neck(n,x,z,w,l,low,mat):
 hi=seat_y(hood_bvh,x,z)-2.0
 return box(n,(x,(hi+low)/2,z),(w,hi-low,l),mat,1)
# Original illustrative stowed support rod, underside LH. The bends at both
# ends remain visible; its deployed position is not a validated safety support.
rodpoints=[(-697,565,-59),(-677,565,-59),(-674,562,-57),(-672,558,-49),(-652,527,42),(-609,460,248),(-576,409,413),(-570,406,427),(-559,406,434)]
save('prop-rod',[tube('prop.formed_steel_rod',smooth(rodpoints,8),3.25,steel,N=18)])
# Pivot bracket and actual open socket; eye supports short bent end.
pivot=ring('prop.pivot_open_bore',(-686,565,-59),4.9,8.5,8,'X',darksteel)
neck=hood_neck('prop.integral_mount_neck',-686,-59,8,7,573.3,darksteel)
flange=hood_mount('prop.integral_hood_attachment',-686,-59,18,15,darksteel)
save('prop-pivot',[pivot,neck,flange])
save('prop-bush',[ring('prop.replaceable_pivot_bush',(-686,565,-59),3.9,4.7,8,'X',plastic)])
# Separate clip, open C jaw and base, not a solid block. The clip contacts the
# rod at the latch end; exact clip orientation is a representative reconstruction.
clipcentre=Vector((-576,409,413));d=Vector((.24,-.29,1)).normalized()
clip=hose('prop.clip_open_jaw',[tuple(clipcentre-5*d),tuple(clipcentre+5*d)],7.5,4.3,plastic,36)
cut(clip,box('_jaw_opening',(-576,400,413),(6.1,13,16),plastic))
neck=hood_neck('prop.clip_integral_neck',-576,413,8,7,416.1,plastic)
base=hood_mount('prop.clip_integral_attachment',-576,413,17,12,plastic)
save('prop-clip',[clip,neck,base])
# Routing on vehicle RH; reconstructed cable section does not share accelerator
# cable or booster hole. A new dedicated pierced grommet location in dash is
# reused in the vehicle assembly. Path and cable length are illustrative.
path=[(-8,423,517),(-8,423,535),(35,423,522),(75,425,480),(112,425,439),(260,425,400),(390,425,370),(505,430,320),(566,435,230),(609,462,90),(625,470,-70),(620,476,-260),(610,480,-420),(600,470,-560),(600,470,-585),(600,470,-610),(600,470,-630),(600,470,-650),(600,470,-670),(604,455,-690),(604,455,-704)]
pts=smooth(path,10)
save('cable-jacket',[hose('release.hollow_outer_Bowden_jacket',pts,3.2,1.7,rub)])
# Cable core genuinely occupies jacket lumen and extends beyond each end.
corepts=smooth([(-8,423,491),(-8,423,504),*path,(604,451,-714),(604,447,-724)],10)
# Use exactly same centreline within jacket to avoid crossing the jacket wall.
corepts=[(-8,423,491),(-8,423,505),*pts,(604,455,-714),(604,455,-725)]
save('cable-core',[tube('release.drawn_inner_steel_wire',corepts,.9,bright,N=12)])
save('latch-ferrule',[ring('release.front_cable_end_sleeve',(-8,423,509),1.15,3.0,13,'Z',gold)])
# Barrel slides through the latch lever eye along its X-axis.
q=cx('release.swaged_terminal',2.15,4.1,(-8,423,491),gold);cut(q,cyl('_radial_wire_bore',1.1,8,(-8,423,491),bright,axis='Z'));save('latch-barrel',[q])
save('handle-ferrule',[ring('release.rear_cable_end_sleeve',(604,455,-709),1.2,2.5,8,'Z',gold)])
# Grommet has a real through bore and stepped body. A matching opening is
# created in the existing firewall and insulator (not an unrelated passage).
save('firewall-grommet',[ring('release.dash_grommet_front', (600,470,-628.9),3.8,11,3.4,'Z',rub),ring('release.dash_grommet_stem',(600,470,-637.5),3.8,8.0,13.6,'Z',rub),ring('release.dash_grommet_rear',(600,470,-645.5),3.8,10,2.5,'Z',rub)])
# Spring clip (90467-09043), U-shaped grip with a pierced mounting stem:
# representative detail without claiming a factory clip profile.
cc=Vector((75,425,480));d=Vector((77,2,-83)).normalized()
q=hose('release.cable_clamp_open_bore',[tuple(cc-5*d),tuple(cc+5*d)],6.5,4.2,plastic,36)
cut(q,box('_open_clamp_slot',(75,432,480),(14,10,5.8),plastic))
lo=max(seat_y(support_bvh,xx,zz,False) for xx in (71,75,79) for zz in (476,480,484))+.4
assert lo<419
stem=box('release.cable_clamp_foot',(75,(lo+419.0)/2,480),(8,419.0-lo,8),plastic,1)
save('cable-clamp',[q,stem])
# Interior pull lever housing on right-hand driver's lower dash. Dedicated
# stepped mounting tabs and open pivot bores; colour is representative.
base=box('handle.pressed_mount_base',(597,440,-643.5),(51,17,2.5),darksteel,2)
for x in (580,614):cut(base,cyl('_handle_screw_pass',2.9,25,(x,440,-643.5),bright,axis='Z'))
# Small folded extension and side lugs form a single housing subcomponent.
extension=box('handle.integral_long_mount_flange',(600,437,-671.5),(16,3,56),darksteel,1)
lugs=[]
for x in (588,612):
 q=box('handle.housing_pivot_ear',(x,439,-709),(3,24,25),darksteel,2)
 cut(q,cx('_handle_pivot_hole',3.5,15,(x,439,-709),bright));lugs.append(q)
bridge=box('handle.integral_pivot_yoke_bridge',(600,438,-698),(27,3,4),darksteel,1);save('handle-bracket',[base,extension,bridge,*lugs])
# The lever itself has an open pivot hole and separate cable eye.
lever=box('handle.integral_lever_arm',(600,435,-716),(18,18,27),plastic,4)
cut(lever,cx('_release_pivot_opening',3.5,27,(600,439,-709),bright))
grip=box('handle.integral_finger_pull',(600,421,-734),(42,12,33),plastic,4)
# Raised visual ridge molded into handle.
ridge=box('handle.integral_grip_ridge',(600,422,-748),(34,5,4),plastic,1)
ear=box('handle.integral_cable_end_ear',(604,449,-725),(4,17,11),plastic,1);cut(ear,cx('_handle_cable_terminal_bore',2.4,12,(604,455,-725),bright));cut(ear,cyl('_core_entry_slot',1.25,12,(604,455,-719),bright,axis='Z'));save('handle-lever',[lever,grip,ridge,ear])
save('handle-pin',[cx('handle.pivot_pin',3.1,30,(600,439,-709),bright),cx('handle.head_left',4.8,1.8,(584.1,439,-709),bright),cx('handle.head_right',4.8,1.8,(615.9,439,-709),bright)])
def screw(n):
 return [cyl(n+'.shank',2.3,17,(0,0,8.5),bright,axis='Z'),cyl(n+'.washer',5.2,1.5,(0,0,-.75),bright,axis='Z'),cyl(n+'.head',4.4,3.5,(0,0,-3.25),bright,N=24,axis='Z')]
save('handle-screw',screw('handle.install_screw'),(0,0,0))
(P/'body_control_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_CONTROL_ASSETS',len(pos))
