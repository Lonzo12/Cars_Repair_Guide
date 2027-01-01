"""Curved rear glass and independently inspectable bonded layers and trim.
Original teaching geometry fitted to B112 aperture, not manufacturing CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_back_door.py').read_text().split('out=sheet(')[0])
import math
from mathutils import Vector
clear=material('Clear neutral rear safety glass, lightly tinted',(.48,.69,.70,.29),.03,.12)
frit=material('Black ceramic screen print',(.021,.024,.026,1),.05,.57)
trace=material('Brown metallic conductive screen print',(.48,.23,.12,1),.6,.36)
bond=material('Black cured glass adhesive',(.025,.027,.03,1),0,.85)
mould=material('Matte black flexible glass moulding',(.045,.05,.055,1),0,.69)
brass=material('Tinned brass connector',(.64,.60,.48,1),.77,.30)
def contour(d):
 # d>0 inward, matched four rounded corners of existing B112 aperture.
 p=poly_round([(CX-648+d,674+d),(CX+648-d,674+d),(CX+535-d,1118-d),(CX-535+d,1118-d)],64-d*.45,14)
 out=[]
 for i,a in enumerate(p):
  b=p[(i+1)%len(p)]
  n=max(1,math.ceil(math.dist(a,b)/12))
  # Different offsets share vertex count: fixed subdivision of long segments.
  n=84 if i in (13,41) else 38 if i in (27,55) else 1
  for k in range(n):
   t=k/n;out.append(tuple((1-t)*a[j]+t*b[j] for j in range(2)))
 return out
def ring(n,outer,inner,z0,z1,mat):
 a,b=contour(outer),contour(inner);N=len(a);vs=[];fs=[]
 for z in (z0,z1):
  for r in (a,b):
   vs.extend((x,y,surface(x,y)+z) for x,y in r)
 for i in range(N):
  j=(i+1)%N
  fs.extend([(i,j,N+j,N+i),(2*N+i,3*N+i,3*N+j,2*N+j),(i,2*N+i,2*N+j,j),(N+i,N+j,3*N+j,3*N+i)])
 return mesh(n,vs,fs,mat,True)
def pane(n):
 # Closed two curved surfaces and a genuine polished edge: concentric
 # radial tessellation prevents long triangles over the curved crown.
 rim=contour(3.4);N=len(rim);R=38;vs=[];fs=[]
 for z in (-4.4,-.4):
  vs.append((CX,896,surface(CX,896)+z))
  for j in range(1,R+1):
   f=j/R
   for x,y in rim:
    x=CX+(x-CX)*f;y=896+(y-896)*f
    vs.append((x,y,surface(x,y)+z))
 L=1+N*R
 for d in (0,L):
  for i in range(N):
   k=(i+1)%N;fs.append((d,d+1+i,d+1+k))
  for a in range(R-1):
   b=d+1+a*N
   for i in range(N):
    k=(i+1)%N;fs.append((b+i,b+k,b+N+k,b+N+i))
 for i in range(N):
  k=(i+1)%N;b=1+(R-1)*N
  fs.append((b+i,b+k,L+b+k,L+b+i))
 return mesh(n,vs,fs,clear,True)
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.13),visible=True):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-glazing-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex,visible)
ref='68105 / 68131-46070, -46080, -46090, -46100 (варианты)'
finish('pane',[pane('back-glazing.curved_4mm_safety_glass')],ref,'Заднее гнутое стекло двери багажника','Curved rear door window glass','glass',ex=(0,.045,-.24))
finish('frit',[ring('back-glazing.ceramic_black_border',3.6,26,-.05,.30,frit)],ref+' (слой)','Керамическая чёрная окантовка стекла (слой)','Black ceramic frit band (integral layer)','glass',ex=(0,.04,-.15))
# Eleven lines across the clear field. Geometry made as thin stamped
# ribbons with real thickness and follows the same curvature as glass.
def ribbon(n,points,width,z,mat):
 vs=[];fs=[];N=len(points)
 for k in range(N):
  p=Vector(points[k]);t=Vector(points[min(k+1,N-1)])-Vector(points[max(k-1,0)]);t.normalize();q=Vector((-t.y,t.x))
  for s,dz in [(-1,0),(1,0),(1,.25),(-1,.25)]:
   x,y=p+s*q*width*.5;vs.append((x,y,surface(x,y)+z+dz))
 for k in range(N-1):
  for j in range(4):l=(j+1)%4;fs.append((4*k+j,4*k+l,4*(k+1)+l,4*(k+1)+j))
 fs.extend([(3,2,1,0),tuple(range(4*(N-1),4*N))])
 return mesh(n,vs,fs,mat)
def half(y):return 648-(y-674)*113/444-36
ys=[713+i*36 for i in range(11)]
grid=[]
for j,y in enumerate(ys):
 w=half(y)-4
 points=[(CX+w*(2*i/96-1),y) for i in range(97)]
 grid.append(ribbon('defogger.line_%02d'%(j+1),points,1.35,.55,trace))
# Bus bars, ends deliberately abut tracks, not representations of verified circuit.
for s in (-1,1):
 grid.append(ribbon('defogger.side_bus_'+str(s),[(CX+s*half(y),y) for y in range(706,1081,3)],7,.55,trace))
finish('defogger',grid,ref+' (слой)','Сетка обогрева стекла, 11 дорожек и шины (слой)','Rear window defogger eleven traces and bus bars','glass',ex=(0,.07,-.07))
# Visible lower wavy printed track on reference photograph; its exact
# electrical role and connection are unknown, so not labeled as antenna.
points=[(CX-570+1140*i/400,695+6*math.sin(i*2*pi/25)) for i in range(401)]
finish('lower-track',[ribbon('back-glazing.lower_wave_screen_print',points,1.3,.55,trace)],ref+' (слой)','Нижняя волнистая дорожка на стекле (слой)','Lower wavy printed trace (function unconfirmed)','glass',ex=(0,-.09,-.065))
# Local small metal terminals, actual raised bent tab and circular relief.
def terminal():
 p=box('terminal.bond_pad',(0,0,0),(12,14,1.4),brass,0.3)
 blade=box('terminal.upturned_tab',(0,4,6.2),(6.3,1.5,11),brass,.2)
 cut(blade,cyl('_tab_open_hole',1.3,8,(0,4,8),brass,N=28))
 return [p,blade]
finish('terminal',terminal(),'64815-14050','Клемма заднего стекла','Back window terminal',origin=(0,0,0))
for s in (-1,1):
 y=898;x=CX+s*half(y)
 inst('terminal-'+('rh' if s==1 else 'lh'),'terminal',(x*.001,y*.001,(surface(x,y)+3.1)*.001),'mount',ex=(s*.09,0,.17))
 instances[-1]['r']=[math.atan(.56),0,0]
# Separate backing strip, sits on inboard margin of the screen-print.
finish('adhesive',[ring('back-glazing.bonded_perimeter_bead',4.5,8.8,1.5,7.3,bond)],'расходный материал; номер не подтверждён','Контур клея заднего стекла','Rear window adhesive bead','mount',ex=(0,.10,.16),visible=False)
# Two setting pads within the lower perimeter; individually inspectable.
finish('spacer',[box('setting_spacer.closed_cell_pad',(0,0,0),(28,9,4),rubber,1)],'64818-46010','Проставка установки заднего стекла №1','Back window spacer No.1',origin=(0,0,0))
for s in (-1,1):
 x=CX+s*355;y=691
 inst('spacer-'+('rh' if s==1 else 'lh'),'spacer',(x*.001,y*.001,(surface(x,y)+5.2)*.001),'mount',ex=(s*.09,-.06,.13),visible=False)
# Continuous trim sits in the actual gap between glass and metal.
finish('moulding',[ring('back-glazing.perimeter_moulding_slim_profile',.55,2.65,-4.7,1.1,mould)],'75573-46010','Наружный молдинг заднего стекла','Back window outside moulding','trim',ex=(0,.15,-.13))
def garnish(n,top):
 # Separate upper/lower slender decorative lips above the exterior skin.
 a=contour(-3.5);b=contour(-11.0)
 N=len(a);chosen=[]
 for i,(x,y) in enumerate(a):
  if (y>1110 if top else y<681):chosen.append(i)
 # wrap lower indices to consecutive segment
 if not top:chosen=sorted(chosen,key=lambda k:(k+N//2)%N)
 vs=[];fs=[]
 for z in (-5.0,-1.0):
  for r in (a,b):
   vs.extend((r[i][0],r[i][1],surface(*r[i])+z) for i in chosen)
 L=len(chosen)
 for j in range(L-1):
  k=j+1;fs.extend([(j,k,L+k,L+j),(2*L+j,3*L+j,3*L+k,2*L+k),(j,2*L+j,2*L+k,k),(L+j,L+k,3*L+k,3*L+j)])
 fs.extend([(0,L,3*L,2*L),(L-1,2*L-1,4*L-1,3*L-1)])
 return mesh(n,vs,fs,mould,True)
finish('upper-moulding',[garnish('back-glazing.upper_outside_lip',True)],'75571-46010','Верхний наружный молдинг заднего стекла','Upper outside back window moulding','trim',ex=(0,.18,-.12))
finish('lower-moulding',[garnish('back-glazing.lower_outside_lip',False)],'75575-46010','Нижний наружный молдинг заднего стекла','Lower outside back window moulding','trim',ex=(0,-.18,-.12))
(P/'body_back_glazing_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,glassBoundary=contour(3.4),lineY=ys),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_GLAZING_ASSETS',len(assets),'PHYSICAL',len(instances))
