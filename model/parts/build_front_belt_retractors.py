"""Static, externally visible EXZ10 front belt retractor reconstruction.
Based on EPC 710567 and matching removed-part photographs. No operational
locking mechanism, pyrotechnic internals, deployment or repair information.
Dimensions and packaging are visual estimates, not measured CAD.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(h.replace("'body-seat-cushion-'","'body-front-belt-retractor-'"))
gold=mat('Yellow zinc stamped retractor bracket',(.48,.43,.24),.73,.42)
bright=mat('Silver galvanized steel',(.52,.57,.60),.77,.38)
black=mat('Black finished seat belt reel edge',(.055,.065,.074),.14,.78)
belt=mat('Black woven safety belt webbing',(.055,.063,.074),.015,.94)
ivory=mat('Ivory polymer side guard',(.65,.65,.58),.012,.76)
grey=mat('Opaque gray external housing',(.25,.28,.28),.26,.63)
orange=mat('Muted orange external identification band',(.68,.36,.09),.03,.70)
yellow=mat('Yellow opaque electrical connector body',(.83,.61,.105),.01,.72)
dark=mat('Dark connector body and harness exterior',(.055,.065,.07),.015,.82)
# Original tiny repeating woven texture; not a downloaded photograph.
img=bpy.data.images.new('Original black woven webbing repeat',64,64,alpha=True);rng=random.Random(147);px=[]
for j in range(64):
 for i in range(64):
  w=.135+.025*(1 if (i%4<2)==(j%4<2) else -1)+.008*sin(2*pi*i/8)+rng.uniform(-.008,.008)
  px.extend((w*.94,w,w*1.07,1))
img.pixels.foreach_set(px);img.pack();nodes=belt.node_tree.nodes;tex=nodes.new('ShaderNodeTexImage');tex.image=img;tex.extension='REPEAT';belt.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
XM=779;YM=357.5;ZM=-1505.5
def ip(y,rows):
 for (a,x),(b,z) in zip(rows,rows[1:]):
  if y<=b:return x+(z-x)*(y-a)/(b-a)
 return rows[-1][1]
def xb(y):return ip(y+YM,[(280,814),(415,805),(580,798)])-XM
def revolve(n,ax,prof,m,close=True,N=72,inner=None,smooth=True):
 # Profiles are exterior silhouettes only; no internal mechanism.
 V=[];F=[];L=len(prof)
 for a,r in prof:
  for k in range(N):
   t=2*pi*k/N;c=r*cos(t);s=r*sin(t)
   V.append((a,c,s) if ax=='X' else (c,s,a))
 for j in range(L-1):
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 if inner:
  for a in (prof[-1][0],prof[0][0]):
   for k in range(N):
    t=2*pi*k/N;c=inner*cos(t);s=inner*sin(t);V.append((a,c,s) if ax=='X' else (c,s,a))
  for j in (L-1,L):
   for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
  for k in range(N):l=(k+1)%N;F.append(((L+1)*N+k,(L+1)*N+l,l,k))
 elif close:
  V.extend([(prof[0][0],0,0),(prof[-1][0],0,0)] if ax=='X' else [(0,0,prof[0][0]),(0,0,prof[-1][0])])
  for k in range(N):l=(k+1)%N;F.extend([(L*N,l,k),(L*N+1,(L-1)*N+k,(L-1)*N+l)])
 else:
  for k in range(N):l=(k+1)%N;F.append(((L-1)*N+k,(L-1)*N+l,l,k))
 return mesh(n,V,F,m,smooth)
def add_uv(q):
 uv=q.data.uv_layers.new(name='Original woven repeat')
 for loop in q.data.loops:
  v=q.data.vertices[loop.vertex_index].co;xx=v.x*1000;yy=v.z*1000;zz=-v.y*1000
  uv.data[loop.index].uv=(math.atan2(yy,xx)*6.0/(2*pi),zz/5.5)
# A common optical drum with visible wound fabric; rolled edges and plated
# side flanges only, never a working ratchet, ratchet pawl or internal spring.
q=revolve('reel.external_wound_webbing_surface','Z',[(-23.0,20.7),(-22.4,21.3),(-19.5,21.55),(-4,21.9),(6,21.8),(19.5,21.55),(22.4,21.3),(23,20.7)],belt);add_uv(q)
obs=[q]
for sg in (-1,1):
 p=[(sg*a,r) for a,r in [(23.3,20.6),(23.6,22.0),(24.6,22.0),(25.0,21.0)]]
 obs.append(revolve('reel.visible_end_flange_'+str(sg),'Z',p,black))
finish('reel',obs,'Катушка с намотанной лентой переднего ремня (внешний вид)','Front belt wound webbing reel, exterior visual model','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
# Ivory opaque side cap. One closed outer face, thin open back cavity;
# no hidden locking, timing or restraint internals reproduced.
def cap_shell():
 N=80;outer=[(0,21.2),(1.3,22.1),(4.8,22.2),(7.35,21.25),(8.1,18.8)]
 inner=[(6.1,19.0),(4.9,19.65),(0,19.4)]
 V=[];F=[];smooth=[]
 layers=outer+inner
 for z,r in layers:V.extend((r*cos(2*pi*k/N),r*sin(2*pi*k/N),z) for k in range(N))
 for a,b in [(0,1),(1,2),(2,3),(3,4),(5,6),(6,7),(7,0)]:
  for k in range(N):
   l=(k+1)%N;F.append((a*N+k,a*N+l,b*N+l,b*N+k));smooth.append((a,b)!=(7,0))
 V.extend([(0,0,8.1),(0,0,6.1)])
 for k in range(N):
  l=(k+1)%N;F.append((8*N,4*N+k,4*N+l));smooth.append(False);F.append((8*N+1,5*N+l,5*N+k));smooth.append(False)
 q=mesh('retractor.side_guard_open_back_shell',V,F,ivory)
 for poly,sm in zip(q.data.polygons,smooth):poly.use_smooth=sm
 return q
obs=[cap_shell()]
# Molded rounded external lugs are integral visual detail, separate from
# the metal frame and not intended to represent real functional retention.
for yy in (-16.5,16.5):
 obs.append(box('guard.integral_rounded_lug',(12.4,yy,3.6),(10,7.6,6.5),ivory,1.6))
finish('side-guard',obs,'Белый наружный защитный кожух катушки ремня','Ivory external retractor side guard','73210-46020-C0 / 73220-46030-C0 · часть сборки; точная конструкция не подтверждена',(0,0,0))
# Two handed pressed frames with real mounting openings, mirrored across
# the vehicle but following the previously modeled actual post aperture datum.
for side,sg in [('rh',1),('lh',-1)]:
 obs=[]
 # Local Z is mirrored when the shared LH rotation is applied. Thus the
 # upper/lower lug holes remain aligned with the same raw vehicle Z.
 zupper=sg*(-1510-ZM);zlower=sg*(-1500-ZM)
 # Main silhouette and both tapered mounting tabs are one continuous
 # stamping (no floating eyelets); rounded corners follow the photo.
 corners=[(-43,-25.9),(-50,zlower-11.3),(-66,zlower-11.3),(-70.2,zlower-7.1),(-70.2,zlower+7.1),(-66,zlower+11.3),(-50,zlower+11.3),(-43,25.9),(40,25.9),(48,zupper+11.3),(66,zupper+11.3),(70.2,zupper+7.1),(70.2,zupper-7.1),(66,zupper-11.3),(48,zupper-11.3),(40,-25.9)]
 def rounded(c):
  out=[]
  for j,p in enumerate(c):
   a=c[j-1];b=c[(j+1)%len(c)]
   q=tuple(p[k]+.14*(a[k]-p[k]) for k in (0,1));r=tuple(p[k]+.14*(b[k]-p[k]) for k in (0,1))
   for k in range(9):
    t=k/8;out.append(tuple((1-t)**2*q[i]+2*t*(1-t)*p[i]+t*t*r[i] for i in (0,1)))
  return out
 L=rounded(corners)
 H=[rr(0,0,45,38.8,5.6),circle(-33,0,4.6,48),circle(33,0,4.6,48),circle(-57.5,zlower,5.5,64),circle(57.5,zupper,5.5,64)]
 obs.append(pierced(side+'.continuous_stamped_back_plate_with_mounting_ears',L,H,lambda y,z,d:(xb(y)-4.8+d,y,z),2.1,gold))
 # Open cheek plates either side of wound reel, perimeter follows actual
 # photo silhouette but does not claim an engineering profile.
 L=[(-23.7,-27),(-17,-33),(17,-31),(26,-26),(29,-15),(29,17),(23,29),(-17,29),(-24,23)]
 L=[(min(x,xb(y)-5.1),y) for x,y in L]
 for k in (-1,1):
  H=[circle(0,0,11.8,56),circle(18,-20,3.3,32)]
  obs.append(pierced(side+'.pierced_side_cheek_'+str(k),L,H,lambda x,y,d:(x,y,k*(26.0+d)),2.2,gold))
 # Narrow formed front bridge below the drum, actual round lightening holes.
 L=rr(-28.5,0,20,49,4.2)
 H=[circle(-28.5,z,3.25,40) for z in (-13,13)]
 obs.append(pierced(side+'.lower_front_pierced_bridge',L,H,lambda y,z,d:(-24.9+d,y,z),1.9,gold))
 # Small upper guide edge with a genuine elongated clearance slot.
 obs.append(pierced(side+'.upper_bridge_open_slot',rr(0,0,12,50,2.2),[rr(0,0,5,46.5,2)],lambda x,z,d:(x,24.6+d,z),1.8,bright))
 finish('frame-'+side,obs,'Штампованный каркас катушки '+('правого' if sg>0 else 'левого')+' переднего ремня','Stamped open front retractor frame '+side.upper(),('73210-46020-C0' if sg>0 else '73220-46030-C0')+' · часть сборки',(0,0,0))
# A sealed exterior envelope of the visible module. Only a generic
# smooth outer canister and its label band are represented; no internals,
# activation design or device construction data.
obs=[revolve('sealed_external_module.opaque_envelope','Z',[(-32.0,8.0),(-30.5,9.4),(29.5,9.4),(31.5,7.8)],grey)]
obs.append(revolve('sealed_external_module.orange_identification_band','Z',[(-22.5,9.65),(9.5,9.65)],orange,inner=9.50))
finish('sealed-module',obs,'Закрытый внешний корпус модуля ремня (только внешний вид)','Sealed exterior seat belt module, nonfunctional visual envelope','73210-46020-C0 / 73220-46030-C0 · внешний корпус агрегата',(0,0,0))
# Opaque plug shell from photo, no contacts, wiring pinout or operation.
obs=[box('opaque_connector.yellow_rounded_shell',(0,0,0),(12.5,10.5,16.0),yellow,2.0),
     box('opaque_connector.dark_strain_relief',(0,0,10.1),(7.8,7.1,3.8),dark,1.0)]
finish('connector',obs,'Наружная оболочка разъёма модуля ремня (схема)','Opaque exterior connector shell, visual only','73210-46020-C0 / 73220-46030-C0 · часть сборки; без распиновки',(0,0,0))
# Visual representation of the EPC-listed fixing nut and a representative
# body stud. No strength, torque, real fit, dimension or thread spec.
# Hex profile along X; bore is open without a functional thread.
def hexnut():
 N=60;lev=[(-5.5,5.4),(-4.8,6.0),(-.6,6.0),(0,5.55)];V=[];F=[]
 for x,r in lev:
  for j in range(N):
   a=2*pi*j/N;R=r/cos((a+pi/6)%(pi/3)-pi/6);V.append((x,R*cos(a),R*sin(a)))
 for k in range(3):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 for x in (0,-5.5):
  V.extend((x,3.35*cos(2*pi*j/N),3.35*sin(2*pi*j/N)) for j in range(N))
 for k in (3,4):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 for j in range(N):l=(j+1)%N;F.append((5*N+j,5*N+l,l,j))
 return mesh('retractor_nut.open_bore_hex_profile',V,F,bright)
finish('nut',[hexnut()],'Гайка внешнего крепления катушки ремня','Illustrative retractor fixing nut','90176-06043',(0,0,0))
q=revolve('retractor_mount.illustrative_body_stud','X',[(-14,2.35),(-13.4,2.9),(-2.2,2.9),(-1.9,4.6),(-.25,4.6),(0,4.2)],bright)
finish('stud',[q],'Условная шпилька крепления катушки к стойке','Illustrative body mounting stud','Составная часть крепления; каталожный номер и точный профиль не подтверждены',(0,0,0))
def pl(n,asset,side,x,y,z,grp,ex,extra=None):
 sg=1 if side=='rh' else -1
 r=[0,0 if sg>0 else pi,0]
 if extra is not None:r=extra
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=r,side=side,group=side+'-'+grp,ex=[-sg*ex[0],ex[1],ex[2]]))
datum=[]
for side,sg in [('rh',1),('lh',-1)]:
 pl('frame','frame-'+side,side,XM,YM,ZM,'frame',[.025,0,0])
 pl('reel','reel',side,XM,YM,ZM,'reel',[.09,.04,0])
 for j,k in enumerate((-1,1)):
  # Both caps have the open side toward the reel. Rotation preserves the
  # shared shell and side via opposite Z direction.
  pl('guard-'+str(j+1),'side-guard',side,XM,YM,ZM+sg*k*28.55,'guards',[.03,.02,sg*k*.075],[0,0 if sg*k>0 else pi,0])
 pl('sealed-module','sealed-module',side,XM+2.5,YM-44,ZM,'module',[.11,-.04,0])
 pl('connector','connector',side,XM-5.5,YM-44,ZM+sg*41,'module',[.16,-.06,sg*.06])
 # Existing upper visual hole y=415, z=-1510. Lower lug remains a
 # visible hole; exact OEM second fixation is not asserted by EPC list.
 pl('stud','stud',side,805,415,-1510,'fasteners',[.08,.065,0])
 pl('nut','nut',side,805-5.2,415,-1510,'fasteners',[.15,.075,0])
 datum.append(dict(side=side,x=XM,y=YM,z=ZM,top=[805,415,-1510],bottom=[814+(805-814)*(300-280)/(415-280),300,-1500]))
(P/'front_belt_retractor_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('FRONT_BELT_RETRACTORS',len(assets),len(instances))
