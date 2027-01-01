"""EXZ10 facelift rear lamps: original illustrative meshes, not optical CAD.
The 2000 rear photographs have red stop/tail and two clear windows; the
middle T20 signal bulb is amber. Common legacy +X is vehicle RH."""
from pathlib import Path
import math,json,bpy,bmesh
from mathutils import Vector
from math import sin,cos,pi,sqrt
P=Path(__file__).resolve().parent
exec((P/'build_body_quarter.py').read_text().split('from math import exp,sqrt')[0])
black=material('Black lamp injection-moulded housing',(.025,.027,.031,1),.08,.43)
mask=material('Gloss black rear applique',(.019,.023,.026,1),.05,.24)
rubber=material('Black closed-cell lamp body gasket',(.02,.024,.027,1),0,.83)
chrome=material('Vacuum-metallized reflector',(.76,.79,.82,1),.84,.19)
red=material('Red optical plastic, unlit',(.72,.022,.024,.78),.04,.2)
clear=material('Clear prismatic optical plastic',(.87,.92,.96,.58),.03,.18)
amber=material('Amber T20 envelope',(.97,.40,.035,.72),.03,.24)
bulbglass=material('Clear bulb envelope',(.87,.92,.98,.3),.02,.17)
contact=material('Brass contacts',(.57,.34,.12,1),.83,.31)
filament=material('Tungsten coil',(.53,.47,.36,1),.7,.35)
steel=material('Galvanized rear quarter return',(.43,.48,.52,1),.64,.39)
zinc=material('Plated mounting steel',(.57,.62,.64,1),.8,.36)
CX=-103.45
def interp(y,points):
 for (a,b),(c,d) in zip(points,points[1:]):
  if y<=c:return b+(d-b)*max(0,min(1,(y-a)/(c-a)))
 return points[-1][1]
def wide(y):return interp(y,[(426,640),(466,678),(532,696),(630,703),(675,698),(840,666),(1000,630),(1100,600),(1168,575)])
def edge(y):return interp(y,[(421,-3410),(461,-3417),(560,-3415),(657,-3406),(840,-3306),(1020,-3204),(1165,-3128)])
# Narrow vertical surround between the door seam and rear-quarter glass.
# Depth increases towards the front of the vehicle. Contour is reconstructed.
def W(s,u,y,d):return (CX+s*(wide(y)+51+u),y,edge(y)+(u+43)*.24+d-76)
def ww(y):return 42-8*max(0,1-min(y-682,1108-y)/12)**2
cells=[('reverse',682,810,748,33,42),('turn',810,950,879,33,44),('stop',950,1108,1023,34,65)]
N=24
def rect(lo,hi):
 return [(ww(lo)*(-1+2*i/N),lo) for i in range(N)]+[(ww(lo+(hi-lo)*i/N),lo+(hi-lo)*i/N) for i in range(N)]+[(ww(hi)*(1-2*i/N),hi) for i in range(N)]+[(-ww(hi-(hi-lo)*i/N),hi-(hi-lo)*i/N) for i in range(N)]
def planar(op,cy,rx,ry):
 a=math.atan2((op[1]-cy)/ry,op[0]/rx)
 return (rx*cos(a),cy+ry*sin(a))
def perimeter():
 a=[]
 for j,(_,lo,hi,*_) in enumerate(cells):
  r=rect(lo,hi)
  if j==0:a+=r[:N]
  a+=r[N:2*N]
 a+=rect(cells[-1][1],cells[-1][2])[2*N:3*N]
 for _,lo,hi,*_ in reversed(cells):a+=rect(lo,hi)[3*N:]
 return a
