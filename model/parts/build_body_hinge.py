"""EXZ10 bonnet hinges and latch, original educational mechanisms.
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
 shift=Vector(B(origin));root=bpy.data.objects.new('hinge.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-hinge-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
steel=material('Stamped hinge steel zinc coating',(.43,.48,.52,1),.78,.43)
darksteel=material('Latch black E-coat steel',(.11,.14,.16,1),.63,.41)
bright=material('Machined zinc hinge pin',(.64,.67,.69,1),.83,.32)
bronze=material('Hinge plain bronze bushing',(.55,.38,.13,1),.64,.33)
springmat=material('Tempered spring steel',(.31,.34,.38,1),.77,.39)
CX=-103.45
def cx_cyl(n,r,h,p,mat,N=64):
 o=cyl(n,r,h,p,mat,N=N);o.rotation_euler.y=pi/2;return o
def prism_yz(n,poly,xlo,xhi,mat):
 vs=[(x,y,z) for x in (xlo,xhi) for y,z in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def ring_x(n,r0,r1,h,p,mat):
 q=cx_cyl(n,r1,h,p,mat,72);cut(q,cx_cyl('_real_bore',r0,h+4,p,bright,72));return q
# Left/right assembly subcomponents, each with separate physical meshes.
for side,sg in [('rh',1),('lh',-1)]:
 x=CX+sg*630
 base=box('hinge.'+side+'.body_flange',(x,451,-305),(68,3,66),steel,3)
 for xx in (-22,22):cut(base,cyl('_body_bolt_hole',4.6,20,(x+xx,451,-305),zinc))
 poly=[(452,-338),(452,-272),(476,-236),(511,-161),(542,-115),(552,-111),(554,-101),(559,-94),(569,-91),(578,-97),(579,-108),(574,-117),(558,-125),(542,-137),(510,-184),(477,-258)]
 leaves=[base]
 for ox in (-8.5,8.5):
  q=prism_yz('hinge.'+side+'.integral_fork_lug',poly,x+ox-1.5,x+ox+1.5,steel)
  cut(q,cx_cyl('_lower_pivot_bore',5.5,15,(x+ox,565,-105),bright));leaves.append(q)
 save('lower-'+side,leaves)
 # Upper hinge leaf fits between the fork lugs; its own bushing is visible.
 q=prism_yz('hinge.'+side+'.upper_pivot_arm',[(555,-117),(548,-104),(552,-94),(565,-88),(580,-91),(583,-69),(586,-72),(585,-102),(576,-115),(564,-119)],x-2.0,x+2.0,steel)
 cut(q,cx_cyl('_upper_bushing_bore',6.7,15,(x,565,-105),bright))
 flange=box('hinge.'+side+'.upper_hood_mounting_flange',(x,585,-80),(49,3,39),steel,3)
 for xx in (-14,14):cut(flange,cyl('_hood_bolt_hole',4.6,24,(x+xx,585,-80),zinc))
 save('upper-'+side,[q,flange])
save('hinge-pin',[cx_cyl('hinge.pin_shank',4.9,23,(0,0,0),bright),cx_cyl('hinge.pin_head_a',7,2.3,(-12.65,0,0),bright),cx_cyl('hinge.pin_head_b',7,2.3,(12.65,0,0),bright)],(0,0,0))
save('hinge-bush',[ring_x('hinge.open_bushing',5.05,6.5,4,(0,0,0),bronze)],(0,0,0))
pad=cyl('hinge.adjustment_shim_type_A',11,1,(0,0,0),bright,64);cut(pad,cyl('_shim_bore',4.7,7,(0,0,0),bright));save('hinge-pad',[pad],(0,0,0))
# Distinct bolted-fastener variants. Their lengths are representative.
def bolt(n,r,length,R):
 return [cyl(n+'.shank',r,length,(0,-length/2,0),bright),cyl(n+'.washer',R+1.7,1.5,(0,.75,0),bright),cyl(n+'.hex_head',R,4,(0,3.5,0),bright,N=6)]
save('upper-bolt',bolt('hinge.hood_mount_bolt',4,7,7),(0,0,0))
save('lower-bolt',bolt('hinge.body_mount_bolt',4,6,7.3),(0,0,0))
# Horizontal stamped latch base matches the earlier canonical support plate.
base=box('latch.stamped_mounting_base',(0,409.4,470),(112,3.0,75),darksteel,4)
cut(base,box('_striker_access_slot',(0,409.4,470),(38,40,24),darksteel,3))
for x,z,r in [(-40,470,4.6),(40,470,4.6),(0,500,4.6)]:cut(base,cyl('_latch_bolt_bore',r,24,(x,410,z),zinc))
save('latch-base',[base])
# Side cage lugs are one service subcomponent with actual pivot holes.
sides=[]
for sg in (-1,1):
 x=sg*23;poly=[(411,443),(411,496),(432,496),(438,487),(438,447),(429,441)]
 q=prism_yz('latch.integral_cage_side_'+str(sg),poly,x-1.5,x+1.5,darksteel)
 for y,z in [(420,454),(428,484),(416,488)]:cut(q,cx_cyl('_latch_pivot_bore',3.7,16,(x,y,z),bright))
 sides.append(q)
save('latch-cage',sides)
# Stamped rotating pawls have open pivot bores and distinct catch profile.
# They are illustrative, not verified functional lock/repair geometry.
q=prism_yz('latch.primary_catch',[(413,443),(428,443),(434,453),(435,468),(430,479),(418,480),(413,472),(412,454)],-2.0,2.0,darksteel)
cut(q,cx_cyl('_primary_pivot',3.7,18,(0,420,454),bright))
cut(q,cx_cyl('_open_striker_catch',5.8,16,(0,423,470),bright))
cut(q,box('_catch_open_mouth',(0,429,470),(16,15,11),darksteel,1))
save('latch-primary',[q])
q=prism_yz('latch.secondary_safety_hook',[(418,477),(418,492),(433,494),(435,481),(429,469),(424,463),(418,465)],6,10,steel)
cut(q,cx_cyl('_secondary_pivot',3.7,16,(8,428,484),bright))
cut(q,cx_cyl('_secondary_striker_clearance',5.8,18,(8,423,470),bright))
cut(q,box('_secondary_open_striker_slot',(8,433,470),(18,24,13),darksteel,2))
save('latch-secondary',[q])
q=prism_yz('latch.release_lever',[(411,481),(412,492),(423,492),(430,489),(425,480),(420,475)],-10,-6,darksteel)
cut(q,cx_cyl('_release_lever_pivot',3.7,16,(-8,416,488),bright))
cut(q,cx_cyl('_release_cable_seat',2.4,16,(-8,423,491),bright))
save('latch-release-lever',[q])
save('latch-pin',[cx_cyl('latch.pivot_pin_shank',3.3,50,(0,0,0),bright),cx_cyl('latch.pin_head_a',5,1.8,(-25.9,0,0),bright),cx_cyl('latch.pin_head_b',5,1.8,(25.9,0,0),bright)],(0,0,0))
save('latch-side-pin',[cx_cyl('latch.short_pivot_shank',3.3,21.2,(0,0,0),bright),cx_cyl('latch.short_pin_head_a',4.6,1.8,(-11.5,0,0),bright),cx_cyl('latch.short_pin_head_b',4.6,1.8,(11.5,0,0),bright)],(0,0,0))
# Three individual representative tension coils; each is a finite wire mesh.
def coil(n,a,b,r,w,turns):
 a=Vector(a);b=Vector(b);d=(b-a).normalized();e=Vector((1,0,0));f=d.cross(e).normalized();e=f.cross(d).normalized();pts=[]
 for j in range(turns*18+1):
  t=j/(turns*18);theta=2*pi*turns*t;p=a.lerp(b,t)+r*(cos(theta)*e+sin(theta)*f);pts.append(tuple(p))
 return tube(n,pts,w,springmat,N=10)
for n,a,b,r,w,t in [
 ('spring-one',(-15,432,446),(-15,432,461),2.8,.65,7),
 ('spring-two',(15,420,465),(15,420,477),2.6,.65,6),
 ('spring-three',(-18,433.5,468),(-18,433.5,480),2.5,.6,6)]:
 save(n,[coil('latch.'+n+'.tension_coil',a,b,r,w,t)])
# Hood-side striker plate and loop, separate educational subcomponent of hood.
base=box('striker.integral_hood_mount_plate',(0,439,470),(64,2.0,32),steel,3)
for xx in (-22,22):cut(base,cyl('_striker_access_bore',3.6,18,(xx,439,470),bright))
loop=tube('striker.integral_bent_catch_loop',[(-11,438,470),(-11,427,470),(-8,423,470),(8,423,470),(11,427,470),(11,438,470)],3.2,bright,N=18)
save('striker',[base,loop])
save('latch-bolt',bolt('latch.mount_bolt',4,9,6.7),(0,0,0))
(P/'body_hinge_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_HINGE_ASSETS',len(pos))
