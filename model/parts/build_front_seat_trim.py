"""Original front seat side shields and hand-operated adjustment controls.
Toyota EPC EXZ10 references; exact plastic color suffix and mechanism unknown.
Educational static geometry; no claim of real seat adjustment function.
"""
from pathlib import Path
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-seat-trim-'"))
h=(P/'build_body_quarter.py').read_text()
def mix(a,b,t):return a+(b-a)*t
exec(h[h.index('def rounded_polygon('):h.index('\n',h.index('return ',h.index('def rounded_polygon(')))])
plastic=mat('Moulded medium grey seat side trim',(.22,.255,.27),.015,.73)
grip=mat('Textured dark gray adjustment handle',(.13,.146,.15),.02,.79)
clipmat=mat('Grey polymer shield retaining clip',(.28,.31,.32),.015,.68)
rodmat=mat('Blackened steel adjustment handle',(.085,.095,.10),.70,.42)
def triang(o):
 bpy.context.view_layer.objects.active=o;m=o.modifiers.new('Triangulate pierced trim','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=m.name)
def roundbar(n,stations,r,m):
 return tube(n,stations,r,m,False,40)
def axial(n,levels,m):
 N=64;V=[];F=[]
 for x,r in levels:
  V.extend((x,r*cos(2*pi*j/N),r*sin(2*pi*j/N)) for j in range(N))
 for k in range(len(levels)-1):
  for j in range(N):l=(j+1)%N;F.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 F.extend([tuple(reversed(range(N))),tuple(range((len(levels)-1)*N,len(levels)*N))])
 return mesh(n,V,F,m,True)
# Dense, constrained front/back skin tessellation makes the rolled
# edge a genuinely curved surface instead of a few long flat facets.
def dist_loop(u,v,L):
 p=Vector((u,v));D=1e10
 for a,b in zip(L,L[1:]+L[:1]):
  a=Vector(a);b=Vector(b);t=b-a;D=min(D,(p-(a+t*max(0,min(1,(p-a).dot(t)/t.length_squared)))).length)
 return D
def curved_shield(n,outline,holes,fn,thickness):
 loops=[outline,*holes];pts=[];edges=[];faces=[]
 for L in loops:
  k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)))
  f=list(range(k,k+len(L)))
  if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))<0:f.reverse()
  faces.append(f)
 for u in range(-235,205,4):
  for v in range(243,291,4):
   if all(dist_loop(u,v,L)>1.4 for L in loops):pts.append((u+.07,v+.09))
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 F=[tuple(f) for f,o in zip(F,of) if len(f)==3 and 0 in o and len(o)==1]
 used=sorted(set(k for f in F for k in f));mp={k:i for i,k in enumerate(used)};V=[V[k] for k in used];F=[tuple(mp[k] for k in f) for f in F];N=len(V)
 vs=[fn(u,v,d) for d in (0,thickness) for u,v in V]
 fs=F+[tuple(N+k for k in reversed(f)) for f in F]
 ct=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
 fs.extend((a,b,b+N,a+N) for (a,b),num in ct.items() if num==1)
 o=mesh(n,vs,fs,plastic,True)
 for f in list(o.data.polygons)[2*len(F):]:f.use_smooth=False
 return o
