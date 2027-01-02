"""EXZ10 original educational side-body outer stampings. The silhouette
is estimated from catalog and prior vehicle datum; not crash or fitment CAD."""
import bpy,bmesh,math,json,os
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
 shift=Vector(B(origin));root=bpy.data.objects.new('side-body.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 if not os.environ.get('BODY_SIDE_ONLY') or n in os.environ['BODY_SIDE_ONLY'].split(','):
  bpy.ops.export_scene.gltf(filepath=str(OUT/('body-side-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
# Common width is centered on the established body datum x=-103.45.
steel=material('Outer body pressed steel',(.46,.52,.55,1),.7,.37)
def wind(u,v):
 t=2*u-1;y=.952+.548*v+.032*(1-t*t);x=-1.134+.704*v+.065*t*t-.033*sin(pi*v)*(1-t*t)
 z=t*(.798-.226*(y-.95)+.013*sin((y-.95)*5.7))
 return (-1000*z-103.45,1000*y-359.85,-1000*x-1434.6)
def station(x,y,z,side):
 return (-103.45+side*x,y,z)
def channel(n,stations,side,mat=steel):
 # stations (common position, width measured within the side plane, depth).
 # Continuous bent open hat-section with return flanges and actual sheet wall.
 # Cross-section's depth is the vehicle width direction, not a solid block.
 vs=[];fs=[]
 for k,(p,w,dep) in enumerate(stations):
  pa=Vector(stations[max(0,k-1)][0]);pb=Vector(stations[min(len(stations)-1,k+1)][0]);d=pb-pa
  e=Vector((side,0,0));b=Vector((0,d.z,-d.y)).normalized()
  h=w/2
  # Outer face, rolled corners, return flange inward, open inner channel.
  base=[(-dep,-h-8),(-dep,-h),(-5,-h+5),(0,-h+11),(0,h-11),(-5,h-5),(-dep,h),(-dep,h+8)]
  normals=[]
  for aa,bb in zip(base,base[1:]):
   u=Vector((bb[0]-aa[0],bb[1]-aa[1]));normals.append(Vector((-u.y,u.x)).normalized())
  inner=[]
  for i,(x,y) in enumerate(base):
   norm=normals[0] if i==0 else normals[-1] if i==len(base)-1 else (normals[i-1]+normals[i]).normalized()
   amount=1.8 if i in (0,len(base)-1) else 1.8/max(.5,norm.dot(normals[i]))
   inner.append((x+amount*norm.x,y+amount*norm.y))
  prof=base+list(reversed(inner))
  vs.extend([tuple(Vector(p)+a*e+c*b) for a,c in prof])
 N=16
 for i in range(len(stations)-1):
  for j in range(N):l=(j+1)%N;fs.append((i*N+j,i*N+l,(i+1)*N+l,(i+1)*N+j))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(stations)-1)*N,len(stations)*N))])
 return mesh(n,vs,fs,mat)
def cyl_x(n,r,h,p):
 o=cyl(n,r,h,p,zinc,N=64);o.rotation_euler.y=pi/2;return o
for suffix,sg in [('rh',1),('lh',-1)]:
 # Factory diagram gives approximate outer rocker replacement span 1816 mm.
 # Lower edge turns around the rear door opening; interior sill exists already.
 s=[(station(814,y,z,sg),w,dep) for y,z,w,dep in [(153,-640,111,21),(154,-730,115,24),(152,-1000,112,24),(154,-1350,112,24),(158,-1500,114,24),(170,-1800,109,24),(179,-2100,102,24),(189,-2350,102,24),(203,-2456,83,20)]]
 q=channel('outer_rocker.'+suffix+'.folded_skin',s,sg)
 for z,y in [(-900,115),(-1450,121),(-2020,135),(-2320,157)]:cut(q,cyl_x('_rocker_weeping_opening',6,100,station(810,y,z,sg)))
 save('rocker-'+suffix,[q])
 # Front outer post lower extension and raked upper windshield frame are one
 # stamped part in the diagram. The upper path follows existing actual glass.
 st=[(station(814,226,-650,sg),105,23),(station(821,300,-630,sg),115,24),(station(822,415,-585,sg),116,25),(station(822,530,-480,sg),99,25)]
 for j in range(9):
  u=0 if sg==1 else 1;v=j/8;x,y,z=wind(u,v)
  x+=sg*35;st.append(((x,y+2,z-22),68-12*v,25))
 q=channel('front_outer_pillar.'+suffix+'.formed_hinge_post_and_screen_rail',st,sg)
 for yy,zz in [(320,-630),(430,-578),(490,-522)]:cut(q,cyl_x('_hinge_post_service_aperture',7.2,180,station(820,yy,zz,sg)))
 for yy,zz in [(308,-626),(332,-614),(418,-581),(442,-569),(362,-607),(388,-594)]:cut(q,cyl_x('_door_hinge_and_check_mount_bore',4.5,180,station(820,yy,zz,sg)))
 save('a-pillar-'+suffix,[q])
 # Center pillar is a tapering structural post between front and slide door.
 st=[(station(x,y,z,sg),w,d) for x,y,z,w,d in [(814,235,-1500,125,24),(814,280,-1500,115,25),(805,415,-1510,104,25),(798,580,-1518,100,25),(774,745,-1528,94,24),(736,930,-1541,85,23),(704,1040,-1550,76,20),(691,1116,-1550,68,18)]]
 q=channel('center_outer_pillar.'+suffix+'.open_pressed_post',st,sg)
 for x,y,z,r in [(814,300,-1500,8),(805,415,-1510,6),(798,580,-1518,8),(774,745,-1528,6),(736,930,-1541,7)]:cut(q,cyl_x('_pillar_mount_hole',r,140,station(x,y,z,sg)))
 # Educational visual mounting apertures for the separate shoulder
 # height-adjuster rail; locations follow the existing approximate post,
 # not measured or approved installation points.
 for yy,xx in [(830,756.54),(980,721.45)]:
  cut(q,cyl_x('_shoulder_height_rail_bore',6.1,100,station(xx,yy,-1541.5,sg)))
 # Separate striker fasteners on the front return face.
 for yy in (440,480):
  zz=-1463.6-.071*(yy-460)
  bore=cyl('_striker_mount_bore',4.35,24,station(790,yy,zz,sg),zinc,64)
  axis=Vector((sg*sin(.245),-cos(.071)*cos(.245),sin(.071)*cos(.245)))
  bore.rotation_mode='QUATERNION';bore.rotation_quaternion=Vector((0,0,1)).rotation_difference(axis.normalized())
  cut(q,bore)
 save('b-pillar-'+suffix,[q])
 # Roof outer longitudinal rail, supported at A/B until rear quarter added.
 st=[(station(x,y,z,sg),w,d) for x,y,z,w,d in [(702,1139,-1126,42,22),(696,1142,-1190,45,24),(695,1144,-1450,48,24),(695,1144,-1700,49,24),(695,1144,-2100,47,24),(694,1143,-2450,48,24),(693,1141,-2810,45,23),(690,1138,-3090,43,20)]]
 q=channel('roof_side_outer.'+suffix+'.open_formed_rail',st,sg)
 for z in (-1230,-1830,-2380,-2870):cut(q,cyl_x('_rail_service_aperture',5.5,130,station(698,1144,z,sg)))
 save('roof-rail-'+suffix,[q])
(P/'body_side_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_SIDE_ASSETS',len(pos))
