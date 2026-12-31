"""EXZ10 front fascia, bumper and grille original educational geometry.
Educational geometry in shared vehicle datum; not factory CAD."""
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
 shift=Vector(B(origin));root=bpy.data.objects.new('fascia.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-fascia-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
from math import exp,sqrt
paint=material('Silver metallic painted bumper polymer',(.51,.58,.63,1),.38,.38)
stripe=material('Satin dark-grey bumper cover',(.19,.215,.235,1),.08,.59)
black=material('UV-stable black radiator grille',(.045,.052,.059,1),.03,.6)
chrome=material('Polished grille brightwork',(.68,.72,.75,1),.80,.22)
steel=material('Pressed bumper reinforcement grey steel',(.36,.40,.43,1),.76,.39)
plast=material('Bumper mounting nylon',(.055,.063,.07,1),.01,.76)
red=material('Deep red badge coating',(.43,.025,.036,1),.28,.33)
CX=-103.45
def mix(a,b,t):return a+(b-a)*t
def clamp(t):return max(0,min(1,t))
def sm(t):t=clamp(t);return t*t*(3-2*t)
def frontz(x):return 622-34*(abs(x)/740)**4
side_profile=[(740,frontz(740)),(772,561),(795,489),(812,400),(827,300),(831,215)]
def half(t):
 if t<=.70:
  x=740*t/.70;return Vector((x,frontz(x)))
 k=(t-.70)/.30*(len(side_profile)-1);j=min(len(side_profile)-2,int(k));u=k-j
 a,b,c,d=(Vector(side_profile[i]) for i in (max(0,j-1),j,j+1,min(len(side_profile)-1,j+2)))
 return .5*((2*b)+(-a+c)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u*u*u)
def arc(t):
 sg=-1 if t<.5 else 1;x,z=half(abs(2*t-1));return Vector((CX+sg*x,z))
def normal(t):
 d=(arc(min(1,t+.0001))-arc(max(0,t-.0001))).normalized()
 return Vector((-d.y,d.x))
def surf(n,kind,mat,nu=128,nv=30,thickness=3.0):
 def sample(u,v,l):
  a=arc(u);no=normal(u);rx=a.x-CX;t=abs(rx)
  if kind=='upper':
   y=mix(145,218,v)+4*(t/831)**3;off=2+5*sin(pi*v)
  elif kind=='lower':
   lo=-175+36*(t/831)**4;hi=143.2+4*(t/831)**3
   y=mix(lo,hi,v);off=-29*(1-v)**2+2*sin(pi*v)
  else:
   lo=219.7+4*(t/831)**3;hi=242+183*(1-sm((t-435)/37))
   y=mix(lo,hi,v);off=-.23*(y-219.7)+10*sm((t-760)/70)*v
  return (a.x+no.x*(off-l*thickness),y,a.y+no.y*(off-l*thickness))
 vs=[sample(i/nu,j/nv,l) for l in (0,1) for j in range(nv+1) for i in range(nu+1)]
 N=(nu+1)*(nv+1);fs=[]
 for j in range(nv):
  for i in range(nu):
   a=j*(nu+1)+i;b=a+nu+1
   fs.extend([(a,a+1,b+1),(a,b+1,b),(N+a,N+b+1,N+a+1),(N+a,N+b,N+b+1)])
 edge=list(range(nu+1))+[(j+1)*(nu+1)+nu for j in range(nv)]+[nv*(nu+1)+i for i in range(nu-1,-1,-1)]+[j*(nu+1) for j in range(nv-1,0,-1)]
 for j,a in enumerate(edge):b=edge[(j+1)%len(edge)];fs.append((a,b,b+N,a+N))
 o=mesh(n,vs,fs,mat,True)
 bm=bmesh.new();bm.from_mesh(o.data);assert all(e.is_manifold for e in bm.edges);bm.free()
 return o
def profile_cutter(n,poly,z0,z1,mat):
 vs=[(CX+x,y,z) for z in (z0,z1) for x,y in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,(j+1)%N+N,j+N) for j in range(N)]
 return mesh(n,vs,fs,mat)
