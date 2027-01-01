"""Original EXZ10 rear washer door-side components. EPC 850244-F identifies
route through right hinge, lower door, left window edge and upper nozzle.
Exact hose sections, clip placement, nozzle internals and dimensions are
illustrative; observed 2000 donor photo confirms upper central nozzle."""
from pathlib import Path
P=Path(__file__).resolve().parent
door=(P/'build_body_back_door.py').read_text()
exec(door.split('out=sheet(')[0])
exec('def inner_z(x,y):'+door.split('def inner_z(x,y):')[1].split('def i_face')[0])
poly=material('Black molded rear washer nozzle',(.038,.043,.046,1),.035,.53)
rub=material('Matte EPDM rear washer tubing',(.028,.033,.035,1),0,.75)
cream=material('Ivory molded hose valve and connector',(.8,.79,.63,1),0,.5)
jetmat=material('Metal washer jet insert',(.62,.63,.65,1),.75,.27)
cloth=material('Dark felt anti-chafe packing',(.105,.11,.112,1),0,.91)
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.06,.08)):
    save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-washer-'+n+'.glb'))
    assets[n]=dict(ref=ref,ru=ru,en=en)
    if group:inst(n,n,pos[n],group,ex)
def direction_cyl(n,r,h,p,v,m,N=64):
    q=cyl(n,r,h,p,m,N)
    q.rotation_euler=Vector(B(v)).to_track_quat('Z','Y').to_euler()
    return q
def radial(n,profile,c,vec,m,N=64,warp=None):
    d=Vector(vec).normalized();u=d.cross(Vector((0,1,0)))
    if u.length<.1:u=d.cross(Vector((1,0,0)))
    u.normalize();v=d.cross(u).normalized();c=Vector(c)
    vs=[tuple(c+d*h+r*(u*cos(i*2*pi/N)+v*sin(i*2*pi/N))) for r,h in profile for i in range(N)]
    if warp:vs=[(a,b,c+warp(a,b)) for a,b,c in vs]
    f=[(j*N+i,j*N+(i+1)%N,((j+1)%len(profile))*N+(i+1)%N,((j+1)%len(profile))*N+i) for j in range(len(profile)) for i in range(N)]
    return mesh(n,vs,f,m,True)
def open_radial(n,profile,c,vec,m,N=64):
    # Watertight C-shaped clip generated directly, with actual end-cap
    # faces. Avoid boolean sliver triangles at the slit of a thin ring.
    d=Vector(vec).normalized();u=Vector((0,0,1))-d*d.z
    if u.length<.1:u=Vector((0,1,0))-d*d.y
    u.normalize();v=d.cross(u).normalized();c=Vector(c)
    gap=pi/6;angles=[gap+(2*pi-2*gap)*i/N for i in range(N+1)];M=N+1
    vs=[tuple(c+d*h+r*(u*cos(a)+v*sin(a))) for r,h in profile for a in angles]
    fs=[]
    for j in range(len(profile)):
        k=(j+1)%len(profile)
        for i in range(N):fs.append((j*M+i,j*M+i+1,k*M+i+1,k*M+i))
    fs.append(tuple(reversed([j*M for j in range(len(profile))])))
    fs.append(tuple(j*M+N for j in range(len(profile))))
    return mesh(n,vs,fs,m,True)
def hollow(n,points,ro,ri,m,N=40):
    pts=[Vector(p) for p in points];vs=[];fs=[];M=len(pts)
    # Parallel transport radial frame to avoid twists on vertical segments.
    frames=[];u=None
    for i,p in enumerate(pts):
        d=(pts[min(i+1,M-1)]-pts[max(i-1,0)]).normalized()
        if u is None:
            u=d.cross(Vector((0,1,0)))
            if u.length<.1:u=d.cross(Vector((1,0,0)))
        else:u=u-d*u.dot(d)
        u.normalize();v=d.cross(u).normalized();frames.append((u.copy(),v))
    for r in (ro,ri):
        for p,(u,v) in zip(pts,frames):
            vs.extend(tuple(p+r*(u*cos(k*2*pi/N)+v*sin(k*2*pi/N))) for k in range(N))
    for off in (0,M*N):
        for j in range(M-1):
            for k in range(N):l=(k+1)%N;fs.append((off+j*N+k,off+j*N+l,off+(j+1)*N+l,off+(j+1)*N+k))
    for j in (0,M-1):
        for k in range(N):l=(k+1)%N;fs.append((j*N+k,j*N+l,M*N+j*N+l,M*N+j*N+k))
    return mesh(n,vs,fs,m,True)