def weld(o):
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
def plate(name,s,d0,d1,mat,front=True):
 # One manifold three-aperture panel; cell seams welded, no overlapping
 # wall faces at shared edges. Both the socket and lens holes are real.
 v=[];f=[]
 for c,(key,lo,hi,cy,rx,ry) in enumerate(cells):
  if not front:rx=ry=13.7
  outer=rect(lo,hi);inner=[planar(p,cy,rx,ry) for p in outer];K=len(outer);b=len(v)
  for d in (d0,d1):
   for ring in (outer,inner):v.extend(W(s,u,y,d) for u,y in ring)
  for i in range(K):
   j=(i+1)%K
   f.extend([(b+i,b+j,b+K+j,b+K+i),(b+2*K+i,b+3*K+i,b+3*K+j,b+2*K+j),
             (b+K+i,b+K+j,b+3*K+j,b+3*K+i)])
   if not (i<N and c>0 or 2*N<=i<3*N and c<2):
    f.append((b+i,b+2*K+i,b+2*K+j,b+j))
 o=mesh(name,v,f,mat,False);weld(o);return o
def loft(name,s,outline,profile,mat):
 # Swept closed elliptical/rectangular ring; profiles closer to center at
 # the back generate true hollow reflective cups rather than solid disks.
 v=[];f=[];K=len(outline)
 for fac,d,cy in profile:
  v.extend(W(s,u*fac,cy+(y-cy)*fac,d) for u,y in outline)
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(K):l=(i+1)%K;f.append((j*K+i,j*K+l,k*K+l,k*K+i))
 return mesh(name,v,f,mat,True)
def wall(name,s,outline,profile,mat):
 # Preserve the lengthwise shape; only inset laterally and at each end.
 v=[];f=[];K=len(outline)
 for inset,d in profile:
  v.extend(W(s,u*(1-inset/42),895+(y-895)*(1-inset/213),d) for u,y in outline)
 for j in range(len(profile)):
  k=(j+1)%len(profile)
  for i in range(K):l=(i+1)%K;f.append((j*K+i,j*K+l,k*K+l,k*K+i))
 return mesh(name,v,f,mat,True)
def ellipse(cy,rx,ry,n=96):return [(rx*cos(2*pi*i/n),cy+ry*sin(2*pi*i/n)) for i in range(n)]
def lens(name,s,cy,rx,ry,mat):
 # Convex thick polymer lens, faint concentric prismatic relief on
 # inner surface. Texture follows actual volume; optics not calculated.
 K=96;R=14;v=[];f=[]
 for layer in (0,1):
  for j in range(1,R+1):
   t=j/R
   for i in range(K):
    a=i*2*pi/K;d=-1.0-5.8*(1-t*t)+layer*1.7
    if layer:d+=.45*sin(j*pi*.75)*cos(a*24)*t
    v.append(W(s,rx*t*cos(a),cy+ry*t*sin(a),d))
  v.append(W(s,0,cy,-6.8+1.7*layer))
 M=R*K+1
 for b in (0,M):
  for i in range(K):l=(i+1)%K;f.append((b+R*K,b+i,b+l))
  for k in range(R-1):
   for i in range(K):
    l=(i+1)%K;a=b+k*K;f.append((a+i,a+l,a+K+l,a+K+i))
 for i in range(K):
  a=(R-1)*K+i;b=(R-1)*K+(i+1)%K;f.append((a,b,b+M,a+M))
 return mesh(name,v,f,mat,True)
def cup(name,s,cy,rx,ry):
 # Elliptical mouth with circular T20 opening. Actual wall finite.
 K=96;v=[];f=[]
 for t,d,extra in [(0,46,0),(.25,32,0),(.50,18,0),(.78,9,0),(1,5,0),(1,6.3,-1.1),(.78,10.3,-1.1),(.5,19.3,-1.1),(.25,33.3,-1.1),(0,47,-1.1)]:
  for i in range(K):
   a=2*pi*i/K;rrx=12.8+(rx-12.8)*t+extra;rry=12.8+(ry-12.8)*t+extra
   # tiny radial scallops at reflector wall, not a photometric surface
   scallop=.35*sin(a*24)*t*(1-t)
   v.append(W(s,(rrx+scallop)*cos(a),cy+(rry+scallop)*sin(a),d))
 for j in range(10):
  k=(j+1)%10
  for i in range(K):l=(i+1)%K;f.append((j*K+i,j*K+l,k*K+l,k*K+i))
 return mesh(name,v,f,chrome,True)