def smooth_poly(poly,n=10):
 # Convex corner rounds, no overshoot around long grille edges.
 pts=[Vector(p) for p in poly];out=[]
 for j,b in enumerate(pts):
  aa=pts[(j-1)%len(pts)]-b;cc=pts[(j+1)%len(pts)]-b
  a=b+aa.normalized()*min(12,.22*aa.length);c=b+cc.normalized()*min(12,.22*cc.length)
  for i in range(n):
   t=i/(n-1);out.append(tuple((1-t)**2*a+2*t*(1-t)*b+t*t*c))
 return out
def bore_z(o,x,y,z,r):cut(o,cyl('_true_bore',r,85,(x,y,z),zinc,axis='Z'))
def bore_y(o,x,y,z,r):cut(o,cyl('_true_bore',r,60,(x,y,z),zinc))
# Outer band with real side tongues engaging the separate slot retainers.
q=surf('bumper.upper_satin_contoured_cover','upper',stripe)
upper=[q]
from mathutils.bvhtree import BVHTree
bv=BVHTree.FromPolygons([q.matrix_world@v.co for v in q.data.vertices],[tuple(f.vertices) for f in q.data.polygons])
for side,sg in [('rh',1),('lh',-1)]:
 for zz in (370,401,432):
  hit,*_=bv.ray_cast(Vector(B((CX,193,zz))),Vector((sg,0,0)),1.2)
  assert hit is not None,('side cover tongue seat',side,zz)
  xx=hit.x*1000+sg*.6;start=hit.x*1000-sg*6.0;centre=(start+xx)/2
  upper.append(box('bumper.upper_integral_side_tongue_'+side,(centre,193,zz),(abs(xx-start),5,10),stripe,1))
for x in (-460,0,460):
 a=box('bumper.upper_integral_mount_tab',(CX+x,216.5,frontz(x)-17),(24,3.0,34),stripe,2)
 bore_y(a,CX+x,216.5,frontz(x)-17,4.2);upper.append(a)
save('upper-cover',upper)
q=surf('bumper.lower_painted_skin','lower',paint)
for label,y,height,w in [('upper',90,66,685),('lower',-37,76,725)]:
 c=box('_'+label+'_intake',(CX,y,605),(w,height,220),dark,13)
 cut(q,c)
 assert len(q.data.polygons)>3500 and q.dimensions.x>1.50,('destructive intake boolean',label)
for x in (-113,113):bore_z(q,CX+x,28,610,3.3)
lower=[q]
for x in (-510,510):
 z=frontz(x)-47;a=box('bumper.lower_integral_attachment_tab',(CX+x,-155,z),(34,3,40),paint,2)
 bore_y(a,CX+x,-155,z,5.4);lower.append(a)
save('lower-cover',lower)
grille_poly=smooth_poly([(-426,405),(-414,413),(414,413),(426,405),(405,354),(379,311),(348,292),(-348,292),(-379,311),(-405,354)],12)
q=surf('grille.painted_front_valance_with_opening','valance',paint,nv=40)
cut(q,profile_cutter('_real_grille_aperture',grille_poly,500,720,dark))
assert len(q.data.polygons)>4000 and q.dimensions.x>1.50,('invalid valance',len(q.data.polygons))
for dx in (-560,560):bore_z(q,CX+dx,237,frontz(dx)-.23*(237-219.7),3.1)
valance=[q]
for dx in (-320,320):
 z=frontz(dx)-.23*(277-219.7)
 valance.append(cyl('valance.integral_rear_retaining_stud',2.5,10,(CX+dx,277,z-7.5),plast,axis='Z'))
for dx in (-250,250):
 z=frontz(dx)-.23*(284.5-219.7)-12
 shelf=box('valance.integral_cushion_shelf',(CX+dx,284.5,z),(22,2.5,20),paint,2)
 bore_y(shelf,CX+dx,284.5,z,5.1);valance.append(shelf)
