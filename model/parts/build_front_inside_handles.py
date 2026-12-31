"""Original EXZ10 front interior handles, external trim and service hardware.
Catalogue + first-generation photo; all geometry estimated, not factory CAD.
No functional lock geometry, linkage travel or repair adjustment specification."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split("# Shared fasteners")[0])
# Replace inherited export helper with distinct file names.
def save(n,obs,origin=None):
 _base_save('insidehandle-'+n,obs,origin)
 pos[n]=pos.pop('insidehandle-'+n)
 (OUT/('body-side-insidehandle-'+n+'.glb')).rename(OUT/('body-door-inside-'+n+'.glb'))
trim=material('Dark charcoal textured molded cabin bezel',(.075,.080,.088,1),.035,.65)
bowlmat=material('Dark gray recessed molded plastic',(.040,.045,.051,1),.04,.55)
gripmat=material('Satin dark charcoal finger lever',(.095,.105,.115,1),.06,.40)
bracket=material('Zinc coated inner handle bracket',(.42,.46,.49,1),.72,.39)
fast=material('Light passivated hardware',(.67,.70,.73,1),.8,.33)
elast=material('Matte charcoal anti-rattle gasket',(.035,.038,.041,1),.02,.84)
thrust=material('Gray polymer thrust spacer',(.35,.38,.41,1),.03,.62)
Y=510;Z=-890;PX=771.8;PZ=-925.5;PY=510
MOUNTS=[(524,-910,790.1),(520,-849,789.6)]
# contours in actual common-body coordinates; rounded lofts with separate
# cavity and exterior walls, no painted "opening".
def profile(s,x,y,z,h,w,r):return [at(s,x,yy,zz) for yy,zz in rounded(y,z,h,w,r)]
def shell(n,s,sections,mat,closed=False,caps=(),skip=()):
    ps=[profile(s,*q) for q in sections];N=len(ps[0]);fs=[]
    for j in range(len(ps) if closed else len(ps)-1):
        if j in skip:continue
        k=(j+1)%len(ps)
        for i in range(N):
            l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
    for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
    return mesh(n,[v for p in ps for v in p],fs,mat,True)
def rect_ring(n,s,x0,x1,outer,inner,mat):
    # ring formed by four closed sections; each rim is truly open
    return shell(n,s,[(x0,*outer),(x1,*outer),(x1,*inner),(x0,*inner)],mat,True)
def ringy(n,ri,ro,h,p,mat):
    q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_pivot_through_bore',ri,h+6,p,mat,64));return q
def helical(n,turns,r,h,mat):
    points=[(r*cos(2*pi*turns*j/100),-h/2+h*j/100,r*sin(2*pi*turns*j/100)) for j in range(101)]
    a=2*pi*turns
    points=[(r+2,-h/2,0),*points,((r+2)*cos(a),h/2,(r+2)*sin(a))]
    return tube(n,points,.40,mat,N=12)
def own(n,obs,side,g,ex):save(n,obs);instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,s,side,p,g,ex,rot=None):instances.append(dict(name=n,id=id+'-'+side,p=[round(x*.001,9) for x in p],side=side,g=g,ex=ex,rot=rot or [0,0,0]))
def shared(n,obs):save(n,obs,(0,0,0))
# Shared illustrative pivot hardware. The principal axis is Y, not X/Z.
shared('pivot-pin',[cyl('inside_handle.pivot_shaft',2.4,34.4,(0,0,0),fast,64),cyl('inside_handle.pin_head',3.8,1.2,(0,17.9,0),fast,48),cyl('inside_handle.pin_retaining_end',3.0,.9,(0,-17.7,0),fast,48)])
shared('pivot-washer',[ringy('inside_handle.thrust_washer',2.65,3.7,.65,(0,0,0),thrust)])
shared('pivot-spring',[helical('inside_handle.return_torsion_spring',3.5,3.12,3.2,fast)])
# Long shared cylinder screw with recessed cross in the cabin side head.
shaft=ax('inside_handle.mount_screw.shank',2.7,24,(0,0,0),fast)
head=ax('inside_handle.mount_screw.head',4.7,2.3,(-13.2,0,0),fast)
for d in ((3.2,4.4,1.0),(3.2,1.0,4.4)):cut(head,box('_cross_drive_recess',(-14.3,0,0),d,fast,.15))
shared('mount-screw',[shaft,head])
shared('mount-washer',[ringx('inside_handle.mount_washer',3.1,5.3,.75,(0,0,0),fast)])
shared('speed-nut',[ringx('inside_handle.captive_nut',3.0,5.3,3.0,(0,0,0),bracket)])
# Distinct same-design standoffs with lengths matching the illustrative panel.
for n,h in [('standoff-short',2.2),('standoff-long',3.1)]:
    shared(n,[ringx('inside_handle.mounting_spacer',3.2,5.0,h,(0,0,0),thrust)])
for side,s in [('rh',1),('lh',-1)]:
    def ex(x,y=0,z=0):return [s*x,y,z]
    rx=[0,0,0] if s==1 else [0,pi,0]
    # The satin rounded rectangular visible bezel has a shallow curved edge
    # and a genuine opening into the recessed bowl.
    q=shell('inside_handle.'+side+'.molded_bezel',s,[
        (758.2,Y,Z,70,138,16),(760.3,Y,Z,73,141,17),
        (764.7,Y,Z,70,138,16),(765.4,Y,Z,65,132,15),
        (765.4,Y,Z,55,121,13),(759.2,Y,Z,54,119,13)
    ],trim,True)
    own('bezel-'+side,[q],side,'trim',ex(-.12,.025))
    q=rect_ring('inside_handle.'+side+'.anti_rattle_gasket',s,765.6,766.5,(Y,Z,65,132,15),(Y,Z,54,119,13),elast)
    own('gasket-'+side,[q],side,'trim',ex(-.085,-.035))
    # Continuous recessed molded bowl, closed bottom but open cabin-facing
    # cavity. Rounded interior transitions from rim to finger pocket.
    q=shell('inside_handle.'+side+'.recessed_bowl',s,[
        (766.7,Y,Z,64,131,15),(770,Y,Z,60,127,14),
        (780.4,Y,Z,54,120,14),(782.4,Y,Z,51,116,13),
        (780.1,Y,Z,45,107,12),(777.5,Y,Z,45,107,12),
        (769.5,Y,Z,53,117,13),(766.7,Y,Z,53,118,13)
    ],bowlmat,True,(3,4),(3,))
    # Close the wall at the open rim via a separate strip integrated into
    # this same physical molding (not a duplicated part).
    for yy,zz,_ in MOUNTS:cut(q,ax('_bowl_fastener_passage',3.3,40,at(s,780,yy,zz),fast))
    own('bowl-'+side,[q],side,'trim',ex(-.075,.04))
    # Stamped support plate behind trim. Its mounting bores align to the
    # canonical inner stamp. A central clearance opening is a real cut.
    q=planar_loft('inside_handle.'+side+'.backing_plate',s,[(783.1,Y,Z,57,119,12),(785.7,Y,Z,57,119,12)],0,bracket)
    cut(q,box('_support_service_window',at(s,784,Y,Z),(15,30,55),bracket,4))
    for yy,zz,_ in MOUNTS:cut(q,ax('_support_mount_hole',3.3,25,at(s,785,yy,zz),fast))
    own('support-'+side,[q],side,'mount',ex(.09,.025))
    # Pivot fork with two real coaxial eyes, inner-facing on the bowl floor.
    # Its positions are illustrative, not a measured functional mechanism.
    hoops=[]
    for yy in (495.0,525.0):
        eye=ringy('inside_handle.fixed_pivot_eye',2.65,5.3,3.2,at(s,PX,yy,PZ),bracket)
        bridge=box('inside_handle.fixed_pivot_foot',at(s,776.1,yy,PZ),(7.6,3.2,7.4),bracket,.5)
        cut(bridge,cyl('_pivot_clearance',2.65,10,at(s,PX,yy,PZ),bracket,48))
        hoops.extend((eye,bridge))
    own('pivot-bracket-'+side,hoops,side,'pivot',ex(.03,.095,-.035))
    # Tapered, rounded, rising grip: separate eye and stylized swept lever.
    # Cross sections round the finger contact surface, not a rectangular block.
    eye=ringy('inside_handle.lever_hinge_eye',2.65,5.4,8.0,at(s,PX,PY,PZ),gripmat)
    sections=[(PZ+1,PX,PY,8,8),(PZ+10,768.7,505,9,10),(PZ+23,765.9,496,10,13),
              (PZ+45,765.5,494,10,12),(PZ+65,765.6,496,9.5,11),(PZ+76,766.8,498,6,8)]
    vv=[];N=36
    for zz,xx,yy,wx,hy in sections:
        vv.extend(at(s,xx+wx/2*cos(2*pi*j/N),yy+hy/2*sin(2*pi*j/N),zz) for j in range(N))
    ff=[tuple(reversed(range(N))),tuple(range((len(sections)-1)*N,len(sections)*N))]
    for j in range(len(sections)-1):
        for i in range(N):
            k=(i+1)%N;ff.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
    lever=mesh('inside_handle.'+side+'.swept_finger_lever',vv,ff,gripmat,True)
    cut(lever,cyl('_lever_pivot_bore',2.65,22,at(s,PX,PY,PZ),gripmat,64))
    # Relief around the separate thrust washer at the root of the lever.
    cut(lever,cyl('_thrust_washer_relief',4.0,1.2,at(s,PX,505.25,PZ),gripmat,64))
    # The real cabin-facing grip has a broad rounded upright heel; model
    # a cosmetic molded face integrated with the same lever, without hiding
    # the separate pivot components when the lever is isolated/removed.
    heel=planar_loft('inside_handle.lever_molded_heel',s,[(760.4,510,PZ,32,13,4),(762.2,510,PZ,35,15.5,4.8),(765.0,510,PZ,33,14,4)],0,gripmat)
    join=box('inside_handle.lever_heel_root',at(s,767.2,PY,PZ),(4.6,6.5,8.0),gripmat,.6)
    cut(join,cyl('_heel_pivot_bore',2.65,16,at(s,PX,PY,PZ),gripmat,48))
    own('lever-'+side,[eye,lever,heel,join],side,'pivot',ex(-.14,.045,.045))
    add('pivot-pin','pivot-pin',s,side,at(s,PX,PY,PZ),'pivot',ex(-.06,.12,0))
    for j,yy in enumerate((505.25,514.75)):
        add('pivot-washer','pivot-washer'+str(j),s,side,at(s,PX,yy,PZ),'pivot',ex(-.075,.065*(1 if j else -1),.03))
    add('pivot-spring','pivot-spring',s,side,at(s,PX,500.0,PZ),'pivot',ex(-.1,-.07,-.04),rx)
    # Two realistic independent screw positions and spacers. Captive nuts
    # placed on other side of pierced inner panel.
    for j,(yy,zz,xx) in enumerate(MOUNTS):
        h=3.1 if j==0 else 2.2
        add('standoff-long' if j==0 else 'standoff-short','standoff'+str(j),s,side,at(s,785.9+h/2,yy,zz),'mount',ex(.05,.06,-.025))
        add('mount-washer','mount-washer'+str(j),s,side,at(s,775.0,yy,zz),'mount',ex(-.085,.05,.025),rx)
        add('mount-screw','mount-screw'+str(j),s,side,at(s,786.2,yy,zz),'mount',ex(-.14,.085,-.05),rx)
        add('speed-nut','speed-nut'+str(j),s,side,at(s,xx+4.7,yy,zz),'mount',ex(.095,-.06,.04),rx)
(P/'front_inside_handle_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(y=Y,z=Z,pivot=[PX,PY,PZ],mounts=MOUNTS)),indent=2)+'\n')
print('FRONT_INSIDE_HANDLE_ASSETS',len(pos),'INSTANCES',len(instances))
