"""Original static EXZ10 upper/lower sliding-door guides and roller units.
Reference catalogue aggregate 68310/68320 and 68350/68360; approximate
educational geometry, not verified motion, fastening or load specification."""
from pathlib import Path
P=Path(__file__).resolve().parent
# Access prior common datum and reusable mesh primitives without exporting.
exec((P/'build_body_slide_rail.py').read_text().split('info={}')[0])
def save_ul(n,objects,origin=None):
 save(n,objects,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-ul-'+n+'.glb'))
def at(s,x,y,z):return (CX+s*x,y,z)
def lower_y(z):return 235+25*cl((-z-1597)/815)
def lo(s,dx,dy,z):return at(s,750+dx,lower_y(z)+dy,z)
def up(s,dx,dy,z):return at(s,654+dx,1107+dy,z)
def sweep_profile(n,s,loc,zs,prof,mat=railmat):
 vs=[loc(s,dx,dy,z) for z in zs for dx,dy in prof];N=len(prof);fs=[]
 for k in range(len(zs)-1):
  for j in range(N):
   l=(j+1)%N;fs.append((k*N+j,k*N+l,(k+1)*N+l,(k+1)*N+j))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(zs)-1)*N,len(zs)*N))]);return mesh(n,vs,fs,mat,True)
def rail_arm(n,pts,halfwidth=3.2,halfdepth=2.2):
 # Forged-strap visual with cross-section orthogonal to each path station.
 pts=[Vector(a) for a in pts];vs=[];fs=[]
 for j,p in enumerate(pts):
  d=(pts[min(j+1,len(pts)-1)]-pts[max(j-1,0)]).normalized()
  u=d.cross(Vector((0,0,1)))
  if u.length<.01:u=d.cross(Vector((1,0,0)))
  u.normalize();v=d.cross(u).normalized()
  for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]:vs.append(tuple(p+a*u*halfwidth+c*v*halfdepth))
 for j in range(len(pts)-1):
  for k in range(4):l=(k+1)%4;fs.append((j*4+k,j*4+l,(j+1)*4+l,(j+1)*4+k))
 fs.extend([tuple(reversed(range(4))),tuple(range((len(pts)-1)*4,len(pts)*4))]);return mesh(n,vs,fs,hingemat,True)
