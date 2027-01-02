"""Original visual reconstruction of the 1999–2002 EXZ10 lower RH fascia.
EPC 550637-D, 1997 same generation donor photos, owner manual layout:
one long trim from the centre stack to the driver, U opening, lighter,
ashtray, cupholder, switch apertures and small driver stowage compartment.
No measured OEM dimensions or proven operational motion.
"""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
P=Path(__file__).resolve().parent
source=(P/'build_instrument_panel.py').read_text().split('# Lower exterior edge')[0]
exec(source.replace("'body-instrument-panel-'+name+'.glb'","'body-lower-instrument-trim-'+name+'.glb'"))
# Matching medium grey visual reconstruction. Smooth lower bolsters use
# the shared B160/B161 curved datum, with a locally rounded lower surface.
skin=mat('Medium grey lower instrument fascia',(.18,.192,.20),0,.77)
tex(skin,164,(.42,.43,.44))
binmat=mat('Dark inner moulded storage polymer',(.116,.12,.13),0,.81)
cupmat=mat('Medium-grey tray polymer',(.20,.21,.22),0,.73)
clipmat=mat('Yellow nylon trim clip (OEM photo colour)',(.63,.42,.045),0,.70)
base_surface=surface
def surface(x,s):
 p=base_surface(x,s)
 # A subtle convex knee bolster and centre lower lip, not a flat plate.
 v=smooth((s+145)/38)*smooth((60-s)/72)
 p.z-=v*(9*math.exp(-((x+5)/140)**4)+9*math.exp(-((x-615)/105)**4))
 return p
assets={};inst=[]
def add(n,objs,ref,ru,en,origin,grp,ex,placements=None):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 if placements is None:inst.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=grp,ex=ex))
 else:
  for id,p,r,e in placements:inst.append(dict(id=id,asset=n,p=[(p[0]+CX)/1000,p[1]/1000,p[2]/1000],r=r,group=grp,ex=e))
def shrink(L,c,f):return [tuple(c[k]+(p[k]-c[k])*f for k in (0,1)) for p in L]
def circle(x,s,r,N=64):return [(x+r*math.cos(2*math.pi*k/N),s+r*math.sin(2*math.pi*k/N)) for k in range(N)]
# A single uninterrupted lower trim with actual U-shaped steering
# opening. The top boundary follows the prior main moulding with clearance.
outline=rounded([(-132,-9),(145,-9),(177,62),(308,86),(349,101),
 (356,28),(372,-46),(417,-73),(517,-76),(565,-64),(576,-18),(583,38),(589,100),
 (607,105),(654,87),(669,111),(674,49),(664,-67),(642,-114),(590,-128),
 (478,-129),(359,-120),(245,-129),(135,-143),(-127,-133),(-157,-113),(-142,-66)],13)
lighter=rr(-89,-42,65,55,6)
ash=rr(45,-42,110,53,7)
cup=rr(-25,-91,186,18,5)
pocket=rounded([(594,-32),(658,-32),(653,41),(600,41)],8)
parking=rr(237,-69,22,32,3)
dimmer=rr(560,-101,18,20,3)
fuse=rr(614,-94,64,24,4)
grille=[rr(202+k*4,1,1.7,16,0.5) for k in range(5)]
holes=[lighter,ash,cup,pocket,parking,dimmer,fuse]+grille
assert all(all(inside(p,outline) for p in h) for h in holes)
q=solid('lower_finish.single_curved_skin_open_column_notch',outline,holes,-3.1,0,skin,7)
# Real flared recess: a rectangular pocket with a circular through-hole
# at the back, generated as continuous double-wall geometry.
cx,cs=-89,-42
outer=dense(shrink(lighter,(cx,cs),.962));N=len(outer);ang=[math.atan2(s-cs,x-cx) for x,s in outer]
circ=[(cx+17.8*math.cos(a),cs+17.8*math.sin(a)) for a in ang]
v=[];f=[]
for inner in (False,True):
 for t in (0,.15,.45,.78,1):
  for k,(x,s) in enumerate(outer):
   u,w=circ[k];x=(1-t)*x+t*u;s=(1-t)*s+t*w
   # Back hole clear; the inner wall is slightly inset only along recess.
   inset=2.3 if inner else 0
   x-=inset*math.cos(ang[k]);s-=inset*math.sin(ang[k])
   v.append(point(x,s,-1-22*t))
