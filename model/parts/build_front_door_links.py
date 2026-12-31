"""Original, deliberately non-operational front door external control links.
EPC confirms link, guide, knob, snap and silencer service parts. Reconstructed
shape and static positions are illustrative, not actual route, dimensions,
adjustment, latch engagement or lock bypass. Sealed lock/actuator are unchanged."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('doorlinks-'+n,obs,origin)
 pos[n]=pos.pop('doorlinks-'+n)
 (OUT/('body-side-doorlinks-'+n+'.glb')).rename(OUT/('body-door-link-'+n+'.glb'))
rodmat=material('Zinc plated bent control rod',(.62,.66,.68,1),.80,.34)
fast=material('Bright guide mounting hardware',(.65,.68,.70,1),.76,.36)
nylon=material('Off-white nylon guide and retaining snap',(.72,.70,.61,1),.03,.64)
dark=material('Dark molded lock control knob',(.075,.082,.087,1),.025,.58)
elast=material('Black anti-rattle elastomer sleeve',(.048,.052,.054,1),.015,.83)
def ringy(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_guide_through_bore',ri,h+4,p,mat,64));return q
def smoother(points,f=.25):
 soft=[points[0]]
 for j in range(1,len(points)-1):
  a,b,c=points[j-1:j+2]
  q=tuple(b[k]+f*(a[k]-b[k]) for k in range(3));r=tuple(b[k]+f*(c[k]-b[k]) for k in range(3))
  for i in range(13):
   u=i/12;soft.append(tuple((1-u)**2*q[k]+2*(1-u)*u*b[k]+u*u*r[k] for k in range(3)))
 soft.append(points[-1]);return soft
def sy(s,points):return [at(s,*p) for p in smoother(points)]
def ploft(n,sections,mat,caps=(),closed=False):
 polys=[[(x,y,z) for x,z in rounded(0,0,w,l,r)] for y,w,l,r in sections];N=len(polys[0]);fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  k=(j+1)%len(polys)
  for i in range(N):l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
# Open underside, curved top and actual shallow finger indentation. The real
# knob reference is 69741-90K00-C0; color and dimensions remain approximate.
q=ploft('door_link.control_knob_molded_grip',[
 (0,8.5,15.4,3.1),(2.3,8.6,15.4,3.1),(12,8.1,13.8,3.0),(14.3,7.6,12.8,2.8)
 ],dark,caps=(0,3))
cut(q,cyl('_blind_knob_stem_recess',1.8,11.0,(0,3.65,0),dark,64))
cut(q,box('_thumb_rest_shallow_recess',(0,14.4,0),(4.6,1.4,8.0),dark,.7))
shared('control-knob',[q])
shared('knob-belt-guide',[
 ringy('door_link.upper_passage_sleeve',1.87,4.05,3.35,(0,0,0),nylon),
 ringy('door_link.finished_upper_guide_flange',1.87,5.9,1.0,(0,2.25,0),dark)
])
shared('silencer',[ringz('door_link.hollow_anti_rattle_sleeve',1.63,3.25,17.0,(0,0,0),elast)])
# A generic reusable rod snap with actual central bore and a narrow
# open side split. No particular release direction or access instruction.
q=ringz('door_link.slit_nylon_rod_snap',1.73,4.1,7.0,(0,0,0),nylon)
cut(q,box('_radial_split',(4.1,0,0),(6.0,1.4,9.0),nylon,.15))
shared('rod-snap',[q])
# Separate illustrative screw with geometric recessed cross and true shaft.
shank=ax('door_link.guide_screw_shank',2.3,9.8,(4.9,0,0),fast)
hd=ax('door_link.guide_screw_head',4.4,2.0,(-1.15,0,0),fast)
cut(hd,box('_cross_a',(-1.9,0,0),(1.3,5.0,.8),fast,.15));cut(hd,box('_cross_b',(-1.9,0,0),(1.3,.8,5.0),fast,.15))
shared('guide-screw',[shank,hd])
shared('guide-washer',[ringx('door_link.guide_mount_washer',2.75,5.0,.65,(0,0,0),fast)])
shared('guide-nut',[ringx('door_link.guide_captive_nut',2.55,4.6,2.3,(0,0,0),fast)])
REMOTE=[(770,515,-966),(770,515,-1030),(770,515,-1080),(770,515,-1180),(770,515,-1240),(770,521,-1264),(771.5,540,-1303),(771.5,540,-1350)]
# Canonical panel mount holes backed by visible guide foot. These are
# chosen on reconstructed panel, not measured real mounting points.
MOUNTS=[(523,-1080,790.44),(523,-1180,789.51),(560,-1375,780.7)]
KNOB=(764,-1375)
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rx=[0,0,0] if s==1 else [0,pi,0]
 # Long continuous static remote control rod, endpoints deliberately
 # terminate in exterior guides; no linkage to opaque latch mechanism.
 # Smooth manufactured offsets represented volumetrically.
 q=tube('door_link.'+side+'.original_remote_link',sy(s,REMOTE),1.43,rodmat,N=24)
 own('remote-link-'+side,[q],side,'links',ex(-.11,.06,.03))
 # A short isolated outside-handle rod sample fits the existing generic rod
 # clip bore. It terminates away from the sealed lock housing, so no
 # operational locking geometry or real access path is reconstructed.
 z=HB-8.6;px=depth(HY,HB)-4.0;hx=px-7.8;ly=Y-13
 xc=hx-7.5
 # The first three stations pass along the clip's true X bore.
 pts=[(xc+1.6,ly,z),(xc-5.3,ly,z),(xc-8.9,ly-4.0,z-3.0),
      (xc-11.0,ly-12,z-18),(xc-10.0,ly-20,z-26),(xc-8.0,ly-31,z-42)]
 q=tube('door_link.'+side+'.short_external_link_sample',sy(s,pts),1.40,rodmat,N=24)
 own('outer-link-'+side,[q],side,'links',ex(.07,.045,-.06))
 # Independent vertical lock knob link, non-functional and ending short
 # of the opaque latch/drive. Rounded smooth shaft with separated knob.
 x,z=KNOB;pts=[(x,542,z),(x,557,z),(x,574,z),(x,590,z),(x,601.5,z)]
 q=tube('door_link.'+side+'.vertical_knob_stem',sy(s,pts),1.44,rodmat,N=24)
 own('knob-stem-'+side,[q],side,'knob',ex(-.085,.12,.015))
 add('control-knob','control-knob',s,side,at(s,x,592.4,z),'knob',ex(-.09,.17,0),rx)
 add('knob-belt-guide','belt-guide',s,side,at(s,x,586.6,z),'knob',ex(-.03,.085,.04),rx)
 # Lower rod supports attach to the actual pierced metal inner panel.
 # Each consists of a true axially open nylon guide, bridge and a separate
 # mounting foot with a genuinely pierced screw passage.
 for j,(yy,zz,panel) in enumerate(MOUNTS):
  xmax=panel-1.30;footx=xmax-1.15
  if j<2:
   x=770;y=515
   eye=ringz('door_link.guide_longitudinal_eye',1.8,4.4,9.8,at(s,x,y,zz),nylon)
   # Arm attaches to side of guide rather than covering the axial bore.
   arm=box('door_link.integral_guide_bridge',at(s,(x+4.4+footx)/2,y,zz),((footx-(x+4.4))+.4,4.3,8.2),nylon,.5)
   riser=box('door_link.guide_foot_riser',at(s,footx,y+4.9,zz),(2.3,9.0,9.0),nylon,.55)
   foot=box('door_link.pierced_mounting_foot',at(s,footx,yy,zz),(2.3,11,12),nylon,.95)
  else:
   x,z=KNOB;y=550
   eye=ringy('door_link.vertical_guide_eye',1.8,3.7,8.4,at(s,x,y,z),nylon)
   arm=box('door_link.vertical_guide_bridge',at(s,(x+3.7+footx)/2,y,zz),((footx-(x+3.7))+.5,4.0,7.4),nylon,.45)
   riser=box('door_link.vertical_guide_riser',at(s,footx,555,zz),(2.3,13.4,8.6),nylon,.45)
   foot=box('door_link.pierced_mounting_foot',at(s,footx,yy,zz),(2.3,11,12),nylon,.9)
  for o in (foot,riser):cut(o,ax('_guide_actual_screw_bore',2.7,20,at(s,footx,yy,zz),fast,64))
  own('support'+str(j)+'-'+side,[eye,arm,riser,foot],side,'mount',ex(-.08,.04,.04*(j-1)))
  add('guide-washer','washer'+str(j),s,side,at(s,footx-1.55,yy,zz),'mount',ex(-.105,.075,.03),rx)
  add('guide-screw','screw'+str(j),s,side,at(s,footx-1.9,yy,zz),'mount',ex(-.15,.09,.02),rx)
  add('guide-nut','nut'+str(j),s,side,at(s,panel+(4.25 if j==2 else 3.25),yy,zz),'mount',ex(.11,-.025,-.035),rx)
 # Actual ring-shaped anti-rattle and slotted retainers on straight rod
 # portions, separately selectable. The clips are not lock actuators.
 for j,zz in enumerate((-1048,-1150)):
  add('silencer','silencer'+str(j),s,side,at(s,770,515,zz),'retain',ex(-.08,-.06,.035*(j-1)),rx)
 for j,zz in enumerate((-980,-1215)):
  add('rod-snap','snap'+str(j),s,side,at(s,770,515,zz),'retain',ex(-.11,.08,-.025),rx)
(P/'front_door_link_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(remote=REMOTE,mounts=MOUNTS,knob=KNOB)),indent=2)+'\n')
print('FRONT_DOOR_LINKS',len(pos),len(instances))
