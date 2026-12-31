"""Original EXZ10 rear sliding door glazing, approximate visual reconstruction.
Both panes fit the existing B91 frames/division and their real through slot.
Static closed glass only; no verified regulator travel, factory thickness or seal."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
glass=material('Tempered rear movable blue-green glass, illustrative 3.5 mm',(.31,.56,.59,.31),.05,.14)
fixedglass=material('Tempered rear fixed green tinted glass',(.30,.53,.55,.34),.05,.16)
flock=material('Flocked black rubber window run',(.04,.045,.049,1),.03,.86)
mould=material('Black satin belt moulding',(.035,.043,.046,1),.16,.4)
rub=material('Hollow EPDM perimeter seal',(.035,.039,.042,1),.015,.8)
pad=material('Elastomer glass shoe insert',(.085,.088,.091,1),.02,.75)
zinc=material('Stamped zinc-plated glass support shoe',(.62,.66,.70,1),.78,.39)
def save_g(n,os,origin=None):
 save(n,os,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-glass-'+n+'.glb'))
def swept(n,s,pts,prof,mat,closed=False):
 # Path ascends front, turns rear along top, descends rear; inward is the
 # clockwise normal in the (Y,Z) plane. Closed fixed aperture has same order.
 N=len(prof);vs=[];fs=[]
 for j,(y,z) in enumerate(pts):
  a=Vector(pts[(j-1)%len(pts)] if closed or j>0 else pts[j]);b=Vector(pts[(j+1)%len(pts)] if closed or j<len(pts)-1 else pts[j])
  d=(b-a).normalized();q=Vector((d.y,-d.x))
  for dx,off in prof:
   yy,zz=Vector((y,z))+q*off;vs.append(winpt(s,yy,zz,dx))
 for j in range(len(pts) if closed else len(pts)-1):
  k=(j+1)%len(pts)
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 if not closed:fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 return mesh(n,vs,fs,mat,True)
def along(n,pts,prof,s,mat):
 # Long belt section follows curved local silhouette and true lower slot.
 vs=[];fs=[];N=len(prof)
 for y,z in pts:
  for dx,dy in prof:vs.append(winpt(s,y+dy,z,dx))
 for j in range(len(pts)-1):
  for k in range(N):
   l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))]);return mesh(n,vs,fs,mat,True)
def hollow(n,points,r,ri,mat):
 pts=[Vector(p) for p in points];N=20;vs=[];fs=[]
 for j,p in enumerate(pts):
  d=(pts[(j+1)%len(pts)]-pts[j-1]).normalized();v=d.cross(Vector((1,0,0))).normalized();w=d.cross(v).normalized()
  for rad in (r,ri):vs.extend([tuple(p+rad*(cos(2*pi*k/N)*v+sin(2*pi*k/N)*w)) for k in range(N)])
 for j in range(len(pts)):
  k=(j+1)%len(pts)
  for layer in (0,1):
   for i in range(N):
    l=(i+1)%N;a=j*2*N+layer*N;b=k*2*N+layer*N
    fs.append((a+i,a+l,b+l,b+i) if layer==0 else (a+i,b+i,b+l,a+l))
 return mesh(n,vs,fs,mat,True)
def main_edge(y,k):return frontwin(y)-32.5 if k==0 else dividerz(y)+5.0
def main_bottom(u):
 # Lower edge slightly below the window-frame lower slot, between stampings.
 return 593+33*smooth(u)-5*exp(-((u-.56)/.09)**2)
def main_pt(s,u,v,dx=-7.8):
 y=mix(main_bottom(u),1066.1,v);z=mix(main_edge(y,0),main_edge(y,1),u)
 return winpt(s,y,z,dx)
def fixed_low(u):return 662+8*u
def fixed_edge(y,k):return dividerz(y)-5.8 if k==0 else rearwin(y)+32.0
def fixed_pt(s,u,v):y=mix(fixed_low(u),1066.2,v);return winpt(s,y,mix(fixed_edge(y,0),fixed_edge(y,1),u),-7.8)
def slot_y(z):return belt(cl((-z-1605)/855))
def shoe(n,profile,length,mat):
 N=len(profile);vs=[(x,y,z) for z in (-length/2,length/2) for x,y in profile]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(k,(k+1)%N,N+(k+1)%N,N+k) for k in range(N)]
 return mesh(n,vs,fs,mat)
q=shoe('sliding_glass_shoe.open_steel_channel',[(-4.9,-5.8),(4.9,-5.8),(4.9,2.3),(3.35,2.3),(3.35,-4.4),(-3.35,-4.4),(-3.35,2.3),(-4.9,2.3)],34,zinc)
lug=box('sliding_glass_shoe.pierced_mounting_lug',(0,-13.35,0),(3.1,15,24),zinc,1.3);cut(lug,cyl_x('_regulator_attachment_bore',4,22,(0,-14.5,0)))
save_g('shoe',[q,lug],(0,0,0))
q=shoe('sliding_glass_shoe.open_elastomer_insert',[(-3.1,-4.15),(3.1,-4.15),(3.1,2.0),(2.65,2.0),(2.65,-2.3),(-2.65,-2.3),(-2.65,2.0),(-3.1,2.0)],32,pad)
save_g('shoe-pad',[q],(0,0,0))
shared=[];info={}
for side,s in [('rh',1),('lh',-1)]:
 q=sheet('rear_slide_glass.'+side+'.curved_tempered_movable_pane',lambda u,v:main_pt(s,u,v),72,54,(-s*3.5,0,0),glass)
 save_g('moving-'+side,[q])
 q=sheet('rear_slide_glass.'+side+'.separate_fixed_quarter_light',lambda u,v:fixed_pt(s,u,v),36,54,(-s*3.5,0,0),fixedglass)
 save_g('fixed-'+side,[q])
 # Open flocked U-channel along front/top: actual inner glass edge
 # clear of the frame and division profile, with separate rubber insert.
 pts=[(y,frontwin(y)-26.2) for y in [632+438.5*j/40 for j in range(41)]]
 pts += [(1070.5,mix(frontwin(1070.5)-26.2,dividerz(1070.5)+10, j/28)) for j in range(1,29)]
 prof=[(-14.2,.6),(-4.7,.6),(-4.7,7.7),(-6.3,7.7),(-6.3,2.0),(-12.2,2.0),(-12.2,7.7),(-14.2,7.7)]
 q=swept('rear_slide_glass.'+side+'.front_top_flocked_U_run',s,pts,prof,flock)
 save_g('main-run-'+side,[q])
 # Narrow insert lies inside the existing separate metal division guide.
 pts=[(662.8+j*(1068.6-662.8)/36,dividerz(662.8+j*(1068.6-662.8)/36)) for j in range(37)]
 # Front moveable glass is on +Z side of division: sweep inward normal
 # of upward path is -Z, so reverse profile's side offsets.
 prof=[(-12.25,-1.9),(-4.75,-1.9),(-4.75,-7.4),(-6.1,-7.4),(-6.1,-3.45),(-11.8,-3.45),(-11.8,-7.4),(-12.25,-7.4)]
 q=swept('rear_slide_glass.'+side+'.division_flocked_insert',s,pts,prof,flock)
 save_g('division-run-'+side,[q])
 # Closed seal around distinct fixed pane. It is a genuine open
 # gasket cross-section, not a dark painted plane on the glass.
 pts=[]
 for j in range(32):
  y=mix(658.7,1070.4,j/31);pts.append((y,dividerz(y)-1.9))
 for j in range(1,18):
  y=1070.4;pts.append((y,mix(dividerz(y)-1.9,rearwin(y)+27,j/17)))
 for j in range(1,32):
  y=mix(1070.4,664.6,j/31);pts.append((y,rearwin(y)+27))
 for j in range(1,17):
  t=j/17;y=mix(664.6,658.7,t);pts.append((y,mix(rearwin(664.6)+27,dividerz(658.7)-1.9,t)))
 prof=[(-14.1,.7),(-5.1,.7),(-5.1,7),(-6.3,7),(-6.3,1.9),(-12.35,1.9),(-12.35,7),(-14.1,7)]
 q=swept('rear_slide_glass.'+side+'.closed_fixed_quarter_gasket',s,pts,prof,flock,True)
 save_g('fixed-gasket-'+side,[q])
 # Exterior and interior belt weatherstrips on either side of the true
 # through slot. The lips sit near but do not occupy the glazing plane.
 pts=[(slot_y(z)+37,z) for z in [-1629-j*(655/54) for j in range(55)]]
 q=along('rear_slide_glass.'+side+'.outer_belt_moulding',pts,[(-3.5,0),(-3.5,4.7),(-5.0,5.2),(-6.6,3.7),(-6.8,1.3),(-5.5,.1)],s,mould)
 save_g('outer-belt-'+side,[q])
 q=along('rear_slide_glass.'+side+'.inner_belt_weatherstrip',pts,[(-15.5,0),(-15.5,4.7),(-14.0,5.2),(-12.35,3.6),(-12.2,1.2),(-13.5,.1)],s,flock)
 save_g('inner-belt-'+side,[q])
 # Hollow primary perimeter seal. Routed between door stampings below the
 # belt, around the frame above it, away from roller mounts and glass slot.
 points=[]
 for j in range(26):
  y=mix(239,593,j/25);z=edge(y,0)-10;points.append(pt(s,y,z,-25))
 for j in range(1,42):
  y=mix(593,1092,j/41);z=frontwin(y)-4
  points.append(winpt(s,y,z,-24-12*exp(-((y-1066)/36)**2)))
 for j in range(1,45):
  t=j/44;y=1092;z=mix(frontwin(y)-4,rearwin(y)+4,t);points.append(winpt(s,y,z,-24))
 for j in range(1,42):
  y=mix(1092,636,j/41);points.append(winpt(s,y,rearwin(y)+4,-24))
 for j in range(1,27):
  y=mix(636,265,j/26);points.append(pt(s,y,edge(y,1)+10,-25))
 for j in range(1,50):
  t=j/50;y=mix(265,239,t);z=mix(edge(265,1)+10,edge(239,0)-10,t);points.append(pt(s,y,z,-25))
 q=hollow('rear_slide_glass.'+side+'.continuous_hollow_door_perimeter_seal',points,3.8,2.2,rub)
 save_g('door-seal-'+side,[q])
 # Support shoes at two actual locations on the lower edge; their
 # regulator fastening lugs remain unconnected until the next package.
 for j,u in enumerate((.25,.56)):
  x,y,z=main_pt(s,u,0, -9.55)
  for n,ex in [('shoe',[s*.07,-.09,.02]),('shoe-pad',[-s*.06,-.04,.025])]:
   shared.append(dict(name=n,id=f'{n}-{side}-{j+1}',side=side,p=[x*.001,y*.001,z*.001],ex=ex,rot=[0,0,0]))
 info[side]={'mainBottom':[main_pt(s,u,0,-9.55) for u in (.25,.56)],'mainSamples':[main_pt(s,u,v,-9.55) for u,v in ((.2,.5),(.55,.7),(.8,.3))],'fixedSamples':[fixed_pt(s,u,v) for u,v in ((.25,.3),(.6,.65))],'sealPoints':points}
(P/'body_slide_glazing_positions.json').write_text(json.dumps({'assets':pos,'shared':shared,'datum':info},indent=2)+'\n')
print('BODY_SLIDE_GLAZING_ASSETS',len(pos),'SHARED',len(shared))
