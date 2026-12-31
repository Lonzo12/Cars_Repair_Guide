"""Original approximate EXZ10 windshield/cowl models in the shared vehicle datum.
The former visual shell's windscreen silhouette is retained, not a factory scan."""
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
 shift=Vector(B(origin));root=bpy.data.objects.new('cowl.'+n,None);bpy.context.collection.objects.link(root)
 bpy.ops.object.select_all(action='DESELECT');root.select_set(True)
 for o in objs:o.matrix_world.translation-=shift;o.parent=root;o.select_set(True)
 bpy.context.view_layer.objects.active=root
 pos[n]=[round(x*S,9) for x in origin]
 bpy.ops.export_scene.gltf(filepath=str(OUT/('body-cowl-'+n+'.glb')),export_format='GLB',use_selection=True,export_apply=True,export_yup=True)
def wind(u,v):
 # Direct original procedural silhouette in body coordinates; +X legacy RH.
 t=2*u-1;y=.952+(.548*v)+.032*(1-t*t);x=-1.134+.704*v+.065*t*t-.033*sin(pi*v)*(1-t*t)
 z=t*(.798-.226*(y-.95)+.013*sin((y-.95)*5.7))
 return (-1000*z-103.45,1000*y-359.85,-1000*x-1434.6)
save('windshield',[sheet('windshield.curved_laminated_sheet',wind,64,40,(0,-3.0,-3.1),glass)])
# Separate glass dam follows perimeter on inner face, not a painted outline.
boundary=[wind(i/64,0) for i in range(64)]+[wind(1,i/40) for i in range(40)]+[wind(1-i/64,1) for i in range(64)]+[wind(0,1-i/40) for i in range(40)]
save('glass-dam',[tube('windshield.dam_closed_loop',[(x,y-8,z-8) for x,y,z in boundary],3.2,rubber,True)])
# Cowl top ahead of lower glass with a curved drained steel trough; shape
# follows lower glass edge. The open basin and folded flanges are real geometry.
def trough(u,v):
 x,y,z=wind(u,0)
 return (x,y-12-49*sin(pi*v)**2,z+12+153*v)
q=sheet('cowl.stamped_open_water_trough',trough,70,32,(0,-1.5,0),metal)
for u in (.035,.965):
 x,y,z=trough(u,.50);cut(q,cyl('_actual_drain',9,100,(x,y,z),zinc))
for u in (.18,.82):
 x,y,z=trough(u,.91);cut(q,box('_insert_square_passage',(x,y,z),(9.4,70,9.4),zinc))
for u,v,wx in [(.32,.40,72),(.68,.36,52)]:
 x,y,z=trough(u,v)
 for dx in (-wx/2+7,wx/2-7):cut(q,cyl('_cover_rivet_passage',2.8,70,(x+dx,y,z),zinc))
for u in (.24,.76):
 x,y,z=trough(u,.99);cut(q,cyl('_seal_clip_passage',4.2,70,(x,y,z),zinc))
x,y,z=trough(.55,.22)
a=Vector(trough(.5501,.22))-Vector(trough(.5499,.22));b=Vector(trough(.55,.2201))-Vector(trough(.55,.2199));normal=a.cross(b).normalized()
opening=cyl('_plug_bore',12.6,70,(x,y,z),zinc);opening.rotation_euler=Vector(B(normal)).to_track_quat('Z','Y').to_euler();cut(q,opening)
save('panel',[q])
# Side stampings taper to the lower corners; cover a distinct end portion.
for side,u0,u1 in [('rh',.004,.075),('lh',.925,.996)]:
 def side_fn(u,v):
  x,y,z=trough(u0+(u1-u0)*u,v)
  return (x,y+4+18*sin(pi*u)*sin(pi*v),z)
 q=sheet('cowl.side_'+side+'.pressed_cover',side_fn,14,26,(0,-1.5,0),metal)
 x,y,z=side_fn(.5,.63);cut(q,cyl('_side_mount',4,60,(x,y,z),zinc))
 save('panel-side-'+side,[q])