M=N*5
for j in range(4):
 for k in range(N):
  l=(k+1)%N;a=j*N+k;b=j*N+l;c=(j+1)*N+l;d=(j+1)*N+k
  f.extend([(a,b,c,d),(M+a,M+d,M+c,M+b)])
for j in (0,4):
 for k in range(N):
  a=j*N+k;b=j*N+(k+1)%N;f.append((a,b,M+b,M+a))
recess=mesh('lower_finish.integral_lighter_recess_open_back',v,f,skin,True)
# Three local receiver tabs. Their precise actual positions are not known;
# placed behind the lower fascia at plausible and tested locations.
mtabs=[];clips=[]
for j,(x,s) in enumerate([(-130,-100),(280,52),(618,64)],1):
 p=surface(x,s);nr=normal(x,s)
 # A small integral rear tab, around 5 mm thick, ends inside the U clip.
 pp=point(x,s,-9)
 # Each tab and clip is oriented in the local X/S frame. Clip axis Z
 # follows the rear direction at these approximate nearly vertical points.
 r=math.atan2(nr.y,-nr.z)
 xx,yy,zz=pp
 tab=box('lower_finish.moulded_clip_tab_'+str(j),(xx,yy,zz+2),(1.8,4.5,9.0),skin,.55)
 mtabs.append(tab)
 clips.append((f'clip-{j}',(xx,yy,zz+5.3),[0,0,0],[0,0,.10]))
add('panel',[q,recess,*mtabs],'55432-46010-B1','Нижняя правая облицовка торпедо с центральной частью','Instrument panel finish, lower RH',(220,493,-894),'panel',[0,0,-.23])
# Independent lighter hole bezel (the actual lighter/socket is a later part).
q=solid('lighter_bezel.open_ring',circle(cx,cs,14.8,64),[circle(cx,cs,10.7,64)],-27,-21.9,black,4)
add('lighter-bezel',[q],'55477-26030','Кольцо проёма прикуривателя','Cigarette lighter hole bezel',tuple(surface(cx,cs)),'inserts',[-.08,.08,-.17])
# Driver small storage box 55479: curved face with molded shallow
# pull recess, open molded tray behind. Small dimensions reflect the
# current approximate RH layout; not a measured real opening.
px,ps=625.5,4.0
lid=shrink(pocket,(px,ps),.94)
handle=rr(px,ps+24,42,12,3)
lidface=solid('driver_pocket.curved_face_with_recess',lid,[handle],-4.2,1.1,skin,5)
rim=solid('driver_pocket.integral_handle_border',shrink(handle,(px,ps+24),.94),[rr(px,ps+24,35,8,2)],-11,0,skin,3)
well=solid('driver_pocket.recess_floor',rr(px,ps+24,34,7,2),[],-13,-11.5,binmat,3)
# Open-top tray: continuous outer/inner loft, turned lip, sealed floor.
# Position behind the face; all surfaces are approximate and do not claim
# the original hinge motion.
py=surface(px,ps).y;zz=surface(px,ps).z
def rect_ring(x0,x1,z0,z1,r,N=8):
 out=[]
 for x,z,a in [(x1-r,z1-r,0),(x0+r,z1-r,90),(x0+r,z0+r,180),(x1-r,z0+r,270)]:
  for k in range(N+1):
   t=math.radians(a+90*k/N);out.append((x+r*math.cos(t),z+r*math.sin(t)))
 return out
profiles=[(py-26,px-22,px+22,zz+20,zz+67,6),
 (py-22,px-22,px+22,zz+19,zz+69,6),
 (py+5,px-27,px+27,zz+17,zz+75,7),
 (py+23,px-28,px+28,zz+17,zz+77,7),
 (py+26,px-30,px+30,zz+16,zz+79,7),
 (py+29,px-30,px+30,zz+16,zz+79,7),
 (py+29,px-27,px+27,zz+20,zz+75,6),
 (py+24,px-26,px+26,zz+20,zz+73,5),
 (py+5,px-24,px+24,zz+21,zz+71,5),
 (py-19,px-20,px+20,zz+23,zz+64,4)]
