"""Original EXZ10 left/passenger glove compartment, based on EPC and two
photos of 55550-46010-B1. One catalogue door assembly includes its hollow
ribbed bin, skin, integral hinge ears and non-operational latch surfaces.
The separately listed lower hinge shafts, pin, bracket and cushions are
independent assets. Dimensions and attachment are illustrative estimates.
"""
from pathlib import Path
import math,bpy,bmesh,json
from mathutils import Vector
P=Path(__file__).resolve().parent
# Shared dashboard curvature and meshing helper; no previous asset exported.
source=(P/'build_instrument_panel.py').read_text().split('# Lower exterior edge')[0]
exec(source.replace("'body-instrument-panel-'+name+'.glb'","'body-glove-compartment-'+name+'.glb'"))
skin=mat('Medium grey pebbled glovebox face',(.20,.205,.21),0,.78)
tex(skin,163,(.44,.45,.46))
inside_mat=mat('Charcoal inner bin polymer',(.105,.115,.12),0,.83)
latch=mat('Dark graphite glovebox latch',(.045,.049,.052),0,.7)
poly_pin=mat('Dark zinc hinge shaft (appearance estimated)',(.29,.32,.34),.62,.47)
assets={};instances=[]
def add(n,objs,ref,ru,en,origin,group,ex,instances0=None):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 if instances0 is None:instances.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=ex))
 else:
  for ident,p in instances0:instances.append(dict(id=ident,asset=n,p=[(p[0]+CX)/1000,p[1]/1000,p[2]/1000],r=[0,0,0],group=group,ex=ex))
def shrink(L,c,f):return [tuple(c[k]+(p[k]-c[k])*f for k in (0,1)) for p in L]
# Fit the photographic taller rounded face to the refitted actual opening.
glove=rounded([(-617,-107),(-177,-107),(-178,98),(-202,127),(-381,118),(-575,143),(-605,126)],20)
outline=shrink(glove,(-395,12),.965)
hole=rr(-380,85,54,36,7)
face=solid('glovebox.outer_contoured_skin',outline,[hole],-4.6,1.8,skin,7)
# Recessed finger bowl with hollowed frame. Keep the paddle in the upper
# part of the pocket, as shown in the B1 donor photograph.
orb=shrink(hole,(-380,85),.94);ir=rr(-380,84.5,43,28,5)
rim=solid('glovebox.recess_border',orb,[ir],-11,0,latch,4)
back=solid('glovebox.deep_finger_recess_floor',shrink(ir,(-380,84.5),.98),[],-15,-11.7,latch,4)
paddle=solid('glovebox.shaped_finger_pull',rr(-380,91,38,8,3),[],-8,-.5,skin,4)
# Bin profile. Build a continuous outer surface and inner surface from the
# bottom around a real turned upper lip, with separately sealed base faces.
# Rib bulges are integral and taper towards the upper and lower edge.
def loop(x0,x1,z0,z1,r=14,N=10):
 R=min(r,(x1-x0)/3,(z1-z0)/3)
 pts=[]
 for cx,cz,a in [(x1-R,z1-R,0),(x0+R,z1-R,90),(x0+R,z0+R,180),(x1-R,z0+R,270)]:
  for k in range(N+1):
   th=math.radians(a+90*k/N);pts.append((cx+R*math.cos(th),cz+R*math.sin(th)))
 # uniform samples along line runs, same count across rings
 out=[]
 for i,p in enumerate(pts):
  q=pts[(i+1)%len(pts)]
  count=22 if i%(N+1)==N else 1
  for k in range(count):out.append(tuple(p[j]+(q[j]-p[j])*k/count for j in (0,1)))
 return out
