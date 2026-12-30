"""Original visual Bowden cables and independent hardware, Toyota Raum EXZ10.
Run Blender in background: blender -b --python model/parts/build_control_cables.py.
No use of copied CAD or factory dimensions.
"""
import bpy, bmesh, math, os, sys
from mathutils import Vector
from pathlib import Path
from math import sin,cos,pi
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from cable_routes import ROUTES,JACKET_RANGE
OUT=P.parent.parent/'public'/'parts'/'raum-5efe';S=.001
bpy.ops.wm.read_factory_settings(use_empty=True)
def mm(v):return tuple(x*S for x in v)
# input locations use native glTF frame (X lateral, Y up, Z forward).
def xyz(v):return Vector((v[0],-v[2],v[1]))
def mat(n,c,metal,rough):
 m=bpy.data.materials.new(n);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
rub=mat('EPDM outer jacket',(.031,.037,.044),.02,.72)
nylon=mat('Low friction inner liner',(.19,.2,.23),.02,.45)
steel=mat('Zinc coated spring steel',(.53,.57,.61),.76,.32)
wire=mat('Twisted steel control wire',(.35,.39,.45),.9,.3)
paint=mat('Black coated stamped steel',(.08,.09,.105),.68,.44)
silver=mat('Aluminised heat protection',(.66,.68,.7),.76,.48)
def mesh(n,vs,fs,m,smooth=True):
 me=bpy.data.meshes.new(n);me.from_pydata([mm(v) for v in vs],[],fs);me.update();bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free()
 o=bpy.data.objects.new(n,me);bpy.context.collection.objects.link(o);me.materials.append(m)
 for f in me.polygons:f.use_smooth=smooth
 return o
def block(n,loc,size,m,rounding=0):
 bpy.ops.mesh.primitive_cube_add(size=1,location=mm(loc));o=bpy.context.object;o.name=n;o.dimensions=mm(size);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.data.materials.append(m)
 if rounding:
  b=o.modifiers.new('Rounded stamped edges','BEVEL');b.width=rounding*S;b.segments=3;bpy.ops.object.modifier_apply(modifier=b.name)
 return o
def cyl(n,r,h,loc,m,nv=64,axis=(0,0,1)):
 bpy.ops.mesh.primitive_cylinder_add(vertices=nv,radius=r*S,depth=h*S,location=mm(loc));o=bpy.context.object;o.name=n;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler();o.data.materials.append(m);return o
def cut(o,c):
 bpy.context.view_layer.objects.active=o;b=o.modifiers.new('Real cutout','BOOLEAN');b.object=c;b.operation='DIFFERENCE';b.solver='EXACT';bpy.ops.object.modifier_apply(modifier=b.name);bpy.data.objects.remove(c,do_unlink=True)