assets={};instances=[];pos={}
def finish(n,obs,ru,en,ref,origin=None):
 save(n,obs,origin);(OUT/('body-quarter-'+n+'.glb')).rename(OUT/('body-rear-lamp-'+n+'.glb'))
 assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(id,n,p,group,ex,visible=True,rot=(0,0,0)):
 instances.append(dict(id=id,asset=n,p=list(p),r=list(rot),ex=list(ex),group=group,visible=visible))
def component(s,side,kind,obs,ru,en,ref,ex,visible=True):
 n=kind+'-'+side;finish(n,obs,ru,en,ref);put(n,n,pos[n],side,ex,visible)
for side,s,label in [('rh',1,'Правый'),('lh',-1,'Левый')]:
 ref='81550-46020' if s>0 else '81560-46020'
 common=ref+' (в составе)'
 component(s,side,'case',[wall('rear_lamp.side_wall_'+side,s,perimeter(),[(0,3),(0,47),(2.4,47),(2.4,3)],black),plate('rear_lamp.backplate_'+side,s,47,50,black,False)],label+' корпус заднего фонаря с тремя гнёздами',side.upper()+' rear lamp housing',common,(0,0,.09))
 component(s,side,'bezel',[plate('rear_lamp.three_aperture_mask_'+side,s,-.9,2.5,mask,True)],label+' чёрный обод трёх секций',side.upper()+' black three-aperture rear lamp bezel',common,(0,0,-.075))
 component(s,side,'gasket',[wall('rear_lamp.body_seal_'+side,s,perimeter(),[(1,50.4),(1,54),(5,54),(5,50.4)],rubber)],label+' уплотнитель корпуса заднего фонаря',side.upper()+' rear combination lamp body gasket','81554-46010' if s>0 else 'В составе 81560-46020; отдельный номер не подтверждён',(0,0,.14))
 for key,lo,hi,cy,rx,ry in cells:
  title={'stop':'стоп-сигнала и габарита','turn':'поворотника','reverse':'заднего хода'}[key]
  component(s,side,key+'-lens',[lens('rear_lamp.'+key+'_optical_lens_'+side,s,cy,rx-.6,ry-.6,red if key=='stop' else clear)],label+' рассеиватель '+title,side.upper()+' '+key+' lens',common,(s*.055,0,-.18))
  component(s,side,key+'-reflector',[cup('rear_lamp.'+key+'_reflector_'+side,s,cy,rx-3,ry-3)],label+' отражатель '+title,side.upper()+' '+key+' reflector',common,(s*.025,0,-.12),True)
# T20 bulb body; local +Z passes towards vehicle front / socket.
def ringmesh(name,profiles,m,n=64):
 v=[];f=[]
 for rx,ry,z in profiles:
  v.extend((rx*cos(2*pi*j/n),ry*sin(2*pi*j/n),z) for j in range(n))
 for i in range(len(profiles)):
  k=(i+1)%len(profiles)
  for j in range(n):l=(j+1)%n;f.append((i*n+j,i*n+l,k*n+l,k*n+j))
 return mesh(name,v,f,m,True)
