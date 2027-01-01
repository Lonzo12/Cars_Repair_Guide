"""Four handed SEPA rear seatback adjusters per EPC 710579P.
Original static educational reconstruction, not measured or load-rated.
Common Y-up +Z forward, mm. Separate hardware, actual apertures.
"""
from pathlib import Path
from mathutils.geometry import convex_hull_2d
P=Path(__file__).resolve().parent
src=(P/'build_front_seat_cushions.py').read_text().split('# Actual through-apertures')[0]
exec(src.replace("'body-seat-cushion-'","'body-rear-seat-adjuster-'"))
CS=cos(math.radians(12));SN=sin(math.radians(12));BY=350;BZ=-2377
def T(x,s,d):return (x,BY+s*CS+d*SN,BZ-s*SN+d*CS)
def cap(a,b,ra,rb):
 pts=[(p[0]+r*cos(2*pi*j/64),p[1]+r*sin(2*pi*j/64)) for p,r in [(a,ra),(b,rb)] for j in range(64)]
 return [pts[i] for i in convex_hull_2d([Vector(x) for x in pts])]
def lathe(n,levels,m,axis='X'):
 V=[];F=[];N=64
 for x,r,k in levels:
  for j in range(N):
   a=2*pi*j/N;rad=r if k==0 else r*cos(pi/6)/cos((a+pi/6)%(pi/3)-pi/6)
   c=rad*cos(a);s=rad*sin(a);V.append((x,c,s) if axis=='X' else (c,x,s))
 for j in range(len(levels)-1):
  for i in range(N):l=(i+1)%N;F.append((j*N+i,j*N+l,(j+1)*N+l,(j+1)*N+i))
 a=len(V);V.extend([(levels[0][0],0,0),(levels[-1][0],0,0)] if axis=='X' else [(0,levels[0][0],0),(0,levels[-1][0],0)])
 for i in range(N):l=(i+1)%N;F.extend([(a,l,i),(a+1,(len(levels)-1)*N+i,(len(levels)-1)*N+l)])
 return mesh(n,V,F,m)
# Common shoulder rivet through the actual upper/lower bores.
finish('pivot',[lathe('adjuster.shoulder_rivet', [(-5.2,9,0),(-4.8,9,0),(-4.75,6.15,0),(4.75,6.15,0),(4.8,9,0),(5.2,9,0)],zinc)],'Заклёпка шарнира регулировки задней спинки (схема)','Rear backrest adjuster shoulder pivot','Внутренняя деталь сборки 72710/72720/72730/72740; оценочная',(0,0,0))
# Hex flange fastener, smooth representative shank (thread not measured).
finish('upper-bolt',[lathe('adjuster.upper_flange_bolt',[(-4.6,4.8,0),(2.2,4.8,0),(2.3,8.7,0),(3.7,8.7,0),(3.8,7.6,1),(8,7.6,1)],zinc)],'Болт верхнего крепления регулятора спинки','Rear seatback adjuster upper bolt','91515-81025 (форма и видимая длина оценочные)',(0,0,0))
finish('floor-bolt',[lathe('adjuster.floor_hex_flange_bolt',[(-12,3.9,0),(-.1,3.9,0),(0,7.3,0),(1.45,7.3,0),(1.55,6.6,1),(6,6.6,1)],zinc,'Y')],'Болт нижнего крепления регулятора задней спинки','Rear seatback adjuster lower mounting bolt','91511-60816 (форма и длина оценочные)',(0,0,0))
datum=[]
for name,side,x,sg,ref,ru in [
 ('rh-inner','rh',179,1,'72710-46010','правый внутренний'),
 ('rh-outer','rh',487,-1,'72730-46020','правый наружный'),
 ('lh-inner','lh',51,-1,'72720-46010','левый внутренний'),
 ('lh-outer','lh',-489,1,'72740-46030','левый наружный')]:
 # sg points inward relative to each backrest; upper/lower plates lie
 # behind the foam and next to its tubular frame. Actual profile inferred.
 px=x+sg*18.0;bx=px+3.7 if name=='lh-inner' else px;py,pz=T(x,5,-24)[1:]
 U=cap((5,-24),(80,-15),17.0,12.5)
 H=[circle(5,-24,6.55,64)]+[circle(s,-15,5.35,64) for s in (30,80)]
 # express every unique component in global coordinates with its own origin
 u=pierced(name+'.upper_adjuster_link_with_bores',U,H,lambda s,d,h:T(x+sg*(10.7+h),s,d),3.,frame)
 finish(name+'-upper',[u],'Верхний рычаг регулятора спинки, '+ru,'Rear seatback adjuster upper link '+name,ref+' (элемент сборки)',(x,py,pz))
 place(name+'-upper',name+'-upper',x,pz,side,name+'-upper',[sg*.09,.14,0])
 # Lower plate has a genuine centre bore and rounded elongated weight
 # relief, extends from floor mounting shoe upward to the pivot centre.
 # Two bolted holes in the flange and a thin stamped web; a narrow
 # simulated pressed seam between solids keeps meshes disjoint.
 L=cap((pz,py),(-2474,181),19.5,10.5)
 # clip bottom at 170.5 by using a polygon with rounded end at 181
 hole=cap((-2450,235),(-2430,285),5.3,6.5)
 lo=pierced(name+'.lower_adjuster_support_web',L,[circle(pz,py,6.55,64),hole],lambda z,y,h:(x+sg*(16.3+h),y,z),3.4,rein)
 foot=pierced(name+'.pierced_lower_mounting_flange',rr(px,-2473,28,54,5),[circle(bx,z,4.55,64) for z in (-2490,-2456)],lambda a,z,h:(a,165.4+h,z),4.8,rein)
 finish(name+'-lower',[lo,foot],'Опора регулятора спинки, '+ru,'Rear seatback adjuster lower support '+name,ref+' (элемент сборки)',(x,py,pz))
 place(name+'-lower',name+'-lower',x,pz,side,name+'-lower',[-sg*.09,-.12,-.08])
 # Symmetric pin centered between the real coaxial plates.
 place(name+'-pivot','pivot',x+sg*15.2,pz,side,name+'-pivot',[sg*.13,0,.025],dy=py)
 for j,s in enumerate((30,80)):
  _,y,z=T(x,s,-15);place(name+'-upper-bolt-'+str(j),'upper-bolt',x+sg*12.1,z,side,name+'-fasteners',[sg*.15,.04,0],dy=y)
  if sg<0:instances[-1]['r']=[0,pi,0]
 for j,z in enumerate((-2490,-2456)):
  place(name+'-floor-bolt-'+str(j),'floor-bolt',bx,z,side,name+'-fasteners',[0,.095,-.05],dy=170.3)
 datum.append(dict(name=name,x=x,sg=sg,px=bx,pivotY=py,pivotZ=pz,ref=ref))
(P/'rear_seat_adjusters_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('REAR_ADJUSTERS',len(assets),len(instances))