def save(n,objs):
 bpy.ops.object.select_all(action='DESELECT'); root=bpy.data.objects.new('control_cables.'+n,None);bpy.context.collection.objects.link(root);root.select_set(True)
 for o in objs:o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 if not os.environ.get('CABLE_ONLY') or n in os.environ['CABLE_ONLY'].split(','):bpy.ops.export_scene.gltf(filepath=str(OUT/('control-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def smooth(pts):
 # Centripetal-ish Catmull–Rom with uniform interpolation samples at <= 10 mm.
 p=[Vector(v) for v in pts];out=[]
 for i in range(len(p)-1):
  a=p[max(0,i-1)];b=p[i];c=p[i+1];d=p[min(len(p)-1,i+2)];n=max(6,math.ceil((c-b).length/8))
  for j in range(n):
   t=j/n;out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t))
 return out+[p[-1]]
def sweep(n,pts,outer,inner,m,N=20):
 # Transport local frame without introducing an artificial twist.
 pts=[Vector(p) for p in pts];vs=[];fs=[];axis=None
 for i,p in enumerate(pts):
  t=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
  if axis is None:axis=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized()
  else:axis=(axis-axis.dot(t)*t).normalized()
  v=t.cross(axis).normalized()
  for r in (outer,inner):
   for k in range(N):vs.append(tuple(p+r*(cos(k*2*pi/N)*axis+sin(k*2*pi/N)*v)))
 for i in range(len(pts)-1):
  for k in range(N):
   z=(k+1)%N;a=i*2*N;b=(i+1)*2*N
   fs.append((a+k,a+z,b+z,b+k));fs.append((a+N+k,b+N+k,b+N+z,a+N+z))
 for i in (0,len(pts)-1):
  a=i*2*N
  for k in range(N):z=(k+1)%N;fs.append((a+k,a+N+k,a+N+z,a+z))
 return mesh(n,vs,fs,m)
def ferrule(n,p,t,r,l,m):
 p=Vector(p);t=Vector(t).normalized()
 return sweep(n,[p-t*l/2,p+t*l/2],r,r-1.25,m,32)
for name,coords in ROUTES.items():
 pts=[xyz(p) for p in coords];core=smooth(pts);start,end=JACKET_RANGE[name];first=next(i for i,p in enumerate(core) if (p-pts[start]).length<1e-4);last=next(i for i,p in enumerate(core) if (p-pts[end]).length<1e-4);j=core[first:last+1];r=3.4 if name=='accelerator' else 4.3
 ja=sweep(name+'.outer_sheath',j,r,1.8,rub)
 a=(j[1]-j[0]).normalized();b=(j[-1]-j[-2]).normalized()
 ends=[ferrule(name+'.swaged_front_ferrule',j[0]+a*7,a,r+2,18,steel),ferrule(name+'.swaged_rear_ferrule',j[-1]-b*7,b,r+2,18,steel)]
 save(name+'-sheath',[ja,*ends])
 # steel strand core, small inner lumen visual only; terminal stoppers integral to core
 c=sweep(name+'.steel_core',core,1.35,.10,wire,16)
 for idx,t in [(0,(core[1]-core[0]).normalized()),(-1,(core[-1]-core[-2]).normalized())]:
  p=core[idx];ends=[]
  # barrel oriented approximately perpendicular to pull direction; distinct integral terminal
  perp=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized()
  rterm=3.0 if name=='parking-one' else 2.1 if name=='accelerator' else 3.4
  if name=='parking-one' and idx==0:perp=Vector((1,0,0))
  if (name=='accelerator' or name=='parking-one') and idx==-1:perp=Vector((0,0,1))
  ends.append(cyl(name+'.crimped_barrel_'+str(idx),rterm,4 if name=='accelerator' and idx==-1 else 8 if name=='parking-one' and idx==-1 else 7 if name=='accelerator' else 10,p,steel,48,perp))
  if idx==0:front=ends[0]
  else:rear=ends[0]
 save(name+'-core',[c,front,rear])

# The following hardware profiles are inferred from the exploded EPC and
# typical stamped cable retainers; no exact shape or dimensions are implied.
def ring_z(n,r,inner,h,m,loc=(0,0,0)):
 p=Vector(loc);return sweep(n,[p-Vector((0,0,h/2)),p+Vector((0,0,h/2))],r,inner,m,64)
def bolt(n,r,length):
 return [cyl(n+'.shank',r,length,(0,0,-length/2),steel),cyl(n+'.hex_head',r*1.78,r*1.25,(0,0,r*.625),steel,6),cyl(n+'.integrated_washer',r*2.03,1.2,(0,0,-.6),steel)]
def nut(n,inner,outer,h):
 o=cyl(n+'.hex_body',outer,h,(0,0,0),steel,6);cut(o,cyl('_open_nut_bore',inner,h+2,(0,0,0),steel));return [o]
def mounting_clip(n,r,skin,width,tab,m):
 # Curved strap with two base tabs; longitudinal axis Blender Z.
 vs=[];fs=[];steps=72
 for k in range(steps+1):
  a=math.radians(-55+290*k/steps)
  for rr,z in [(r,-width/2),(r+skin,-width/2),(r+skin,width/2),(r,width/2)]:vs.append((rr*cos(a),rr*sin(a),z))
 for k in range(steps):
  for x in range(4):fs.append((4*k+x,4*k+(x+1)%4,4*(k+1)+(x+1)%4,4*(k+1)+x))
 fs.extend([(0,1,2,3),(steps*4+3,steps*4+2,steps*4+1,steps*4)])
 a=mesh(n+'.open_spring_retainer',vs,fs,m)
 b=block(n+'.integral_mounting_ear',(0,-r-tab/2,0),(width+2,tab,skin),m,.65)
 cut(b,cyl('_mount_hole',3.3,skin+4,(0,-r-tab/2,0),steel))
 return [a,b]
# Eye-ended intermediate lever with actual through bores.
lever=block('parking.intermediate_lever.pressed_link',(0,0,0),(26,75,3.0),paint,3)
for y,r in [(-27,4.15),(0,5.1),(27,4.15)]:cut(lever,cyl('_lever_opening',r,9,(0,y,0),steel))
save('parking-intermediate-lever',[lever])
w=block('parking.equalizer.stamped_crossbeam',(0,0,0),(57,19,3),steel,2.5)
for x in (-20,20):
 cut(w,block('_cable_terminal_slot',(x,7,0),(7,15,8),steel,1))
cut(w,cyl('_equalizer_central_rod_opening',4.2,9,(0,0,0),steel))
save('parking-equalizer',[w])
support=block('parking.cable_support.base',(0,0,0),(64,31,3.2),paint,2)
for x in (-25,25):cut(support,cyl('_support_mount_hole',3.4,9,(x,0,0),steel))
wall=block('parking.cable_support.integral_upright',(0,13.5,12),(64,3,24),paint,2)
for x in (-20,20):cut(wall,cyl('_cable_end_opening',7.3,9,(x,13.5,12),steel,axis=(0,1,0)))
save('parking-support',[support,wall])
save('parking-clip-one',mounting_clip('parking.clamp_no1',4.6,1.3,14,15,steel))
save('parking-clip-two',mounting_clip('parking.clamp_no2',5.1,1.6,17,19,paint))
save('parking-polymer-clip',mounting_clip('parking.polymer_retainer',4.7,2.4,13,12,nylon))
hpath=smooth([xyz(p) for p in ROUTES['parking-two']]);hpath=[p for p in hpath if -350<p.x<-250]
save('parking-heat-sleeve',[sweep('parking.cable_heat_insulation.formed_open_sleeve',hpath,7.5,4.9,silver,32)])
save('parking-swivel-nut',nut('parking.adjustment_swivel_nut',4.05,7.4,6.4))
save('parking-clip-bolt',bolt('parking.cable_bracket_bolt',3,14))
save('parking-eye-spacer',[ring_z('parking.control_link_spacer',7.6,4.1,5.0,steel)])
save('parking-pin',[cyl('parking.intermediate_link.pin',4,24,(0,0,0),steel),cyl('parking.pin_head',7,2,(0,0,13),steel)])
# Two E-rings, standalone, omitting exact factory slot geometry.
for n,r in [('parking-clevis-clip',3.1),('parking-e-ring',4.1)]:
 q=ring_z(n+'.spring_ring',r+2,r,1,steel);cut(q,block('_radial_open_slot',(0,r+1,0),(r*1.5,r+3,3),steel));save(n,[q])
save('accelerator-clamp',mounting_clip('accelerator.control_cable_clamp',3.6,1.25,13,20,steel))
