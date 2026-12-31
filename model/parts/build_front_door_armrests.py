"""Photo-informed original EXZ10 front armrests. The catalog confirms the
handed armrest and upper panel; exact shell, recesses, mounts and switch openings
are illustrative and reconciled to this existing educational reconstruction."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('doorarmrest-'+n,obs,origin)
 pos[n]=pos.pop('doorarmrest-'+n)
 (OUT/('body-side-doorarmrest-'+n+'.glb')).rename(OUT/('body-door-armrest-'+n+'.glb'))
baseMat=material('Light grey molded armrest polymer',(.35,.37,.38,1),.02,.66)
capMat=material('Warm grey softly textured upper armrest',(.41,.425,.435,1),.02,.75)
dark=material('Graphite switch carrier finish',(.09,.10,.11,1),.03,.57)
cupMat=material('Grey molded handhold recess',(.25,.27,.28,1),.025,.70)
rubber=material('Graphite non-slip well liner',(.06,.066,.073,1),.02,.88)
bossMat=material('Dark nylon mounting spacer',(.10,.115,.12,1),.03,.72)
plateMat=material('Zinc plated backing hardware',(.51,.55,.58,1),.78,.40)
boltMat=material('Bright mounting screw steel',(.66,.69,.72,1),.75,.36)
# Cross sections in the X/Z plane. x increases outward; Y is vertical.
def plan(x,z,w,l,r):return rounded(x,z,w,l,r)
def ploft(n,s,sections,mat,skip=(),caps=(),closed=False):
 polys=[[(CX+s*x,y,z) for x,z in plan(xx,zz,w,l,r)] for y,xx,zz,w,l,r in sections]
 N=len(polys[0]);fs=[]
 for j in range(len(polys) if closed else len(polys)-1):
  if j in skip:continue
  k=(j+1)%len(polys)
  for i in range(N):
   l=(i+1)%N;fs.append((j*N+i,j*N+l,k*N+l,k*N+i))
 for j in caps:fs.append(tuple(range(j*N,(j+1)*N)))
 return mesh(n,[p for q in polys for p in q],fs,mat,True)
def plate(n,s,y0,y1,x,z,w,l,r,mat):
 return ploft(n,s,[(y0,x,z,w,l,r),(y1,x,z,w,l,r)],mat,caps=(0,1))
def cuttop(q,s,x,z,w,l,r,y=441):
 cut(q,plate('_vertical_opening',s,y-28,y+28,x,z,w,l,r,baseMat))
def mount(s,y,z,x):return at(s,x,y,z)
MOUNTS=[(420,-970,747.98,747.35), (407,-1230,749.32,743.75)]
# Separate backing washers and hex retainers have real holes; shared across
# both doors and both mounts. Clamp the reconstructed card, not a floating
# screw into the open service aperture. Actual load rating not represented.
q=box('armrest.backing_plate',(0,0,0),(1.6,23,24),plateMat,2.0)
cut(q,ax('_armrest_backing_bore',3.05,8,(0,0,0),plateMat))
shared('backing-plate',[q])
q=ax('armrest.hex_captive_nut',5.3,3.5,(0,0,0),plateMat,6)
cut(q,ax('_armrest_nut_through_bore',2.65,8,(0,0,0),plateMat))
shared('captive-nut',[q])
for j,(y,z,card,spacerEnd) in enumerate(MOUNTS):
 lo=742.1;hi=spacerEnd
 shared('spacer'+str(j),[ringx('armrest.mount_spacer',3.2,6.0,hi-lo,(0,0,0),bossMat)])
 # Independent full fastener including rounded flanged head and shank.
 # Phillips-style recess is geometrically visible, with no claimed factory
 # thread pitch or dimensional spec.
 lo=736.9;hi=card+11.0;h=hi-lo
 shank=ax('armrest.screw_shank',2.40,h,(h/2,0,0),boltMat)
 head=ax('armrest.screw_flange',4.6,1.1,(-.65,0,0),boltMat)
 q=ax('armrest.screw_head',3.85,2.1,(-2.15,0,0),boltMat)
 cut(q,box('_cross_recess_a',(-3.1,0,0),(1.3,1.0,5.0),boltMat,.25))
 cut(q,box('_cross_recess_b',(-3.1,0,0),(1.3,5.0,1.0),boltMat,.25))
 shared('mount-screw'+str(j),[shank,head,q])
# Symmetric pull-cup removable base liner.
# Reuse handed rotation; local liner reference is center of its lower face.
q=plate('armrest.non_slip_liner',1,0,.9,-CX,0,24.6,77,7,rubber)
shared('cup-liner',[q])
# Driver has two pairs of separate rocker openings and two small button
# openings; passenger single rocker. Apertures await the separate switch pack.
data={}
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rot=[0,0,0] if s==1 else [0,pi,0]
 # Long sculpted hollow body, narrowing at both lower corners; upper face
 # open so the removable upper panel, switch carrier and pull recess fit in.
 # Calm original 2000 grey palette, no source photo textures.
 shell=ploft('armrest.'+side+'.hollow_lower_body',s,[
  (389,720,-1154,42,398,17),
  (392,716.5,-1154,49,416,20),
  (409,712.5,-1153,58,438,22),
  (433,711.5,-1152,61,448,23),
  (439.6,711.5,-1152,61,448,23),
  (439.6,711.5,-1152,55.2,442,20.2),
  (433,711.5,-1152,55.2,442,20.2),
  (409,712.5,-1153,52.2,432,19),
  (394.2,719,-1154,37,397,14)
 ],baseMat,closed=True,skip=(8,),caps=(0,8))
 for j,(y,z,card,spacerEnd) in enumerate(MOUNTS):
  # True mounting hole through the outer facing wall of armrest.
  cut(shell,ax('_armrest_real_mount_aperture',3.2,28,at(s,736,y,z),bossMat,64))
  add('spacer'+str(j),'spacer'+str(j),s,side,at(s,(742.1+spacerEnd)/2,y,z),'mount',ex(.12,.04,0),rot)
  add('mount-screw'+str(j),'screw'+str(j),s,side,at(s,736.9,y,z),'mount',ex(-.12,.06,.025),rot)
  add('backing-plate','backplate'+str(j),s,side,at(s,card+4.9,y,z),'mount',ex(.18,-.06,.02),rot)
  add('captive-nut','nut'+str(j),s,side,at(s,card+8.0,y,z),'mount',ex(.22,-.06,.02),rot)
 own('base-'+side,[shell],side,'body',ex(-.17,-.045,.01))
 # Independent upper moulding follows sculpted shell, true apertures for
 # detachable switch carrier and recessed handhold. Smooth rounded edge.
 cap=ploft('armrest.'+side+'.upper_cover',s,[
  (440.0,711.5,-1152,61.0,448,23),
  (441.3,711.5,-1152,61,448,23),
  (443.0,711.5,-1152,59,446,22.0)
 ],capMat,caps=(0,2))
 bx=711.2;bz=-1030 if s==1 else -1012
 bw=46 if s==1 else 38;bl=166 if s==1 else 85
 cuttop(cap,s,bx,bz,bw,bl,10)
 cupx,cupz=711.0,-1240
 cuttop(cap,s,cupx,cupz,37.0,105,9)
 own('upper-'+side,[cap],side,'body',ex(-.04,.095,.02))
 # Graphite panel: actual sockets rather than drawn buttons. Flat underside
 # drops into top aperture through a separate narrow rim and locating lip.
 bezel=ploft('armrest.'+side+'.pierced_switch_upper_panel',s,[
  (443.15,bx,bz,bw+5,bl+6,12),
  (445.3,bx,bz,bw+5,bl+6,12),
  (446.0,bx,bz,bw+3,bl+4,11)
 ],dark,caps=(0,2))
 lip=ploft('armrest.switch_panel_locating_lip',s,[
  (438.5,bx,bz,bw-.7,bl-.7,9.8),(443.0,bx,bz,bw-.7,bl-.7,9.8),
  (443.0,bx,bz,bw-4.5,bl-4.5,8.2),(438.5,bx,bz,bw-4.5,bl-4.5,8.2)
 ],dark,closed=True)
 slots=[]
 if s==1:
  for xx in (700.0,722.0):
   for zz in (-1027,-1064):slots.append((xx,zz,17.6,27.5,3.8))
  slots.extend([(700.0,-975,13.5,19,3.5),(722.0,-975,13.5,19,3.5)])
 else:slots.append((711.2,-1008,21.6,31,4.4))
 for xx,zz,w,l,r in slots:cuttop(bezel,s,xx,zz,w,l,r,445)
 own('switch-bezel-'+side,[bezel,lip],side,'switch',ex(-.025,.15,-.015))
 # Deep, open-topped moulded door-pull recess; no fake black painted hole.
 # Rim is separate from cap and clear of cut edge; wall and floor form one mesh.
 cup=ploft('armrest.'+side+'.open_pull_cup',s,[
  (445.1,cupx,cupz,41.7,111,11),(443.3,cupx,cupz,41.7,111,11),
  (443.12,cupx,cupz,36.4,104.4,8.6),(417,cupx,cupz,29,88,8),
  (413.4,cupx,cupz,27,83,7.2),(415.6,cupx,cupz,24.8,78,7.2),
  (418.3,cupx,cupz,26.6,85,7.4),(444.8,cupx,cupz,34.1,100,8.0)
 ],cupMat,closed=True,skip=(4,),caps=(4,5))
 own('pull-cup-'+side,[cup],side,'grip',ex(-.07,.18,.05))
 add('cup-liner','cup-liner',s,side,at(s,cupx,415.8,cupz),'grip',ex(-.15,.22,.05),rot)
 data[side]={'switch':[bx,bz,bw,bl],'slots':slots,'cup':[cupx,cupz,37.0,105]}
(P/'front_door_armrest_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(mounts=MOUNTS,sides=data)),indent=2)+'\n')
print('FRONT_DOOR_ARMRESTS',len(pos),len(instances))
