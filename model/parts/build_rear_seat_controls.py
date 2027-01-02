"""Original rear SEPA recliner trim, handles and right connecting tube.
EPC 710579P; approximate static visual reconstruction, no lock function.
"""
from pathlib import Path
from mathutils.geometry import convex_hull_2d
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-rear-seat-control-'"))
plastic=mat('Medium gray moulded rear recliner protective cover',(.22,.245,.255),.01,.75)
grip=mat('Textured medium gray molded lever grip',(.145,.164,.175),.015,.83)
shaft=mat('Blackened steel release shaft and connecting tube',(.19,.21,.22),.76,.42)
N=64
def ring_lathe(n,levels,m,sg=1):
 # Closed ring cross section, with optional hex outer radius.
 V=[];F=[]
 for x,r,hexagon in levels:
  for j in range(N):
   a=2*pi*j/N;k=r*cos(pi/6)/cos((a+pi/6)%(pi/3)-pi/6) if hexagon else r
   V.append((sg*x,k*cos(a),k*sin(a)))
 for j in range(len(levels)):
  i=(j+1)%len(levels)
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,i*N+l,i*N+k))
 return mesh(n,V,F,m,True)
def solid_lathe(n,levels,m):
 V=[];F=[]
 for level in levels:
  x,r,*h=level;he=h[0] if h else 0
  for j in range(N):
   a=2*pi*j/N;k=r*cos(pi/6)/cos((a+pi/6)%(pi/3)-pi/6) if he else r;V.append((x,k*cos(a),k*sin(a)))
 for j in range(len(levels)-1):
  for k in range(N):l=(k+1)%N;F.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 a=len(V);V.extend([(levels[0][0],0,0),(levels[-1][0],0,0)])
 for j in range(N):l=(j+1)%N;F.extend([(a,l,j),(a+1,(len(levels)-1)*N+j,(len(levels)-1)*N+l)])
 return mesh(n,V,F,m,False)
