"""EXZ10 front exterior: original hood, bolt-on fenders and liners.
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
 shift=Vector(B(origin));root=bpy.data.objects.new('hood.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:
  assert o.type=='MESH' and len(o.data.polygons)>0, ('empty export',n,o.name)
  o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-hood-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
from math import exp,sqrt
skin=material('Silver painted exterior sheet steel',(.51,.58,.63,1),.59,.34)
frame=material('Under-hood galvanized reinforcement',(.32,.37,.4,1),.65,.46)
liner=material('Moulded polyethylene wheel liner',(.04,.047,.055,1),.0,.78)
CX=-103.45
def mix(a,b,t):return a+(b-a)*t
def clamp(t):return max(0,min(1,t))
def smooth(t):t=clamp(t);return t*t*(3-2*t)
def hoodpt(t,v):
 # Front contour follows radiator frame; rear meets forward cowl seal,
 # not the original coarse visual bonnet's overlap with the new cowl.
 x=CX+t*(500+188*v+36*sin(pi*v))
 z=mix(568-38*t*t,-120-65*t*t,v)
 y=mix(421,608,smooth(v))+16*(1-t*t)+5*sin(pi*v)*(1-t*t)
 return x,y,z
def hood(u,v):return hoodpt(2*u-1,v)
q=sheet('hood.painted_crowned_outer_skin',hood,64,72,(0,-1.4,0),skin)
# Two real washer nozzle seats, based on repair manual p.168; positions are illustrative.
for t in (-.44,.44):
 x,y,z=hoodpt(t,.72);cut(q,box('_front_washer_nozzle_snap_aperture',(x,y,z),(10.5,40,13.4),zinc,1.1))
# Stamped underside is part of the hood assembly, not a duplicated service
# part. Individual open channels leave useful clearance above the existing
# engine, with genuine pierced holes and diagonal structure.
def inner_strip(name,fn,nu=16,nv=54):
 return sheet(name,fn,nu,nv,(0,-2.0,0),frame)
hood_inner=[]
for sg in (1,-1):
 def inner(u,v):
  t=sg*(.82+.09*u);x,y,z=hoodpt(t,.07+.86*v)
  return x,y-5.5-4*sin(pi*u),z
 hood_inner.append(inner_strip('hood.integral_outer_flanged_inner_'+str(sg),inner,9,48))
 # Recessed diagonal stiffeners meet the bonnet outer shell.
 def diag(u,v):
  t=sg*(.18+.39*v+.035*(2*u-1));x,y,z=hoodpt(t,.19+.55*v);return x,y-5-5*sin(pi*u),z
 hood_inner.append(inner_strip('hood.integral_diagonal_inner_'+str(sg),diag,10,36))
# Front and rear cross lips with actual openings, subordinate to the same hood.
for label,v0,v1 in [('front',.035,.105),('rear',.88,.97)]:
 def cross(u,v):
  x,y,z=hoodpt(1.80*u-.90,mix(v0,v1,v));return x,y-5-4*sin(pi*v),z
 a=inner_strip('hood.integral_'+label+'_inner_cross_member',cross,46,12)
 for t in (-.54,.54):
  x,y,z=hoodpt(t,(v0+v1)/2);cut(a,cyl('_inner_access_hole',8,70,(x,y,z),zinc))
 hood_inner.append(a)
# Integral underside attachment lands for the independently modelled
# hinges and striker. The outer painted skin remains unpierced.
for sg in (-1,1):
 hx=CX+sg*630
 m=box('hood.integral_hinge_mount_land_'+str(sg),(hx,589.5,-80),(54,2.0,42),frame,3)
 for dx in (-14,14):cut(m,cyl('_hinge_attachment_bore',4.7,24,(hx+dx,589.5,-80),zinc))
 hood_inner.append(m)
 # Return flanges connect the stamped land to the existing inner frame.
 for dx in (-24,24):
  hood_inner.append(box('hood.integral_hinge_mount_return_'+str(sg),(hx+dx,594.2,-80),(2,9.6,34),frame,1))
sm=box('hood.integral_striker_mount_land',(0,441.0,470),(68,1.5,34),frame,3)
hood_inner.append(sm)
for dx in (-30,30):hood_inner.append(box('hood.integral_striker_mount_return',(dx,443.8,470),(2,6.4,26),frame,1))
save('panel',[q,*hood_inner])
def side_width(y,z):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 return 842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
def v_by_z(z):return clamp((568-z)/688)
def top_y(z):return hoodpt(1,v_by_z(z))[1]-3
def low(y0,z):
 d=z-y0;r=351
 return max(95,CY+sqrt(max(0,r*r-d*d)) if abs(d)<r else 95)
CY=-68.4
for side,sg,cz in [('rh',1,-196.88),('lh',-1,-200.06)]:
 # Outer side skin, arch cut by parametric contour. Trailing edge follows new
 # lower hinge post; front lamp/bumper opening intentionally left independent.
 def sidept(u,v):
  z=mix(-615+310*v,505-18*v,u);y=mix(low(cz,z),top_y(z),v)
  return CX+sg*side_width(y,z),y,z
 a=sheet('fender.'+side+'.curved_outer_wheel_arch_skin',sidept,80,36,(-sg*1.35,0,0),skin)
 # Shoulder joins hood opening, with a flanged narrow bolting land.
 def shoulder(u,v):
  z=mix(-160,487,u);y=top_y(z);xo=side_width(y,z)
  t=1;xx,yy,zz=hoodpt(sg,v_by_z(z));xin=abs(xx-CX)+8
  # Gradual curved rolled shoulder, skin slightly below bonnet.
  x=CX+sg*mix(xo,xin,v);return x,y+7*sin(pi*v)-3*v,z
 b=sheet('fender.'+side+'.contoured_shoulder',shoulder,64,20,(0,-1.4,0),skin)
 for z in (-140,-55,85,230,408):
  u=(z+160)/647;x,y,zz=shoulder(u,.92);cut(b,cyl('_genuine_fender_attachment_bore',4.3,70,(x,y,zz),zinc))
 save('fender-'+side,[a,b])
 # Front wheel liner follows actual tyre radius, but has no pretend
 # steering/suspension geometry. Thicker moulded lip and clips separately.
 def linerpt(u,v):
  a=pi*(.07+.86*u);r=mix(325,315,v);x=CX+sg*mix(805,696,v)
  return (x,CY+r*sin(a),cz+r*cos(a))
 p=sheet('fender.'+side+'.moulded_curved_wheel_liner',linerpt,64,20,(0,-2.5,0),liner)
 for u in (.14,.36,.64,.86):
  x,y,z=linerpt(u,.08);aa=pi*(.07+.86*u);c=cyl('_liner_clip_bore',4.4,80,(x,y,z),zinc);c.rotation_euler=Vector(B((0,sin(aa),cos(aa)))).to_track_quat('Z','Y').to_euler();cut(p,c)
 save('liner-'+side,[p])
 # Narrow protector covers behind the wheel arch, separate flexible panel.
 def protect(u,v):
  z=mix(-543,-500,v);y=mix(126,274,u);return CX+sg*(810-12*v+2*sin(pi*u)),y,z
 q=sheet('fender.'+side+'.side_panel_protector',protect,14,10,(-sg*2,0,0),liner)
 for y in (151,248):cut(q,cyl('_protector_clip_bore',4.2,30,(CX+sg*805,y,-520),zinc,axis='Y'))
 save('protector-'+side,[q])
 # Rear fender mount brackets share one reference, independent RH/LH instances.
# Actual small formed mounting bracket (same service number both sides).
a=box('fender.bracket_flange',(0,0,0),(38,3,29),frame,2)
cut(a,cyl('_bracket_bore',4.5,25,(0,0,0),zinc))
b=box('fender.bracket_return',(0,-12,12),(38,24,3),frame,1);cut(b,cyl('_return_bore',4.5,18,(0,-10,12),zinc,axis='Z'))
save('rear-bracket',[a,b],(0,0,0))
# Small upper right fender-side plate, recess and actual bolt holes.
q=box('fender.rh.upper_side_plate',(0,0,0),(69,2.7,44),frame,3)
for x in (-23,23):cut(q,cyl('_upper_plate_bore',4.4,25,(x,0,0),zinc))
save('upper-side-plate',[q],(0,0,0))
# Small representative liner retaining bracket and independent push clip.
a=box('fender.liner_bracket',(0,0,0),(24,3,28),frame,2);cut(a,cyl('_bracket_bore',4.5,25,(0,0,0),zinc));save('liner-bracket',[a],(0,0,0))
save('liner-retainer',[cyl('liner.retainer_head',8,3,(0,1.5,0),liner),cyl('liner.retainer_stem',3.3,9,(0,-4.5,0),liner),cyl('liner.retainer_barb',4.1,2,(0,-5,0),liner)],(0,0,0))
save('liner-clip',[cyl('liner.clip_head',7,2,(0,1,0),liner),cyl('liner.clip_stem',3.6,10,(0,-5,0),liner)],(0,0,0))
# Screw-in height bumpers, and independent hood-hole plug.
save('hood-bumper',[cyl('hood.bump_elastomer_head',12,10,(0,5,0),rubber),cyl('hood.bump_threaded_stem',6,7,(0,-3.5,0),rubber)],(0,0,0))
save('hood-plug',[cyl('hood.plug_elastomer_flange',10,3,(0,1.5,0),rubber),cyl('hood.plug_stem',7.5,7,(0,-3.5,0),rubber)],(0,0,0))
# Refitted existing headlamp cover seals use the same approximate upper
# perimeter as the installed paired front lamp models. Keep the original
# instance origins exactly; the existing asset IDs remain canonical.
outline=[(-125,-73),(-137,-59),(-121,-20),(-97,23),(-52,57),(25,81),(102,92),(172,94),(190,78),(186,15),(175,-28),(150,-63),(100,-77),(10,-77),(-70,-77)]
def lamp_outline(t):
 j=int(t);u=t-j
 p0,p1,p2,p3=(Vector(outline[(j+k)%len(outline)]) for k in (-1,0,1,2))
 return .5*((2*p1)+(-p0+p2)*u+(2*p0-5*p1+4*p2-p3)*u*u+(-p0+3*p1-3*p2+p3)*u*u*u)
for side,sg,origin in [('rh',1,(200.325815,419.196531,533.910751)),('lh',-1,(-407.225817,419.196531,533.910751))]:
 pts=[]
 for j in range(55):
  t=2.9+4.15*j/54;q=lamp_outline(t);d=(lamp_outline(t+.01)-lamp_outline(t-.01)).normalized()
  x,y=q+3.9*Vector((-d.y,d.x));z=500+81.9-.085*max(q.x,0)+1.8*sin(2*pi*t/len(outline))
  pts.append((-103.45+sg*(600+x),335+y,z))
 save('headlamp-seal-'+side,[tube('hood.'+side+'.front_headlamp_weatherstrip',pts,2.6,rubber)],origin)
(P/'body_hood_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_HOOD_ASSETS',len(pos))
