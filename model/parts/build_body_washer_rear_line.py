"""EXZ10 body-side rear washer line from one common pump to right swing door.
Original educational static routing based on EPC 850244-F and B119/120
canonical endpoints. No measured hose lengths, real installation clearance,
pressure or dynamic door kinematics asserted."""
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parent
exec((P/'build_body_dash.py').read_text().split('# Booster mounting plane:')[0])
bws=(P/'build_body_back_washer.py').read_text()
exec('def direction_cyl'+bws.split('def direction_cyl',1)[1].split('# Single tiny')[0])
rub=material('Rear washer line black EPDM',(.028,.033,.035,1),0,.73)
poly=material('Matte rear washer line clip polymer',(.04,.047,.051,1),.025,.57)
cream=material('Ivory molded rear washer union',(.8,.79,.63,1),0,.49)
assets={};instances=[]
def add(n,asset,p,r,g,ex):instances.append(dict(id=n,asset=asset,p=[round(float(a),9) for a in p],r=list(r),group=g,ex=list(ex)))
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,.08)):
    save(n,obs,origin);(OUT/('body-dash-'+n+'.glb')).rename(OUT/('body-washer-rear-line-'+n+'.glb'))
    assets[n]=dict(ref=ref,ru=ru,en=en)
    if group:add(n,n,pos[n],[0,0,0],group,ex)
def reuse(n,asset,p,rot,g,ex=(0,.04,.1)):add(n,asset,[v*S for v in p],rot,g,ex)
def frame(axis,zref=(0,0,1)):
    x=Vector(axis).normalized();z=Vector(zref)-x*x.dot(Vector(zref))
    if z.length<.09:z=Vector((0,1,0))-x*x.dot(Vector((0,1,0)))
    z.normalize();y=z.cross(x).normalized()
    R=Matrix((x,y,z)).transposed()
    # Three.js XYZ intrinsic rotation order (not Blender's extrinsic Euler).
    if abs(R[0][2])<.9999999:
        return [math.atan2(-R[1][2],R[2][2]),math.asin(max(-1,min(1,R[0][2]))),math.atan2(-R[0][1],R[0][0])]
    return [math.atan2(R[2][1],R[1][1]),math.asin(max(-1,min(1,R[0][2]))),0]