# Left/right moulded louvers with narrow actual air slots and round wiper-pivot
# pass-through, all within the open basin above the stamped lower surface.
for side,u0,u1 in [('rh',.075,.498),('lh',.502,.925)]:
 def grille(u,v):
  x,y,z=trough(u0+(u1-u0)*u,v);return (x,wind(u0+(u1-u0)*u,0)[1]-5+3*sin(pi*v),z)
 q=sheet('cowl.louver_'+side+'.curved_shell',grille,62,20,(0,-3,0),dark)
 for j in range(19):
  u=.06+j*.043
  x,y,z=grille(u,.55);cut(q,box('_air_slot',(x,y,z),(13,80,51),dark,2.5))
 x,y,z=grille(.87,.78);cut(q,cyl('_wiper_pivot_bore',10,60,(x,y,z),zinc))
 uu=(.18 if side=='rh' else .82);x,y,z=grille((uu-u0)/(u1-u0),.91);cut(q,cyl('_screw_passage',3.1,70,(x,y,z),zinc))
 uu=(.24 if side=='rh' else .76);x,y,z=grille((uu-u0)/(u1-u0),.99);cut(q,cyl('_clip_passage',4.2,70,(x,y,z),zinc))
 save('louver-'+side,[q])
 # Each screw mounting hole is similarly pierced in the forward extension.
# Removable small stamped heater inlet cover and access blank, with attachment.
for n,u,v,wx,wz in [('heater-cover',.32,.40,72,42),('access-cover',.68,.36,52,35)]:
 x,y,z=trough(u,v)
 def cover(a,b):
  # Match the concave panel instead of placing a flat plate through it.
  xx,yy,zz=trough(u+(a-.5)*wx/1590,v+(b-.5)*wz/153);return xx,yy+3.0,zz
 a=sheet(n+'.flanged_removable_plate',cover,18,18,(0,-1.5,0),metal)
 for dx in (-wx/2+7,wx/2-7):cut(a,cyl('_rivet_hole',2.8,30,(x+dx,y+4,z),zinc))
 save(n,[a])
# Long rubber strips along real curved cowl edges.
for n,v,yoff,r in [('hood-seal',1,15,6),('water-seal',.05,-8,4)]:
 points=[]
 for i in range(65):
  x,y,z=trough(i/64,v);points.append((x,y+yoff,z))
 save(n,[tube('cowl.'+n+'.continuous_elastomer',points,r,rubber)])
for n,width in [('glass-stopper-one',32),('glass-stopper-two',28)]:
 x,y,z=wind(.22 if n.endswith('one') else .78,0)
 a=box(n+'.mount_base',(x,y-17,z-14),(width,5,22),dark,1.5);b=box(n+'.raised_stop',(x,y-12,z-22),(width,7,5),dark,1)
 cut(a,cyl('_stopper_bore',3.1,20,(x,y-17,z-11),zinc))
 save(n,[a,b])
# Distinct actual hardware with centred local attachment origins.
save('screw',[cyl('screw.shank',2.35,12,(0,-6,0),zinc),cyl('screw.flange_head',5,2,(0,1,0),zinc,6)],(0,0,0))
q=box('resin_insert.square_body',(0,-4,0),(9,8,9),dark,1);cut(q,cyl('_insert_bore',2.45,18,(0,-4,0),zinc));save('insert',[q],(0,0,0))
save('rivet',[cyl('rivet.pin',2.35,11,(0,-5.5,0),zinc),cyl('rivet.flange',4.6,1.7,(0,0.85,0),zinc)],(0,0,0))
save('clip',[cyl('clip.crown',6,2.4,(0,1.2,0),dark),cyl('clip.barbed_stem',2.8,10,(0,-5,0),dark),cyl('clip.retention_ring',4,2,(0,-6,0),dark)],(0,0,0))
save('plug',[cyl('plug.flange',14.5,3,(0,1.5,0),rubber),cyl('plug.retention',12.4,5,(0,-2.5,0),rubber)],(0,0,0))
(P/'body_cowl_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_COWL_ASSETS',len(pos))