def bulb(kind,m,dual):
 obs=[ringmesh('T20.glass_envelope',[(4.8,4.8,5),(8.7,8.7,1),(10,10,-8),(9,9,-19),(5.4,5.4,-25),(1,1,-27),(.7,.7,-25),(4.5,4.5,-23),(8.1,8.1,-18),(9.1,9.1,-8),(7.9,7.9,0),(4.1,4.1,4)],m)]
 obs+=[box('T20.wedge_base',(0,0,9),(12,5.5,12),black,1)]
 # Rounded wire contacts on opposite faces; no bulb pinout claim.
 for sx in (-1,1):
  for sy in (-1,1) if dual else (sx,):
   obs.append(tube('T20.folded_contact',[(sx*3,sy*2.8,4),(sx*3,sy*3,12),(sx*2.6,sy*1.6,14)],.45,contact))
 for j in range(2 if dual else 1):
  x0=(j-.5)*4 if dual else 0
  for sx in (-1,1):obs.append(tube('T20.internal_support',[(sx*3,0,3),(x0+sx*2.4,0,-12-3*j)],.35,contact))
  obs.append(tube('T20.visible_coil',[(x0-2.4+4.8*i/48,.69*cos(i*2*pi/8),-12-3*j+.69*sin(i*2*pi/8)) for i in range(49)],.16,filament))
 return obs
for key,ru,en,ref,m,dual in [
 ('stop','Лампа T20 12 В 21/5 Вт стоп/габарит','T20 12V 21/5W stop-tail bulb','90981-13044',bulbglass,True),
 ('turn','Янтарная лампа T20 12 В 21 Вт поворота','T20 12V 21W amber rear signal bulb','90981-15011',amber,False),
 ('reverse','Лампа T20 12 В 21 Вт заднего хода','T20 12V 21W reverse bulb','90981-13043 / Stanley W7575',bulbglass,False)]:
 finish(key+'-bulb',bulb(key,m,dual),ru,en,ref,(0,0,0))
 # Side-specific sockets follow the curved body opening, with genuine
 # annular throat and receptacle; their geometry is educational.
 for side,sg in [('rh',1),('lh',-1)]:
  cy=next(q[3] for q in cells if q[0]==key)
  socket=ringmesh('T20.socket.open_ring',[(11.1,11.1,-4),(11.1,11.1,0),(16.8,16.8,0),(16.8,16.8,3),(12,12,3),(12,12,10),(8.7,8.7,10),(8.7,8.7,-4)],black)
  back=ringmesh('T20.socket.connector_base',[(11.8,8.2,10),(11.8,8.2,20.5),(9.1,5.8,20.5),(9.1,5.8,12),(8.7,5.6,12),(8.7,5.6,10)],black,n=48)
  ob=[socket,back]
  for x in (-10.7,10.7):ob.append(box('T20.socket.locking_tab',(x,0,1.5),(4.5,6,2),black,.5))
  for x in (-4,0,4) if dual else (-3.5,3.5):ob.append(box('T20.socket.contact',(x,0,18),(1.2,1.2,5),contact,.1))
  # Bake each shell into the same precise sloped bore coordinate.
  from mathutils import Matrix
  bpy.context.view_layer.update()
  for o in ob:
   o.data.transform(o.matrix_world);o.matrix_world=Matrix.Identity(4)
   for v in o.data.vertices:
    u,y,z=v.co.x*1000,v.co.z*1000,-v.co.y*1000
    v.co=B(W(sg,u,cy+y,50.5+z))
  n=key+'-socket-'+side
  finish(n,ob,('Правый' if sg>0 else 'Левый')+' патрон T20 '+{'stop':'стоп/габарита','turn':'поворота','reverse':'заднего хода'}[key],side.upper()+' rear '+key+' T20 twist socket','90075-60015 / 90075-60013 (вариант по VIN)')
  put(n,n,pos[n],side,(sg*.10,0,.20),False)
  put(key+'-bulb-'+side,key+'-bulb',[k/1000 for k in W(sg,0,cy,34)],side,(sg*.10,0,.13),True)
# Rear lamp body corner return and pierced mounting frame. These are new
# illustrative body stampings, bridging the existing quarter's rear edge
# to the lamp gasket without moving the canonical door or hinge.
from math import exp
def qwidth(y,z,s):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
 belt=614.15+.018*(-z-1434.6)
 oldb=(belt+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldb-.62)/.42)**2-9*exp(-((oldb-.547)/.032)**2)-12*exp(-((oldb-.264)/.036)**2)
 upper=1000*(.798-.226*(oldy-.95)+.013*sin((oldy-.95)*5.7))+14
 t=max(0,min(1,(y-belt)/115));return w+(upper-w)*t*t*(3-2*t)
