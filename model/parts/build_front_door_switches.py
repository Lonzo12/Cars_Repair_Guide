"""EXZ10 front door switch packs: original photo-informed visual reconstruction.
No factory circuit, connector pinout, current rating or service instructions."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('doorswitch-'+n,obs,origin)
 pos[n]=pos.pop('doorswitch-'+n)
 (OUT/('body-side-doorswitch-'+n+'.glb')).rename(OUT/('body-door-switch-'+n+'.glb'))
housing=material('Black injection molded switch case',(.054,.063,.068,1),.025,.68)
capmat=material('Dark graphite tactile rocker cap',(.085,.092,.095,1),.025,.57)
white=material('Matte pale switch legends',(.79,.82,.82,1),0,.66)
nylon=material('Warm ivory actuator polymer',(.70,.68,.59,1),.025,.71)
steel=material('Plated switch spring and pivot steel',(.61,.65,.67,1),.80,.31)
bronze=material('Bronze illustrative contact surfaces',(.68,.41,.15,1),.75,.35)
pcbmat=material('Green instructional PCB substrate',(.045,.25,.15,1),.08,.65)
chipmat=material('Black electronic package',(.075,.081,.088,1),.03,.59)
def ringy(n,ri,ro,h,p,mat):
 q=cyl(n,ro,h,p,mat,64);cut(q,cyl('_through_bore',ri,h+4,p,mat,64));return q
def ploft(n,s,sections,mat,closed=False,caps=(),local=False):
 # sections: y, transverse centre, z centre, width, length, rounded corner.
 # For the tactile rocker, y can be a callable creating the curved top.
 polys=[]
 for y,xx,zz,w,l,r in sections:
  q=[]
  for x,z in rounded(xx,zz,w,l,r):
   yy=y(x,z) if callable(y) else y
   q.append((x if local else CX+s*x,yy,z))
  polys.append(q)
 N=len(polys[0]);fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  k=(j+1)%len(polys)
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def slab(n,s,y0,y1,x,z,w,l,r,mat,local=False):
 return ploft(n,s,[(y0,x,z,w,l,r),(y1,x,z,w,l,r)],mat,caps=(0,1),local=local)
def opening(q,s,x,z,w,l,r,y=425):
 cut(q,slab('_switch_opening',s,y-25,y+25,x,z,w,l,r,housing))
def cap(n,w,l,small=False,legend=None):
 # Original curved cap, independently selectable. Lower neck narrows within
 # the true aperture of the previous upper panel. Pivot passes through neck.
 if small:
  q=ploft('switch.'+n+'.molded_push_cap',1,[(-6.4,0,0,w*.56,l*.56,2),(-1.0,0,0,w-.8,l-.8,3.0),(.25,0,0,w,l,3.0),(2.8,0,0,w-.6,l-.6,3)],capmat,caps=(0,3),local=True)
 else:
  q=ploft('switch.'+n+'.curved_rocker',1,[(-6.4,0,0,w*.71,l*.66,3),(-1,0,0,w-.55,l-.8,3.4),(.4,0,0,w,l,3.4),(lambda x,z:3.20+1.2*(abs(z)/(l/2))**2,0,0,w-.9,l-.9,3.1),(3.25,0,0,w*.60,l*.34,2.4)],capmat,caps=(0,4),local=True)
  cut(q,ax('_transverse_pivot_bore',1.25,w+10,(0,-5,0),steel,48))
 obs=[q]
 if legend:
  # Generic legible labels only; no manufacturer mark or protected artwork.
  bpy.ops.object.text_add(location=B((0,3.30 if not small else 2.86,0)))
  o=bpy.context.object;o.name='switch.legend_'+legend;o.data.body=legend;o.data.align_x='CENTER';o.data.align_y='CENTER';o.data.size=(3.55 if not small else 2.3)*S;o.data.extrude=.035*S;o.data.materials.append(white)
  bpy.ops.object.convert(target='MESH');obs.append(bpy.context.object)
 shared(n,obs)
cap('rocker',16.4,26.2);cap('auto-rocker',16.4,26.2,legend='AUTO')
cap('passenger-rocker',20.3,29.7)
cap('window-lock-button',12.4,17.8,True,'WIN')
cap('door-lock-button',12.4,17.8,True,'LOCK')
shared('rocker-pivot',[ax('switch.transverse_rocker_pivot',1.08,18.7,(0,0,0),steel,48)])
shared('passenger-pivot',[ax('switch.transverse_passenger_pivot',1.08,23.1,(0,0,0),steel,48)])
# A generic contact pocket, return spring and guide plunger repeated for each
# button. They illustrate construction only, not Toyota's actual internals.
q=box('switch.contact_insulator',(0,0,0),(9.0,4.6,11.2),nylon,.6)
cut(q,cyl('_contact_pocket',2.6,8,(0,0,0),nylon,48));shared('contact-block',[q])
shared('contact-ring',[ringy('switch.bronze_annular_contact',1.85,2.55,.45,(0,0,0),bronze)])
pts=[(2.7*cos(2*pi*4.75*j/150),-3.4+6.8*j/150,2.7*sin(2*pi*4.75*j/150)) for j in range(151)]
shared('return-spring',[tube('switch.continuous_return_spring',pts,.31,steel,N=12)])
shared('plunger',[cyl('switch.polymer_actuator_stem',1.65,6.6,(0,0,0),nylon,48),cyl('switch.integral_lower_thrust_flange',2.23,.55,(0,-3.6,0),nylon,48)])
# Individual bronze terminals illustrated without assignments/pinout.
shared('connector-terminal',[box('switch.plated_blade_terminal',(0,0,0),(1.35,9.8,.76),bronze,.16)])
# Representative individual package and passive (no functional circuit).
shared('ic-package',[box('switch.generic_integrated_package',(0,0,0),(7.6,1.7,9.8),chipmat,.35)]+[box('switch.package_leg',(s*4.65,-.55,z),(1.6,.35,.55),bronze,.09) for s in (-1,1) for z in (-3.3,-1.1,1.1,3.3)])
shared('passive-package',[box('switch.generic_passive_body',(0,0,0),(2.6,1.5,4.5),chipmat,.3),box('switch.passive_end_A',(0,0,-2.0),(2.65,1.55,.5),bronze,.08),box('switch.passive_end_B',(0,0,2.0),(2.65,1.55,.5),bronze,.08)])
# Shared true shell fasteners: miniature screw with separate cross recess.
q=cyl('switch.cover_screw_head',2.0,1.15,(0,-.8,0),steel,48)
cut(q,box('_cross_slot_a',(0,-1.28,0),(2.6,.7,.55),steel,.12))
cut(q,box('_cross_slot_b',(0,-1.28,0),(.55,.7,2.6),steel,.12))
shared('cover-screw',[q,cyl('switch.cover_screw_shank',.95,4.8,(0,2,0),steel,48)])
data=json.loads((P/'front_door_armrest_positions.json').read_text())['datum']['sides']
detail={}
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rot=[0,0,0] if s==1 else [0,pi,0]
 bx,bz,bw,bl=data[side]['switch']
 slots=data[side]['slots']
 # Main switch case has genuinely open top/bottom, ribs and four screw
 # supports at the corners, fitted within the prior armrest cavity.
 W,L=(41.0,146.0) if s==1 else (32.0,69.0)
 HZ=bz
 q=ploft('switch.'+side+'.hollow_case',s,[
  (416.4,bx,HZ,W,L,6),(436.8,bx,HZ,W,L,6),
  (436.8,bx,HZ,W-3.0,L-3.0,4.5),(416.4,bx,HZ,W-3.0,L-3.0,4.5)
 ],housing,closed=True)
 supports=[q];mounts=[]
 for xx in (bx-W/2+4.4,bx+W/2-4.4):
  for zz in (HZ-L/2+7.8,HZ+L/2-7.8):
   mounts.append((xx,zz))
   supports.append(ringy('switch.integral_screw_support',1.14,2.5,5.0,at(s,xx,419.0,zz),housing))
   add('cover-screw','screw'+str(len(mounts)-1),s,side,at(s,xx,414.1,zz),'case',ex(0,-.12,.02),rot)
 own('case-'+side,supports,side,'case',ex(-.03,-.052,.025))
 # Bottom cover and physically hollow downward connector shroud.
 conx=bx;conz=-1090 if s==1 else -1030
 cw,cl=(24.5,23.4) if s==1 else (22.0,14.0)
 q=slab('switch.'+side+'.bottom_cover',s,414.25,416.15,bx,HZ,W-.15,L-.15,6,housing)
 opening(q,s,conx,conz,cw+.6,cl+.6,2.5,415)
 for xx,zz in mounts:cut(q,cyl('_cover_through_bore',1.23,10,at(s,xx,415,zz),housing,48))
 own('bottom-cover-'+side,[q],side,'case',ex(0,-.135,-.025))
 q=ploft('switch.'+side+'.open_connector_shroud',s,[
  (405.8,conx,conz,cw,cl,2.6),(414.0,conx,conz,cw,cl,2.6),
  (414.0,conx,conz,cw-3.0,cl-3.0,1.5),(405.8,conx,conz,cw-3.0,cl-3.0,1.5)
 ],housing,closed=True)
 own('connector-'+side,[q],side,'connector',ex(0,-.18,.045))
 pins=[(conx+x,conz+z) for x in (-5,5) for z in (-8.1,-5.4,-2.7,0,2.7,5.4,8.1)] if s==1 else [(conx+x,conz) for x in (-7.2,-3.6,0,3.6,7.2)]
 for j,(xx,zz) in enumerate(pins):
  add('connector-terminal','terminal'+str(j),s,side,at(s,xx,411.4,zz),'connector',ex(0,-.22,(j-len(pins)/2)*.003),rot)
 # Original illustrative PCB: substrate + non-functional isolated copper pads,
 # genuinely pierced at screw supports; no real schematics/terminal pinout.
 board=slab('switch.'+side+'.pcb_substrate',s,417.1,418.25,bx,HZ,W-4.0,L-4.0,4.0,pcbmat)
 for xx,zz in mounts:cut(board,cyl('_pcb_mount_clearance',2.65,8,at(s,xx,417.7,zz),housing,48))
 # Raised separated sample printed contact pads, part of PCB, not wiring.
 pads=[]
 for xx,zz,*_ in slots:
  for dx in (-3.0,3.0):
   pads.append(box('switch.isolated_copper_land',at(s,xx+dx,418.32,zz-5.8),(2.35,.12,2.1),bronze,.15))
 own('pcb-'+side,[board]+pads,side,'electronics',ex(0,-.095,.01))
 # Discrete packages in spaces between actuator sites, only visual proxies.
 icz=-1047 if s==1 else -1025
 add('ic-package','ic',s,side,at(s,bx,419.35,icz),'electronics',ex(.035,-.12,.06),rot)
 for j,zz in enumerate((-1003,-1083) if s==1 else (-990,)):
  add('passive-package','passive'+str(j),s,side,at(s,bx,419.25,zz),'electronics',ex(.05,-.10,-.045),rot)
 # Switch support plate, seven real plunger openings and two integral
 # pin supports per rocker. Correct RHD presentation uses canonical datum.
 carrier=slab('switch.'+side+'.actuator_carrier',s,437.08,437.9,bx,HZ,W+.15,L+.15,5.8,housing)
 pieces=[carrier]
 slotinfo=[]
 for j,(xx,zz,w,l,r) in enumerate(slots):
  small=w<15
  if s==1 and not small:kind='auto-rocker' if (xx>710 and zz>-1040) else 'rocker'
  elif s==1:kind='window-lock-button' if xx<710 else 'door-lock-button'
  else:kind='passenger-rocker'
  cut(carrier,cyl('_actuator_through_bore',2.05,6,at(s,xx,437.4,zz),housing,48))
  if not small:
   gap=8.0 if s==1 else 10.1
   for direction in (-1,1):
    xp=xx+direction*gap
    q=box('switch.integral_pivot_tower',at(s,xp,440.1,zz),(1.35,4.1,5.4),housing,.35)
    cut(q,ax('_pivot_tower_bore',1.25,6,at(s,xp,440.0,zz),housing,48));pieces.append(q)
   add('rocker-pivot' if s==1 else 'passenger-pivot','pivot'+str(j),s,side,at(s,xx,440.0,zz),'keys',ex(.10,.11,.015),rot)
  add(kind,'key'+str(j),s,side,at(s,xx,445,zz),'keys',ex(0,.14+.018*j,.025*(j%2)),rot)
  add('contact-block','contact-block'+str(j),s,side,at(s,xx,421.0,zz),'mechanism',ex(.025,-.045,-.03),rot)
  add('contact-ring','contact-ring'+str(j),s,side,at(s,xx,423.65,zz),'mechanism',ex(.04,.04,.035),rot)
  add('return-spring','spring'+str(j),s,side,at(s,xx,427.7,zz),'mechanism',ex(.04,.08,-.04),rot)
  add('plunger','plunger'+str(j),s,side,at(s,xx,434.65,zz),'mechanism',ex(.06,.105,.035),rot)
  slotinfo.append(dict(x=xx,z=zz,kind=kind,small=small))
 own('carrier-'+side,pieces,side,'mechanism',ex(0,.065,.04))
 detail[side]=dict(slots=slotinfo,pins=pins,mounts=mounts,center=[bx,HZ],connector=[conx,conz,cw,cl])
(P/'front_door_switch_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=detail),indent=2)+'\n')
print('FRONT_DOOR_SWITCHES',len(pos),len(instances))