save('valance',valance)
def gz(x,y):return frontz(x)-.23*(y-219.7)
cy=354
def contour(scale):return [(x*scale,cy+(y-cy)*scale) for x,y in grille_poly]
def grill_ring(name,profiles,mat):
 vs=[];fs=[];N=len(grille_poly)
 for scale,depth in profiles:vs += [(CX+x,y,gz(x,y)+depth) for x,y in contour(scale)]
 for i in range(len(profiles)):
  j=(i+1)%len(profiles)
  for k in range(N):l=(k+1)%N;fs.append((i*N+k,i*N+l,j*N+l,j*N+k))
 return mesh(name,vs,fs,mat,True)
grp=[grill_ring('grille.integral_black_perimeter',[(.945,-5),(.945,-13),(.897,-13),(.897,-5)],black),grill_ring('grille.integral_bright_outer_edge',[(.943,0.1),(.943,-4.8),(.920,-4.8),(.920,.1)],chrome)]
def span(y):
 p=contour(.908);xs=[]
 for i,(x0,y0) in enumerate(p):
  x1,y1=p[(i+1)%len(p)]
  if (y0<=y<y1) or (y1<=y<y0):xs.append(x0+(x1-x0)*(y-y0)/(y1-y0))
 return min(xs),max(xs)
def slat(n,y,w,h,depth,mat,front=-4.5):
 x0,x1=w;v=[]
 for j in range(65):
  x=mix(x0,x1,j/64);z=gz(x,y)+front
  v.extend([(CX+x,y-h/2,z),(CX+x,y+h/2,z),(CX+x,y+h/2,z-depth),(CX+x,y-h/2,z-depth)])
 f=[(0,1,2,3),(256,259,258,257)]
 for j in range(64):
  for k in range(4):f.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 return mesh(n,v,f,mat,True)
for y in (318,342,366,390):
 w=span(y);grp.append(slat('grille.integral_open_horizontal_louver',y,w,5.5,12,black))
 grp.append(slat('grille.integral_bright_louver_edge',y,w,1.8,1.1,chrome,-3.9))
for x in (-175,175):
 z=gz(x,354)-15;grp.append(box('grille.integral_rear_rib',(CX+x,354,z),(5,102,7),black,1))
badge_y=358
q=box('grille.integral_badge_mount',(CX,badge_y,gz(0,badge_y)-6),(36,39,6),black,3)
for dx in (-10,10):bore_z(q,CX+dx,badge_y,gz(0,badge_y)-6,2.4)
grp.append(q)
for dx in (-370,370):
 zz=gz(dx,416)-15
 tab=box('grille.integral_pierced_upper_mount_tab',(CX+dx,416,zz),(22,2.5,16),black,2)
 bore_y(tab,CX+dx,416,zz,3.1);grp.append(tab)
 neck=box('grille.integral_upper_tab_neck',(CX+dx,411.5,zz),(12,8,6),black,1);bore_y(neck,CX+dx,411.5,zz,3.2);grp.append(neck)
save('grille',grp)
z=gz(0,badge_y)+5.5
badge_poly=[(-16,badge_y+19),(16,badge_y+19),(15,badge_y-5),(8,badge_y-16),(0,badge_y-20),(-8,badge_y-16),(-15,badge_y-5)]
a=profile_cutter('emblem.shield_back',badge_poly,z-2,z+1,chrome)
small=[(x*.80,badge_y+(y-badge_y)*.82) for x,y in badge_poly]
b=profile_cutter('emblem.inset_dark_red_field',small,z+1.1,z+2.1,red)
r=tube('emblem.raised_stylized_R',[(CX-6,badge_y-10,z+2.6),(CX-6,badge_y+10,z+2.6),(CX+3,badge_y+10,z+2.6),(CX+7,badge_y+6,z+2.6),(CX+3,badge_y+1,z+2.6),(CX-6,badge_y+1,z+2.6),(CX+8,badge_y-10,z+2.6)],1.6,chrome,N=12)
pegs=[cyl('emblem.retention_peg',1.8,14,(CX+dx,badge_y,z-8.5),plast,axis='Z') for dx in (-10,10)]
save('grille-emblem',[a,b,r,*pegs])
for n,yy,x0,x1 in [('grille-protector-upper',428,-395,395),('grille-protector-lower',289,-333,333)]:
 pts=[(CX+x,yy,gz(x,425)-1 if yy==428 else gz(x,yy)+3.2) for x in [mix(x0,x1,j/75) for j in range(76)]]
 save(n,[tube(n+'.elastomer_edge_protector',pts,2.5,rubber,N=14)])