def bezier(a,b,c,d,N=32):
    a,b,c,d=map(Vector,(a,b,c,d))
    return [tuple((1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d) for t in (j/N for j in range(N+1))]
def concat(*segs):return segs[0]+sum((s[1:] for s in segs[1:]),[])
def spline(points,N=18):
    q=[Vector(p) for p in points];out=[]
    for j in range(len(q)-1):
        a,b,c,d=q[max(0,j-1)],q[j],q[j+1],q[min(len(q)-1,j+2)]
        for k in range(N):
            t=k/N;out.append(tuple(.5*(2*b+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)))
    return out+[tuple(q[-1])]
def trimdist(pts,start,end):
    vs=[Vector(v) for v in pts];ar=[0]
    for a,b in zip(vs,vs[1:]):ar.append(ar[-1]+(b-a).length)
    def p_at(s):
        for k in range(len(ar)-1):
            if ar[k+1]>=s:return vs[k].lerp(vs[k+1],(s-ar[k])/(ar[k+1]-ar[k]))
        return vs[-1]
    return [tuple(p_at(start))]+[tuple(v) for s,v in zip(ar,vs) if start<s<end]+[tuple(p_at(end))]
def arclen(pts):return sum((Vector(a)-Vector(b)).length for a,b in zip(pts,pts[1:]))
# Single tiny dark nozzle confirmed at top centre of rear door. The prior
# sheet already has a true 9 mm hole at this datum. A separate gasket and
# snap-in stem are modeled in the original opening.
x=CX;y=1140;z=surface(x,y)
outerFace=(x,y,z)
nz=(x,y,z-3.1)
stem=radial('rear_washer_nozzle.open_snap_stem',[(1.5,0),(3.9,0),(4.12,4),(3.9,8),(3.3,9),(3.55,12),(3.0,15),(1.5,15)],(x,y,z-1.5),(0,0,1),poly)
# Bevelled compact domed cover with real intersecting bores. Downward
# outlet axis represents general aim only (no measured jet angle).
head=box('rear_washer_nozzle.rounded_outer_head',(x,y,z-6.8),(13.2,11.8,9.4),poly,3.6)
jetAxis=Vector((0,-.68,-.733)).normalized()
exitPoint=Vector((x,y-1.4,z-8.4))
cut(head,direction_cyl('_jet_body_passage',2.0,20,exitPoint,jetAxis,poly))
cut(head,direction_cyl('_feed_body_passage',1.5,20,(x,y,z-3),(0,0,1),poly))
finish('nozzle',[head,stem],'85395-46010','Форсунка заднего омывателя','Rear washer nozzle head and open stem','nozzle',ex=(0,.05,-.06))
# Jet insert is an educational detail of assembled nozzle, not separately
# listed on EPC. Its lumen is real and separate from plastic.
jet=radial('rear_washer_nozzle.open_jet_insert',[(.65,-1.3),(1.9,-1.3),(1.9,1.2),(1.65,2.6),(.65,2.6)],exitPoint,jetAxis,jetmat)
finish('jet-insert',[jet],'85395-46010 (в составе; условно)','Жиклёр задней форсунки','Illustrative open jet insert','nozzle-detail',ex=(.035,.03,-.045))
gasket=radial('rear_washer_nozzle.rubber_mount_washer',[(4.22,-.5),(7.1,-.5),(7.1,.5),(4.22,.5)],(x,y,z-.85),(0,0,1),rub,warp=lambda xx,yy:surface(xx,yy)-z)
finish('nozzle-seal',[gasket],'85395-46010 (в составе; условно)','Уплотнение задней форсунки','Rear nozzle mounting gasket','nozzle',ex=(-.045,.025,-.045))
# Short terminal hose extends inward across the pierced upper reinforcement
# and bends left in the modeled door cavity. Lower route turns through an
# existing service opening toward the inside; no measured OEM routing.
def inside(xx,yy,off=18):return (xx,yy,inner_z(xx,yy)+off)
def cavity(xx,yy,off=20,clear=9):return (xx,yy,surface(xx,yy)+min(off,inner_z(xx,yy)-surface(xx,yy)-clear))
zH=z+25.0
term=concat(bezier((x,y,z+11.5),(x,y,z+16),(x-1,y,zH),(x-10,y,zH)),bezier((x-10,y,zH),(x-22,y,zH),(x-42,y,zH),(x-64,y,zH)),bezier((x-64,y,zH),(x-80,y,zH),(x-94,y,zH),(x-112,y,zH)))
finish('nozzle-hose',[hollow('rear_washer_hose.terminal_open_lumen',term,3.4,2.45,rub)],'85373-16010 / 85373R','Концевой шланг к задней форсунке','Rear washer terminal hose','nozzle',ex=(0,.065,.075))
# 85348U connector; opposing barbs, genuine open bore. Position along a
# straight portion; hose ends seat on barbs. No pressure/valve assertion.
p1=Vector(term[-1]);j1=Vector((x-121,y,zH));j1a=(-1,0,0)
def joint(n,p,d,ref,name,en,group='route'):
    q=radial('rear_washer_connector.open_barbed_fitting',[(1.55,-11),(3.05,-11),(3.3,-8),(3.05,-6),(4.0,-4),(4.0,4),(3.05,6),(3.3,8),(3.05,11),(1.55,11)],p,d,cream)
    finish(n,[q],ref,name,en,group,ex=(0,.08,.09))
joint('upper-joint',j1,j1a,'85348U / 85355-20200 (вариант)','Соединитель верхнего шланга','Rear washer upper straight connector','nozzle')
# Door-side long portion, from the top across left edge and down to lower
# frame. EPC shows these turns; control points follow modeled inner skin.
# All paths begin/end at defined datum with slight barb overlap.
upperStart=(x-130,y,zH)
upperPts=spline([upperStart,(x-160,y,zH),cavity(x-350,1138,28,7),cavity(x-415,1137,32,6.8),cavity(x-475,1137,32,6.1),cavity(x-520,1136,30,6.8),cavity(x-568,1102,23),cavity(x-606,1000,20),cavity(x-640,870,20),cavity(x-666,735,20),cavity(x-657,665,20),cavity(x-610,630,22),cavity(x-542,619,24)])
finish('upper-door-hose',[hollow('rear_washer_hose.upper_left_window_route',upperPts,3.05,2.20,rub)],'85372N / 85372Q (схема 850244-F)','Шланг от левой стойки двери к верхней форсунке','Rear washer hose along left window frame','route',ex=(0,.07,.11))
# The following hose rounds the lower-left corner to cross the inner door.
# Locate connector tangent on final straight end of previous spline.
p=Vector(upperPts[-1]);d=(p-Vector(upperPts[-2])).normalized();j=p+d*9
joint('left-joint',j,d,'85348T / 85355-20200 (вариант)','Соединитель нижней ветви заднего омывателя','Rear washer lower left connector')
lowerStart=tuple(j+d*9);lowerPts=spline([lowerStart,cavity(x-480,605,37),inside(x-455,562,24),inside(x-420,490,24),inside(x-310,470,24),inside(x,470,24),inside(x+260,470,24),inside(x+470,470,24),inside(x+545,484,24),inside(x+576,510,24)])
finish('lower-door-hose',[hollow('rear_washer_hose.lower_cross_door_route',lowerPts,3.4,2.45,rub)],'85372P / 85372Q (схема 850244-F)','Шланг вдоль нижней части задней двери','Rear washer lower cross-door hose','route',ex=(0,-.07,.13))
# A straight-through external valve body, shape/innards unverified. Separate
# actual passage, no simulation of one-way action or factory pinout.
p=Vector(lowerPts[-1]);d=(p-Vector(lowerPts[-2])).normalized();vcenter=p+d*11
valve=radial('rear_washer_valve.open_external_body',[(1.6,-14),(3.3,-14),(3.4,-11),(3.0,-8),(6.5,-6),(6.5,6),(3.0,8),(3.4,11),(3.3,14),(1.6,14)],vcenter,d,cream)
finish('check-valve',[valve],'85031-30010 / 85031-12250 (варианты EPC)','Корпус обратного клапана заднего омывателя','Rear washer check valve exterior visual','route',ex=(.04,.04,.10))
start=tuple(vcenter+d*11);last=inside(x+652,635,28)
hingePts=spline([start,inside(x+610,550,24),inside(x+640,585,28),last])
finish('hinge-hose',[hollow('rear_washer_hose.door_hinge_side',hingePts,3.4,2.45,rub)],'85372P / 85348S (схема 850244-F)','Шланг у правого края двери','Rear washer hinge-side door hose','route',ex=(.08,.03,.13))
# Open rubber/foam anti-chafe sleeves from EPC packings, approximate shape.
def pack(n,pts,ref,ru,en):
    L=arclen(pts);p=trimdist(pts,L*.45-15,L*.45+15)
    finish(n,[hollow('rear_washer.anti_chafe_open_sleeve',p,6.1,4.1,cloth)],ref,ru,en,'mounts',ex=(0,.04,.1))
pack('upper-packing',upperPts,'85389-46040','Защитная обкладка верхнего шланга','Rear washer upper chafe packing')
pack('lower-packing',lowerPts,'85389-46030','Защитная обкладка нижнего шланга','Rear washer lower chafe packing')
# Repeated clips with real ring and open mouth; use a local basis matching
# the hose tangent and a standoff toward the inner sheet.
clipSamples=[]
for seq,frac in [(upperPts,.43),(upperPts,.55),(lowerPts,.28),(lowerPts,.68),(hingePts,.5)]:
    k=int((len(seq)-1)*frac);pc=Vector(seq[k]);d=(Vector(seq[k+1])-Vector(seq[k-1])).normalized();clipSamples.append((pc,d))
for i,(pc,d) in enumerate(clipSamples):
    ring=open_radial('rear_washer_clip.open_retaining_ring',[(3.65,-2.5),(5.4,-2.5),(5.7,-1.5),(5.7,1.5),(5.4,2.5),(3.65,2.5)],pc,d,poly)
    # Clip slot away from panel. All clips are separate physical models.
    # Short stand-off kept on cabin side of sheet, no assumed actual holes.
    base=box('rear_washer_clip.integral_standoff',(pc.x,pc.y,pc.z-(6.7 if i==0 else 8.6)),(9,7,5),poly,.8)
    foot=box('rear_washer_clip.integral_base',(pc.x,pc.y,pc.z-(7.2 if i==0 else 11.8)),(12,9,2),poly,.7)
    finish('clip-'+str(i+1),[ring,base,foot],'90469-07011 / 90467-09043 (типы EPC)','Клипса шланга заднего омывателя '+str(i+1),'Rear washer hose retaining clip '+str(i+1),'mounts',ex=(0,.045,.12))
(P/'body_back_washer_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(nozzle=outerFace,jetPoint=list(exitPoint),jetAxis=list(jetAxis),stemStart=[x,y,z-1.5],terminal=term,upper=upperPts,lower=lowerPts,hinge=hingePts,upperJoint=list(j1),leftJoint=list(j),valve=list(vcenter),bodyJoin=list(last),clipCenters=[list(p) for p,_ in clipSamples])),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_WASHER_ASSETS',len(assets),'PHYSICAL',len(instances))
