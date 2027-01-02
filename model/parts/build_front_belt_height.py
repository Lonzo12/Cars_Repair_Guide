"""Original static educational geometry of Toyota Raum front shoulder anchor.
EPC 710567 gives assemblies; interior rail/carriage/stem shapes are illustrative,
not factory dimensions, actual adjustment mechanism or repair instructions.
Coordinates: X positive RH before presentation reflection, Y up, +Z nose.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(h.replace("'body-seat-cushion-'","'body-front-belt-height-'"))
railmat=mat('Stamped zinc-coated shoulder-height guide',(.53,.57,.61),.75,.35)
carriermat=mat('Darker stamped shoulder anchor carrier',(.28,.32,.36),.73,.42)
covermat=mat('Light gray molded shoulder guide cover',(.48,.50,.51),.012,.7)
buttonmat=mat('Light gray textured slider pad',(.38,.40,.42),.012,.76)
capmat=mat('Light gray anchor bolt cap',(.46,.485,.49),.02,.68)
metal=mat('Zinc plated anchor hardware',(.59,.62,.64),.80,.36)
YM=905;ZM=-1541.5;XM=700
# The existing virtual pillar surfaces, interpolated onto a shared local datum.
def ip(y,rows):
 for (a,x),(b,z) in zip(rows,rows[1:]):
  if y<=b:return x+(z-x)*(y-a)/(b-a)
 return rows[-1][1]
def xb(y):return ip(y+YM,[(745,774),(930,736),(1040,704)])-XM
def xt(y):return ip(y+YM,[(760,715),(845,696),(925,678),(1005,658)])-XM
def dz(y):return -1 # z is fixed on a common alignment, not measured OEM
def prof(n,outline,holes,face,t,m):
 return pierced(n,outline,holes,lambda y,z,d:(face(y)+d,y,z),t,m)
def xsweep(n,yrange,z1,z2,profile,m):
 # Continuous thin plate sections at pillar's taper, closed ends.
 stations=[yrange[0]]+[y for y in (-60,20,25,100) if yrange[0]<y<yrange[1]]+[yrange[1]]
 vs=[];fs=[];N=len(profile)
 for y in stations:vs.extend((xb(y)+x,y,z) for x,z in profile)
 for i in range(len(stations)-1):
  for j in range(N):k=(j+1)%N;fs.append((i*N+j,i*N+k,(i+1)*N+k,(i+1)*N+j))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(stations)-1)*N,len(stations)*N))])
 return mesh(n,vs,fs,m,False)
def radial_x(n,levels,m,inner=None,N=64):
 # Rotational profile with optionally genuine axial bore. Levels oriented outward +X.
 V=[];F=[];L=len(levels)
 for x,r,kind in levels:
  for j in range(N):
   a=2*pi*j/N;rr=r/cos((a+pi/6)%(pi/3)-pi/6) if kind=='hex' else r
   V.append((x,rr*cos(a),rr*sin(a)))
 for k in range(L-1):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 if inner:
  for x in (levels[-1][0],levels[0][0]):
   V.extend((x,inner*cos(2*pi*j/N),inner*sin(2*pi*j/N)) for j in range(N))
  for k in range(L-1,L+1):
   for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
  for j in range(N):l=(j+1)%N;F.append(((L+1)*N+j,(L+1)*N+l,l,j))
 else:
  V.extend([(levels[0][0],0,0),(levels[-1][0],0,0)])
  for j in range(N):k=(j+1)%N;F.extend([(L*N,k,j),(L*N+1,(L-1)*N+j,(L-1)*N+k)])
 return mesh(n,V,F,m,True)
# The rails follow the pillar's taper. Actual circular mounting holes and
# rounded window apertures; not an actual ratchet/pawl or holding-load model.
L=rr(0,0,172,32,6)
H=[circle(y,0,5.9,64) for y in (-75,75)]+[rr(y,0,11,8.2,3.6) for y in (-48,-24,0,24,48)]
obs=[prof('shoulder_guide.perforated_stamped_backing_rail',L,H,lambda y:xb(y)-4.5,2.0,railmat)]
for sg in (-1,1):
 obs.append(xsweep('shoulder_guide.folded_return_'+str(sg),(-61,61),0,0,[(-4.75,sg*15.9),(-12.2,sg*15.9),(-12.2,sg*11.8),(-10.0,sg*11.8),(-10.0,sg*13.75),(-4.75,sg*13.75)],railmat))
finish('rail',obs,'Перфорированная направляющая регулятора высоты ремня (схема)','Front shoulder anchor stamped guide rail','73200-12050-B6 · составная часть, точный профиль неизвестен',(0,0,0))
# Carrier between open guide returns, with true central axial opening.
L=rr(0,0,35,23,4)
q=prof('height_carrier.pierced_stamped_plate',L,[circle(0,0,6.15,64)],lambda y:xb(y)-9.6,2.35,carriermat)
finish('carrier',[q],'Подвижная пластина регулятора высоты ремня (схема)','Illustrative shoulder height carrier plate','73200-12050-B6 · внутренняя часть',(0,0,0))
# Hollow illustrative extension connects the carrier to the trim opening.
x0=xt(0)-9.3;x1=xb(0)-10.15
q=radial_x('height_carrier.open_boss_sleeve',[(x0,7.1,'round'),(x0+.55,7.7,'round'),(x0+3.3,7.7,'round'),(x0+4.8,6.8,'round'),(x1-2.2,6.8,'round'),(x1,7.4,'round')],carriermat,5.55)
# Oblique terminal face follows the carrier's stamped slope with a
# positive visual seam across the entire end, rather than clipping its plate.
for v in q.data.vertices:
 x=v.co.x*1000;y=v.co.z*1000
 t=max(0,min(1,(x-(x1-9))/9))
 v.co.x+=(xb(y)-xb(0))*t*.001
finish('sleeve',[q],'Полая опорная втулка верхнего крепления ремня (схема)','Illustrative hollow shoulder anchor boss','73200-12050-B6 · условная внутренняя часть',(0,0,0))
# Slotted bezel following the existing interior trim face. Rounded ends;
# both outer panel and its opening are actual 3D mesh, not texture.
L=rr(0,0,177,33.2,6)
H=[rr(0,0,114,18.7,5.5)]
q=prof('shoulder_anchor.trim_plate_real_long_slot',L,H,lambda y:xt(y)-3.0,2.3,covermat)
finish('cover',[q],'Окантовка регулятора высоты верхнего крепления ремня','Shoulder belt anchorage plate cover','73135-12030-B9',(0,0,0))
# Small visible slider pad: slot is open, pad has a real opening for the
# stem and a shallow smooth crown; it is separate in the educational model.
q=prof('height_carrier.molded_visible_slider',rr(0,0,31,17.6,3.5),[circle(0,0,8.0,64)],lambda y:xt(y)-7.8,3.8,buttonmat)
finish('slider',[q],'Видимая полимерная накладка ползунка регулятора (схема)','Illustrative visible slider trim','73200-12050-B6 · внутренняя часть регулятора',(0,0,0))
# Cap is an open-backed rounded hollow cover around the independent guide bolt.
# Using Boolean cavity, preserve genuine 1.6–2.5 mm walls.
capx=xt(0)-19.7
q=box('anchor_cap.rounded_outer_shell',(capx,0,0),(13.6,33.5,29.5),capmat,4.6)
c=box('_cap_open_back',(capx+3,0,0),(13.6,29.4,25.4),capmat,3.0);cut(q,c)
finish('cap',[q],'Колпачок болта верхнего крепления ремня','Front shoulder belt anchor bolt cap','73178-33010-B4 (до 08.2000; поздний 73178-33020-B3)',(0,0,0))
# Hardware axes follow the reconstructed mounting stations. The external
# shapes are catalogue illustrations, no strength, thread, torque or fit claim.
def bolt(n,head,shaft,length):
 lev=[(-5.3,head*.84,'hex'),(-4.7,head*.92,'hex'),(-1.5,head*.92,'hex'),(-1.3,head,'round'),(-.2,head,'round'),(-.05,shaft,'round')]
 for j in range(7):
  x=.6+j*(length-2.4)/7;lev.extend([(x,shaft*.92,'round'),(x+.24,shaft,'round'),(x+.60,shaft*.92,'round')])
 lev.extend([(length-.8,shaft*.89,'round'),(length,shaft*.72,'round')])
 return radial_x(n,lev,metal)
finish('rail-bolt',[bolt('height_rail.flanged_hex_bolt',7.8,4.9,14)],'Болт крепления направляющей регулятора','Illustrative shoulder height rail bolt','90105-10162',(0,0,0))
finish('anchor-bolt',[bolt('shoulder_anchor.flanged_guide_bolt',8.9,5.15,18)],'Болт верхнего направляющего ушка ремня','Illustrative upper belt anchorage bolt','90109-11027',(0,0,0))
def place_shared(n,asset,side,x,y,z,group,ex,angle=0):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=[0,0 if sg>0 else pi,angle],side=side,group=side+'-'+group,ex=[-sg*ex[0],ex[1],ex[2]]))
datum=[]
for side in ('rh','lh'):
 for n,g,e in [('rail','rail',[.03,0,0]),('carrier','carrier',[.075,.025,0]),('sleeve','carrier',[.115,.025,0]),('cover','trim',[.17,0,0]),('slider','trim',[.21,.04,0]),('cap','trim',[.28,.02,0])]:
  place_shared(n,n,side,XM,YM,ZM,g,e)
 for j,y in enumerate((-75,75)):
  # Fastener head clears sloping stamped plate, shaft traverses both
  # model bores; there is no claim of actual installed thread engagement.
  place_shared('rail-bolt-'+str(j+1),'rail-bolt',side,XM+xb(y)-6.9,YM+y,ZM,'fasteners',[.10,(-1 if j==0 else 1)*.045,0],.23)
 place_shared('anchor-bolt','anchor-bolt',side,XM+xt(0)-12.0,YM,ZM,'fasteners',[.24,0,0])
 datum.append(dict(side=side,xBase=XM,y=YM,z=ZM,railHoleY=[830,980],railSurfaceX=[XM+xb(-75),XM+xb(75)],trimX=XM+xt(0),bossX=[XM+x0,XM+x1]))
(P/'front_belt_height_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('FRONT_BELT_HEIGHT',len(assets),len(instances))
