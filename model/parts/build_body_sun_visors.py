"""Original EXZ10 standard roof visors with covered vanity mirrors and
fixed assist grips. Common-datum, educational, estimated dimensions."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_headlining.py').read_text().split("q=sheet('headlining")[0])
from mathutils import Matrix
from math import sqrt
vinyl=material('Fine grey padded vinyl',(.53,.54,.55,1),0,.83)
plastic=material('Light grey molded plastic',(.49,.50,.51,1),.02,.67)
covermat=material('Inset grey textured plastic',(.45,.46,.47,1),.02,.72)
mirror=material('Polished vanity mirror glass',(.83,.89,.93,1),.97,.055)
steel=material('Zinc-plated pivot and screw',(.51,.55,.59,1),.82,.34)
gasket=material('Dark gray felt liner',(.17,.18,.19,1),.02,.86)
instances=[]; assets={};probes=[]
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,-.10,0),visible=True):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-sun-visor-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex,visible)
def inst(n,asset,p,group,ex=(0,-.10,0),visible=True):
 instances.append(dict(id=n,asset=asset,p=[round(x,9) for x in p],r=[0,0,0],ex=list(ex),group=group,visible=visible))
def bevel(o,w):
 bpy.context.view_layer.objects.active=o
 mod=o.modifiers.new('Soft rolled perimeter','BEVEL');mod.width=w*.001;mod.segments=4
 bpy.ops.object.modifier_apply(modifier=mod.name)
def shape(n,poly,y0,y1,mat,r=0):
 vs=[(x,y,-v) for y in (y0,y1) for x,v in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 o=mesh(n,vs,fs,mat);
 if r:bevel(o,r)
 return o
def roundpoly(poly,r=6):
 # Smooth concave and convex outline corners by quadratic vertex arcs.
 out=[]
 for i,(x,z) in enumerate(poly):
  p=Vector((x,z));a=Vector(poly[i-1])-p;b=Vector(poly[(i+1)%len(poly)])-p
  da=min(r,a.length*.36);db=min(r,b.length*.36);a=p+a.normalized()*da;b=p+b.normalized()*db
  for k in range(7):
   t=k/6;v=(1-t)**2*a+2*(1-t)*t*p+t*t*b;out.append(tuple(v))
 return out
def cap(n,R,h,p,mat):
 return cyl(n,R,h,p,mat,N=64)
def xcyl(n,r,h,p,mat):
 o=cyl(n,r,h,p,mat,N=48);o.rotation_euler.y=pi/2;bpy.context.view_layer.update();return o
# Local visor coordinates: u inward from outer hinge, v rearwards, plane
# slopes up slightly towards center of the roof. Local original geometry is
# converted to common datum once; vehicle presentation reflects once later.
def mapobj(o,s,y0):
 M=Matrix(((-s,0,0,(CX+s*500)*.001),(0,1,0,1.155),(0,.0,1,y0*.001),(0,0,0,1)))
 # Blender x=u, y=v, z=local y. Tilt plane by 0.043 along u.
 M[2][0]=.043
 bpy.context.view_layer.update()
 W=M@o.matrix_world
 o.data.transform(W);o.matrix_world=Matrix.Identity(4)
 if W.to_3x3().determinant()<0:
  bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 o.data.update()
 return o
def ovalplate(n,p,dx,dz,h,mat):
 o=box(n,p,(dx,h,dz),mat,min(3,h*.28));return o
for side,s,ru in [('rh',1,'правого'),('lh',-1,'левого')]:
 x0=CX+s*500;z0=-1155;y0=inner_y(x0,z0)-23
 group='visors';ref='74310-46012-B1' if s==1 else '74320-46012-B1'
 prefix='visor-'+side+'-'
 # Asymmetric wing, rounded outer corner, reduced inner extension, actual
 # cutout for pivot at outer upper edge and support rod near the inner wing.
 outline=roundpoly([(-25,21),(-15,8),(-7,8),(-7,21),(20,21),(20,0),(278,0),(278,22),(313,22),(313,0),(380,0),(390,9),(390,40),(338,44),(320,62),(302,121),(283,137),(-14,137),(-29,123),(-29,41)],9)
 panel=shape(prefix+'padded_molded_asymmetric_wing',outline,-8.2,8.0,vinyl,2.7)
 # Actual cavity, not a plane painted as a mirror. Cutting from cabin side.
 bpy.context.view_layer.objects.active=panel
 mod=panel.modifiers.new('Triangulate pocket blank','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=mod.name)
 cut(panel,box('_mirror_cavity',(135,-6,-79),(158,20,89),vinyl,3))
 cut(panel,xcyl('_pivot_shaft_socket',4.8,46,(30,0,-14),steel))
 cut(panel,box('_retaining_pin_socket_clearance',(295.5,0,-10),(62,9.2,9.2),vinyl,.5))
 finish(prefix+'panel',[mapobj(panel,s,y0)],ref+' (панель в составе)',f'Панель {ru} солнцезащитного козырька',f'{side.upper()} padded sun visor panel',group,ex=(s*.11,-.19,.01))
 # Mirror frame fits cavity; cover and mirror are genuinely independent.
 frame=box(prefix+'rounded_vanity_mirror_frame',(135,-3.5,-79),(152,7.6,83),plastic,5)
 cut(frame,box('_open_mirror_aperture',(135,-3.5,-79),(138,20,69),plastic,4))
 finish(prefix+'mirror-frame',[mapobj(frame,s,y0)],'в составе '+ref,f'Рамка зеркала {ru} козырька',f'{side.upper()} vanity mirror frame',group,ex=(s*.07,-.14,-.03))
 glass=box(prefix+'polished_mirror_glass',(135,-0.1,-79),(135,2.2,66),mirror,.45)
 finish(prefix+'mirror-glass',[mapobj(glass,s,y0)],'в составе '+ref,f'Зеркало {ru} козырька',f'{side.upper()} vanity mirror glass',group,ex=(s*.05,-.10,-.07))
 lid=box(prefix+'rounded_mirror_lid',(135,-6.8,-79),(136,4.0,67),covermat,2)
 cut(lid,box('_finger_recess',(135,-8.8,-52),(37,2.7,12),covermat,1.1))
 finish(prefix+'mirror-cover',[mapobj(lid,s,y0)],'в составе '+ref,f'Крышка зеркала {ru} козырька',f'{side.upper()} vanity mirror cover',group,ex=(s*.05,-.24,-.13))
 # Retaining pin has actual round cross section across the open notch.
 pin=xcyl(prefix+'retaining_pin',3.1,47,(295.5,0,-10),steel)
 finish(prefix+'retaining-pin',[mapobj(pin,s,y0)],'в составе '+ref,f'Ось фиксации {ru} козырька',f'{side.upper()} visor keeper pin',group,ex=(s*.06,-.10,.04))
 # Roof pivot support plate, holes aligned to the two real headliner holes.
 hp=inner_y(x0,z0);yy=hp-5.3
 bracket=ovalplate(prefix+'roof_pivot_mount',(x0,yy,z0),27,37,5,plastic)
 for dz in (-12,12):cut(bracket,cap('_screw_through',3.55,25,(x0,yy,z0+dz),steel))
 # Cylindrical socket projects downward and has a central bore.
 neck=cap(prefix+'pivot_socket',6.9,6.8,(x0,yy-5.8,z0),plastic)
 cut(neck,cap('_pivot_socket_bore',4.65,22,(x0,yy-5.8,z0),steel))
 cut(bracket,cap('_pivot_center_bore',4.65,22,(x0,yy,z0),steel))
 finish(prefix+'pivot-mount',[bracket,neck],'в составе '+ref,f'Кронштейн оси {ru} козырька',f'{side.upper()} visor pivot mount',group,ex=(s*.1,-.06,.08))
 # Smooth L-shaped shaft in mount bore and panel bore. Kept below the liner.
 path=[(x0,yy+1,z0),(x0,yy-12.5,z0),(x0-s*1,y0+3,z0-6),(x0-s*5,y0+.043*5,z0-14),(x0-s*12,y0+.043*12,z0-14),(x0-s*41,y0+.043*41,z0-14)]
 shaft=tube(prefix+'bent_pivot_shaft',path,3.9,steel,N=32)
 finish(prefix+'pivot-shaft',[shaft],'в составе '+ref,f'Поворотная ось {ru} козырька',f'{side.upper()} bent visor pivot shaft',group,ex=(s*.1,-.11,.12))
 # Clip holder: upper screw socket and a real C-shaped retaining saddle.
 hx=x0-s*295;hz=z0-10;hy=inner_y(hx,z0)-4
 topbase=ovalplate(prefix+'holder_mount_flange',(hx,hy,z0),19,27,5,plastic)
 cut(topbase,cap('_holder_screw_bore',3.5,20,(hx,hy,z0),steel))
 # Screw tunnel passes vertically; stem is offset rearwards so screw has clearance.
 pin_y=y0+.043*295
 stem=box(prefix+'holder_offset_stem',(hx,(hy-2.6+pin_y+5)/2,hz-4),(13,hy-2.6-(pin_y+5),7),plastic,1)
 # Ring around X, slotted open on cabin underside.
 ring=xcyl(prefix+'open_snap_jaw',7.35,13,(hx,pin_y,hz),plastic)
 cut(ring,xcyl('_round_pin_opening',3.7,20,(hx,pin_y,hz),steel))
 cut(ring,box('_open_snap_slot',(hx,pin_y-6.1,hz),(24,8,6.0),plastic,.2))
 finish(prefix+'holder',[topbase,stem,ring],'74348-33030-B1',f'Держатель {ru} козырька',f'{side.upper()} slotted visor holder',group,ex=(s*.04,-.08,.15))
 for j,dz in enumerate((-12,12)):probes.append(dict(kind='pivot',name=prefix+'pivot-mount',p=[x0,yy,z0+dz]));inst(prefix+'pivot-screw-'+str(j+1),'visor-screw',[x0*.001,(yy-2.65)*.001,(z0+dz)*.001],group,(s*.08,-.12,.15),False)
 probes.append(dict(kind='holder',name=prefix+'holder',p=[hx,hy,z0]))
 inst(prefix+'holder-screw','visor-screw',[hx*.001,(hy-2.65)*.001,z0*.001],group,(s*.06,-.13,.15),False)
# Reusable screws: real head cross recess and helical thread, lengths are estimates.
def screw(n,ref,r,head,ln,ru,en):
 o=cap(n+'.pan_head',head,2.7,(0,-1.35,0),steel)
 for dims in ((head*1.35,1.7,1.2),(1.2,1.7,head*1.35)):cut(o,box('_cross_recess',(0,-2.7,0),dims,steel,.1))
 sh=cap(n+'.shank',r,ln,(0,ln/2,0),steel)
 vs=[];fs=[];N=176;turns=ln/1.5
 for k in range(N+1):
  t=k/N;a=2*pi*turns*t;y=.5+(ln-1)*t
  for dr,dy in [(0,-.36),(.45,0),(0,.36)]:vs.append(((r+dr)*cos(a),y+dy,(r+dr)*sin(a)))
 for k in range(N):
  for j in range(3):h=(j+1)%3;fs.append((3*k+j,3*k+h,3*(k+1)+h,3*(k+1)+j))
 fs.extend([(0,2,1),(3*N,3*N+1,3*N+2)])
 finish(n,[o,sh,mesh(n+'.helical_thread',vs,fs,steel,True)],ref,ru,en,origin=(0,0,0))
screw('visor-screw','90162-50022',2.25,4.7,10,'Крестовой винт крепления козырька','Visor mounting screw')
screw('grip-screw','90159-60319',2.65,5.3,15,'Крестовой винт потолочной ручки','Assist grip mounting screw')
# Three identical fixed U-shaped grips: separate cover at both ends, actual
# screw bores and open handhold. The photo of the genuine grip shows caps.
# 160mm screw centers; rounded arch with subtly flattened oval section.
def grip_path():
 pts=[]
 for j in range(81):
  t=j/80;z=-80+160*t;y=-11-33*sin(pi*t)**.75
  pts.append((0,y,z))
 return pts
# Using oval cross-section sweeping centerline aligned along longitudinal car axis.
def oval_sweep(n,pts,mat):
 vs=[];fs=[];N=40
 for i,p in enumerate(pts):
  p=Vector(p);t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
  side=Vector((1,0,0));up=t.cross(side).normalized()
  a=10.6+1.7*sin(pi*i/(len(pts)-1));b=10.1+1.4*sin(pi*i/(len(pts)-1))
  for j in range(N):theta=2*pi*j/N;vs.append(tuple(p+side*(a*cos(theta))+up*(b*sin(theta))))
 for i in range(len(pts)-1):
  for j in range(N):k=(j+1)%N;fs.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 return mesh(n,vs,fs,mat,True)
grip=oval_sweep('grip.continuous_rounded_handhold',grip_path(),plastic)
# Blend rounded pedestal shells into the swept handle before cutting out
# fastening recesses. One continuous molded mesh, not floating blocks.
def pedestal(z):
 prof=[(-21.5,3.0),(-21.1,8.0),(-19.1,12.4),(-15.0,15.0),(-9.0,15.5),(-3.3,14.9),(-.4,12.8),(-.35,1.0)]
 N=64;vs=[];fs=[]
 for y,r in prof:
  for k in range(N):
   a=2*pi*k/N;vs.append((r*cos(a),y,z+r*1.055*sin(a)))
 for j in range(len(prof)-1):
  for k in range(N):l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(prof)-1)*N,len(prof)*N))])
 return mesh('grip.rounded_integral_mount',vs,fs,plastic,True)
for z in (-80,80):
 boss=pedestal(z)
 bpy.context.view_layer.objects.active=grip;mod=grip.modifiers.new('Continuous molded transition','BOOLEAN');mod.object=boss;mod.operation='UNION';mod.solver='EXACT';bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(boss,do_unlink=True)
 cut(grip,cap('_actual_screw_bore',3.45,55,(0,-5,z),steel))
 cut(grip,box('_underneath_cover_recess',(0,-19,z),(21.0,14.2,26.0),plastic,2.6))
 cut(grip,cap('_screw_head_counterbore',5.9,15.8,(0,-14.1,z),steel))
obs=[grip]
finish('grip',obs,'74611-20030-B8 (корпус в составе)','Потолочная ручка с открытым хватом','Fixed assist grip with mounting bores',origin=(0,0,0))
lid=box('grip.rounded_fastener_cover',(0,-17.4,0),(19.1,3.1,23.2),covermat,2)
finish('grip-cover',[lid],'в составе 74611-20030-B8','Крышка винта потолочной ручки','Assist grip screw cover',origin=(0,0,0))
for n,s,z in [('front-lh',-1,-1510),('rear-lh',-1,-2390),('rear-rh',1,-2390)]:
 x=CX+s*552;y=min(inner_y(x,z+d) for d in (-80,80))-4.6
 inst('grip-'+n,'grip',[x*.001,y*.001,z*.001],'grips',(s*.08,-.12,0))
 for j,dz in enumerate((-80,80),1):
  inst('grip-cover-'+n+'-'+str(j),'grip-cover',[x*.001,y*.001,(z+dz)*.001],'grips',(s*.04,-.19,.03*(-1 if j==1 else 1)))
  inst('grip-screw-'+n+'-'+str(j),'grip-screw',[x*.001,(y-6.45)*.001,(z+dz)*.001],'grips',(s*.04,-.15,.03*(-1 if j==1 else 1)),False)
  probes.append(dict(kind='grip',name='grip-'+n,p=[x,y,z+dz]))
(P/'body_sun_visor_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,probes=probes),ensure_ascii=False,indent=2)+'\n')
print('VISOR_ASSETS',len(assets),'PHYSICAL',len(instances))
