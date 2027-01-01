"""Original EXZ10 rear deck sill cover and five separately inspectable 64716E clips.
EPC 640245-B, 2000 EXZ10 removed-cover front/back photos. Educational estimate."""
import json,math,bpy,bmesh
from pathlib import Path
from math import sin,cos,pi,exp
from mathutils import Vector
P=Path(__file__).resolve().parent
# Export only the existing canonical lower-back panel, preserving local
# datum and original pressing. Its new top return is integral, not a
# duplicate physical model. This is the same implementation used by the
# full floor generator.
floor=(P/'build_body_floor.py').read_text()
exec(floor.split("# Front passenger foot wells")[0])
exec(floor[floor.index('def back_panel():'):floor.index('# Pressed brackets and reinforcements')])
# The two new GLBs use common body datum directly.
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0].replace("'body-roof-'+n+'.glb'","'body-deck-sill-'+n+'.glb'"))
# Floor functions are reset by roof helper; retain only the common flange
# curve, offset by shared datum.
def rearz(x):
 dx=x-CX
 return -3409+15*(abs(dx)/670)**5+14*sum(exp(-((dx-u)/35)**4) for u in (-500,-330,-160,0,160,330,500))*sin(pi*(415-238)/194)
grey=material('Dark grey grained deck trim polymer',(.235,.251,.267,1),.01,.83)
ribmat=material('Hidden charcoal injection moulding ribs',(.124,.138,.151,1),.015,.83)
clipmat=material('Dark grey moulded trim clip',(.20,.216,.232,1),.01,.78)
assets={};instances=[];sites=[]
def finish(n,obs,ru,en,ref,origin=None):
 save(n,obs,origin);assets[n]=dict(ru=ru,en=en,ref=ref,p=pos[n])
def put(n,asset,p,g,ex=(0,.09,.10),vis=True):
 instances.append(dict(id=n,asset=asset,p=[round(v,9) for v in p],r=[0,0,0],group=g,ex=list(ex),visible=vis))
# A one-piece moulded contour: no central lock hole on the side-latching
# EXZ10. The photographed cover has a narrow horizontal upper clip lip,
# rounded shoulders, subtly concave broad face, lower edge return and
# exposed reinforcing ribs on the reverse.
def profile(x):
 t=abs((x-CX)/620);r=rearz(x);lower=280+45*t**8+20*exp(-((abs(x-CX)-580)/82)**4)
 # z forward toward luggage compartment; outer visible face is +Z.
 # Middle is gently convex; the relief around outer ends follows the
 # curved rear roof/quarter joint and not the unused hatch-lock hole.
 W=82-8*t*t-35*exp(-((abs(x-CX)-485)/43)**4);z=r+W
 # ordered centre surface from rear edge across upper lip and down skirt.
 return [(r+4,419),(r+.28*W,420),(r+.63*W,420),(r+.87*W,420),(z,416),(z+5,405),(z+9,lower+(416-lower)*.72),(z+12,lower+(416-lower)*.45),(z+10,lower+(416-lower)*.21),(z+5,lower+5),(z-1,lower),(z-7,lower)]
# Each cross-section is paired with an inner contour, making a true
# thin-wall shell with open reverse face, closed manifold ends and edges.
def section(x):
 a=[Vector(p) for p in profile(x)];out=[]
 for j,p in enumerate(a):
  t0=(a[j]-a[j-1]).normalized() if j else (a[1]-a[0]).normalized()
  t1=(a[j+1]-a[j]).normalized() if j<len(a)-1 else t0
  n0=Vector((t0.y,-t0.x));n1=Vector((t1.y,-t1.x))
  n=(n0+n1).normalized();out.append(tuple(p+n*(2.3/max(.35,n.dot(n0)))))
 return [tuple(p) for p in a]+list(reversed(out))
def sweep(n,lo,hi,fn,N,mat):
 V=[];F=[]
 for i in range(N+1):
  x=lo+(hi-lo)*i/N;V.extend((x,y,z) for z,y in fn(x))
 k=len(fn(lo))
 for i in range(N):
  for j in range(k):
   l=(j+1)%k;F.append((i*k+j,i*k+l,(i+1)*k+l,(i+1)*k+j))
 F.extend([tuple(reversed(range(k))),tuple(range(N*k,(N+1)*k))])
 return mesh(n,V,F,mat,True)
