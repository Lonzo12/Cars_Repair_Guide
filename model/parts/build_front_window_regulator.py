"""Original EXZ10 scissor regulator geometry from repair manual pp.139-140.
Static teaching assembly, dimensions and connections estimated, not verified travel."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_front_doors.py').read_text().split("for side,s in")[0])
_original_save=save
def save(n,obs,origin=None):
 _original_save(n,obs,origin)
 (OUT/('body-side-'+n+'.glb')).rename(OUT/('body-door-regulator-'+n+'.glb'))
from mathutils import Vector
from math import sin,cos,pi,atan2
grey=material('Regulator stamped zinc steel',(.46,.54,.58,1),.74,.39)
darksteel=material('Hardened regulator gear steel',(.22,.27,.30,1),.78,.32)
nylon=material('White polyamide roller',(.80,.78,.69,1),.05,.61)
bright=material('Bright regulator hardware',(.66,.70,.73,1),.78,.31)
black=material('Sector gear guard polymer',(.05,.06,.065,1),.05,.58)
instances=[]
def at(s,x,y,z):return (CX+s*x,y,z)
def own(n,obs,side,g,ex):
 save(n,obs,tuple(a*1000 for a in {'drive-plate-rh': [0.688690633, 0.300999999, -1.155000031], 'drive-plate-lh': [-0.895590633, 0.300999999, -1.155000031]}[n]) if n.startswith('drive-plate-') else None)
 instances.append(dict(name=n,id=n,p=pos[n],side=side,g=g,ex=ex,rot=[0,0,0]))
def add(n,id,s,side,x,y,z,g,ex):
 instances.append(dict(name=n,id=id+'-'+side,p=[round(a*.001,9) for a in at(s,x,y,z)],side=side,g=g,ex=ex,rot=[0,0,0] if s==1 else [0,pi,0]))
def axis(n,r,h,p,mat,N=48):
 o=cyl(n,r,h,p,mat,N);o.rotation_euler.y=pi/2;return o
def ring(n,r,ro,h,p,mat):
 o=axis(n,ro,h,p,mat,64);cut(o,axis('_bore',r,h+4,p,mat,64));return o
def plate(n,s,x,thick,poly,mat):
 vs=[at(s,x+a*thick/2,y,z) for a in (-1,1) for y,z in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,mat)
def capsule(n,s,x,a,b,width,thick,mat):
 ay,az=a;by,bz=b;theta=atan2(bz-az,by-ay);r=width/2
 poly=[(by+r*cos(theta-pi/2+pi*j/20),bz+r*sin(theta-pi/2+pi*j/20)) for j in range(21)]
 poly += [(ay+r*cos(theta+pi/2+pi*j/20),az+r*sin(theta+pi/2+pi*j/20)) for j in range(21)]
 return plate(n,s,x,thick,poly,mat)
def rail(n,s,x,y,zlo,zhi):
 # Continuous C channel with a true roller lumen, narrow inward slot.
 prof=[(-5,-3.0),(-5,-9),(5,-9),(5,9),(-5,9),(-5,3.0),(-3.5,3.0),(-3.5,7.5),(3.5,7.5),(3.5,-7.5),(-3.5,-7.5),(-3.5,-3.0)]
 vs=[at(s,x+a,y+b,z) for z in (zlo,zhi) for a,b in prof];N=len(prof)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)]
 return mesh(n,vs,fs,grey)
def mount_x(y,z):
 # Inner skin position formula matching the reconstructed stamped panel.
 u=(z-(edge(y,0)-17))/(edge(y,1)+17-(edge(y,0)-17));v=(y-234)/344
 return depth(y,z)-44+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-500)/19)**2)
def mounting_tab(n,s,z,width):
 # Formed mounting land follows the shell curvature instead of floating
 # on a flat tangent or cutting through the existing curved inner stamping.
 def fn(u,v):
  y=259+22*v;zz=z-width/2+width*u
  return at(s,mount_x(y,zz)+.7,y,zz)
 q=sheet(n,fn,12,12,(s*2.6,0,0),grey,False)
 cut(q,axis('_mount_bore',4.5,22,at(s,mount_x(270,z),270,z),bright))
 return q
# Standard repeated physical components (one GLB each).
save('roller',[ring('regulator.guide_roller',2.65,7.1,5.5,(0,0,0),nylon)],(0,0,0))
save('roller-shaft-long',[axis('regulator.roller_axle_long',2.47,16.0,(0,0,0),bright),axis('regulator.axle_rivet_head',4.5,1.0,(-8.8,0,0),bright),axis('regulator.axle_outer_head',3.6,.4,(8.25,0,0),bright)],(0,0,0))
save('roller-shaft-short',[axis('regulator.roller_axle_short',2.47,12.2,(0,0,0),bright),axis('regulator.axle_rivet_head',4.5,1.0,(-6.7,0,0),bright),axis('regulator.axle_outer_head',3.6,.4,(6.35,0,0),bright)],(0,0,0))
save('cross-pivot',[axis('regulator.scissor_pivot_shaft',3.9,7.4,(0,0,0),bright),axis('regulator.pivot_head',6.3,1.0,(-4.3,0,0),bright),axis('regulator.pivot_swaged_end',6.1,1.0,(4.3,0,0),bright)],(0,0,0))
save('cross-spacer',[ring('regulator.scissor_spacing_washer',4.15,6.9,1.0,(0,0,0),nylon)],(0,0,0))
save('drive-pivot',[axis('regulator.drive_pivot',4.85,13.8,(0,0,0),bright),axis('regulator.drive_rivet_head',7.0,1.4,(-7.65,0,0),bright),axis('regulator.drive_swaged_cap',6.8,1.3,(7.6,0,0),bright)],(0,0,0))
save('drive-bush',[ring('regulator.drive_pivot_bushing',5.05,7.2,1.1,(0,0,0),nylon)],(0,0,0))
save('mount-bolt',[axis('regulator.mount_bolt_shank',3.9,10.0,(0,0,0),bright),axis('regulator.mount_flanged_head',6.0,1.1,(-5.7,0,0),bright),axis('regulator.mount_hex_head',5.7,3.0,(-7.85,0,0),bright,6)],(0,0,0))
save('glass-bolt',[axis('regulator.glass_bolt_shank',3.8,8.1,(0,0,0),bright),axis('regulator.glass_flange',6.2,1.1,(-4.7,0,0),bright),axis('regulator.glass_hex_head',5.7,3.0,(-6.8,0,0),bright,6)],(0,0,0))
# Reconstructed scissor geometry: top and bottom endpoints are at equal height
# in their respective guide channels in the closed-glass static state.
Y0,Y1=310,532
Z0,Z1=-1180,-860
yc,zc=(Y0+Y1)/2,(Z0+Z1)/2
for side,s in [('rh',1),('lh',-1)]:
 def ex(x,y=0,z=0):return [s*x,y,z]
 # Actual rounded ends, three open coaxial holes each.
 for key,x,a,b in [('drive-arm',805,(Y0,Z0),(Y1,Z1)),('cross-arm',809,(Y0,Z1),(Y1,Z0))]:
  q=capsule('regulator.'+side+'.'+key,x=x,s=s,a=a,b=b,width=20,thick=2.6,mat=grey)
  for (y,z),r in [(a,5.1 if key=='drive-arm' else 2.7),(b,2.7),((yc,zc),4.1)]:
   cut(q,axis('_axle_bore',r,20,at(s,x,y,z),bright))
  own(key+'-'+side,[q],side,'arms',ex(-.05 if key=='drive-arm' else .052,.03 if key=='drive-arm' else -.025))
 # Sector wheel with 22 reconstructed involute-like trapezoidal teeth. It
 # shares the driven arm pivot, but occupies a separate sheet plane.
 poly=[]
 start=pi*.045;step=pi/44;rroot=57;rtip=63
 for k in range(22):
  for t,r in [(0,rroot),(.20,rroot),(.33,rtip),(.67,rtip),(.80,rroot),(1,rroot)]:
   if k and t==0:continue
   ang=start+step*(k+t);poly.append((Y0+r*cos(ang),Z0+r*sin(ang)))
 for j in range(1,49):
  angle=start+22*step+(2*pi-22*step)*j/49;poly.append((Y0+12*cos(angle),Z0+12*sin(angle)))
 q=plate('regulator.'+side+'.toothed_sector',s,810.4,3.2,poly,darksteel)
 cut(q,axis('_sector_pivot_bore',5.1,20,at(s,810.4,Y0,Z0),bright))
 # Remove a lightening cutout away from the gear teeth.
 cut(q,axis('_sector_relief',11,20,at(s,810.4,Y0+24,Z0+24),bright))
 own('sector-'+side,[q],side,'drive',ex(-.075,.035))
 # Drive mounting plate, with central pivot and two genuine mounting ears.
 # Plate attaches to the existing lower door stamp; two lands are below the
 # service aperture rather than clashing with its edges.
 q=plate('regulator.'+side+'.drive_plate',s,800.5,3.2,[(292,-1202),(331,-1202),(343,-1178),(355,-1145),(358,-1125),(355,-1093),(335,-1077),(298,-1083),(277,-1094),(260,-1094),(260,-1220),(278,-1220)],grey)
 cut(q,axis('_pivot_passage',5.15,25,at(s,800.5,Y0,Z0),bright))
 cut(q,axis('_motor_output_passage',5.15,25,at(s,800.5,327.3336851353904,-1112.4897536693345),bright))
 for yy,zz in [(306.3336851353904, -1098.4897536693345), (345.3336851353904, -1099.4897536693345), (313.3336851353904, -1134.4897536693345)]:cut(q,axis('_motor_mount_bore',3.65,25,at(s,800.5,yy,zz),bright))
 # Position the support tabs on the inner panel lands, with holes reserved
 # for bolts crossing panel and plate.
 objs=[q]
 for z in (-1100,-1210):
  mx=mount_x(270,z)
  tab=mounting_tab('regulator.drive_plate.mounting_ear',s,z,24)
  objs.append(tab); bridge=box('regulator.drive_plate.mounting_bridge',at(s,(mx+2.5+798.9)/2,276,z),(max(1.0,798.9-mx-2.5),7,20),grey,.25); cut(bridge,axis('_bridge_bolt_clearance',4.5,45,at(s,800,270,z),bright)); objs.append(bridge)
  cut(q,axis('_drive_plate_mounting_passage',4.5,45,at(s,800,270,z),bright))
 own('drive-plate-'+side,objs,side,'drive',ex(-.10,-.045))
 # Real open glass carrier channel, with two connection tabs at the actual
 # upper shoe bolt datum. Tabs remain on the outboard side of the shoes.
 q=rail('regulator.'+side+'.glass_carrier_C_section',s,817,Y1,-1260,-768);objs=[q]
 for z in (-790,-1240):
  tab=box('regulator.carrier.mount_tab',at(s,810,547.9,z),(2.8,16,26),grey,1)
  cut(tab,axis('_glass_mount_bore',4.5,20,at(s,810,551,z),bright))
  # A return flange bridges the tab and end of the guide profile.
  foot=box('regulator.carrier.return_flange',at(s,815.0,539.9,z),(8.0,1.3,24),grey,.35)
  objs.extend((tab,foot))
  add('glass-bolt','shoe-bolt'+str(z),s,side,807.4,551,z,'top',ex(.07,.05))
 own('upper-rail-'+side,objs,side,'top',ex(.08,.10))
 # Fixed slider track and two bent mounts extending toward the pierced shell.
 q=rail('regulator.'+side+'.body_guide_C_section',s,817,Y0,-945,-811);objs=[q]
 for z in (-900,-820):
  mx=mount_x(270,z)
  tab=mounting_tab('regulator.body_rail.mount_tab',s,z,22)
  poly=[(mx+2.5,270),(mx+2.5,281),(813,300),(813,301),(815.5,301),(815.5,298),(mx+5.1,278),(mx+5.1,270)]
  vs=[at(s,x,y,zz) for zz in (z-7,z+7) for x,y in poly];N=len(poly)
  bridge=mesh('regulator.body_rail.bent_mount',vs,[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(j,(j+1)%N,N+(j+1)%N,N+j) for j in range(N)],grey);cut(bridge,axis('_lower_mount_clearance',4.5,45,at(s,800,270,z),bright));objs.extend((tab,bridge))
 own('lower-rail-'+side,objs,side,'lower',ex(.06,-.095))
 for tag,y,z,x in [('upper-drive',Y1,Z1,805),('upper-cross',Y1,Z0,809),('lower-cross',Y0,Z1,809)]:
  add('roller',tag+'-roller',s,side,817,y,z,'top' if y==Y1 else 'lower',ex(.10,.035))
  # Long vs short rivet seats match the two separate arm planes.
  add('roller-shaft-long' if x==805 else 'roller-shaft-short',tag+'-shaft',s,side,(811.85 if x==805 else 813.75),y,z,'arms',ex(-.095,.02))
 add('cross-pivot','center-pivot',s,side,807,yc,zc,'arms',ex(-.10,0,.055))
 add('cross-spacer','center-spacer',s,side,807,yc,zc,'arms',ex(.08,0,-.045))
 add('drive-pivot','drive-pivot',s,side,805.3,Y0,Z0,'drive',ex(-.12,-.04))
 add('drive-bush','drive-bush',s,side,802.8,Y0,Z0,'drive',ex(-.08,-.025))
 for z in (-1100,-1210,-900,-820):
  mx=mount_x(270,z)
  add('mount-bolt','panel-bolt'+str(z),s,side,mx+1.0,270,z,'drive' if z in (-1100,-1210) else 'lower',ex(-.10,-.045))
(P/'front_window_regulator_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances),indent=2)+'\n')
print('FRONT_WINDOW_REGULATOR_ASSETS',len(pos),'INSTANCES',len(instances))