p=cyl('grille.cushion_flange',7.5,3,(0,1.5,0),rubber);cut(p,cyl('_cushion_real_bore',2.7,15,(0,0,0),zinc))
q=cyl('grille.cushion_stem',4.8,5,(0,-2.7,0),rubber);cut(q,cyl('_cushion_real_bore',2.7,15,(0,0,0),zinc));save('grille-cushion',[p,q],(0,0,0))
# Original open reinforcement C-section. No structural or crash simulation.
def beam_center_z(x):return 582-20*(abs(x-CX)/710)**3
prof=[(-42,-5),(-42,10),(42,10),(42,-5),(38.5,-5),(38.5,6.5),(-38.5,6.5),(-38.5,-5)]
v=[];f=[];N=len(prof)
for i in range(73):
 x=mix(CX-710,CX+710,i/72);z=beam_center_z(x);v.extend([(x,-8+y,z+zz) for y,zz in prof])
for j in range(72):
 for k in range(N):l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
f.extend([tuple(reversed(range(N))),tuple(range(72*N,73*N))])
beam=mesh('bumper.reinforcement_open_pressed_C_section',v,f,steel,False)
for x in (-490,443):
 for y in (-25,9):bore_z(beam,x,y,beam_center_z(x)+10,5.6)
save('reinforcement',[beam])
for side,x in [('lh',-490),('rh',443)]:
 a=box('bumper.'+side+'.arm_rear_mount_plate',(x,-13.5,557),(96,84,3.6),steel,3)
 for dx in (-27,27):
  for yy in (-40,13):bore_z(a,x+dx,yy,557,6.4)
 arm=[]
 for dx in (-13,13):
  rear=558.5;end=beam_center_z(x)+1.2
  arm.append(box('bumper.'+side+'.arm_folded_side_wall',(x+dx,-8,(rear+end)/2),(3,46,end-rear),steel,1))
 c=box('bumper.'+side+'.arm_front_plate',(x,-8,beam_center_z(x)+2.7),(45,53,3),steel,2)
 for yy in (-25,9):bore_z(c,x,yy,beam_center_z(x)+2.7,5.6)
 save('arm-'+side,[a,*arm,c])
for side,sg in [('rh',1),('lh',-1)]:
 z=401
 def inner(y,zz):
  hit,*_=bv.ray_cast(Vector(B((CX,y,zz))),Vector((sg,0,0)),1.2)
  assert hit is not None,('side retainer',side,y,zz)
  return hit.x*1000-sg*.8
 def panel(u,v):
  yy=mix(182,204,v);zz=mix(z-54,z+54,u);return (inner(yy,zz),yy,zz)
 p=sheet('bumper.'+side+'.moulded_side_retainer',panel,54,12,(-sg*3.3,0,0),plast,True)
 for zz in (z-31,z,z+31):
  xx=inner(193,zz);cut(p,box('_side_retainer_slot',(xx,193,zz),(25,8,14),dark,1))
 rr=[p]
 for zz in (z-42,z+42):
  xx=inner(207,zz)-sg*1.65
  def tabpt(u,v):
   yy=mix(200,214,v);zzz=mix(zz-9,zz+9,u);return (inner(yy,zzz),yy,zzz)
  b=sheet('bumper.'+side+'.retainer_integral_tab',tabpt,14,10,(-sg*3.3,0,0),plast,True)
  c=cyl('_retainer_tab_bore',2.7,16,(xx,207,zz),zinc);c.rotation_euler.y=pi/2;cut(b,c);rr.append(b)
 save('side-support-'+side,rr)
 x=CX+sg*510;z=frontz(510)-47;bx=430 if sg>0 else -470
 p=box('bumper.'+side+'.lower_stay_front',(x,-160,z),(32,4,24),steel,2);bore_y(p,x,-160,z,5.2)
 stations=[(x,-160,z-9),(x,-163,z-24),(bx,-164,507),(bx,-148.5,493)]
 v=[(xx+dx,yy+dy,zz) for xx,yy,zz in stations for dx,dy in [(-10,-1.5),(10,-1.5),(10,1.5),(-10,1.5)]]
 f=[(0,1,2,3),(12,15,14,13)]
 for j in range(3):
  for k in range(4):f.append((j*4+k,j*4+(k+1)%4,(j+1)*4+(k+1)%4,(j+1)*4+k))
 arm=mesh('bumper.'+side+'.stay_folded_web',v,f,steel,False);cut(arm,cyl('_rear_stay_bolt_head_clearance',9.2,30,(bx,-151,493),zinc))
 foot=box('bumper.'+side+'.stay_rear_foot',(bx,-148.5,493),(30,4,21),steel,2);bore_y(foot,bx,-148.5,493,5.2)
 save('stay-'+side,[p,arm,foot])