v=[];f=[]
for y,x0,x1,z0,z1,r in profiles:
 ring=rect_ring(x0,x1,z0,z1,r);N=len(ring);v.extend((x,y,z) for x,z in ring)
for j in range(len(profiles)-1):
 for k in range(N):l=(k+1)%N;f.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
f.extend([tuple(reversed(range(N))),tuple(range((len(profiles)-1)*N,len(profiles)*N))])
tray=mesh('driver_pocket.hollow_moulded_storage_bin',v,f,binmat,True)
add('driver-pocket',[lidface,rim,well,tray],'55479-44010-B4','Малый вещевой ящик водителя с утопленной ручкой','Lower instrument cluster finish garnish / driver small storage box',(px,py,zz+35),'inserts',[.12,-.12,-.2])
# Slide-out cup holder 55620: rounded fascia pull + tray with two through
# rings, reinforcing side guide tongues. Uses the original tray image
# form; no claim of actual drawer stop or real full travel.
cc,sc=-25,-91
lip=solid('cupholder.curved_front_finger_lip',shrink(cup,(cc,sc),.949),[],-4.4,2.0,cupmat,4)
cp=surface(cc,sc);Y=cp.y;Z=cp.z
front=Z+17;rear=front+121
# Generate a flat XY-style plate mapped to X/Z, keeping actual holes.
map_before=point
def point(x,z,off):return (x,Y+off,z)
outertray=rr(cc,(front+rear)/2,174,rear-front,8)
holes_c=[circle(cc-42,(front+rear)/2,33,64),circle(cc+42,(front+rear)/2,33,64)]
board=solid('cupholder.double_through_ring_drawer',outertray,holes_c,-2.4,2.4,cupmat,6)
point=map_before
# Two clearance guide strips alongside the outer drawer edge and one
# inset lower cup support strip. Real motion/latch not represented.
rails=[box('cupholder.integral_slide_guide_'+str(j),(cc+sg*91,Y-3.3,(front+rear)/2),(6,5,110),binmat,1) for j,sg in enumerate((-1,1),1)]
support=box('cupholder.lower_support_bridge',(cc,Y-21,(front+rear)/2+8),(158,4,13),cupmat,2)
posts=[box('cupholder.lower_support_side_'+str(j),(cc+sg*76,Y-10.9,(front+rear)/2+8),(4,16,10),cupmat,.8) for j,sg in enumerate((-1,1),1)]
add('cup-holder',[lip,board,support,*rails,*posts],'55620-46010-B1','Выдвижной двойной подстаканник панели приборов','Instrument panel dual cup holder assembly',(cc,Y,(front+rear)/2),'inserts',[0,-.16,-.27])
# 90467-10203 actually photographed as a yellow folded U clip with
# flared tips; open slot not painted. Extrusion of one continuous profile.
profile=[(-3.5,-6.5),(-4.1,-4.8),(-3.8,-1.8),(-2.7,1.0),(-2.3,5.9),(-1,7.0),(1,7.0),(2.3,5.9),(2.7,1.0),(3.8,-1.8),(4.1,-4.8),(3.5,-6.5),(2,-5.0),(2.1,-2.8),(1.3,.4),(1.1,5.0),(-1.1,5.0),(-1.3,.4),(-2.1,-2.8),(-2,-5.0)]
# profile is X/Z, thickness along Y. Each of two jaw surfaces is real.
v=[(x,y,z) for y in (-3.4,3.4) for x,z in profile];N=len(profile)
f=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
q=mesh('lower_finish.open_nylon_spring_clip',v,f,clipmat)
add('clip',[q],'90467-10203','Пружинная клипса нижней облицовки','Instrument trim retaining clip',(0,0,0),'fasteners',[0,0,.12],clips)
(P/'lower_instrument_trim_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,cupY=Y,cupZ=Z,pocketY=py,pocketZ=zz),ensure_ascii=False,indent=2)+'\n')
print('LOWER_INSTRUMENT_TRIM',len(assets),len(inst),'cup',Y,Z,'pocket',py,zz)
