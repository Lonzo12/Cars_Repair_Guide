"""EXZ10 washer reservoir installation and front hose network in vehicle datum.
Original approximate static visual route based on repair manual p168 and EPC.
Front/rear outputs share one service unit, not two pumps. Rear body-side
continuous hose past the front junction is a subsequent assembly."""
from pathlib import Path
from mathutils import Matrix
P=Path(__file__).resolve().parent
exec((P/'build_body_hood.py').read_text().split("q=sheet('hood.painted")[0])
# Reuse the proven hollow sweep and radial profile construction, with no
# rear-door generation side effects. All new routes use common datum mm.
bws=(P/'build_body_back_washer.py').read_text()
exec('def direction_cyl'+bws.split('def direction_cyl',1)[1].split('# Single tiny')[0])
# The previous helpers' names refer to local rear-door materials only when
# invoked through their route generator. Here use original materials.
rub=material('Washer black flexible EPDM hose',(.028,.033,.035,1),0,.73)
poly=material('Black molded washer clip and nozzle gasket',(.04,.047,.051,1),.025,.57)
cloth=material('Textured anti-chafe washer hose padding',(.10,.104,.11,1),0,.9)
cream=material('Ivory molded washer hose connection',(.8,.79,.63,1),0,.49)
assets={};instances=[]
def add(n,asset,p,r,g,ex):
    instances.append(dict(id=n,asset=asset,p=[round(float(a),9) for a in p],r=list(r),group=g,ex=list(ex)))
def finish(n,obs,ref,ru,en,group,origin=None,ex=(0,.08,.08)):
    save(n,obs,origin);(OUT/('body-hood-'+n+'.glb')).rename(OUT/('body-washer-supply-'+n+'.glb'))
    assets[n]=dict(ref=ref,ru=ru,en=en);add(n,n,pos[n],[0,0,0],group,ex)
# Canonical reservoir previously existed only as a compact guide prop.
# Tank behind vehicle LH headlamp, neck to rear, same one-port asset as guide.
base=Vector((-780,110,420));yaw=pi/2
def world(local): # local glTF axes in mm, yaw +90deg
    x,y,z=local;return (base.x+z,base.y+y,base.z-x)
def reuse(n,pid,p,g,r=(0,0,0),ex=(0,.08,.08)):
    add(n,pid,[x*S for x in p],r,g,ex)
reuse('reservoir','body.washer.reservoir',base,'tank',(0,yaw,0),(-.13,.07,.03))
reuse('cap','body.washer.cap',world((75,233,-7)),'tank',(0,yaw,0),(-.035,.12,.02))
reuse('grommet','body.washer.grommet',world((0,27,48)),'tank',(0,yaw,0),(.08,-.04,.04))
reuse('pump','body.washer.pump_dual',world((0,27,50)),'tank',(0,yaw,0),(.15,-.015,.045))
# Same physical type three times, seated on three genuine molded bolt ears.
for j,(x,y,z) in enumerate([(-110,7,-39),(110,12,-34),(-55,103,-67)]):
    reuse('tank-bolt-'+str(j+1),'body.washer.tank_mount_bolt',world((x,y+2.95,z)),'fasteners',(0,yaw,0),((j-1)*.04,.05,.08))
# Actual nozzle seats: use old nozzle geometry, same model twice, face
# rearwards (towards windshield). Genuine outer skin bores in hood.
nozzles=[]
for sg,tag in [(-1,'lh'),(1,'rh')]:
    t=sg*.44;v=.72;xx,yy,zz=hoodpt(t,v)
    dx=Vector(hoodpt(t+.001,v))-Vector(hoodpt(t-.001,v))
    dv=Vector(hoodpt(t,v+.001))-Vector(hoodpt(t,v-.001))
    norm=dv.cross(dx).normalized()
    if norm.y<0:norm=-norm
    rear=Vector((0,0,-1));rear=(rear-norm*rear.dot(norm)).normalized()
    side=norm.cross(rear).normalized()
    R=Matrix((side,norm,rear)).transposed()
    rotation=(math.atan2(-R[1][2],R[2][2]),math.asin(max(-1,min(1,R[0][2]))),math.atan2(-R[0][1],R[0][0]))
    mount=Vector((xx,yy,zz))+norm*.85
    origin=mount-R@Vector((17,7,0))
    reuse('front-nozzle-'+tag,'body.washer.nozzle',origin,'front-nozzles',rotation,(sg*.03,.08,.04))
    nozzles.append((tag,xx,yy,zz,list(origin),list(-side)))