# License bracket without a fabricated registration number.
base=box('bumper.licence_mount_frame',(CX,54,628),(300,130,6),black,5)
cut(base,box('_open_plate_frame',(CX,54,628),(274,104,30),dark,3))
tabs=[]
for x in (-113,113):
 q=box('bumper.licence_mount_integral_tab',(CX+x,28,625),(24,15,5),black,2);bore_z(q,CX+x,28,625,3.3);tabs.append(q)
 tabs.append(box('bumper.licence_mount_integral_neck',(CX+x,7,625),(12,30,4),black,1))
save('licence-bracket',[base,*tabs])
def bolt(n,r,length,R,axis='Z'):
 if axis=='Z':
  return [cyl(n+'.shank',r,length,(0,0,-length/2),zinc,axis='Z'),cyl(n+'.washer',R+1.5,1.3,(0,0,.65),zinc,axis='Z'),cyl(n+'.hex_head',R,4,(0,0,3.5),zinc,N=6,axis='Z')]
 return [cyl(n+'.shank',r,length,(0,-length/2,0),zinc),cyl(n+'.washer',R+1.5,1.3,(0,.65,0),zinc),cyl(n+'.hex_head',R,4,(0,3.5,0),zinc,N=6)]
save('arm-bolt',bolt('bumper.arm_mount_bolt',5.4,12,9.0),(0,0,0))
save('beam-bolt',bolt('bumper.reinforcement_bolt',4.8,13,7.4),(0,0,0))
save('stay-bolt',bolt('bumper.stay_bolt',4.5,12,7,'Y'),(0,0,0))
save('licence-screw',bolt('bumper.licence_frame_screw',2.9,18,4.6),(0,0,0))
save('grille-screw',bolt('grille.fixing_screw',2.7,5.5,4.7,'Y'),(0,0,0))
p=cyl('bumper.clip_split_stem',3.8,9,(0,-4.5,0),plast);cut(p,box('_split_slot',(0,-5.5,0),(1.3,9,10),dark))
save('push-clip',[p,cyl('bumper.clip_top_flange',9,2,(0,1,0),plast),cyl('bumper.clip_push_pin',2.4,6,(0,-1,0),plast)],(0,0,0))
p=cyl('grille.garnish_clip_stem',2.7,8,(0,0,-4),plast,axis='Z');cut(p,box('_split_slot',(0,0,-5),(1.2,8,8),dark))
save('grille-clip',[p,cyl('grille.clip_flange',6.1,2,(0,0,1),plast,axis='Z')],(0,0,0))
n=cyl('grille.cap_nut_hex',6.2,6,(0,0,-3),zinc,N=6,axis='Z');cut(n,cyl('_nut_bore',2.9,7,(0,0,-3),dark,axis='Z'));save('grille-cap-nut',[n,cyl('grille.nut_closed_cap',5.3,1.1,(0,0,-6.3),zinc,axis='Z')],(0,0,0))
(P/'body_fascia_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_FASCIA_ASSETS',len(pos))
