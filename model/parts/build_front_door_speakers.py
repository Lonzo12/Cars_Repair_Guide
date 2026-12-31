"""Original sectional teaching model of a moving-coil front door loudspeaker.
Nominal geometry reconciled to the reconstructed door; not Toyota CAD or a
measurement of 86160-46010, and no acoustic/electrical specification implied."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_front_door_handles.py').read_text().split('# Shared fasteners')[0])
def save(n,obs,origin=None):
 _base_save('doorspeaker-'+n,obs,origin)
 pos[n]=pos.pop('doorspeaker-'+n)
 (OUT/('body-side-doorspeaker-'+n+'.glb')).rename(OUT/('body-door-speaker-'+n+'.glb'))
paper=material('Charcoal cellulose cone',(.12,.135,.14,1),.015,.9)
rubber=material('Flexible dark surround',(.045,.048,.052,1),.01,.86)
suspension=material('Amber woven suspension spider',(.43,.29,.12,1),0,.82)
steel=material('Speaker coated stamped steel',(.27,.30,.32,1),.74,.45)
ferrite=material('Dark grey ferrite',(.12,.115,.11,1),.12,.7)
plastic=material('Black adapter and terminal polymer',(.065,.073,.08,1),.025,.68)
copper=material('Copper voice-coil winding',(.63,.29,.095,1),.78,.35)
poly=material('Amber polyimide coil support',(.47,.29,.12,1),.1,.63)
contact=material('Plated speaker contacts',(.68,.64,.44,1),.7,.40)
Y=310;Z=-815;BASE=754
# A closed lathed cross-section, with genuine open annuli and continuous
# corrugated suspension, using original geometry.
def lathe(n,profile,mat,N=96):
 vs=[(x,r*cos(2*pi*j/N),r*sin(2*pi*j/N)) for x,r in profile for j in range(N)]
 fs=[]
 for i in range(len(profile)):
  k=(i+1)%len(profile)
  for j in range(N):l=(j+1)%N;fs.append((i*N+j,i*N+l,k*N+l,k*N+j))
 return mesh(n,vs,fs,mat,True)
def shell(n,profile,th,mat):return lathe(n,profile+[(x+th,r) for x,r in reversed(profile)],mat)
# All shared assets have the same local datum at speaker face (x=754 mm).
# The outer adapter and bracket are handed because the canonical mounting
# locations are not rotationally symmetric.
shared('surround',[shell('speaker.flexible_rolled_surround',[(4.6,48.8),(4.3,50),(1.4,51.2),(.6,53.0),(1.2,54.8),(4.4,56),(4.5,57.1)],.60,rubber)])
shared('cone',[shell('speaker.pressed_conical_diaphragm',[(22.6,12.3),(20,18),(17,25),(13,33),(8.8,41),(4.9,48.6)],.48,paper)])
# Dust cap actual domed shell, closed tiny central disk separately.
profile=[(12.5+9.5*(r/11.9)**2,r) for r in [0.15,1,2,3,4,5,6,7,8,9,10,11,11.9]]
shared('dust-cap',[shell('speaker.domed_dust_cover',profile,.48,paper),ax('speaker.dust_cap_centre',.15,.48,(12.75,0,0),paper,32)])
# Stamped basket with eight open ventilation sectors, each continuous tapered rib.
ribs=[]
for j in range(8):
 a=2*pi*(j+.5)/8
 # Real rib thickness and web, narrowing towards the motor end.
 prof=[(6.7,56.8),(8.2,55.9),(17,40),(26.5,24.2)]
 vs=[]
 for x,r in prof:
  for dx in (0,.9):
   for da in (-.13,.13):
    vs.append((x+dx,r*cos(a+da),r*sin(a+da)))
 fs=[(0,1,3,2),(12,14,15,13)]
 for k in range(3):
  n=k*4;m=n+4
  fs.extend(((n,n+1,m+1,m),(n+2,m+2,m+3,n+3),(n,m,m+2,n+2),(n+1,n+3,m+3,m+1)))
 ribs.append(mesh('speaker.basket_vent_web_%02d'%j,vs,fs,steel,True))
ribs.append(lathe('speaker.basket_rear_annulus',[(27.6,13.2),(27.6,24.4),(29.1,24.4),(29.1,13.2)],steel))
shared('basket',ribs)
profile=[(24.0+.75*sin((r-12.3)*pi/2.0),r) for r in [12.3+i*.35 for i in range(34)]]
shared('spider',[shell('speaker.corrugated_centering_spider',profile,.45,suspension)])
shared('bobbin',[lathe('speaker.hollow_coil_former',[(23.3,10.8),(23.3,12.0),(39.6,12.0),(39.6,10.8)],poly)])
# Actual separate cylindrical winding envelope with individual visible turns.
# Representative, not wire gauge/winding count or operational specification.
shared('voice-coil',[lathe('speaker.copper_winding_form',[(31.9,12.15),(31.9,12.8),(36.8,12.8),(36.8,12.15)],copper)]+[lathe('speaker.visible_winding_turn_%02d'%j,[(32.05+j*.43,12.82),(32.18+j*.43,12.99),(32.34+j*.43,12.82),(32.18+j*.43,12.78)],copper,64) for j in range(11)])
shared('top-plate',[lathe('speaker.front_magnetic_annulus',[(29.4,13.4),(29.4,23.4),(33.6,23.4),(33.6,13.4)],steel)])
shared('magnet',[lathe('speaker.ferrite_ring_magnet',[(33.9,13.7),(33.9,18.7),(40.8,18.7),(40.8,13.7)],ferrite)])
shared('back-plate',[ax('speaker.steel_back_plate',18.7,2.5,(42.2,0,0),steel,96)])
shared('pole-piece',[ax('speaker.central_pole_piece',10.2,12.9,(34.1,0,0),steel,96)])
# A separate small terminal block and pair of plated contact blades, outside
# the basket on the lower end, with no operational wiring recipe.
shared('terminal-block',[box('speaker.insulating_terminal_block',(18,43.0,0),(8,8,18),plastic,1.2)])
shared('terminal-contact',[box('speaker.plated_contact_blade',(0,0,0),(9,.9,3.1),contact,.35)])
# Gasket sealing ring; flange and adapter have three real fastener bores.

mounts=[(310+60*cos(a*pi/180),-815+60*sin(a*pi/180),x) for a,x in [(30,790.92),(150,777.38),(210,778.43)]]
# Separate handed flange and adapter. Bosses actually extend to the pierced
# canonical metal, with clearance at their end for the deflected sheet.
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 rot=[0,0,0] if s==1 else [0,pi,0]
 for n,g,x,y,z,d in [('surround','diaphragm',BASE,Y,Z,-.10),('cone','diaphragm',BASE,Y,Z,-.13),('dust-cap','diaphragm',BASE,Y,Z,-.18),('basket','frame',BASE,Y,Z,.04),('spider','diaphragm',BASE,Y,Z,.095),('bobbin','motor',BASE,Y,Z,.12),('voice-coil','motor',BASE,Y,Z,.16),('top-plate','motor',BASE,Y,Z,.20),('magnet','motor',BASE,Y,Z,.25),('back-plate','motor',BASE,Y,Z,.31),('pole-piece','motor',BASE,Y,Z,.36),('terminal-block','terminal',BASE,Y,Z,.14)]:
  add(n,n,s,side,at(s,x,y,z),g,ex(d,0,0),rot)
 for j,z in enumerate((-5,5)):
  add('terminal-contact','contact'+str(j),s,side,at(s,BASE+21,Y+47.9,Z+z),'terminal',ex(.18,-.08,0),rot)
 flange=ringx('speaker.'+side+'.pierced_front_flange',57.3,63.0,1.65,at(s,BASE+5.1,Y,Z),steel)
 adapter=ringx('speaker.'+side+'.mounting_adapter',57.5,63.1,4.0,at(s,BASE+8.9,Y,Z),plastic)
 gasket=ringx('speaker.'+side+'.soft_mounting_gasket',57.3,62.7,.45,at(s,BASE+6.425,Y,Z),rubber)
 pieces=[adapter]
 for j,(y,z,x) in enumerate(mounts):
  cut(gasket,ax('_speaker_gasket_fastener_hole',2.3,16,at(s,BASE+6.425,y,z),rubber))
  cut(flange,ax('_speaker_flange_fastener_hole',2.3,16,at(s,BASE+5.1,y,z),steel))
  cut(adapter,ax('_speaker_adapter_fastener_hole',2.3,20,at(s,BASE+8.9,y,z),plastic))
  lo=BASE+11.0;hi=x-1.7
  pieces.append(ringx('speaker.adapter_mounting_boss',2.3,4.2,hi-lo,at(s,(lo+hi)/2,y,z),plastic))
  # Actual mounting screw meshes with separate head and shank, each length
  # matched to the reconstructed door curvature, not a factory fastener spec.
  lo=BASE+2.8;hi=x+2.6
  screw=[ax('speaker.mount_screw_shank',1.9,hi-lo,at(s,(lo+hi)/2,y,z),steel),ax('speaker.mount_screw_head',3.0,1.25,at(s,lo-.8,y,z),steel,12)]
  own('screw%d-%s'%(j,side),screw,side,'mount',ex(-.10,.06,.025))
 own('gasket-'+side,[gasket],side,'mount',ex(-.055))
 own('flange-'+side,[flange],side,'frame',ex(-.035))
 own('adapter-'+side,pieces,side,'mount',ex(.05))
(P/'front_door_speaker_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,datum=dict(center=[BASE,Y,Z],mounts=mounts,panelOpeningRadius=33)),indent=2)+'\n')
print('FRONT_DOOR_SPEAKERS',len(pos),len(instances))
