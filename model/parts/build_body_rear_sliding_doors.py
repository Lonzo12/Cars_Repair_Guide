"""Original educational EXZ10 rear sliding door shell assemblies, 2000-era
photo/EPC informed. Body aperture reconciled to the established legacy
common datum. Approximate shapes only, no factory sheet metal or load spec."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split("for suffix,sg in")[0])
from math import exp,sqrt,pi
CX=-103.45
paint=material('Silver metallic sliding door exterior',(.48,.54,.58,1),.67,.36)
inner=material('Pressed galvanized sliding door inner steel',(.37,.43,.46,1),.72,.45)
beam=material('Sliding door reinforcement steel',(.29,.33,.37,1),.73,.40)
black=material('Dark finished sliding window division guide',(.065,.075,.08,1),.28,.50)
def mix(a,b,t):return a+(b-a)*t
def cl(t):return max(0,min(1,t))
def smooth(t):t=cl(t);return t*t*(3-2*t)
def interp(y,st):
 for (a,x),(b,z) in zip(st,st[1:]):
  if y<=b:return mix(x,z,cl((y-a)/(b-a)))
 return st[-1][1]
# Door outer boundaries lie in the actual old B-pillar to quarter opening.
# A rounded lower rear corner follows the rocker rise ahead of the wheel.
LOWER=[(232,-1578,-2448),(263,-1578,-2460),(310,-1579,-2462),(415,-1581,-2463),(530,-1584,-2463),(590,-1586,-2463),(636,-1588,-2463)]
def edge(y,k):return interp(y,[(a,p[k]) for a,*p in LOWER])
def belt(u):return mix(594,632,smooth(u))
def bottom(u):return mix(232,257,smooth(u))+7*max(0,(u-.92)/.08)**2
def qwidth(y,z,s):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
 if s<0:w+=21*exp(-((y-485)/120)**4-((z+2580)/120)**4)
 return w
def frontwidth(y,z):
 return interp(y,[(222,815),(300,830),(415,836),(530,831),(590,820),(636,820)])
def depth(y,z,s):
 u=cl((edge(y,0)-z)/(edge(y,0)-edge(y,1)))
 return mix(frontwidth(y,z),qwidth(y,z,s),u)+1.7*sin(pi*u)
def pt(s,y,z,dx=0):return (CX+s*(depth(y,z,s)+dx),y,z)
def oerp(s,u,v,dx=0):
 y=mix(bottom(u),belt(u),v);z=mix(edge(y,0),edge(y,1),u)
 return pt(s,y,z,dx)
def save_door(n,obs,origin=None):
 save(n,obs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-door-'+n+'.glb'))
def bore(o,s,y,z,r):cut(o,cyl_x('_pressed_round_aperture',r,190,(CX+s*790,y,z)))
def rect(o,s,y,z,h,w,r=12):cut(o,box('_rounded_pressed_aperture',(CX+s*790,y,z),(190,h,w),inner,r))
def frontwin(y):return interp(y,[(594,-1587),(650,-1590),(745,-1595),(930,-1600),(1096,-1604)])
def rearwin(y):return interp(y,[(632,-2463),(745,-2480),(900,-2507),(1096,-2538)])
def winx(s,y,z):
 u=cl((frontwin(y)-z)/(frontwin(y)-rearwin(y)))
 f=interp(y,[(594,819),(650,811),(745,795),(850,775),(950,751),(1096,705)])
 oldy=(y+359.85)/1000
 w=1000*(.798-.226*(oldy-.95)+.013*sin((oldy-.95)*5.7))+14
 re=mix(qwidth(belt(1),z,s),w,smooth((y-belt(1))/115))
 return mix(f,re,u)
def winpt(s,y,z,dx=0):return CX+s*(winx(s,y,z)+dx),y,z
def dividerz(y):return interp(y,[(620,-2297),(745,-2310),(1090,-2348)])
# Genuine open U-channel swept in the Y/Z window plane; allows a separate
# future movable pane and separate small rear fixed light, not duplicate glass.
def run_channel(n,s,pts,mat):
 prof=[(-14,0),(-3,0),(-3,8),(-4.5,8),(-4.5,1.7),(-12.5,1.7),(-12.5,8),(-14,8)]
 N=len(prof);vs=[];fs=[]
 for j,(y,z) in enumerate(pts):
  a=Vector(pts[max(0,j-1)]);b=Vector(pts[min(j+1,len(pts)-1)]);d=(b-a).normalized()
  # Curtain-side offset directed towards front window opening.
  for dx,off in prof:
   yy,zz=Vector((y,z))+Vector((-d.y,d.x))*off
   vs.append(winpt(s,yy,zz,dx))
 for j in range(len(pts)-1):
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,(j+1)*N+l,(j+1)*N+i))
 fs.extend((tuple(range(N)),tuple(range((len(pts)-1)*N,len(pts)*N))))
 return mesh(n,vs,fs,mat,True)
MOUNT=[(516,-1745,4.4),(516,-1620,4.4)]
metadata={}
for side,s in [('rh',1),('lh',-1)]:
 metadata[side]={}
 # Continuous painted outer stamp with subtly curved sides and genuine
 # handle aperture/fastener holes, plus return hems integrated with skin.
 q=sheet('slide_door.'+side+'.painted_outer_skin',lambda u,v:oerp(s,u,v),84,42,(-s*1.35,0,0),paint)
 rect(q,s,522,-1684,34,104,10)
 for y,z,r in MOUNT:bore(q,s,y,z,r)
 # Lower edge moulding mount bores, approximate visual provision.
 for z in (-1630,-1820,-2020,-2220,-2390):bore(q,s,387,z,3.2)
 hems=[]
 for e in (0,1):
  def hem(u,v,e=e):
   y=mix(bottom(e)+4,belt(e)-4,u);z=edge(y,e)+(-1 if e==0 else 1)*10*v
   return pt(s,y,z,-1.6-7.5*v)
  hems.append(sheet('slide_door.'+side+'.outer_return_hem',hem,45,7,(-s*1.1,0,0),paint))
 def lowerhem(u,v):
  p=oerp(s,u,0);y=p[1]+9*v;z=p[2]
  return pt(s,y,z,-1.65-8*v)
 hems.append(sheet('slide_door.'+side+'.lower_return_hem',lowerhem,64,6,(-s*1.15,0,0),paint))
 save_door('outer-'+side,[q]+hems)
 # Pressed inner panel set back from painted skin, with actual large service
 # apertures, mounting cutouts and shaped contour. Exact stamping uncertain.
 def inp(u,v):
  y=mix(bottom(u)+12,belt(u)-21,v);z=mix(edge(y,0)-15,edge(y,1)+15,u)
  raised=6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)
  return pt(s,y,z,-47+raised)
 q=sheet('slide_door.'+side+'.pierced_inner_stamp',inp,84,42,(-s*1.8,0,0),inner)
 for y,z,h,w in [(407,-1827,185,245),(420,-2180,200,277)]:rect(q,s,y,z,h,w,24)
 for y,z,r in [(510,-1664,9),(510,-1838,8),(505,-1998,8),(517,-2310,8),(280,-1690,6),(280,-1980,6),(288,-2320,6),(448,-2393,7)]:bore(q,s,y,z,r)
 # Provision for separate lower/centre roller brackets in future batches.
 for y,z in [(274,-1615),(293,-1620),(271,-2402),(290,-2402),(505,-2402),(531,-2402),(476,-2405),(524,-2405)]:bore(q,s,y,z,4.5)
 for y,z in [(327,-2018),(354,-2018),(339,-2052)]:bore(q,s,y,z,4)
 # Independent interior mount holes for future trim and handle.
 # Upper round handle mount: photo-informed location (estimated), separate from service holes.
 bore(q,s,548,-1664,9.0)
 for y,z in [(290,-1775),(290,-2195),(529,-1798),(537,-2030),(548,-2280),(423,-1640),(429,-2406)]:bore(q,s,y,z,4.8)
 save_door('inner-'+side,[q])
 # Continuous pressed hat-section belt reinforcement (open profile).
 st=[]
 for u in (0,.10,.25,.42,.60,.78,.92,1):
  y=belt(u)-31;z=mix(edge(y,0)-24,edge(y,1)+24,u);st.append((pt(s,y,z,-8),21,4.0))
 q=channel('slide_door.'+side+'.belt_open_hat_reinforcement',st,s,beam)
 save_door('belt-reinf-'+side,[q])
 # Hollow intrusion tube behind outer skin, separately inspectable.
 pts=[]
 for u,y in ((.045,347),(.20,357),(.40,369),(.60,386),(.80,409),(.95,425)):
  z=mix(edge(y,0)-14,edge(y,1)+14,u);pts.append(pt(s,y,z,-17))
 metadata[side]['beamPoints']=pts
 q=tube('slide_door.'+side+'.curved_intrusion_beam',pts,8.0,beam,N=28)
 cut(q,tube('_beam_inner_lumen',[(x,y,z+3 if j==0 else z-3 if j==len(pts)-1 else z) for j,(x,y,z) in enumerate(pts)],5.1,beam,N=28))
 save_door('intrusion-beam-'+side,[q])
 # Full window frame with finite thickness, real open aperture, tapered
 # trailing seam aligned to the prior rear-quarter panel and roof rail.
 outer_yz=[];inner_yz=[]
 # Front lower corner to roof. Aperture is inset along both y and z.
 for j in range(35):
  t=j/34;y=mix(598,1096,t);yy=mix(623,1072,t);outer_yz.append((y,frontwin(y)));inner_yz.append((yy,frontwin(yy)-25))
 for j in range(1,25):
  t=j/24;y=1096;yy=1072;outer_yz.append((y,mix(frontwin(y),rearwin(y),t)));inner_yz.append((yy,mix(frontwin(yy)-25,rearwin(yy)+25,t)))
 for j in range(1,35):
  t=j/34;y=mix(1096,636,t);yy=mix(1072,661,t);outer_yz.append((y,rearwin(y)));inner_yz.append((yy,rearwin(yy)+25))
 for j in range(1,24):
  t=j/24;u=1-t;y=belt(u)+4;yy=y+25
  outer_yz.append((y,mix(rearwin(636),frontwin(598),t)))
  inner_yz.append((yy,mix(rearwin(661)+25,frontwin(623)-25,t)))
 N=len(outer_yz);vs=[winpt(s,y,z,dx) for dx in (-4,-15) for a in (outer_yz,inner_yz) for y,z in a];fs=[]
 for j in range(N):
  k=(j+1)%N;fs.extend(((j,k,N+k,N+j),(2*N+j,3*N+j,3*N+k,2*N+k),(j,2*N+j,2*N+k,k),(N+j,N+k,3*N+k,3*N+j)))
 q=mesh('slide_door.'+side+'.continuous_window_frame',vs,fs,paint,True)
 # Real slot along full lower rail, reserved for later separate panes.
 def slit(u,v):
  y=belt(u)+.5+37*v;z=mix(-1605,-2460,u)
  return winpt(s,y,z,-12.4)
 metadata[side]['slotSamples']=[]
 for u in (.18,.42,.70):
  a=slit(u,0);b=slit(u,1);metadata[side]['slotSamples'].append(dict(start=[a[0]+s*2.9,a[1],a[2]],end=[b[0]+s*2.9,b[1],b[2]]))
 cut(q,sheet('_window_through_slot',slit,72,12,(s*5.8,0,0),black))
 # Upper roller mounting provision, two actual bores in front upper corner.
 for yy in (1054,1076):bore(q,s,yy,-1615,3.2)
 save_door('window-frame-'+side,[q])
 # Separate rear fixed-window divider, continuous U channel and pierced
 # lower extension. Keeping gap to upper frame until glass package.
 pts=[(y,dividerz(y)) for y in [662.5+j*(1069-662.5)/30 for j in range(31)]]
 q=run_channel('slide_door.'+side+'.window_division_open_guide',s,pts,black)
 save_door('division-'+side,[q])
 # The movable main pane has front and rear lower guide channels; the
 # fixed rear light does not pass into the lower door.
 for key,z0,z1 in [('front-guide',-1641,-1638),('rear-guide',-2290,-2297)]:
  st=[(pt(s,y,z,-31.7),18,5.2) for y,z in [(282,z0),(392,mix(z0,z1,.5)),(520,z1),(565,z1)]]
  q=channel('slide_door.'+side+'.'+key,st,s,inner)
  save_door(key+'-'+side,[q])
 # Separate pressed inner-panel reinforcement bracket with genuine lightening
 # slot and clearance holes. Model is not a real roller/load specification.
 def bracketp(u,v):
  y=463+68*v;z=-2424+38*u
  # Conform to canonical inner pressing rather than using detached flat
  # block. Positive side of its actual pressed wall with narrow clearance.
  t=cl((z-(edge(y,0)-15))/((edge(y,1)+15)-(edge(y,0)-15)))
  a=bottom(t)+12;b=belt(t)-21;v0=cl((y-a)/(b-a))
  raised=6*sin(pi*t)*sin(pi*v0)-3*exp(-((y-510)/23)**2)
  return pt(s,y,z,-47+raised+.65)
 q=sheet('slide_door.'+side+'.inside_panel_bracket_no3',bracketp,14,20,(s*2.8,0,0),inner,True)
 rect(q,s,502,-2405,27,19,4)
 for y in (476,524):bore(q,s,y,-2405,4.3)
 save_door('bracket-'+side,[q])
(P/'rear_slide_door_positions.json').write_text(json.dumps(dict(assets=pos,datum=dict(lower=LOWER,belt=[594,632],doorHandleMounts=MOUNT,bodyFront='b-pillar',bodyRear='quarter',windowDivision=[(620,-2297),(1090,-2348)],sides=metadata)),indent=2)+'\n')
print('REAR_SLIDE_DOOR_SHELLS',len(pos))
