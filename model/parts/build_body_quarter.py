"""Original EXZ10 rear quarter, wheelhouse and quarter-window visual models.
Educational geometry follows shared datum and catalog contours."""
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
 shift=Vector(B(origin));root=bpy.data.objects.new('quarter.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-quarter-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
from math import exp,sqrt
steel=material('Quarter pressed painted steel',(.51,.58,.63,1),.59,.35)
innersteel=material('Inner wheelhouse grey zinc steel',(.32,.37,.40,1),.67,.54)
glass=material('2.8 mm green tinted quarter glass',(.38,.65,.65,.35),.06,.19)
X0=-103.45;CY=-68.3;CZ=-2719.6
def mix(a,b,t):return a+(b-a)*t
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def belt(z):return 614.15+.018*(-z-1434.6)
def lower_width(y,z,sg):
 # Prior procedural form translated to the actual rear-wheel datum.
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
 # The cap is already modeled in the left rear quarter. Small local crown
 # places the outer metallic door just beyond the actual cap face.
 if sg<0:w+=21*exp(-((y-485)/120)**4-((z+2580)/120)**4)
 return w
def upper_width(y,z,sg):
 oldy=(y+359.85)/1000
 w=1000*(.798-.226*(oldy-.95)+.013*sin((oldy-.95)*5.7))+14
 return mix(lower_width(belt(z),z,sg),w,smooth((y-belt(z))/115))
def sx(y,z,sg,upper=False):return X0+sg*(upper_width(y,z,sg) if upper else lower_width(y,z,sg))
def low_edge(z):
 d=z-CZ;r=350
 arch=CY+sqrt(max(0,r*r-d*d)) if abs(d)<r else 100
 base=100+18*exp(-((z+2470)/80)**2)
 return max(base,arch)
def quarter_lower(u,v,sg):
 z=mix(-2470,-3397,u);y=mix(low_edge(z),belt(z),v);return sx(y,z,sg),y,z
def quarter_upper(u,v,sg):
 front=mix(-2470,-2550,v);rear=mix(-3397,-3115,v);z=mix(front,rear,u)
 y=mix(belt(z),1114,v);return sx(y,z,sg,True),y,z
# Window outline: trapezoidal fixed pane, taper matching prior side glass
# silhouette. Inner window hole is a genuine 3D opening, not a painted patch.
window_corners=[(662,-2662),(662,-3328),(1083,-3096),(1083,-2750)]
def rounded_polygon(corners,frac=.045,steps=8):
 pts=[]
 for j,p in enumerate(corners):
  a=corners[j-1];b=corners[(j+1)%len(corners)]
  q=(mix(p[0],a[0],frac),mix(p[1],a[1],frac));r=(mix(p[0],b[0],frac),mix(p[1],b[1],frac))
  for k in range(steps):
   t=k/(steps-1);pts.append(tuple((1-t)**2*q[i]+2*t*(1-t)*p[i]+t*t*r[i] for i in (0,1)))
 return pts
outerwin=rounded_polygon(window_corners)
def prism(n,outline,xlo,xhi,mat):
 vs=[(x,y,z) for x in (xlo,xhi) for y,z in outline];N=len(outline)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def pane_mesh(n,outline,sg,offset,thickness,mat):
 # Flat-ish curved glass bounded by rounded contour; radial mesh gives
 # smoothly varying lateral position and finite thickness.
 cy=sum(p[0] for p in outline)/len(outline);cz=sum(p[1] for p in outline)/len(outline)
 N=len(outline);R=12;vs=[];fs=[]
 for layer in (0,1):
  for j in range(1,R+1):
   for y0,z0 in outline:
    y=mix(cy,y0,j/R);z=mix(cz,z0,j/R);vs.append((sx(y,z,sg,True)+sg*(offset-layer*thickness),y,z))
  vs.append((sx(cy,cz,sg,True)+sg*(offset-layer*thickness),cy,cz))
 M=R*N+1
 for layer in (0,1):
  a=layer*M;center=a+R*N
  for i in range(N):fs.append((center,a+i,a+(i+1)%N))
  for k in range(R-1):
   for j in range(N):
    l=(j+1)%N;fs.append((a+k*N+j,a+k*N+l,a+(k+1)*N+l,a+(k+1)*N+j))
 for j in range(N):
  a=(R-1)*N+j;b=(R-1)*N+(j+1)%N;fs.append((a,b,b+M,a+M))
 return mesh(n,vs,fs,mat,True)
def inset(outline,factor):
 cy=sum(y for y,z in outline)/len(outline);cz=sum(z for y,z in outline)/len(outline)
 return [(mix(cy,y,factor),mix(cz,z,factor)) for y,z in outline]
# Centre rail recess: a genuine open aperture in the reconstructed quarter.
# The fuel filler aperture is below it, and the fixed window remains above.
def slide_rail_opening(low,sg):
 cut(low,box('_sliding_rail_recess',(X0+sg*790,580,-2860),(420,36,784),dark,0))
 for z in (-2530,-2730,-2930,-3130,-3230):
  c=cyl('_rail_protector_mount_bore',2.5,210,(X0+sg*790,603,z),zinc,32)
  c.rotation_euler.y=pi/2;cut(low,c)
import os
rail_only=os.environ.get('RAIL_ONLY')=='1'
old_positions=json.loads((P/'body_quarter_positions.json').read_text()) if rail_only else {}
for side,sg in [('rh',1),('lh',-1)]:
 low=sheet('quarter.'+side+'.curved_lower_arch_skin',lambda u,v:quarter_lower(u,v,sg),84,40,(-sg*1.4,0,0),steel)
 up=sheet('quarter.'+side+'.upper_window_frame',lambda u,v:quarter_upper(u,v,sg),80,42,(-sg*1.4,0,0),steel)
 cut(up,prism('_quarter_window_opening',outerwin,X0-1200,X0+1200,metal))
 if sg<0:
  cut(low,box('_fuel_door_aperture',(-930,485,-2580),(160,124,132),dark,12))
 slide_rail_opening(low,sg)
 save('panel-'+side,[low,up],[v*1000 for v in old_positions['panel-'+side]] if rail_only else None)
 if rail_only:continue
 # Separate outer wheelhouse arch shell, just inside outer quarter skin.
 def wheelhouse(u,v):
  a=pi*(.24+.76*u);x=X0+sg*mix(813,690,v);r=mix(348,342,v)
  return (x,CY+r*sin(a),CZ+r*cos(a))
 q=sheet('quarter.'+side+'.curved_outer_wheelhouse',wheelhouse,64,16,(0,-1.8,0),innersteel)
 # Real drainage/service apertures in lower forward/rear edges.
 for aa in (.05,.95):
  x,y,z=wheelhouse(aa,.45)
  cut(q,cyl('_wheelhouse_drain',5.5,65,(x,y,z),zinc,axis='Z'))
 save('wheelhouse-outer-'+side,[q])
 # Curved 2.8mm green glass (catalog option), separate adhesive dam.
 outline=inset(outerwin,.965)
 save('glass-'+side,[pane_mesh('quarter.'+side+'.green_glazing',outline,sg,-.5,2.8,glass)])
 dline=inset(outerwin,.975)
 save('glass-dam-'+side,[tube('quarter.'+side+'.closed_adhesive_dam',[(sx(y,z,sg,True)-sg*5.5,y,z) for y,z in dline],2.5,rubber,True)])
if rail_only:
 print('RAIL_RECESS_PANELS',len(pos));raise SystemExit
# Fuel filler door is a separate body-colour stamped closure, not the cap.
sg=-1
# Rounded rectangular panel, conforms to the local crown and real opening.
fueloutline=rounded_polygon([(426,-2642),(426,-2518),(544,-2518),(544,-2642)],.12)
# The skin mimics the quarter curvature at the cap location. No faux latch.
def door_mesh(outline):
 cy=sum(y for y,z in outline)/len(outline);cz=sum(z for y,z in outline)/len(outline);N=len(outline);R=8;vs=[];fs=[]
 for layer in (0,1):
  for j in range(1,R+1):
   for y0,z0 in outline:
    y=mix(cy,y0,j/R);z=mix(cz,z0,j/R);vs.append((sx(y,z,-1)-.8+layer*1.3,y,z))
  vs.append((sx(cy,cz,-1)-.8+layer*1.3,cy,cz))
 M=R*N+1
 for layer in (0,1):
  a=layer*M;center=a+R*N
  for i in range(N):fs.append((center,a+i,a+(i+1)%N))
  for k in range(R-1):
   for j in range(N):
    l=(j+1)%N;fs.append((a+k*N+j,a+k*N+l,a+(k+1)*N+l,a+(k+1)*N+j))
 for j in range(N):
  a=(R-1)*N+j;b=(R-1)*N+(j+1)%N;fs.append((a,b,b+M,a+M))
 return mesh('fuel_lid.curved_stamped_skin',vs,fs,steel,True)
q=door_mesh(fueloutline)
# Hinge leaf welded to the inner closure, represented without functional lock.
hinge=box('fuel_lid.integral_hinge_leaf',(-935,485,-2525),(4,42,13),innersteel,1.5)
for yy in (473,497):cut(hinge,cyl('_hinge_mount_bore',3.2,16,(-935,yy,-2525),zinc,axis='Z'))
save('fuel-lid',[q,hinge])
# Separate small spacer and lid stop; dimensions illustrative.
save('glass-spacer',[box('quarter.glazing_spacer',(0,0,0),(7,9,18),rubber,1.4)],(0,0,0))
save('fuel-lid-stopper',[cyl('fuel_lid.stopper_head',6,3,(0,1.5,0),rubber),cyl('fuel_lid.stopper_mount',3.5,6,(0,-3,0),rubber)],(0,0,0))
(P/'body_quarter_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_QUARTER_ASSETS',len(pos))
