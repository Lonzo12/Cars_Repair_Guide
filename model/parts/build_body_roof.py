"""EXZ10 standard solid roof and individual pressed reinforcements.
Original approximate teaching geometry in shared vehicle datum."""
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
 shift=Vector(B(origin));root=bpy.data.objects.new('roof.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-roof-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
skin=material('Silver pressed roof steel',(.51,.58,.63,1),.59,.34)
beam=material('Zinc steel roof reinforcement',(.40,.45,.49,1),.69,.44)
felt=material('Moulded roof sound-deadening pad',(.08,.09,.10,1),0,.92)
CX=-103.45
def mix(a,b,t):return a+(b-a)*t
def z_front(t):return -1011-65*t*t
def z_rear(t):return -3129+23*t*t
def top(x,z):
 t=max(-1,min(1,(x-CX)/668));v=max(0,min(1,(z-z_front(t))/(z_rear(t)-z_front(t))))
 return 1143+35*(1-t*t)+3*sin(pi*v)*(1-t*t)
def roofpt(u,v):
 t=2*u-1;x=CX+668*t;z=mix(z_front(t),z_rear(t),v)
 return x,top(x,z),z
save('panel',[sheet('roof.crowned_continuous_solid_outer_skin',roofpt,80,92,(0,-1.25,0),skin)])
# Each transverse reinforcement is an open formed sheet hat, with bent
# flanges along the roof skin. Profile spans Z/Y and sweeps along X.
def cross_beam(n,zfun,W,H,depth=5,side=653,holes=(),slots=()):
 w=W/2;t=1.6;F=11
 prof=[(-w-F,0),(-w,0),(-w+4,-H),(w-4,-H),(w,0),(w+F,0),(w+F,-t),(w-2,-t),(w-6,-H+t),(-w+6,-H+t),(-w+2,-t),(-w-F,-t)]
 vs=[];fs=[];N=len(prof);nr=40
 for j in range(nr+1):
  x=CX+side*(2*j/nr-1);z=zfun(x);y=top(x,z)-depth
  for dz,dy in prof:vs.append((x,y+dy,z+dz))
 for j in range(nr):
  for k in range(N):l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(nr*N,(nr+1)*N))])
 q=mesh(n,vs,fs,beam)
 for dx in holes:
  x=CX+dx;z=zfun(x);y=top(x,z)-depth-H
  cut(q,cyl('_actual_mount_bore',3.5,70,(x,y,z),zinc,N=64))
 for dx in slots:
  x=CX+dx;z=zfun(x);y=top(x,z)-depth-H
  cut(q,box('_pressed_service_slot',(x,y,z),(45,75,23),beam,4))
 return q
def header_z(x):return z_front((x-CX)/668)-50
def back_z(x):return z_rear((x-CX)/668)+52
# Header follows windshield upper boundary, kept behind its actual volume.
save('windshield-header',[cross_beam('roof.windshield_header.open_stamped_transverse_member',header_z,62,23,depth=9,side=649,holes=(-590,590),slots=(-350,0,350))])
# Four transverse normal-roof bows as individually inspectable parts.
for n,z,W,H,holes in [('brace-one',-1510,60,17,(-610,610)),('brace-two',-1940,62,19,(-610,610)),('brace-three',-2370,58,18,()),('brace-four',-2780,64,20,())]:
 save(n,[cross_beam('roof.'+n+'.open_hat_section',lambda x,z=z:z,W,H,depth=6,side=652,holes=holes,slots=(-410,0,410))])
save('back-opening-header',[cross_beam('roof.back_door_opening_upper_frame',back_z,60,28,depth=7,side=651,holes=(-602,602),slots=(-330,0,330))])
# Adhesive-backed felt on inner face, in clear spaces between the members.
def padpt(u,v):
 x=CX+(2*u-1)*420;z=mix(-1250,-1430,v);return x,top(x,z)-3.5,z
save('center-silencer',[sheet('roof.center_silencer.contoured_felt_pad',padpt,24,16,(0,-4,0),felt)])
save('small-silencer',[box('roof.reusable_sound_pad',(0,0,0),(49,4,34),felt,2)],(0,0,0))
plate=box('roof.noise_control_plate',(0,0,0),(62,2,42),beam,2)
for xx in (-20,20):cut(plate,cyl('_plate_bore',3,13,(xx,0,0),zinc))
save('noise-control-plate',[plate],(0,0,0))
save('bolt',[cyl('roof.bolt_shank',3,15,(0,-7.5,0),zinc),cyl('roof.bolt_washer',6,1.5,(0,.75,0),zinc),cyl('roof.bolt_head',5,3,(0,3,0),zinc,N=6)],(0,0,0))
(P/'body_roof_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_ROOF_ASSETS',len(pos))