info={}
UPH=[(1054,-1615),(1076,-1615)]
LOH=[(274,-1615),(293,-1620)]
for side,s in [('rh',1),('lh',-1)]:
 # The upper guide is open downwards; two rolled lips retain the
 # vertically oriented guide wheel, leaving an actual stem passage.
 prof=[(-5.9,-12),(-12.6,-12),(-12.6,11),(12.6,11),(12.6,-12),(5.9,-12),(5.9,-9.6),(10.2,-9.6),(10.2,8.6),(-10.2,8.6),(-10.2,-9.6),(-5.9,-9.6)]
 q=sweep_profile('upper_guide.'+side+'.open_downward_channel',s,up,[-1614-k*(904/72) for k in range(73)],prof)
 save_ul('upper-rail-'+side,[q])
 # Upper rail stop: elastomer block inside guide, not a functional limit.
 q=box('upper_guide.'+side+'.rear_end_stop',up(s,0,0,-2506),(17,15,13),rub,2.1)
 save_ul('upper-stop-'+side,[q])
 # Two holes align to newly pierced canonical window frame.
 def upperbase(u,v):return winpt(s,1047+37*v,-1625+16*u,-19.0)
 q=sheet('upper_roller.'+side+'.pierced_mounting_plate',upperbase,12,18,(-s*3.1,0,0),hingemat)
 for y,z in UPH:cut(q,rx('_upper_mount_bore',3.2,64,winpt(s,y,z,-17),zinc))
 save_ul('upper-mount-'+side,[q])
 # Offset arm lies inboard of window frame and rises beneath the rail.
 pts=[winpt(s,1064,-1622,-25.5),winpt(s,1077,-1627,-29),
      up(s,15,-22,-1639),up(s,8.7,-19.2,-1645)]
 upper_pts=pts; q=rail_arm('upper_roller.'+side+'.offset_carrier_arm',pts,3,2.1)
 save_ul('upper-arm-'+side,[q])
 # Horizontal boss and vertical stem, ring and hub have real bores.
 z=-1645;pc=up(s,0,-.8,z)
 q=box('upper_roller.'+side+'.pierced_end_boss',up(s,0,-19.2,z),(11.5,5,15),hingemat,.7)
 cut(q,cyl('_upper_axle_bore',3.3,24,up(s,0,-19.2,z),zinc,48))
 save_ul('upper-support-'+side,[q])
 save_ul('upper-wheel-'+side,[ring('upper_roller.'+side+'.nylon_wheel',9.65,5.2,7.6,pc,poly,axis='Y')])
 save_ul('upper-hub-'+side,[ring('upper_roller.'+side+'.bored_hub',5.0,3.1,8.1,pc,zinc,axis='Y')])
 save_ul('upper-pin-'+side,[cyl('upper_roller.'+side+'.vertical_axle',2.9,27,up(s,0,-9.8,z),zinc,48)])
 save_ul('upper-washer-'+side,[ring('upper_roller.'+side+'.thrust_washer',5.4,3.1,1.5,up(s,0,-6,z),zinc,axis='Y')])
 # Lower guide opens toward outer sill, above the inner floor member.
 prof=[(14,-6.7),(14,-14.3),(-13.5,-14.3),(-13.5,14.3),(14,14.3),(14,6.7),(11.6,6.7),(11.6,11.9),(-11.1,11.9),(-11.1,-11.9),(11.6,-11.9),(11.6,-6.7)]
 q=sweep_profile('lower_guide.'+side+'.open_sill_channel',s,lo,[-1597-k*(815/72) for k in range(73)],prof)
 save_ul('lower-rail-'+side,[q])
 q=box('lower_guide.'+side+'.rear_buffer',lo(s,-.1,0,-2399),(19,20,12),rub,2.2)
 save_ul('lower-stop-'+side,[q])
 # Pierced lower base plate aligned with canonical rear door inner panel.
 def lowerbase(u,v):return ip(s,265+37*v,-1632+25*u,-3.7)
 q=sheet('lower_roller.'+side+'.pierced_base_plate',lowerbase,15,18,(-s*3.3,0,0),hingemat)
 for y,z in LOH:cut(q,rx('_lower_base_bore',4.3,64,ip(s,y,z,0),zinc))
 save_ul('lower-base-'+side,[q])
 pts=[ip(s,280,-1628,-12),at(s,753,269,-1633),at(s,766.2,254.5,-1638),lo(s,18.2,8.7,-1642)]
 q=rail_arm('lower_roller.'+side+'.bent_base_arm',pts,2.2,1.6)
 save_ul('lower-arm-'+side,[q])
 z=-1650;pc=lo(s,-5,0,z)
 q=box('lower_roller.'+side+'.pierced_carrier',lo(s,19.5,0,-1650),(4.3,11.5,39),hingemat,1.0)
 for zz in (-1659,-1640):cut(q,rx('_lower_axle_bore',3.35,40,lo(s,19.5,0,zz),zinc))
 save_ul('lower-carrier-'+side,[q])
 z=-1659;pc=lo(s,-5,0,z)
 save_ul('lower-wheel-'+side,[ring('lower_roller.'+side+'.load_tread',10.8,5.6,8,pc,poly)])
 save_ul('lower-hub-'+side,[ring('lower_roller.'+side+'.bored_hub',5.35,3.25,8.2,pc,zinc)])
 save_ul('lower-pin-'+side,[rx('lower_roller.'+side+'.load_axle',3.0,32,lo(s,6,0,z),zinc)])
 save_ul('lower-washer-'+side,[ring('lower_roller.'+side+'.thrust_washer',5.5,3.25,1.4,lo(s,.1,0,z),zinc)])
 z=-1640;pc=lo(s,-3.3,0,z)
 save_ul('lower-guide-wheel-'+side,[ring('lower_roller.'+side+'.lateral_guide_tread',7.3,3.25,7.5,pc,poly,axis='Y')])
 save_ul('lower-guide-pin-'+side,[cyl('lower_roller.'+side+'.lateral_guide_axle',3.0,16.5,pc,zinc,48)])
 q=box('lower_roller.'+side+'.lateral_guide_support',lo(s,4.8,-5.15,z),(24.2,2.6,11.8),hingemat,.6)
 cut(q,cyl('_guide_axle_bore',3.25,18,lo(s,-3.3,-5.15,z),zinc,48))
 save_ul('lower-guide-support-'+side,[q])
 info[side]={'upperWheel':up(s,0,-.8,-1645),'lowerWheel':lo(s,-5,0,-1659),'lowerGuideWheel':lo(s,-3.3,0,-1640),'upperHoles':[winpt(s,y,z,-18) for y,z in UPH],'lowerHoles':[ip(s,y,z,-3) for y,z in LOH],'upperRange':[-1614,-2518],'lowerRange':[-1597,-2412],'upperArm':upper_pts,'lowerArm':pts}
# Handed instances share bolt models; upper head points inboard.
save_ul('upper-bolt',[rx('upper_mount_bolt.shank',2.75,15,(0,0,0),zinc),rx('upper_mount_bolt.hex_head',5.0,3.7,(-9.6,0,0),zinc,6)],(0,0,0))
save_ul('lower-bolt',[rx('lower_mount_bolt.shank',3.8,13,(0,0,0),zinc),rx('lower_mount_bolt.hex_head',6.4,4,(-8.85,0,0),zinc,6)],(0,0,0))
(P/'body_slide_ul_positions.json').write_text(json.dumps({'assets':pos,'datum':info},indent=2)+'\n')
print('BODY_SLIDE_UPPER_LOWER_ASSETS',len(pos))
