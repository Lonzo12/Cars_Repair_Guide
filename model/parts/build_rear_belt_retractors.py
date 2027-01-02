"""Original static rear outer belt reel visual models, with approximate body packaging.
EXZ10 manual p.149 confirms belt at front of rear quarter trim. Assembly references
are documented separately; no locking, spring or restraint mechanism is modeled.
All dimensions are educational visual estimates, not OEM CAD or repair data.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
# Reuse only the geometric helper definitions and the original woven texture.
h=(P/'build_front_belt_retractors.py').read_text()
exec(h[:h.index('# A common optical drum')].replace("'body-front-belt-retractor-'","'body-rear-belt-retractor-'"))
# Rear reels have a different exterior profile, no electrical connector or
# external pretensioner reproduced. Closed opaque caps conceal all internals.

q=revolve('rear_reel.visible_black_wound_fabric','Z',[(-22.8,18.6),(-22.3,20.7),(-19,21.15),(-8,21.5),(7,21.4),(19,21.2),(22.3,20.7),(22.8,18.6)],belt);add_uv(q)
obs=[q]
for s in (-1,1):
 obs.append(revolve('rear_reel.visible_rolled_flange_'+str(s),'Z',[(s*a,r) for a,r in [(23.05,19.8),(23.45,22),(24.4,22),(24.9,20.5)]],black))
ref='73360-46020-C0 / 73370-46020-C0 · часть сборки'
finish('reel',obs,'Катушка с намотанной лентой заднего ремня','Rear belt wound webbing reel, exterior',ref,(0,0,0))
# Closed, nonfunctional cap silhouettes with molded edge and exterior ribs.
for n,m,R in [('guard-light',ivory,22.7),('guard-dark',dark,23.3)]:
 obs=[revolve('rear_retractor.'+n+'.opaque_rounded_external_cap','Z',[(0,R-1.2),(.9,R),(4.5,R),(6.8,R-1.4),(7.4,R-4)],m)]
 for a in [-1,1]:
  obs.append(box('rear_retractor.'+n+'.integral_rounded_tab',(a*20.2,-12.5,3.7),(8,8,5.1),m,1.2))
 finish(n,obs,('Светлый' if n=='guard-light' else 'Тёмный')+' наружный кожух задней катушки','Rear retractor '+n+' opaque exterior cover',ref,(0,0,0))
# Read the same analytic exterior contour used in the canonical quarter.
# The shape approximates only a visible backing tab, not structural engineering.
from math import exp
def skin(y,z,sg):
 oldx=(-z-1434.6)/1000;oldy=(y+359.85)/1000
 w=842.5-119*(abs(oldx)/2.0225)**9-49*((oldy-.62)/.42)**2-9*exp(-((oldy-.547)/.032)**2)-12*exp(-((oldy-.264)/.036)**2)
 if sg<0:w+=21*exp(-((y-485)/120)**4-((z+2580)/120)**4)
 return w
XM=748;YM=385;ZM=-2708
# One-piece silhouette with folded metal cheek plates, open reel window,
# rounded end mounting tab and an actual clear top slot for future webbing.
for side,sg in [('rh',1),('lh',-1)]:
 r='73360-46020-C0' if sg>0 else '73370-46020-C0'
 # Single continuous main back stamping; top centre has one visible eye.
 zz=sg*4
 L=[(-37,-26),(-42,-19),(-42,19),(-37,26),(27,26),(34,19),(42,zz+13),(56,zz+11),(60,zz+6),(60,zz-6),(56,zz-11),(42,zz-13),(34,-19),(27,-26)]
 # Softened planar corners.
 def rounded(c):
  out=[]
  for i,p in enumerate(c):
   a=c[i-1];b=c[(i+1)%len(c)]
   q=tuple(p[k]+.17*(a[k]-p[k]) for k in (0,1));t=tuple(p[k]+.17*(b[k]-p[k]) for k in (0,1))
   for j in range(9):
    u=j/8;out.append(tuple((1-u)**2*q[k]+2*u*(1-u)*p[k]+u*u*t[k] for k in (0,1)))
  return out
 obs=[pierced(side+'.rear_retractor_open_back_stamping',rounded(L),[rr(-2,0,43,38,6),circle(49,zz,5.8,56),circle(-32,0,4.5,48)],lambda y,z,d:(27+d,y,z),2.0,gold)]
 L=[(-23,-25),(-15,-31),(17,-31),(26,-24),(26,22),(17,29),(-15,29),(-23,23)]
 for k in (-1,1):
  obs.append(pierced(side+'.formed_open_side_cheek_'+str(k),rounded(L),[circle(0,0,10.8,56),circle(16,-19,3,40)],lambda x,y,d:(x,y,k*(25.5+d)),2.05,gold))
 obs.append(pierced(side+'.top_open_webbing_guide',rr(0,0,13,55.0,2.2),[rr(0,0,5.4,46.3,2.1)],lambda x,z,d:(x,28.9+d,z),1.8,bright))
 obs.append(pierced(side+'.lower_open_bridge',rr(-26.9,0,11,55,2.8),[circle(-26.9,z,3,40) for z in (-14,14)],lambda y,z,d:(-23.9+d,y,z),1.7,gold))
 finish('frame-'+side,obs,'Штампованный каркас катушки '+('правого' if sg>0 else 'левого')+' заднего ремня','Rear retractor open stamped frame '+side.upper(),r+' · часть сборки',(0,0,0))
 # A separate non-OEM visual backing support takes the hole toward the
 # existing body contour without modifying factory-like geometry.
 # Right and left have the same visible arrangement but fitted outer ends.
 z0=sg*4;y0=49
 obs=[pierced(side+'.support.pierced_visual_backing_plate',rr(y0,z0,29,32,5),[circle(y0,z0,5.8,56)],lambda y,z,d:(29.3+d,y,z),2.0,bright)]
 for k in (-1,1):
  def fn(u,v):
   y=y0-11+22*v;z=z0+k*(12.9+2.4*u)
   end=skin(YM+y,ZM+sg*z,sg)-XM-1.8
   return 31.05+(end-31.05)*u,y,z
  # Closed thin curved strips: visually separate web plates, no strength spec.
  V=[];F=[];nu=14;nv=10
  for layer in (0,1):
   for j in range(nv+1):
    for i in range(nu+1):
     x,y,z=fn(i/nu,j/nv);V.append((x,y,z+k*layer*1.35))
  N=(nu+1)*(nv+1)
  for j in range(nv):
   for i in range(nu):
    a=j*(nu+1)+i;b=a+nu+1;F.extend([(a,a+1,b+1,b),(N+a,N+b,N+b+1,N+a+1)])
  E=list(range(nu+1))+[(j+1)*(nu+1)+nu for j in range(nv)]+[nv*(nu+1)+i for i in range(nu-1,-1,-1)]+[j*(nu+1) for j in range(nv-1,0,-1)]
  F.extend((a,E[(j+1)%len(E)],E[(j+1)%len(E)]+N,a+N) for j,a in enumerate(E))
  obs.append(mesh(side+'.support.visual_formed_return_'+str(k),V,F,bright))
 finish('support-'+side,obs,'Условная опорная пластина задней катушки '+('справа' if sg>0 else 'слева'),'Illustrative rear quarter backing support '+side.upper(),'Условное крепление; отдельный OEM номер и форма не подтверждены',(0,0,0))
# Generic bolt exterior displayed only. No thread geometry, no torque or
# effective mechanical specification. Shaft fits the illustrative scene bore.
# Instead orient shaft toward body (+X) with head to cabin. A short hex cap.
N=6;V=[];F=[]
for x,r in [(-5.6,6.2),(-4.8,6.9),(-1.1,6.9),(-.2,6.5)]:
 for i in range(N):
  a=2*pi*i/N+pi/6;R=r/cos(pi/6);V.append((x,R*cos(a),R*sin(a)))
for j in range(3):
 for i in range(N):k=(i+1)%N;F.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
F.extend([tuple(reversed(range(N))),tuple(range(3*N,4*N))])
# Separate visual head and shank, flange on the head side, shank on the body side.
obs=[mesh('visual_bolt.hexagonal_exterior_head',V,F,bright),revolve('visual_bolt.flange_and_plain_shank','X',[(-.12,8.5),(1.1,8.5),(1.35,5.0),(8.8,5.0),(9.2,4.4)],bright)]
finish('bolt',obs,'Условный болт крепления задней катушки','Illustrative rear reel fixing bolt','Условный крепёж; OEM и размеры не подтверждены',(0,0,0))
def pl(n,asset,side,x,y,z,grp,ex,r=None):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=r if r is not None else [0,0 if sg>0 else pi,0],side=side,group=side+'-'+grp,ex=[-sg*ex[0],ex[1],ex[2]]))
datum=[]
for side,sg in [('rh',1),('lh',-1)]:
 pl('frame','frame-'+side,side,XM,YM,ZM,'frame',[.025,0,0])
 pl('reel','reel',side,XM,YM,ZM,'reel',[.09,.04,0])
 for k,n in [(-1,'guard-dark'),(1,'guard-light')]:
  pl(n,n,side,XM,YM,ZM+sg*k*28.0,'guards',[.03,.02,sg*k*.075],[0,0 if sg*k>0 else pi,0])
 pl('support','support-'+side,side,XM,YM,ZM,'fasteners',[-.075,.05,0])
 pl('bolt','bolt',side,XM+25.69,YM+49,ZM+4,'fasteners',[.13,.08,0])
 datum.append(dict(side=side,x=XM,y=YM,z=ZM,fix=[XM+27,YM+49,ZM+4]))
(P/'rear_belt_retractor_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('REAR_BELT_RETRACTORS',len(assets),len(instances))