def triang(o):
 bpy.context.view_layer.objects.active=o;m=o.modifiers.new('Actual apertures triangulated','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=m.name)
def cap(a,b,ra,rb):
 pts=[(p[0]+r*cos(2*pi*j/N),p[1]+r*sin(2*pi*j/N)) for p,r in [(a,ra),(b,rb)] for j in range(N)]
 return [pts[i] for i in convex_hull_2d([Vector(x) for x in pts])]
def shield(n,sg,ry,rz,capped=False):
 # Continuous open-backed moulded shell. Rounded taper, integral
 # rolled rim, a true hollow cavity and optional central shaft aperture.
 V=[];F=[]
 def rim(x,k,dy=0):
  return [(sg*x,dy+(ry*k)*cos(2*pi*j/N),rz*k*sin(2*pi*j/N)*(1+.10*cos(2*pi*j/N))) for j in range(N)]
 def hole(x,r):return [(sg*x,r*cos(2*pi*j/N),r*sin(2*pi*j/N)) for j in range(N)]
 profiles=[rim(4.2,.94),rim(5.6,1),rim(21.7,1),rim(30.0,.86),rim(33.5,.72)]
 if not capped:
  profiles += [hole(33.5,5.5),hole(31.2,5.5)]
 else:
  profiles += [hole(33.5,.7),hole(31.2,.7)]
 profiles += [rim(31.2,.685),rim(28.6,.80),rim(21.2,.92),rim(5.9,.92),rim(4.2,.86)]
 # Inner and outer surfaces share real rim; centre hole closed by two
 # separate triangulated disks only on the capped inner hinge shield.
 for a in profiles:V.extend(a)
 for j in range(len(profiles)):
  k=(j+1)%len(profiles)
  if capped and j==5:continue
  for i in range(N):l=(i+1)%N;F.append((j*N+i,j*N+l,k*N+l,k*N+i))
 if capped:
  F.extend([tuple(range(5*N,6*N)),tuple(reversed(range(6*N,7*N)))])
 q=mesh(n,V,F,plastic,True)
 # True mounting screw bores through the outer face, exact location
 # approximate. Capped cover has two, external cover one.
 holes=[(-14,-11)] if not capped else [(-12,-11),(12,11)]
 for y,z in holes:
  cut(q,cyl('_moulded_screw_bore',2.35,15,(sg*32.35,y,z),plastic,'X',N=48))
 triang(q)
 return q,holes
# One shared release lever and one shared shaft (EPC same handle both sides).
# True through aperture in tapered rounded paddle, axis of shaft verified.
L=cap((0,0),(53,0),10.4,8.2) # z, y
q=pierced('rear_recline_handle.moulded_rounded_paddle',L,[circle(0,0,5.15,64)],lambda z,y,d:(36.0+d,y,z),8.0,grip)
finish('lever',[q],'Ручка рычага освобождения задней спинки (серый тип F)','Rear reclining release handle, medium gray Type F','72507-28011-B5 (пластиковая часть)',(0,0,0))
q=solid_lathe('rear_recline_handle.axis_stub',[(.25,4.6),(9,4.6),(10,4.3),(33.9,4.3),(34.0,6.5),(35.75,6.5),(35.8,4.95),(44,4.95),(44.1,2.95),(48,2.95)],shaft)
finish('shaft',[q],'Ось рукоятки освобождения задней спинки (схема)','Rear reclining release handle shaft','72507-28011-B5 (внутренняя часть, размеры оценочные)',(0,0,0))
q=ring_lathe('rear_recline_handle.hex_nut_with_bore',[(44.25,3.15,0),(47.75,3.15,0),(47.8,5.8,1),(44.2,5.8,1)],zinc)
finish('nut',[q],'Гайка крепления рукоятки регулятора','Rear reclining handle retaining nut','90179-06299 (геометрия оценочная)',(0,0,0))
# One common screw model, mounted through every catalogue cover bore.
q=solid_lathe('recline_cover.round_flange_screw',[(23.0,1.95,0),(33.65,1.95,0),(33.7,4.25,0),(34.7,4.25,0),(36.5,3.6,0)],zinc)
# Cross recess in visible head; not exact screw head standard.
cut(q,box('_cross_recess_a',(36.45,0,0),(2.0,1.15,5.8),zinc,0));cut(q,box('_cross_recess_b',(36.45,0,0),(2.0,5.8,1.15),zinc,0));triang(q)
finish('screw',[q],'Винт крепления пластикового кожуха задней спинки','Rear reclining plastic cover screw','90167-40044 (геометрия оценочная)',(0,0,0))
data=json.loads((P/'rear_seat_adjusters_positions.json').read_text())['datum'];datum=[]
for a in data:
 n=a['name'];side=a['name'][:2]
 if n=='lh-inner':continue
 out=-a['sg'];x=a['x']-out*10;y=a['pivotY'];z=a['pivotZ']
 capped=n=='rh-inner'
 refs={'rh-outer':'71833-46010-B5','lh-outer':'71834-46010-B3','rh-inner':'72551-46010-B3'}
 labels={'rh-outer':'Правый наружный','lh-outer':'Левый наружный','rh-inner':'Правый внутренний'}
 RY,RZ=(28,25) if n=='rh-outer' else (27.5,24.5) if n=='lh-outer' else (25,23)
 # Unique covers with matching handed contours. All position coordinates
 # use the actual common pivot. Rotate shared handle pieces for LH.
 q,holes=shield(n+'.hollow_reclining_cover',out,RY,RZ,capped)
 finish(n+'-cover',[q],labels[n]+' пластиковый кожух регулятора задней спинки',n+' rear seat reclining protection cover',refs[n],(0,0,0))
 place(n+'-cover',n+'-cover',x,z,side,n+'-cover',[out*.12,.035,0],dy=y)
 for j,(hy,hz) in enumerate(holes):
  place(n+'-screw-'+str(j),'screw',x,z+hz,side,n+'-fasteners',[out*.16,.02,0],dy=y+hy)
  if out<0:instances[-1]['r']=[0,0,pi]
 if not capped:
  for k,ex in [('lever',[out*.19,.035,.045]),('shaft',[out*.11,0,0]),('nut',[out*.23,0,.015])]:
   place(n+'-'+k,k,x,z,side,n+'-controls',ex,dy=y)
   if out<0:instances[-1]['r']=[0,0,pi]
 datum.append(dict(name=n,x=x,y=y,z=z,out=out,holes=holes,capped=capped))
# Right connecting pipe identified on SEPA from 05.1997; left pipe not
# confirmed for model year 2000. Actual axial hollow tube, no function claim.
a,b=199.6,466.4
q=ring_lathe('rear_reclining_connecting_pipe.open_tube',[(0,4.25,0),(b-a,4.25,0),(b-a,6.2,0),(0,6.2,0)],shaft)
finish('pipe-rh',[q],'Соединительная трубка правого регулятора задней спинки','RH rear reclining connecting pipe','72345-46010 (SEPA; размеры оценочные)',(0,0,0))
place('pipe-rh','pipe-rh',a,data[0]['pivotZ'],'rh','rh-pipe',[0,-.08,.12],dy=data[0]['pivotY'])
(P/'rear_seat_controls_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum,pipe=[a,b,data[0]['pivotY'],data[0]['pivotZ']]),ensure_ascii=False,indent=2)+'\n')
print('REAR_CONTROLS',len(assets),len(instances))
