"""Original approximate EXZ10 dash/firewall stamping and insulator.
The mounting interfaces refer to existing teaching models, not factory CAD."""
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
 shift=Vector(B(origin));root=bpy.data.objects.new('dash.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-dash-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
from math import exp,sqrt
from mathutils import Matrix,Euler
# Common vehicle datum (+X legacy RH) follows the already-modelled floor,
# brake booster and steering column. Unsurveyed stamped form is illustrative.
metal.name='Galvanized stamped dash steel';felt=material('Moulded dark felt dash insulation',(.075,.085,.09,1),0,.94)
def smoothstep(a):a=max(0,min(1,a));return a*a*(3-2*a)
def base_height(x):
 # Meet the front floor toe at z=-620, including central tunnel crown.
 q=x+103.45
 return 174+38*exp(-(q/130)**8)+max(0,(abs(q)-625)/85)*25
def top_params(x):
 t=max(-1,min(1,-(x+103.45)/790))
 return 592.15+32*(1-t*t)-25, -300.6-65*t*t+6
def z_field(x,y):
 # A vertical middle mounting band, lower toe transition and swept upper flange.
 h,z=top_params(x)
 b=base_height(x)
 z0=-631.0+10.2*(1-smoothstep((y-b)/65))
 z0+=(z+631)*smoothstep((y-520)/(h-520))
 # Broad pressed reinforcement recesses only outside known attachment band.
 for xc,yc,amp,wx,wy in [(-560,345,-12,90,75),(-300,335,-14,65,80),(-65,300,-10,75,70),(115,390,-9,55,55)]:
  z0+=amp*exp(-((x-xc)/wx)**8-((y-yc)/wy)**8)
 return z0
def panelpt(u,v):
 # Side edges remain free for the pillars, no pretend complete welded body.
 t=2*u-1;x=-103.45+t*(700+35*v)
 b=base_height(x);h,z=top_params(x);y=b+2.6+(h-b-2.6)*v
 return x,y,z_field(x,y)
def hole_z(o,x,y,r,depth=150):
 cut(o,cyl('_pierced_passage',r,depth,(x,y,z_field(x,y)),zinc,N=72,axis='Z'))
def rot_cyl(n,r,h,p,d):
 o=cyl(n,r,h,p,zinc,N=72);o.rotation_euler=Vector(B(d)).to_track_quat('Z','Y').to_euler();return o
# Booster mounting plane: front of sheet at -631, rear -632.7 mm.
q=sheet('dash.stamped_panel',panelpt,128,64,(0,0,-1.7),metal)
# Accelerator cable and two mounting fasteners.
for x,y,r in [(430,380,23.5),(393,343,4.8),(393,417,4.8),(467,343,4.8),(467,417,4.8),(560,344,4),(560,376,4),(560,399,15.5),(-445,390,15.5),(-220,415,15.5),(-610,310,9),(-72,415,13)]:
 hole_z(q,x,y,r)
# Dedicated representative hood release cable and bracket passages.
for x,y,r in [(600,470,8.6),(580,440,2.9),(614,440,2.9)]:hole_z(q,x,y,r)
# Actual illustrative rear washer hose pass-through near LH firewall edge.
hole_z(q,-735,400,6.6)
# Actual two insulating-panel fastener passages; later trim will use same holes.
for x,y in [(-650,445),(85,440)]:hole_z(q,x,y,3.2)
# Angled steering shaft tunnel. Three.js XYZ Euler converted to a common
# world rotation. Cover's native +Y points rearward along the intermediate shaft.
rx,ry,rz=(-.895342626,0,-.584599718)
R=Matrix.Rotation(rx,3,'X')@Matrix.Rotation(ry,3,'Y')@Matrix.Rotation(rz,3,'Z')
d=R@Vector((0,1,0));e1=R@Vector((1,0,0));e2=R@Vector((0,0,1))
cover=Vector((380.7,343.42,-701.86))
front=cover+d*((-631-cover.z)/d.z)
# Front entry lies in the flat band, and shaft bore continues to the ring.
cut(q,cyl('_steering_tunnel_entry',32,80,front,zinc,N=96,axis='Z'))
end=cover-3.7*d
# Flared hollow stamped tunnel. Shape the entry in the flat plane, gently
# transition to oblique ring. Both inner and outer surfaces have real thickness.
profiles=[]
for center,a,b,rad in [(front+Vector((0,0,.3)),Vector((1,0,0)),Vector((0,1,0)),34),(front.lerp(end,.22),e1,e2,31),(front.lerp(end,.62),e1,e2,25),(end,e1,e2,21.5)]:
 profiles.append((center,a,b,rad))
vs=[];N=96
for inner in (False,True):
 for centre,a,b,r in profiles:
  r-=1.5 if inner else 0
  vs.extend([tuple(centre+r*(cos(2*pi*j/N)*a+sin(2*pi*j/N)*b)) for j in range(N)])
fs=[];M=len(profiles)*N
for k in range(len(profiles)-1):
 for j in range(N):
  l=(j+1)%N;a=k*N+j;b=k*N+l;c=(k+1)*N+l;dd=(k+1)*N+j
  fs.extend([(a,b,c,dd),(M+a,M+dd,M+c,M+b)])
for k in (0,len(profiles)-1):
 for j in range(N):
  a=k*N+j;b=k*N+(j+1)%N;fs.append((a,b,b+M,a+M))
tunnel=mesh('dash.integral_hollow_steering_tunnel',vs,fs,metal,True)
# End flange with same four bolt locations as existing steel cover.
def ring(n,centre,r0,r1,h,axis,a,b,mat):
 vs=[]
 for rad,z in [(r1,-h/2),(r1,h/2),(r0,h/2),(r0,-h/2)]:
  vs.extend([tuple(centre+z*axis+rad*(cos(2*pi*j/N)*a+sin(2*pi*j/N)*b)) for j in range(N)])
 fs=[(k*N+j,k*N+(j+1)%N,((k+1)%4)*N+(j+1)%N,((k+1)%4)*N+j) for k in range(4) for j in range(N)]
 return mesh(n,vs,fs,mat,True)
flange=ring('dash.integral_tunnel_end_flange',end-0.85*d,18,35.3,1.5,d,e1,e2,metal)
for a,b in [(26,0),(-26,0),(0,26),(0,-26)]:cut(flange,rot_cyl('_steering_cover_stud_hole',5.1,30,end+a*e1+b*e2,d))
save('panel',[q,tunnel,flange])
# Insulation, true contoured thickness, removed around drive-side pedal,
# steering and parking cable interfaces rather than overlapping those fittings.
def insulationpt(u,v):
 x=-103.45+(2*u-1)*660
 y0=base_height(x)+18;yt,z=top_params(x);y=y0+(yt-y0-36)*v
 return x,y,z_field(x,y)-4.8
q=sheet('dash.moulded_sound_absorber',insulationpt,102,48,(0,0,-6.0),felt)
# Relief windows are not linked to structural openings outside this educational model.
for x,y,w,h in [(430,405,150,232),(560,376,90,134),(326,295,114,120),(380,345,100,102),(270,408,92,123)]:
 cut(q,box('_mount_relief',(x,y,-642),(w,h,420),dark,8))
for x,y,r in [(-445,390,22.0),(-220,415,16.5),(-610,310,10),(-72,415,14),(-650,445,4),(85,440,4),(600,470,8.8),(580,440,3.3),(614,440,3.3)]:
 hole_z(q,x,y,r)
hole_z(q,-735,400,9.4)
save('insulator',[q])
# Separate moulded plugs, lip and stem with observable insertion seat.
for n,r in [('plate-plug',15),('instrument-plug',8.5),('service-plug',12.5)]:
 a=cyl(n+'.front_flange',r+4.5,2.6,(0,1.3,0),rubber)
 b=cyl(n+'.captive_stem',r,5,(0,-2.5,0),rubber)
 c=cyl(n+'.retention_lip',r+.35,1.2,(0,-3.3,0),rubber)
 save(n,[a,b,c],(0,0,0))
save('insulator-screw',[cyl('dash.screw.shank',2.6,14,(0,-7,0),zinc),cyl('dash.screw.washer',5.8,1.5,(0,.75,0),zinc),cyl('dash.screw.head',4.8,3,(0,3,0),zinc,N=6)],(0,0,0))
(P/'body_dash_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_DASH_ASSETS',len(pos))
