"""Original EXZ10 separate-front-seat track reconstruction.
The 72011/12/21/22 adjusters are catalog assemblies; lower rails, sliders,
roller details and mounts below are individual educational subcomponents,
not independently orderable OEM parts. Exact cage count/fit is unverified.
Body datum is X positive RH, Z forward, Y up in mm.
"""
from pathlib import Path
import json, math
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-seat-track-'+name+'.glb'"))
black=mat('Black e-coated seat track steel',(.075,.09,.10),.73,.42)
slide=mat('Satin stamped seat slider',(.27,.30,.32),.80,.34)
bearing=mat('Polished roller steel',(.62,.65,.66),.90,.26)
cage=mat('Zinc-plated bearing cage',(.46,.49,.48),.76,.40)
poly=mat('Textured charcoal seat rail protector',(.036,.043,.046),.02,.68)
assets={};instances=[];mounts=[]
def finish(n,obs,ru,en,reference,origin=(0,0,0)):
 save(n,obs,origin=origin); assets[n]=dict(ru=ru,en=en,ref=reference)
def place(n,asset,p,side,group,ex=(0,.10,0),rotation=(0,0,0)):
 instances.append(dict(id=n,asset=asset,p=[round((p[0]+CX)*.001,8),round(p[1]*.001,8),round(p[2]*.001,8)],r=list(rotation),side=side,group=group,ex=list(ex)))
def pierced_pad(n,x,y,z,w,l,r,m):
 o=box(n,(x,y+1.5,z),(w,3,l),m,.5)
 cut(o,cyl('_mounting_bore',r,24,(x,y+1.5,z),m))
 return o
def ramp(n,x,y,z,rx,rz):
 # Formed 3 mm offset support with a shallow folded edge; custom short
 # sweep ends clear of the pad and lower rail, at their contact surfaces.
 # Begin beyond mounting pad's end so actual bolt aperture stays open.
 s=1 if rz>z else -1
 pts=[(x,y+2.5,z+s*15.25),(x,y+4.3,z+s*19),
      (x+.22*(rx-x),y+23,z+s*26),
      (x+.72*(rx-x),190,z+s*(abs(rz-z)*.72)),
      (rx,201.65,rz-s*5),(rx,201.65,rz)]
 pts=sorted(pts,key=lambda p:p[2])
 return sweep(n,pts,[(-15,0),(-15,3),(-12,4),(-12,2.5),(12,2.5),(12,4),(15,3),(15,0)],black)