# bottom and top dimensions estimated from known aperture and donor photo.
# The front wall lies behind the decorative skin, the bin opens upward.
profiles=[
 (493,-558,-229,-870,-724,12,False),
 (497,-562,-225,-874,-721,12,False),
 (512,-567,-220,-872,-714,12,False),
 (545,-578,-213,-871,-704,13,False),
 (585,-586,-206,-869,-694,14,False),
 (623,-590,-201,-868,-688,14,False),
 (641,-590,-202,-867,-684,14,False),
 (645,-596,-196,-870,-681,15,False),
 (650,-596,-196,-870,-681,15,False),
 (653,-592,-200,-866,-685,14,False),
 (653,-586,-206,-860,-691,12,True),
 (645,-583,-209,-857,-692,11,True),
 (620,-582,-209,-859,-695,11,True),
 (582,-578,-214,-861,-702,11,True),
 (544,-570,-221,-863,-712,10,True),
 (516,-559,-228,-864,-722,10,True),
 (500,-554,-233,-863,-729,9,True)]
def outer_profile(y):
 for a,b in zip(profiles[:9],profiles[1:10]):
  if y<=b[0]:
   t=max(0,min(1,(y-a[0])/(b[0]-a[0])))
   return a[3]*(1-t)+b[3]*t,a[4]*(1-t)+b[4]*t
 return profiles[9][3],profiles[9][4]
def face_clearance(x,y):
 # Solve the shared surface at y, including the swept lobe. The
 # back of the trim stays behind the open bin, not inside its wall.
 low=-135;high=180
 for _ in range(19):
  mid=(low+high)/2
  if surface(x,mid).y<y:low=mid
  else:high=mid
 z=surface(x,(low+high)/2).z
 recess=19*math.exp(-((x+380)/45)**4)*smooth((y-580)/40)
 return z+11+recess
v=[];f=[]
for y,x0,x1,z0,z1,r,inner in profiles:
 ring=loop(x0,x1,z0,z1,r);N=len(ring)
 for x,z in ring:
  front,rear=outer_profile(y)
  delta=max(0,face_clearance(x,y)-front)
  z+=delta*max(0,min(1,(rear-z)/(rear-front)))
  if not inner:
   # forward/outside wall has three integral raised reinforcing ribs.
   w=max(0,min(1,(z-z1+25)/25));t=smooth((y-505)/22)*smooth((640-y)/20)
   z+=3.2*w*t*sum(math.exp(-((x-c)/6)**4) for c in [-500,-396,-290])
   z+=2.2*w*math.exp(-((y-523)/10)**4)*smooth((x-x0)/22)*smooth((x1-x)/22)
  v.append((x,y,z))
for j in range(len(profiles)-1):
 for k in range(N):q=(k+1)%N;f.append((j*N+k,j*N+q,(j+1)*N+q,(j+1)*N+k))
f.extend([tuple(reversed(range(N))),tuple(range((len(profiles)-1)*N,len(profiles)*N))])
tray=mesh('glovebox.hollow_moulded_bin_turned_lip_ribs',v,f,inside_mat,True)
def union(o,c):
 bpy.context.view_layer.objects.active=o;m=o.modifiers.new('Integral moulded hinge ear','BOOLEAN');m.object=c;m.operation='UNION';m.solver='EXACT';bpy.ops.object.modifier_apply(modifier=m.name);bpy.data.objects.remove(c,do_unlink=True)
# Two pairs of ears and two independent shafts. Ears are integral to the
# bin, each pair has actual coaxial holes. No claim of measured real hinge.
hy,hz=475,-859
hinges=[-530,-257]
for center in hinges:
 for x in [center-9,center+9]:
  block=box('integral_hinge_tab',(x,487,hz),(6,38,17),inside_mat,2)
  cut(block,cyl('_hinge_through_bore',4.5,20,(x,hy,hz),inside_mat,axis='X',N=48))
  union(tray,block)
