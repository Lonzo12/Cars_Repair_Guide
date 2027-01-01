"""Original EXZ10 aperture trim rubber profiles, not measured factory CAD.
Separate body-mounted seals from door-mounted weatherstrip. Coordinates mm
in legacy vehicle datum; handed presentation is handled by registry."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split('# Common width')[0])
CX=-103.45
rub=material('Soft hollow EPDM seal bulb',(.028,.032,.034,1),.01,.78)
grip=material('Textured edge grip rubber',(.045,.047,.049,1),.02,.82)
roofrub=material('Satin black roof-edge weatherstrip',(.036,.041,.044,1),.02,.68)
def smooth_path(corners,closed=True):
 # Cubic Catmull-Rom sampling preserves the tapered aperture silhouette.
 c=[Vector(p) for p in corners];pts=[]
 for j in range(len(c) if closed else len(c)-1):
  a=c[(j-1)%len(c)] if closed or j>0 else c[j]
  b=c[j];d=c[(j+1)%len(c)]
  e=c[(j+2)%len(c)] if closed or j+2<len(c) else d
  count=max(3,int((d-b).length/13))
  for k in range(count):
   t=k/count;pts.append(.5*((2*b)+(-a+d)*t+(2*a-5*b+4*d-e)*t*t+(-a+3*b-3*d+e)*t*t*t))
 if not closed:pts.append(c[-1])
 return pts
def frame(points,j,side,closed):
 d=(points[(j+1)%len(points)]-points[(j-1)%len(points)] if closed else points[min(j+1,len(points)-1)]-points[max(0,j-1)]).normalized()
 # Project constant width direction onto perpendicular section.
 e=Vector((side,0,0));e=(e-e.dot(d)*d).normalized()
 q=Vector((0,d.z,-d.y)).normalized()
 return e,q
def sweep(n,points,side,profile,mat,closed=True,inner=None):
 N=len(profile);L=2 if inner else 1;vs=[];fs=[]
 for j,p in enumerate(points):
  e,q=frame(points,j,side,closed)
  for ring in [profile,inner] if inner else [profile]:
   vs.extend([tuple(p+a*e+b*q) for a,b in ring])
 stride=N*L
 for j in range(len(points) if closed else len(points)-1):
  k=(j+1)%len(points)
  for l in range(L):
   for i in range(N):
    m=(i+1)%N;a=j*stride+l*N;b=k*stride+l*N
    fs.append((a+i,a+m,b+m,b+i) if l==0 else (a+i,b+i,b+m,a+m))
 if not closed:
  for j in [0,len(points)-1]:
   a=j*stride
   if inner:
    for i in range(N):
     m=(i+1)%N;fs.append((a+i,a+N+i,a+N+m,a+m))
   else:fs.append(tuple(a+i for i in range(N)))
 return mesh(n,vs,fs,mat,True)
# Distinct body opening rim follows the established front/rear sill,
# tapered A/B pillars, lower roof rail and quarter opening. The flange
# and rubbers are educational shape estimates, not a fit measurement.
front=[(779,224,-751),(775,248,-721),(730,350,-715),(728,480,-666),(759,590,-601),(748,680,-647),(731,800,-746),(708,940,-918),(682,1065,-1080),(675,1094,-1133),(674,1098,-1320),(676,1105,-1430),(686,1050,-1452),(708,930,-1450),(739,745,-1440),(764,580,-1430),(776,415,-1420),(781,275,-1411),(778,227,-1378),(776,221,-1150),(776,221,-900)]
rear=[(778,233,-1610),(776,285,-1590),(769,415,-1583),(757,580,-1586),(741,745,-1599),(710,930,-1605),(680,1070,-1608),(675,1110,-1644),(675,1096,-1930),(675,1105,-2240),(678,1100,-2505),(692,1020,-2500),(716,900,-2476),(740,745,-2449),(757,636,-2434),(768,530,-2430),(770,415,-2430),(768,315,-2423),(762,269,-2383),(768,246,-2180),(773,234,-1890),(776,232,-1700)]
# Profile has true open U-channel (edge slot + gripping lips); hollow
# side bulb is separate material in the same physical OEM part.
u=[(-5,-4),(-5,5),(-3.3,5),(-3.3,-1.7),(-1.9,-1.7),(-1.9,1.3),(-.4,1.3),(-.4,-1.7),(1.4,-1.7),(1.4,5),(3.1,5),(3.1,-4)]
def bulb(r1,r2):
 return [(6.2+r1*cos(2*pi*j/20),-.2+r2*sin(2*pi*j/20)) for j in range(20)]
datum={}
for side,s in [('rh',1),('lh',-1)]:
 for key,path in [('front',front),('rear',rear)]:
  pts=smooth_path([(CX+s*(x-(32 if key=='front' else 66)-(105*math.exp(-((y-300)/210)**4-((z+2300)/300)**4) if key=='rear' and s<0 else 0)),y,z) for x,y,z in path])
  if key=='front' and s>0:
   for p in pts:
    w=math.exp(-((p.y-448)/85)**4-((p.z+670)/100)**4);p.z-=36*w;p.x-=33*w
  a=sweep(key+'.'+side+'.flange_grip',pts,s,u,grip)
  b=sweep(key+'.'+side+'.hollow_compression_bulb',pts,s,bulb(3.3,5.1),rub,inner=bulb(2.1,3.9))
  # Save as one modeled manufactured trim weatherstrip, not multiple
  # catalog parts for inseparable cross-section materials.
  n=key+'-'+side;save(n,[a,b]);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-aperture-'+n+'.glb'))
  datum[n]={'path':[list(p) for p in pts], 'position':pos[n]}
 # Narrow longitudinal roof-edge trim distinct from opening loops.
 pts=smooth_path([(CX+s*x,y,z) for x,y,z in [(817,674,-555),(804,770,-677),(785,880,-807),(755,1000,-954),(726,1097,-1085),(703,1110,-1143),(703,1110,-1250),(703,1110,-1520),(703,1110,-1800),(703,1110,-2100),(703,1110,-2380),(724,1101,-2525),(751,1035,-2547),(762,975,-2543)]],False)
 # An open grip channel with an outward-folded flexible blade.
 prof=[(-3,-3),(2,-3),(4,-1),(7,0),(10,4),(8.4,4.7),(5,1.5),(1.8,-.4),(1.8,3.5),(.3,3.5),(.3,-1.4),(-1.5,-1.4),(-1.5,3.4),(-3,3.4)]
 n='roof-'+side;q=sweep(n+'.grip_and_flexible_lip',pts,s,prof,roofrub,False);save(n,[q]);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-aperture-'+n+'.glb'))
 datum[n]={'path':[list(p) for p in pts],'position':pos[n]}
(P/'body_aperture_seal_positions.json').write_text(json.dumps(datum,indent=2)+'\n')
print('BODY_APERTURE_ASSETS',len(pos))