lowerProfile=[(-22,0),(22,0),(22,20),(13,20),(13,17),(19,17),(19,3),(-19,3),(-19,17),(-13,17),(-13,20),(-22,20)]
upperProfile=[(-10,28),(10,28),(10,14),(17,14),(17,10.5),(7,10.5),(7,24.5),(-7,24.5),(-7,10.5),(-17,10.5),(-17,14),(-10,14)]
Y=206
for side,sg in [('rh',1),('lh',-1)]:
 for kind,rx,fx,rxrear,rzrear,yrear,ref in [
  ('outer',sg*535,sg*510,sg*590,-1415.52,144.4,'72011-46010 / 72011-46030' if sg>0 else '72012-46010'),
  ('inner',sg*235,sg*235,sg*235,-1435,158.8,'72021-46010 / 72021-46030' if sg>0 else '72022-46010')]:
  key=side+'-'+kind; sideRu='правого' if sg>0 else 'левого'; kindRu='наружная' if kind=='outer' else 'внутренняя'
  # Real retaining lips and 15 separate latch windows in outward wall.
  q=sweep(key+'.formed_lower_C_channel',[(rx,Y,-1490),(rx,Y,-1080)],lowerProfile,black)
  # latch aperture row remains visible when upper member is separated.
  # Rectangular holes in exactly one side wall, outward from each seat.
  sign=sg if kind=='outer' else -sg
  for j in range(15):
   z=-1398+j*15.5
   tool=box('_lock_window',(rx+sign*20.5,Y+10,z),(10,7,7.4),steel,.5)
   cut(q,tool)
  yf=151.8 if kind=='inner' else 144.2;pf=yf+.65;pr=yrear+.65
  # The existing floor contact surface is not a factory locating drawing.
  # Four feet for each seat, matching all reconstructed floor bores.
  front=[pierced_pad(key+'.front_bolted_foot',fx,pf,-1130,32,30,5.8,black),ramp(key+'.front_offset_formed_support',fx,pf,-1130,rx,-1087)]
  rear=[pierced_pad(key+'.rear_bolted_foot',rxrear,pr,rzrear,30,30,5.8,black),ramp(key+'.rear_offset_formed_support',rxrear,pr,rzrear,rx,-1478)]
  n='lower-'+key;finish(n,[q,*front,*rear],f'{kindRu.capitalize()} нижняя салазка {sideRu} переднего сиденья','Lower seat track, '+side.upper()+' '+kind,ref+' (часть узла; вариант уточнять)',origin=(rx,Y,-1285))
  place(n,n,(rx,Y,-1285),side,kind,(0,-.09,0))
  place('upper-'+key,'upper',(rx,Y,-1285),side,kind,(0,.17,0))
  for j,z in enumerate((-1380,-1178)):
   for ss in (-1,1):
    place(f'cage-{key}-{j}-{ss}','cage',(rx+ss*10.15,Y+6.75,z),side,'rolling',(ss*.075,.065,0))
    for k in (-1,1):
     place(f'roller-{key}-{j}-{ss}-{k}','roller',(rx+ss*14,Y+6.75,z+k*18),side,'rolling',(ss*.105,.075,k*.018))
  place('upper-cover-'+key,'upper-cover',(rx,Y,-1450),side,'covers',(0,.11,-.085))
  for qz,rot in [(-1490,0),(-1080,pi)]:
   place('protector-'+key+('-rear' if qz< -1300 else '-front'),'protector',(rx,Y,qz),side,'covers',(0,.04,-.11 if qz< -1300 else .11),(0,rot,0))
  for name,x,base,z,thick in [('front',fx,yf,-1130,2),('rear',rxrear,yrear,rzrear,2.8 if kind=='outer' else 2)]:
   place('bolt-'+key+'-'+name,'bolt',(x,base+3.85,z),side,'fasteners',(0,.14,0))
   place('nut-'+key+'-'+name,'nut',(x,base-thick-.38,z),side,'fasteners',(0,-.12,0))
   mounts.append(dict(side=side,kind=kind,end=name,x=x,y=base,z=z,thickness=thick))
# Shared slider: an inverted open hat with interlocking lips, pierced
# upper spine at its two frame interfaces. Not a duplicate of lower rail.
q=sweep('upper_slider.integral_inverted_retaining_lips',[(0,0,-165),(0,0,185)],upperProfile,slide)
for z in (-125,125):cut(q,cyl('_seat_frame_attachment',4.6,20,(0,27,z),slide))
finish('upper',[q],'Верхняя подвижная направляющая салазок (внутренняя деталь)','Upper sliding nested channel','72011/72012/72021/72022, внутреннее устройство условное')
# Cylindrical rolling element with smaller integral axial stubs; true
# separate mesh, no disconnected shaft or permanently overlapping pieces.
def axial_roll(profile,n=48):
 v=[];f=[]
 for x,r in profile:
  for j in range(n):
   a=2*pi*j/n;v.append((x,r*cos(a),r*sin(a)))
 for k in range(len(profile)-1):
  for j in range(n):l=(j+1)%n;f.append((k*n+j,k*n+l,(k+1)*n+l,(k+1)*n+j))
 f.extend([tuple(reversed(range(n))),tuple((len(profile)-1)*n+j for j in range(n))])
 return mesh('rolling_element.integral_axial_journals',v,f,bearing,True)