# Clip wraps into the illustrative front frame aperture and rear slot. Exact retention
# design is unknown, visible studs and compliant shoulders are represented.
q=axial('shield_clip.integral_head_and_stem',[(187.1,2.6),(189.3,3.65),(193.0,3.1),(196,3.1),(197.3,3.9),(199,3.1),(210.5,3.1),(215.0,3.1),(215.25,7.2),(217.7,7.2),(218.5,5.6)],clipmat)
finish('clip',[q],'Клипса боковой накладки переднего сиденья (серый полимер)','Seat side shield clip, illustrative profile','90467-07161-B2',(0,0,0))
for side,sg in [('rh',1),('lh',-1)]:
 cx=sg*385
 for typ,s in [('outer',sg),('inner',-sg)]:
  label=('наружная' if typ=='outer' else 'внутренняя')
  # Profile in local Z,Y. Rolled rim curves inwards around marginal
  # contour, leaving the back open rather than occupying the seat frame.
  if typ=='outer':
   corners=[(-232,260),(-230,286),(-211,289),(-174,288),(-48,289),(114,289),(181,285),(199,272),(195,254),(167,246),(-147,245),(-208,247)]
  else:
   corners=[(-193,261),(-190,285),(-154,289),(-108.5,289),(-105.5,275.8),(-74.5,275.8),(-71.5,289),(127,289),(184,282),(193,268),(183,253),(151,247),(-142,247),(-179,252)]
  outline=rounded_polygon(corners,.16,9)
  holes=[circle(-40,268,4.25,48),circle(127,268,4.25,48)]
  if typ=='outer':holes.append(circle(-217,278,6.4,48))
  def xface(z,y):
   # Rounded return within the final 12 mm of boundary. Sparse actual
   # triangulation is stable as extrusion thickness remains constant.
   d=dist_loop(z,y,outline)
   return 211.8-7.2*max(0,1-d/12)**2
  q=curved_shield(side+'.'+typ+'.shaped_open_back_shield',outline,holes,lambda z,y,d:(s*(xface(z,y)+d),y,z),2.25)
  triang(q)
  n=typ+'-'+side;num={'outer':('71811-20300','71812-20270'),'inner':('71861-46020','71862-46020')}[typ][sg<0]
  finish(n,[q],label.capitalize()+' накладка подушки '+('правого' if sg>0 else 'левого')+' сиденья',f'{typ.title()} front seat side shield {side.upper()}',num+' (цветовой суффикс уточнять)',(0,270,0))
  place(n,n,cx,-1285,side,'shields',[s*.15,-.02,0])
  for n,z in [('rear',-1325),('front',-1158)]:
   place(f'clip-{side}-{typ}-{n}','clip',cx,z,side,'clips',[s*.19,-.025,0],dy=268)
   if s<0:instances[-1]['r']=[0,pi,0]
 # Recline lever is a separate styled paddle on an illustrative shaft,
 # situated outside the shield and aligned to the seatback pivot.
 # Shaft starts outside the prior pin, crosses a real trim aperture.
 q=axial(side+'.adjuster_paddle_pivot_stub',[(198.4,3.65),(207,4.5),(215.1,4.5),(222.0,5.35)],rodmat)
 for v in q.data.vertices:v.co.x*=sg
 # Open palm lever paddle with chamfered molded edges.
 # In Z,Y plane it tapers toward the center pivot and broadens forward.
 L=rounded_polygon([(-223,272),(-224,284),(-210,290),(-189,289),(-160,284),(-148,277),(-149,270),(-166,265),(-197,266),(-215,269)],.20,10)
 lever=pierced(side+'.recline_release_grip',L,[],lambda z,y,d:(sg*(222.3+d),y,z),8.5,grip,False)
 # stub was at world y=0,z=0; move to lever pivot in the same local datum.
 q.location.y+=217*S;q.location.z+=278*S
 n='recline-'+side
 finish(n,[q,lever],'Рычаг освобождения наклона спинки '+('правого' if sg>0 else 'левого')+' сиденья',f'Reclining adjuster release lever {side.upper()}',('72525-16010' if sg>0 else '72526-16010')+' (цветовой суффикс уточнять)',(0,270,0))
 place(n,n,cx,-1285,side,'recline',[sg*.24,0,.04])
# U-shaped, bent round bar spanning both tracks at the front of the cushion.
# Separate handle subassembly; endpoints are illustrative (not operational).
path=[(-134,232,-1136),(-134,237,-1115),(-134,242,-1093)]
for j in range(1,19):
 a=pi-pi/2*j/18;path.append((-114+20*cos(a),242,-1093+20*sin(a)))
path.append((114,242,-1073))
for j in range(1,19):
 a=pi/2-pi/2*j/18;path.append((114+20*cos(a),242,-1093+20*sin(a)))
path.extend([(134,237,-1115),(134,232,-1136)])
q=roundbar('seat_adjuster.integral_U_shaped_handle',path,4.65,rodmat)
finish('slide-handle',[q],'П-образная ручка продольной регулировки переднего сиденья','U-shaped seat track release handle','72201-46010',(0,240,-1100))
for side,sg in [('rh',1),('lh',-1)]:
 place('slide-handle-'+side,'slide-handle',sg*385,-1100,side,'slide',[0,-.10,.12])
(P/'front_seat_trim_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum={'seatCentersX':[-385,385],'clipHolesY':268,'clipHolesZ':[-1325,-1158],'reclinePivotY':278,'reclinePivotZ':-1502}),ensure_ascii=False,indent=2)+'\n')
print('FRONT_SEAT_TRIM',len(assets),len(instances))