def qedge(y,s):
 lo,hi=0.,1.
 for k in range(40):
  t=(lo+hi)/2;z=-3397+282*t;belt=614.15+.018*(-z-1434.6);yy=belt+(1114-belt)*t
  if yy<y:lo=t
  else:hi=t
 z=-3397+282*(lo+hi)/2
 return (CX+s*(qwidth(y,z,s)-3),y,z-1.3)
def solid_cutter(n,s,u,cy,r,lo,hi):
 N=48;v=[W(s,u+r*cos(2*pi*k/N),cy+r*sin(2*pi*k/N),d) for d in (lo,hi) for k in range(N)]
 f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(k,(k+1)%N,(k+1)%N+N,k+N) for k in range(N)]
 return mesh(n,v,f,metal)
def warped_ob(n,s,u,cy,d,prof,mat,nv=64):
 v=[];f=[]
 for rx,ry,z in prof:
  v.extend(W(s,u+rx*cos(2*pi*k/nv),cy+ry*sin(2*pi*k/nv),d+z) for k in range(nv))
 for j in range(len(prof)):
  k=(j+1)%len(prof)
  for i in range(nv):l=(i+1)%nv;f.append((j*nv+i,j*nv+l,k*nv+l,k*nv+i))
 return mesh(n,v,f,mat,True)
for side,s,label in [('rh',1,'Правый'),('lh',-1,'Левый')]:
 flange=wall('rear_lamp.pierced_body_mounting_frame_'+side,s,perimeter(),[(1,54.3),(1,56.5),(12,56.5),(12,54.3)],steel)
 # Two actual holes through the open return flange; not painted markers.
 for cy in (819,957):
  cut(flange,solid_cutter('_mounting_stud_hole',s,34,cy,3.4,48,63))
 # Outer folded corner extension follows the existing quarter end.
 def bridge(u,v):
  y=682+426*v;A=W(s,ww(y)-.7,y,56.6);C=qedge(y,s)
  return tuple((1-u)*a+u*c for a,c in zip(A,C))
 fold=sheet('rear_lamp.outer_quarter_return_'+side,bridge,22,100,(-s*1.1,0,0),steel,True)
 component(s,side,'support',[flange,fold],label+' задний угловой кронштейн фонаря с отверстиями',side.upper()+' rear lamp pierced quarter mounting return','в составе боковины; точный номер не подтверждён',(s*.07,0,.20))
 # Two individually inspectable fasteners per lamp. The stud is shown as
 # an independent constituent; specific factory stud size is illustrative.
 for j,cy in enumerate((819,957),1):
  n=f'stud-{j}-{side}'
  ob=solid_cutter('rear_lamp.solid_mounting_stud',s,34,cy,2.55,49.6,63.1)
  ob.data.materials.clear();ob.data.materials.append(zinc)
  finish(n,[ob],label+' крепёжная шпилька фонаря №'+str(j),side.upper()+' rear lamp mounting stud '+str(j),'в составе 81550/81560; размер оценочный')
  put(n,n,pos[n],side,(s*.10,0,.21),False)
  n=f'nut-{j}-{side}'
  ob=warped_ob('rear_lamp.hexagonal_through_nut',s,34,cy,56.8,[(5.2,5.2,0),(5.2,5.2,4.5),(4.7,4.7,5.2),(3.15,3.15,5.2),(3.15,3.15,0)],zinc,nv=6)
  finish(n,[ob],label+' гайка крепления фонаря №'+str(j),side.upper()+' rear lamp retaining nut '+str(j),'90179-05011 / 90178-A0005')
  put(n,n,pos[n],side,(s*.10,0,.26),False)
(P/'body_rear_lamps_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances),indent=2)+'\n')
print('REAR_LAMP_ASSETS',len(assets),'PHYSICAL',len(instances))