finish('roller',[axial_roll([(-4.55,1.9),(-3,1.9),(-3,3.25),(-2.75,3.45),(2.75,3.45),(3,3.25),(3,1.9),(4.55,1.9)])],'Стальной ролик салазки с шейками (схема)','Representative seat-track roller and journals','Внутренняя деталь узла; точный тип и количество не подтверждены')
q=box('rolling_cage.two_window_pierced_strip',(0,0,0),(1.2,6.6,51),cage,.42)
for z in (-18,18):cut(q,cyl('_journal_window',2.18,8,(0,0,z),cage,axis='X',N=32))
finish('cage',[q],'Двухоконная обойма роликов салазки (схема)','Illustrative pierced two-roller cage','Внутренняя деталь узла, не отдельный OEM')
# Hollow upper rear end protector: open underneath, thin wall.
coverProfile=[(-12.6,23),(-12.6,31.1),(12.6,31.1),(12.6,23),(10.5,23),(10.5,28.55),(-10.5,28.55),(-10.5,23)]
q=sweep('top_cover.integral_open_moulded_shell',[(0,0,-2),(0,0,25)],coverProfile,poly)
cap=box('top_cover.integral_rear_end_return',(0,26.7,-2.8),(25.2,8.2,1.35),poly,.3)
finish('upper-cover',[q,cap],'Задняя крышка верхней салазки','Seat track upper rear cover','72125-16020')
# Lower-track end protector: true open U-shaped thin shell clearing the
# lower channel, end lip mostly open so nesting remains visible.
# use continuous section around base with a clean inner cavity (no
# zero-thickness seam between the base and side legs)
prof=[(-24,-1.9),(24,-1.9),(24,22.6),(12.5,22.6),(12.5,20.6),(22.5,20.6),(22.5,-.35),(-22.5,-.35),(-22.5,20.6),(-12.5,20.6),(-12.5,22.6),(-24,22.6)]
q=sweep('lower_protector.integral_open_shell',[(0,0,-4.2),(0,0,5.5)],prof,poly)
finish('protector',[q],'Защитный наконечник нижней салазки','Seat track lower rail protector','72129-16020')
# Geometry-only hex flange bolt and open captive nut. Illustrative size,
# no real torque, thread specification, grade or interchange claim.
def radial(n,levels,m,inner=None):
 N=72;v=[];f=[]
 def rhex(r,a):return r/cos((a+pi/6)%(pi/3)-pi/6)
 for y,r,k in levels:
  for j in range(N):
   a=2*pi*j/N;rr=rhex(r,a) if k=='hex' else r;v.append((rr*cos(a),y,rr*sin(a)))
 L=len(levels)
 for i in range(L-1):
  for j in range(N):l=(j+1)%N;f.append((i*N+j,i*N+l,(i+1)*N+l,(i+1)*N+j))
 if inner:
  for y in (levels[-1][0],levels[0][0]):
   for j in range(N):a=2*pi*j/N;v.append((inner*cos(a),y,inner*sin(a)))
  for i in (L-1,L):
   for j in range(N):l=(j+1)%N;f.append((i*N+j,i*N+l,(i+1)*N+l,(i+1)*N+j))
  for j in range(N):l=(j+1)%N;f.append(((L+1)*N+j,(L+1)*N+l,l,j))
 else:
  v.extend([(0,levels[0][0],0),(0,levels[-1][0],0)])
  for j in range(N):
   k=(j+1)%N;f.append((L*N,k,j));f.append((L*N+1,(L-1)*N+j,(L-1)*N+k))
 return mesh(n,v,f,m,False)
lev=[(-17,4.4,'round')]
for j in range(9):
 y=-16.65+j*1.62;lev += [(y,4.48,'round'),(y+.37,4.82,'round'),(y+.85,4.48,'round')]
lev += [(-1.5,4.65,'round'),(-.05,4.65,'round'),(0,8.5,'round'),(1.4,8.5,'round'),(1.6,6.7,'hex'),(6.7,6.7,'hex'),(7.0,6.25,'hex')]
finish('bolt',[radial('mounting_bolt.integral_flange_hex_head',lev,zinc)],'Фланцевый болт крепления салазок (условный размер)','Representative flanged seat-track fixing bolt','Крепёж группы 7101; конкретный номер и размер уточнять по VIN')
finish('nut',[radial('captive_nut.open_axial_bore',[(-6.0,7.15,'hex'),(-.2,7.15,'hex'),(0,6.8,'hex')],zinc,5.0)],'Закладная гайка опоры салазок (схема)','Representative captive floor nut','Внутренний крепёж опоры; точная конструкция не подтверждена')
(P/'front_seat_tracks_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,mounts=mounts,datum=dict(railY=Y,railCenters=[-535,-235,235,535],railEnds=[-1490,-1080])),ensure_ascii=False,indent=2)+'\n')
print('FRONT_SEAT_TRACKS',len(assets),len(instances),len(mounts))