# On the inside, the observed small projecting latch casing is above the
# bin lip. Its housing is part of the door assembly, not a wrong centre-box
# latch SKU. A modest disconnected clearance from the bin is left for the
# unmeasured mount. No real lock operation claimed.
housing=box('glovebox.back_latch_casing',(-380,665,-850),(48,22,25),latch,3)
cut(housing,cyl('_link_pin_bore',2.8,55,(-380,668,-850),latch,axis='X',N=40))
# The external photo has an upward latch tab. Represent its visible shape.
top=box('glovebox.visible_latch_tab',(-380,682,-850),(13,10,8),inside_mat,2)
add('door',[face,rim,back,paddle,tray,housing,top],'55550-46010-B1','Бардачок пассажира: дверца, полый лоток и ручка в сборе','Passenger glove compartment door and bin assembly',(-395,590,-810),'door',[0,0,-.26])
# Turned single solid pin, with cylindrical shank and retaining shoulder.
def lathe_x(name,profiles,mat0,N=48):
 vs=[];ff=[];rings=[]
 for x,r in profiles:
  if r<1e-8:rings.append([len(vs)]);vs.append((x,0,0))
  else:rings.append(list(range(len(vs),len(vs)+N)));vs.extend((x,r*math.cos(2*math.pi*k/N),r*math.sin(2*math.pi*k/N)) for k in range(N))
 for a,b in zip(rings,rings[1:]):
  for k in range(N):
   j=(k+1)%N
   if len(a)==1:ff.append((a[0],b[k],b[j]))
   elif len(b)==1:ff.append((a[k],b[0],a[j]))
   else:ff.append((a[k],b[k],b[j],a[j]))
 return mesh(name,vs,ff,mat0,True)
q=lathe_x('hinge_shaft.shoulder_and_retaining_tip',[(-15.8,0),(-15.8,6.1),(-14.5,6.5),(-12.6,6.5),(-12.6,4.0),(12.6,4.0),(13.1,3.6),(14.8,3.6),(15.1,3.0),(15.1,0)],poly_pin)
add('hinge-shaft',[q],'55574-10010','Ось петли бардачка','Glove compartment door hinge shaft',(0,0,0),'hinges',[.06,-.08,-.12],[(f'hinge-{i+1}',(x,hy,hz)) for i,x in enumerate(hinges)])
# Link/pin observed at upper latch area, separate catalogue part.
q=lathe_x('latch_link.retaining_pin',[(-26,0),(-26,3.7),(-25,4.0),(-24.5,2.45),(24.5,2.45),(25.5,3.6),(26.4,3.6),(26.4,0)],zinc,N=40)
add('link-pin',[q],'55562-10010','Штифт / звено фиксатора бардачка','Glove compartment door lock link pin',(0,0,0),'latch',[.10,.1,-.1],[('link-pin',(-380,668,-850))])
# Bent stamped metal mating bracket with real mounting hole and clearance
# window; positioned above the latch and behind fascia, illustrative.
# Cross section in Y/Z extruded along X by cross_sweep helper.
q=cross_sweep('lock_mount.bent_steel_bracket',[(-405,0,0),(-355,0,0)],[( -839,687),(-820,687),(-808,675),(-808,661),(-805,661),(-805,676),(-819,690),(-839,690)],steel)
# cross_sweep uses profile dz,dy. Connected flange and channel.
cut(q,cyl('_mounting_hole',3.4,16,(-380,689,-830),zinc,N=48,axis='Y'))
# A slot in the vertical leg, illustrating the punched bracket.
cut(q,box('_bracket_slot',(-380,668,-806.5),(16,8,15),steel,2))
add('lock-bracket',[q],'55378-46010','Кронштейн крепления замка бардачка','Glove compartment door lock mounting bracket',(-380,680,-825),'latch',[0,.16,.12])
# Two dark elastomer stop cushions (estimated shape). Keep them behind the
# opening perimeter, not covering the visible exterior face.
q=lathe_x('glovebox_cushion.elastomer_flange_and_stem',[(-6,0),(-6,3.5),(-3,3.5),(-3,7.1),(0,7.1),(2,6),(2,3.6),(5,3.6),(5,0)],rub,N=48)
# Lathe axis X: orient instance stem along X as an illustrative side stop.
add('cushion',[q],'90541-05080','Резиновый упор бардачка','Glove compartment door cushion',(0,0,0),'hinges',[.10,.03,.12],[('cushion-outer',(-604,637,-852)),('cushion-inner',(-188,637,-852))])
(P/'glove_compartment_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,hingeAxisMm=[hy,hz]),ensure_ascii=False,indent=2)+'\n')
print('GLOVE_COMPARTMENT',len(assets),len(instances))