# Same one original tee connector used in the compact instruction and
# vehicle, trunk lateral, branch points towards front.
tee=(CX,520,155)
reuse('tee','body.washer.tee',tee,'front-route',(pi/2,0,0),(0,-.055,.07))
# Both branches have a distinct, real open hose. T in a common orientation
# with the original compact guide fitting, on the underside of hood.
# Positive-X barb of local pump -> world rearward, negative-X rear port
# points frontwards. Both lines overlap only the intended seating length.
frontStart=world((21,31,74));rearStart=world((-21,31,74))
frontPts=spline([frontStart,(-706,141,380),(-696,163,363),(-692,215,350),(-716,300,295),(-741,390,165),(-733,448,8),(-697,505,-75),(-647,525,-40),(-601,520,58),(-475,503,161),(-323,507,205),(-176,512,205),(CX-22,520,196),(CX,520,184),(CX,520,168)])
finish('front-feed',[hollow('washer_front_feed.hollow_hose_from_shared_pump',frontPts,3.5,2.4,rub,N=32)],'90099-33906 / 85371','Шланг переднего омывателя от общего насоса','Front washer feed from shared pump','front-route',ex=(-.02,-.05,.06))
# Left outlet on T; route to the LH nozzle inlet from +X.
nl=Vector(nozzles[0][4]);nr=Vector(nozzles[1][4]);ld=Vector(nozzles[0][5]);rd=Vector(nozzles[1][5])
leftPts=spline([(CX-11,520,155),(CX-33,520,155),(-215,518,148),(-285,528,129),(nl[0]+60,nl[1]-25,nl[2]+42),(nl[0]+35,nl[1]-18,nl[2]+7),tuple(nl+ld*16),tuple(nl-ld*2)])
finish('front-branch-lh',[hollow('washer_front_hose.left_branch_open_lumen',leftPts,3.35,2.4,rub,N=32)],'85372H / 90446-07001','Шланг левой форсунки лобового стекла','LH front nozzle hose','front-route',ex=(-.04,-.055,.06))
# The identical RH nozzle has inlet on its right side, so loop around
# approach rather than mirror the same part into an incorrect variant.
rightPts=spline([(CX+11,520,155),(CX+33,520,155),(5,518,151),(100,520,152),(nr[0]+69,nr[1]-35,nr[2]+45),(nr[0]+53,nr[1]-25,nr[2]+10),tuple(nr+rd*32+Vector((0,-10,0))),tuple(nr+rd*12+Vector((0,-3,0))),tuple(nr-rd*2)])
finish('front-branch-rh',[hollow('washer_front_hose.right_branch_open_lumen',rightPts,3.35,2.4,rub,N=32)],'85372J / 90099-33080','Шланг правой форсунки лобового стекла','RH front nozzle hose','front-route',ex=(.04,-.055,.06))
# Rear output feeder has its own open tube to a connector at front of
# firewall. Body-side connection to the rear door is a subsequent assembly.
rearPts=spline([rearStart,(-706,141,460),(-694,162,475),(-685,220,442),(-680,310,365),(-674,390,270),(-690,465,140),(-739,486,-40),(-785,482,-170),(-795,460,-296),(-790,442,-385),(-790,442,-431)])
finish('rear-feed',[hollow('washer_rear_feed.open_hose_from_shared_pump',rearPts,3.5,2.4,rub,N=32)],'85371R / 90446-07001','Шланг от заднего выхода насоса к передней перегородке','Rear washer pump feed toward firewall','rear-route',ex=(-.08,-.015,.06))
# Open straight connection at end matching actual route tangent. Asset
# already exists in guide, reused exactly, so do not add another GLB.
p=Vector(rearPts[-1]);d=(p-Vector(rearPts[-2])).normalized()
end=p+d*10
rear_d=d.copy()
reuse('rear-front-joint','body.washer.inline_joint',end,'rear-route',(0,pi/2,0),(-.07,.05,.04))
# Small, separate water-tight flexible clips at explicit route positions,
# actual open C-ring (no boolean slit). Use only few representative
# locations from schematic; factory chassis attachment details unconfirmed.
for j,(seq,f) in enumerate([(frontPts,.35),(frontPts,.77),(rearPts,.58),(leftPts,.45),(rightPts,.57)]):
    k=int((len(seq)-1)*f);pc=Vector(seq[k]);d=(Vector(seq[k+1])-Vector(seq[k-1])).normalized()
    ring=open_radial('washer_hose_clip.open_C_ring',[(3.65,-2.5),(5.4,-2.5),(5.7,-1.5),(5.7,1.5),(5.4,2.5),(3.65,2.5)],pc,d,poly)
    # Foot is based on the SAME radial frame as the open ring. It is
    # physically bonded opposite the slot, not a disconnected pad above
    # the ring when the hose is sloping. No factory mounting hole assumed.
    u=Vector((0,0,1))-d*d.z
    if u.length<.1:u=Vector((0,1,0))-d*d.y
    u.normalize();v=d.cross(u).normalized()
    def oriented_pad(name,centre,dx,dy,dz):
        q=mesh(name,[tuple(centre+d*(sgx*dx/2)+v*(sgy*dy/2)+u*(sgz*dz/2)) for sgz in (-1,1) for sgy,sgx in [(-1,-1),(-1,1),(1,1),(1,-1)]],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],poly)
        bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Rounded molded pad edge','BEVEL');md.width=.35*S;md.segments=3;bpy.ops.object.modifier_apply(modifier=md.name);return q
    stem=oriented_pad('washer_hose_clip.integral_support',pc-u*6.5,5.0,5.5,3.4)
    pad=oriented_pad('washer_hose_clip.integral_mount_pad',pc-u*8.6,10.0,9.0,1.8)
    finish('clip-'+str(j+1),[ring,stem,pad],'16581-11030 / 90469-09006 (типы EPC)','Клипса магистрали омывателя '+str(j+1),'Washer hose clip '+str(j+1),'fasteners',ex=(0,.05,.08))
(P/'body_washer_supply_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datum=dict(tankBase=list(base),yaw=yaw,nozzles=nozzles,frontStart=frontStart,rearStart=rearStart,frontFeed=frontPts,left=leftPts,right=rightPts,rearFeed=rearPts,tee=tee,rearFrontJoint=list(end),rearBodyStart=list(end+rear_d*10))),ensure_ascii=False,indent=2)+'\n')
print('BODY_WASHER_SUPPLY_ASSETS',len(assets),'PHYSICAL',len(instances))