def oriented_pad(name,centre,d,v,u,dx,dy,dz):
    q=mesh(name,[tuple(centre+d*(sgx*dx/2)+v*(sgy*dy/2)+u*(sgz*dz/2)) for sgz in (-1,1) for sgy,sgx in [(-1,-1),(-1,1),(1,1),(1,-1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],poly)
    bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Rounded molded pad edge','BEVEL');md.width=.35*S;md.segments=3;bpy.ops.object.modifier_apply(modifier=md.name);return q
# Canonical endpoints from B120 (front connector) and B119 (door hose).
front=json.loads((P/'body_washer_supply_positions.json').read_text())['datum']
back=json.loads((P/'body_back_washer_positions.json').read_text())['datum']
start=Vector(front['rearBodyStart'])
p=Vector(back['bodyJoin']);d=(Vector(back['hinge'][-1])-Vector(back['hinge'][-2])).normalized()
doorJoint=p+d*10;end=p+d*20
gx,gy=-735,400;gz=z_field(gx,gy)
# Genuine open firewall grommet, elastic lip with groove in pierced sheet.
# Shape is illustrative; the listed harness grommet also serves the hose.
gprofile=[(3.65,-3.2),(8.7,-3.2),(9.0,-2.0),(8.6,-.8),(6.45,-.2),(6.45,2.0),(8.4,2.8),(8.8,4.0),(8.8,11.5),(8.1,13.2),(3.65,13.2)]
grom=radial('rear_washer_firewall.genuine_open_grommet',gprofile,(gx,gy,gz),(0,0,-1),rub,N=72)
finish('firewall-grommet',[grom],'82819-16190','Проходная резиновая втулка шланга заднего омывателя','Rear washer hose firewall grommet','grommet',ex=(.08,.04,.09))
# One model repeated for genuine through-bore straight barbed union type.
# The two ends are integral; joints remain physical instances, not extra
# duplicate subassemblies of previously created pump or door.
joint=radial('rear_washer_body_union.open_barbed_connector',[(1.6,-12),(3.0,-12),(3.28,-9),(3.02,-6),(4.2,-4),(4.2,4),(3.02,6),(3.28,9),(3,12),(1.6,12)],(0,0,0),(1,0,0),cream)
finish('straight-joint',[joint],'85355-20200 / 85348T (вариант EPC)','Прямой соединитель магистрали заднего омывателя','Rear washer straight hose union',origin=(0,0,0))
# Reusable actual watertight open ring and integrated mount foot.
pc=Vector((0,0,0));ax=Vector((1,0,0));u=Vector((0,0,1));v=ax.cross(u).normalized()
clip=open_radial('rear_washer_body_clip.open_C_ring',[(3.65,-2.5),(5.4,-2.5),(5.7,-1.5),(5.7,1.5),(5.4,2.5),(3.65,2.5)],pc,ax,poly,N=64)
stem=oriented_pad('rear_washer_body_clip.integral_support',pc-u*6.5,ax,v,u,5,5.5,3.4)
pad=oriented_pad('rear_washer_body_clip.integral_mount_pad',pc-u*8.6,ax,v,u,10,9,1.8)
finish('route-clip',[clip,stem,pad],'90469-07011 / 90467-09043 (тип EPC)','Клипса длинной магистрали заднего омывателя','Rear washer body hose retaining clip',origin=(0,0,0))
# Static route: LH firewall, left sill under scuff plates, wheel arch
# inboard, rear lower transverse route and separate flexible RH hinge loop.
# Preserve canonical frame and avoid crossing the open cargo aperture.
# Route beneath the rear cushion, rising only behind the LH scuff plate.
nodes=[tuple(start),(-790,442,-482),(-781,438,-521),(-760,423,-564),(gx,gy,gz+40),(gx,gy,gz+24),(gx,gy,gz+10),(gx,gy,gz-10),(gx,gy,gz-25),(gx,gy,gz-43),(-724,362,-704),(-730,292,-753),(-755,230,-825),(-763,203,-912),(-763,203,-975),(-763,203,-1040),(-760,203,-1180),(-760,203,-1350),(-751,214,-1450),(-746,222,-1530),(-742,222,-1600),(-735,222,-1740),(-724,220,-1865),(-690,213,-1950),(-635,213,-2050),(-615,215,-2190),(-615,215,-2250),(-615,217,-2320),(-630,218,-2370),(-635,220,-2408),(-650,385,-2460),(-681,430,-2550),(-720,480,-2700),(-735,505,-2850),(-735,455,-3040),(-715,350,-3160),(-680,330,-3190),(-630,330,-3190),(-450,330,-3190),(-200,330,-3190),(80,330,-3190),(330,330,-3190),(475,330,-3190),(520,330,-3190),(560,346,-3190),(575,415,-3205),(585,530,-3235),(587,645,-3254),(575,700,-3280),tuple(end+d*35),tuple(end+d*15),tuple(end)]
points=spline(nodes,N=22)
# Equal-distance joints are deliberately on near-straight route pieces.
# Find closest actual sample to specified centres, trim hose at ±10 mm
# around each centre so opposed barbs seat in open hose ends.
vs=[Vector(q) for q in points];ar=[0]
for a,b in zip(vs,vs[1:]):ar.append(ar[-1]+(b-a).length)
joint_targets=[(-763,203,-975),(-746,222,-1530),(-615,215,-2250),(-680,330,-3190),(520,330,-3190)]
breaks=[];centres=[]
for j,v in enumerate(joint_targets):
 k=min(range(1,len(vs)-1),key=lambda i:(vs[i]-Vector(v)).length);s=ar[k];axis=(vs[k+1]-vs[k-1]).normalized()
 breaks.append(s);centres.append((list(vs[k]),list(axis)))
 reuse('joint-'+str(j+1),'straight-joint',vs[k],frame(axis),'joints',ex=(0,.07,.1))
reuse('door-joint','straight-joint',doorJoint,frame(d),'joints',ex=(.05,.07,.12))
assert breaks==sorted(breaks)
ranges=[(0,breaks[0]-10)]+[(a+10,b-10) for a,b in zip(breaks,breaks[1:])]+[(breaks[-1]+10,ar[-1])]
meta=[
 ('firewall-feed','85372S / 90099-33080','Шланг через переднюю перегородку к левому порогу','Rear washer hose through LH firewall'),
 ('front-sill','85372W / 90446-07001','Передний участок магистрали вдоль левого порога','Rear washer front LH sill hose'),
 ('rear-sill','85372N / 90099-59167','Длинный участок магистрали под левой обшивкой','Rear washer long LH sill hose'),
 ('left-quarter','85372R / 90099-59024','Шланг вдоль левой задней колёсной арки','Rear washer left rear quarter hose'),
 ('rear-cross','85372Q (положение по 850244-F; условно)','Поперечный участок магистрали в задней части кузова','Rear washer cross-body hose'),
 ('hinge-loop','85372P / 85348S (схема 850244-F)','Гибкая петля шланга к правому краю задней двери','Rear washer flexible right hinge loop')]
segments={}
for (n,ref,ru,en),(a,b) in zip(meta,ranges):
    pp=trimdist(points,a,b);segments[n]=pp
    finish(n,[hollow('rear_washer_body.'+n.replace('-','_')+'_open_lumen',pp,3.4,2.4,rub,N=32)],ref,ru,en,'hoses',ex=(0,.045,.08) if n!='hinge-loop' else (.07,.045,.1))
# Representative repeated clips on non-moving body parts. Select on each
# segment by arc length, orient to face adjacent panel (not a detached foot).
clipSamples=[('firewall-feed',.055,(0,1,0)),('front-sill',.3,(0,1,0)),('front-sill',.72,(0,1,0)),('rear-sill',.32,(0,1,0)),('rear-sill',.75,(0,1,0)),('left-quarter',.3,(1,0,0)),('left-quarter',.65,(1,0,0)),('rear-cross',.28,(0,1,0)),('rear-cross',.72,(0,1,0)),('hinge-loop',.24,(0,1,0))]
clipData=[]
for j,(key,frac,zref) in enumerate(clipSamples):
    pp=[Vector(v) for v in segments[key]];dist=[0]
    for a,b in zip(pp,pp[1:]):dist.append(dist[-1]+(a-b).length)
    k=min(range(1,len(pp)-1),key=lambda i:abs(dist[i]-frac*dist[-1]));p0=pp[k];axis=(pp[k+1]-pp[k-1]).normalized()
    reuse('clip-'+str(j+1),'route-clip',p0,frame(axis,zref),'clips',ex=(0,.04,.09))
    clipData.append([list(p0),list(axis),list(zref),key])
(P/'body_washer_rear_line_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(frontStart=list(start),frontJoint=front['rearFrontJoint'],firewall=[gx,gy,gz],doorHoseEnd=list(p),doorAxis=list(d),doorJoint=list(doorJoint),doorStart=list(end),segments=segments,bodyJoints=centres,clipData=clipData,totalApproxMm=ar[-1])),ensure_ascii=False,indent=2)+'\n')
print('BODY_WASHER_REAR_LINE_ASSETS',len(assets),'PHYSICAL',len(instances),'approx mm',round(ar[-1]))