q=sweep('deck_sill.moulded_curved_top_lip_and_vertical_skirt',CX-620,CX+620,section,180,grey)
bpy.context.view_layer.objects.active=q;tri=q.modifiers.new('Triangulated shell for genuine clip openings','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=tri.name)
for i,dx in enumerate((-535,-250,0,250,535),1):
 x=CX+dx;z=rearz(x)+43
 cut(q,cyl('_deck_sill_retainer_hole',3.0,40,(x,420,z),grey,N=64,axis='Y'))
 sites.append(dict(id='clip-'+str(i),p=[x,420,z],radius=3.0,bodyRadius=2.8))
# Reverse moulded webs and hooked end stiffeners shown by the photo.
# They stop short of the body stamp and are inseparable from the cover.
ribs=[]
for i,dx in enumerate((-565,-410,-345,-190,-18,18,190,345,410,565)):
 x=CX+dx;r=rearz(x);t=abs(dx/620);z=r+82-8*t*t-35*exp(-((abs(x-CX)-485)/43)**4);lower=280+45*t**8+20*exp(-((abs(x-CX)-580)/82)**4)
 def ribprof(xx):
  return [(z-2.1,410),(min(r+47,z-8),409),(min(r+48,z-7),400),(z-13,lower+(416-lower)*.70),(z-9,lower+17),(z-3,lower+10),(z-1.6,lower+13),(z+5,lower+(416-lower)*.45),(z+4,lower+(416-lower)*.77)]
 ribs.append(sweep('deck_sill.integral_reverse_web_'+str(i),x-1.35,x+1.35,ribprof,1,ribmat))
# Five moulded support rings surround but do not block through-holes.
def ringY(n,prof,mat,origin=(0,0,0),N=48):
 V=[];F=[];x,y,z=origin
 for r,h in prof:
  V.extend((x+r*cos(2*pi*j/N),y+h,z+r*sin(2*pi*j/N)) for j in range(N))
 for l in range(len(prof)):
  k=(l+1)%len(prof)
  for i in range(N):
   j=(i+1)%N;F.append((l*N+i,l*N+j,k*N+j,k*N+i))
 return mesh(n,V,F,mat,True)
for site in sites:
 x,y,z=site['p'];ribs.append(ringY('deck_sill.integral_clip_boss',[(5.2,-2.25),(5.2,-3.45),(3.05,-3.45),(3.05,-2.25)],ribmat,(x,y,z)))
finish('cover',[q,*ribs],'Задняя формованная накладка порога багажника','Rear deck trim cover, curved lip and ribbed skirt','64716-46010-B1')
put('cover','cover',pos['cover'],'trim',(0,.14,.17))
# 5 mm push fastener with a rounded head, slotted flexible hollow stem
# and four actual retaining fingers. No fabricated exact clip geometry.
q=cyl('deck_sill_clip.rounded_head',7.0,1.8,(0,1.0,0),clipmat,N=64)
cap=cyl('deck_sill_clip.low_crowned_center',5.5,.65,(0,2.0,0),clipmat,N=64)
stem=ringY('deck_sill_clip.hollow_stem',[(2.2,.1),(2.2,-11.5),(1.75,-12.3),(1.0,-12.3),(1.0,.1)],clipmat)
obs=[q,cap,stem]
for i in range(4):
 a=2*pi*i/4
 V=[(r*cos(a)-w*sin(a),y,r*sin(a)+w*cos(a)) for r,y,w in [(2.05,-2.0,-.48),(2.88,-5.2,-.48),(2.55,-7.3,-.48),(1.8,-10.5,-.48),(2.05,-2,.48),(2.88,-5.2,.48),(2.55,-7.3,.48),(1.8,-10.5,.48)]]
 obs.append(mesh('deck_sill_clip.elastic_retaining_finger',V,[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],clipmat))
finish('clip',obs,'Клипса крепления задней накладки порога багажника','Deck trim rear cover push-in plastic retainer','90467-05140-B1',(0,0,0))
for s in sites:put(s['id'],'clip',[v/1000 for v in s['p']],'clips',(0,.10,.03),True)
(P/'body_deck_sill_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,sites=sites),indent=2)+'\n')
print('DECK_SILL_ASSETS',len(assets),'CLIPS',len(sites),flush=True)
