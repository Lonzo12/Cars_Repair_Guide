"""Static external front inner buckle reconstruction, early 2000 EXZ10.
EPC 710567; visual approximation only. No latch internals, operating
mechanism, safety/strength/repair or electrical schematics.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(h.replace("'body-seat-cushion-'","'body-front-belt-buckle-'"))
black=mat('Dark matte buckle polymer',(.055,.063,.073),.012,.73)
topmat=mat('Textured charcoal buckle bezel',(.076,.087,.096),.012,.78)
red=mat('Red exterior release button',(.64,.035,.028),.005,.72)
metal=mat('Gray zinc metal mounting eye',(.53,.57,.60),.73,.38)
stemmat=mat('Gray static stalk core',(.24,.27,.30),.66,.49)
bootmat=mat('Black soft protective sleeve',(.035,.043,.049),.01,.85)
REF='73230-46020-C0 / 73240-46010-C0 · часть сборки'
AX=193.0;AY=268;AZ=-1375
BX=139.0;BY=410.0;BZ=-1359.0
def mix(a,b,t):return a+(b-a)*t
def smoothstep(t):t=min(1,max(0,t));return t*t*(3-2*t)
def roundcorners(c,frac=.18,steps=9):
 out=[]
 for j,p in enumerate(c):
  a=c[j-1];b=c[(j+1)%len(c)]
  q=tuple(p[k]+frac*(a[k]-p[k]) for k in (0,1));r=tuple(p[k]+frac*(b[k]-p[k]) for k in (0,1))
  for k in range(steps):
   t=k/(steps-1);out.append(tuple((1-t)**2*q[i]+2*t*(1-t)*p[i]+t*t*r[i] for i in (0,1)))
 return out
# The metal eye fits the existing educational frame's rear inner bore.
# The short protected stalk follows the eye; no rated attachment
# geometry or actual assembly/repair details are asserted.
L=roundcorners([(-11,-5),(-7,-10),(6,-11),(12.5,-7),(12.5,7),(6,11),(-7,10),(-11,5)],.20)
q=pierced('buckle.mounting_eye_visible_bore',L,[circle(0,0,5.55,64)],lambda y,z,d:(d,y,z),1.6,metal)
finish('eye',[q],'Металлическая проушина внутреннего замка переднего ремня (схема)','Illustrative inner front belt buckle mounting eye',REF,(0,0,0))
# Rounded opaque outer housing with genuine top recess and bottom passage
# for the stalk. There is no functional locking mechanism inside.
q=box('buckle.rounded_outer_shell',(0,-.7,0),(27.6,47.8,43.2),black,3.4)
cut(q,box('_open_top_recess',(0,10.0,0),(22.6,34,38.0),black,2.0))
cut(q,box('_stalk_passage',(0,-22.5,0),(12.5,12.0,24.8),black,1.0))
# The top cavity and bottom passage are connected by one shallow
# display channel to let viewers inspect the shell without hidden internals.
cut(q,box('_opaque_shell_visual_channel',(0,-11.8,0),(12.0,15.0,24.0),black,1.0))
finish('housing',[q],'Чёрный наружный корпус внутреннего замка ремня','Front buckle outer housing, nonfunctional visual',REF,(0,0,0))
# Separate top bezel with two real apertures: narrow tongue mouth and a
# red-button opening. The button is a static external visual part.
L=rr(0,0,26.9,42.5,4.2)
H=[rr(-6.1,0,12.3,32.4,2.3),rr(7.25,0,5.3,28.0,1.5)]
q=pierced('buckle.top_bezel_open_mouth',L,H,lambda x,z,d:(x,23.5+d,z),3.0,topmat)
finish('bezel',[q],'Верхняя накладка замка с открытым входом для язычка','Buckle top bezel with actual mouth opening',REF,(0,0,0))
q=box('buckle.red_exterior_release_button',(-6.1,25.5,0),(11.3,4.0,31.4),red,1.1)
finish('button',[q],'Красная наружная кнопка замка переднего ремня','Red exterior buckle release button (static)',REF,(0,0,0))
# Stalk bends from frame-eye to the buckle, inside the virtual seat gap.
# Its core and opaque protective sleeve are illustrative, not working
# restraint parts. LH and RH use handed paths preserving world Z.
stations=[(193.4,282.1,-1412),(181.0,284.5,-1411.9),(170.8,286.0,-1411.6),
          (159.0,298,-1410.0),(150.5,311,-1407.5),(142.5,333,-1403.0),
          (139.2,356,-1399.3),(139,376,-1396.4),(139,391,-1396)]
def rounded_path(coords):
 p=[Vector(a) for a in coords];out=[p[0]]
 def line(a,b):
  n=max(1,math.ceil((b-a).length/2.1));out.extend(a+(b-a)*(k/n) for k in range(1,n+1))
 for k in range(1,len(p)-1):
  a,b,c=p[k-1:k+2];r=min(7,(b-a).length*.31,(c-b).length*.31)
  a0=b-(b-a).normalized()*r;c0=b+(c-b).normalized()*r;line(out[-1],a0)
  out.extend((1-t)**2*a0+2*t*(1-t)*b+t*t*c0 for t in (j/6 for j in range(1,7)))
 line(out[-1],p[-1]);return out
stations=[(x,y,z+37) for x,y,z in stations]
path=rounded_path(stations);origin=Vector((160,330,-1368))
def sweep(side,sg,thin):
 source=path if thin else [p for p in path if p.y>=285.0]
 pts=[Vector((p.x-origin.x,p.y-origin.y,sg*(p.z-origin.z))) for p in source]
 # The sleeve opens at both ends around a separate illustrative core.
 if thin:profiles=[rr(0,0,16.2,2.25,.72)]
 else:profiles=[rr(0,0,22.0,6.0,2.0),rr(0,0,17.6,3.4,1.1)]
 V=[];F=[];N=len(profiles[0]);K=len(pts)*N
 for cross in profiles:
  assert len(cross)==N
  for j,p in enumerate(pts):
   tan=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized();u=(Vector((0,0,1))-tan*tan.z).normalized();v=tan.cross(u).normalized()
   V.extend(tuple(p+u*x+v*y) for x,y in cross)
 for layer in range(len(profiles)):
  off=layer*K
  for j in range(len(pts)-1):
   for k in range(N):l=(k+1)%N;F.append((off+j*N+k,off+j*N+l,off+(j+1)*N+l,off+(j+1)*N+k))
 if thin:
  F.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 else:
  for j in (0,len(pts)-1):
   for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,K+j*N+l,K+j*N+k))
 return mesh(side+('.illustrative_stalk_core' if thin else '.open_ended_protective_sleeve'),V,F,stemmat if thin else bootmat,True)
def pl(n,asset,side,x,y,z,group,e,rotation=None):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=rotation if rotation is not None else [0,0 if sg>0 else pi,0],side=side,group=side+'-'+group,ex=[-sg*e[0],e[1],e[2]]))
datum=[]
for side,sg in [('rh',1),('lh',-1)]:
 ref='73230-46020-C0' if sg>0 else '73240-46010-C0'
 for k,thin in [('core',True),('sleeve',False)]:
  finish(k+'-'+side,[sweep(side,sg,thin)],('Условная стойка замка ' if thin else 'Полый защитный чехол стойки замка ')+('правого' if sg>0 else 'левого')+' переднего ремня',('Illustrative inner buckle stalk core ' if thin else 'Open-ended protective stalk sleeve ')+side.upper(),ref+' · часть сборки',(0,0,0))
  pl(k,k+'-'+side,side,origin.x,origin.y,origin.z,'stalk',[.11 if thin else .145,.045,0])
 pl('eye','eye',side,AX,AY,AZ,'eye',[.05,-.045,0])
 for n,e in [('housing',[.16,.10,0]),('bezel',[.16,.155,0]),('button',[.16,.20,0])]:pl(n,n,side,BX,BY,BZ,'housing',e)
 # Reuse the exact existing 90901-19040 exterior model with its axis
 # reoriented to the virtual seat frame, rather than creating a duplicate.
 pl('bolt','existing-90901-19040',side,192.75,AY,AZ,'fasteners',[.10,-.06,0],[0,0,sg*pi/2])
 datum.append(dict(side=side,eye=[AX,AY,AZ],bolt=[192.75,AY,AZ],housing=[BX,BY,BZ],path=[list(q) for q in path]))
(P/'front_belt_buckle_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('FRONT_BELT_BUCKLES',len(assets),len(instances))
