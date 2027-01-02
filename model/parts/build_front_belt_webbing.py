"""EXZ10 front outer belt, illustrative parked ribbon, guide and tongue.
Original visual geometry; no functional restraint engineering, repair,
load, torque, certification, or manufacturing specifications.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
h=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(h.replace("'body-seat-cushion-'","'body-front-belt-webbing-'"))
from mathutils.geometry import delaunay_2d_cdt
grey=mat('Dark gray molded web guide surround',(.22,.24,.25),.015,.76)
steel=mat('Bright stamped belt guide metal',(.55,.59,.61),.78,.4)
gold=mat('Yellow zinc lower anchor exterior',(.48,.43,.25),.73,.42)
black=mat('Dark polymer sliding tongue',(.08,.09,.10),.015,.76)
edge=mat('Woven belt stitched edge',(.035,.040,.046),.005,.98)
wear=mat('Dark woven seatbelt fabric',(.065,.073,.086),.015,.94)
# Original procedural woven repeat, not a downloaded texture.
img=bpy.data.images.new('Original black seatbelt woven repeat',64,64,alpha=True);rng=random.Random(148);px=[]
for j in range(64):
 for i in range(64):
  w=.145+.025*(1 if (i%4<2)==(j%4<2) else -1)+.009*sin(2*pi*i/8)+rng.uniform(-.007,.007)
  px.extend((w*.94,w,w*1.07,1))
img.pixels.foreach_set(px);img.pack();nodes=wear.node_tree.nodes;t=nodes.new('ShaderNodeTexImage');t.image=img;t.extension='REPEAT';wear.node_tree.links.new(t.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
# Shared raw datum at the prior shoulder guide and lower rocker visual anchor.
AX=682.5;AY=905;AZ=-1541.5;LOWX=735;LOWY=173;LOWZ=-1470
def roundcorners(c,frac=.18,steps=9):
 out=[]
 for j,p in enumerate(c):
  a=c[j-1];b=c[(j+1)%len(c)]
  q=tuple(p[k]+frac*(a[k]-p[k]) for k in (0,1));r=tuple(p[k]+frac*(b[k]-p[k]) for k in (0,1))
  for k in range(steps):
   t=k/(steps-1);out.append(tuple((1-t)**2*q[i]+2*t*(1-t)*p[i]+t*t*r[i] for i in (0,1)))
 return out
def distance(p,L):
 p=Vector(p);d=1e9
 for a,b in zip(L,L[1:]+L[:1]):
  a=Vector(a);b=Vector(b);q=b-a;d=min(d,(p-(a+q*min(1,max(0,(p-a).dot(q)/q.length_squared)))).length)
 return d
def dense_panel(n,L,H,fn,t,m,step=3):
 loops=[L,*H];pts=[];edges=[];faces=[]
 for loop in loops:
  k=len(pts);pts.extend(loop);edges.extend((k+i,k+(i+1)%len(loop)) for i in range(len(loop)))
  f=list(range(k,k+len(loop)))
  if sum(a*d-b*c for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]))<0:f.reverse()
  faces.append(f)
 for x in range(math.floor(min(v[0] for v in L)),math.ceil(max(v[0] for v in L)),step):
  for y in range(math.floor(min(v[1] for v in L)),math.ceil(max(v[1] for v in L)),step):
   xy=(x+.13,y+.17)
   if all(distance(xy,q)>.5 for q in loops):pts.append(xy)
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 F=[tuple(f) for f,o in zip(F,of) if len(f)==3 and 0 in o and len(o)==1]
 used=sorted(set(k for f in F for k in f));mp={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(mp[k] for k in f) for f in F];N=len(V)
 vs=[fn(u,v,d) for d in (0,t) for u,v in V];fs=F+[tuple(N+k for k in reversed(f)) for f in F]
 ct=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]));fs.extend((a,b,b+N,a+N) for (a,b),num in ct.items() if num==1)
 return mesh(n,vs,fs,m,False)
def smoothstep(t):t=min(1,max(0,t));return t*t*(3-2*t)
# The guide's upper eye fits between the earlier illustrative bolt and boss;
# the lower opening bends inward below the existing plastic bolt cap.
def gx(y):
 t=smoothstep((-19-y)/17.0);return -11.75-17.95*t
L=roundcorners([(10.5,-9),(10.5,9),(5,13),(-18,13),(-27,28),(-46,28),(-50,22),(-50,-22),(-46,-28),(-27,-28),(-18,-13),(5,-13)],.16)
H=[circle(0,0,5.55,56),rr(-40,0,9.8,48.4,4.0)]
q=dense_panel('shoulder_guide.bent_open_eye_and_belt_slot',L,H,lambda y,z,d:(gx(y)+d,y,z),1.4,steel,2)
finish('guide',[q],'Металлическая направляющая верхней петли переднего ремня (схема)','Illustrative upper shoulder belt guide eye','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
# Rounded plastic surround around the passage, on the cabin-facing side.
L=rr(-40,0,17,55,5.0);H=[rr(-40,0,8.8,47.2,3.7)]
q=dense_panel('shoulder_guide.polymer_surround_open_slot',L,H,lambda y,z,d:(gx(y)-2.55+d,y,z),1.7,grey,2)
finish('guide-surround',[q],'Полимерная окантовка прохода ленты верхней направляющей','Upper belt guide polymer slot surround','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
# Lower anchor as a thin bent visual plate, horizontal mounting eye and
# an elevated slotted loop. All dimensions and mounting positions are estimates.
def lower_y(x):return 173.0+29.0*smoothstep((-11-x)/14.0)-LOWY
L=roundcorners([(14,-8),(13,10),(5,14),(-11,14),(-21,26),(-35,26),(-40,20),(-40,-20),(-35,-26),(-21,-26),(-11,-14),(5,-14)],.16)
H=[circle(0,0,5.65,56),rr(-30,0,8.0,47.7,3.7)]
q=dense_panel('sill_anchor.bent_open_eye_and_webbing_slot',L,H,lambda x,z,d:(x,lower_y(x)+d,z),2.1,gold,2)
finish('lower-anchor',[q],'Нижняя проушина наружного переднего ремня (схема)','Illustrative lower outer webbing anchor eye','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
# Separate flange bolt exterior profile; not functional threads or torque.
h=(P/'build_front_seat_tracks.py').read_text();exec(h[h.index('def radial('):h.index('lev=[(-17,4.4')])
lev=[(-12.0,4.55,'round'),(-11.3,4.8,'round'),(-1.8,4.8,'round'),(-.2,4.9,'round'),(0,9.1,'round'),(1.3,9.1,'round'),(1.5,6.9,'hex'),(5.5,6.9,'hex'),(6.0,6.45,'hex')]
finish('lower-bolt',[radial('sill_anchor.flanged_hex_bolt',lev,steel)],'Наружный болт нижней проушины ремня','Illustrative lower front belt anchor bolt','90901-19040',(0,0,0))
# Real metal tongue plate (only an exterior visual). Wide passage for
# the strap, and a separate visible rectangular aperture at the narrow end.
L=roundcorners([(9,-25.7),(9,25.7),(-7,25.7),(-15,14),(-38,12),(-42,8),(-42,-8),(-38,-12),(-15,-14),(-7,-25.7)],.18)
H=[rr(0,0,5.8,47.2,2.4),rr(-31,0,9.7,7.0,1.8)]
q=dense_panel('belt_tongue.pierced_exterior_metal_plate',L,H,lambda x,z,d:(x,-1.05+d,z),2.1,steel,2)
finish('tongue',[q],'Металлический язычок переднего ремня (внешний вид)','Front belt latch tongue, exterior visual','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
q=dense_panel('belt_tongue.polymer_loop_surround',rr(0,0,19.5,54.5,4.4),[rr(0,0,6.5,46.9,2.5)],lambda x,z,d:(x,1.35+d,z),2.5,black,2)
finish('tongue-surround',[q],'Полимерная накладка направляющей язычка ремня','Polymer sliding tongue trim surround','73210-46020-C0 / 73220-46030-C0 · часть сборки',(0,0,0))
# Continuous static parked textile ribbon. The path is an illustrative
# routing in the existing virtual interior, not actual installation guidance.
# Starts immediately above visible wound web and turns through the guide.
stations=[
 (779,379.8,-1505.5),(779,405,-1505.5),(774,465,-1510),(762,560,-1516),
 (748,590,-1519),(739,602,-1520),(736,607.6,-1520),(731,611.4,-1520),
 (721.5,612.2,-1520),(715.5,618,-1521),(714,637,-1521.9),(700,760,-1530),
 (687,814,-1535),(674,842,-1540),(665,858,-1541.5),(659,865,-1541.5),
 (646,865,-1541.5),(639,859,-1541.5),(639,849,-1541.5),
 (654,760,-1537),(674,650,-1532),(687,550,-1525),(697,430,-1515),
 (701,310,-1500),(704.5,235,-1470),(705,208,-1470),(705,197,-1470)]
def rounded_path(coords):
 p=[Vector(a) for a in coords];out=[p[0]]
 def line(a,b):
  n=max(1,math.ceil((b-a).length/3.0));out.extend(a+(b-a)*(k/n) for k in range(1,n+1))
 for k in range(1,len(p)-1):
  a,b,c=p[k-1:k+2];da=(b-a).length;dc=(c-b).length
  r=min(14,da*.32,dc*.32)
  # Short bends near the slot/seam stay within their visual apertures.
  a0=b-(b-a).normalized()*r;c0=b+(c-b).normalized()*r
  line(out[-1],a0)
  N=max(6,math.ceil((r*2)/1.8))
  out.extend((1-t)**2*a0+2*t*(1-t)*b+t*t*c0 for t in (j/N for j in range(1,N+1)))
 line(out[-1],p[-1]);return out
path=rounded_path(stations)
# Locate the slider precisely on the descending branch, below the guide.
tongue=min((q for k,q in enumerate(path) if k>len(path)*.46 and q.y<600),key=lambda q:abs(q.y-550))
# Closed thin ribbon, narrow beveled edges. Width axes follow the path,
# along projected vehicle Z, with real woven UVs on both broad faces.
def ribbon(side,sg):
 origin=Vector((700,550,-1520));pts=[Vector((p.x-origin.x,p.y-origin.y,sg*(p.z-origin.z))) for p in path]
 # width 44.5 mm, visual thickness 1.15 mm; not OEM measurements.
 w=22.25;t=.575
 cross=[(-w+.22,-t),(w-.22,-t),(w,-t+.18),(w,t-.18),(w-.22,t),(-w+.22,t),(-w,t-.18),(-w,-t+.18)]
 V=[];F=[];N=len(cross);dist=[0.]
 for j,p in enumerate(pts):
  if j:dist.append(dist[-1]+(p-pts[j-1]).length)
  tan=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  u=(Vector((0,0,1))-tan*tan.z).normalized();v=tan.cross(u).normalized()
  V.extend(tuple(p+u*x+v*y) for x,y in cross)
 for j in range(len(pts)-1):
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 F.extend([tuple(reversed(range(N))),tuple(range((len(pts)-1)*N,len(pts)*N))])
 q=mesh(side+'.continuous_parked_woven_ribbon',V,F,wear,True);q.data.materials.append(edge);uv=q.data.uv_layers.new(name='Original black woven belt UV')
 for p in q.data.polygons:
  if p.index>=N*(len(pts)-1) or p.index%N not in (0,4):p.material_index=1
  for k in p.loop_indices:
   j=q.data.loops[k].vertex_index;i,l=divmod(j,N);uv.data[k].uv=((cross[l][0]+w)/5.5,dist[i]/5.5)
 return q
def pl(n,asset,side,x,y,z,group,e):
 sg=1 if side=='rh' else -1
 instances.append(dict(id=side+'-'+n,asset=asset,p=[round((CX+sg*x)*.001,9),round(y*.001,9),round(z*.001,9)],r=[0,0 if sg>0 else pi,0],side=side,group=side+'-'+group,ex=[-sg*e[0],e[1],e[2]]))
datum=[]
for side,sg in [('rh',1),('lh',-1)]:
 ref='73210-46020-C0' if sg>0 else '73220-46030-C0'
 finish('ribbon-'+side,[ribbon(side,sg)],'Наружная текстильная лента '+('правого' if sg>0 else 'левого')+' переднего ремня (статическая компоновка)','Static continuous front outer belt webbing '+side.upper(),ref+' · часть сборки',(0,0,0))
 pl('ribbon','ribbon-'+side,side,700,550,-1520,'ribbon',[.18,0,0])
 pl('guide','guide',side,AX,AY,AZ,'guide',[.08,.055,0]);pl('guide-surround','guide-surround',side,AX,AY,AZ,'guide',[.12,.055,0])
 pl('tongue','tongue',side,tongue.x,tongue.y,tongue.z,'tongue',[.11,0,0]);pl('tongue-surround','tongue-surround',side,tongue.x,tongue.y,tongue.z,'tongue',[.15,.035,0])
 pl('lower-anchor','lower-anchor',side,LOWX,LOWY,LOWZ,'lower',[.06,-.065,0]);pl('lower-bolt','lower-bolt',side,LOWX,LOWY+2.35,LOWZ,'lower',[.13,.045,0])
 datum.append(dict(side=side,guide=[AX,AY,AZ],lower=[LOWX,LOWY,LOWZ],tongue=list(tongue),path=[list(q) for q in path]))
(P/'front_belt_webbing_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('FRONT_BELT_WEBBING',len(assets),len(instances),'tongue',list(tongue),'samples',len(path))
