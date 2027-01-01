"""Original EXZ10 standard map and room lamp assemblies, EPC 810491-A
and photographs of removed units. Illustrative optics/electrics, no pinout."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_headlining.py').read_text().split("q=sheet('headlining")[0])
from math import sqrt
gray=material('Light gray molded lamp housing',(.48,.49,.48,1),.025,.68)
switchmat=material('Gray molded switch handle',(.43,.44,.43,1),.025,.62)
white=material('Ivory nylon electrical connector',(.83,.82,.77,1),.02,.68)
lensmat=material('Translucent clear prismatic polycarbonate',(.79,.83,.82,.72),.01,.32)
glassmat=material('Clear festoon bulb glass',(.83,.90,.94,.24),.03,.12)
nickel=material('Bright nickel plated terminals',(.67,.70,.73,1),.83,.23)
brass=material('Brass switch contact strip',(.62,.38,.10,1),.77,.28)
tungsten=material('Tungsten filament and support',(.24,.22,.18,1),.73,.40)
steel=material('Zinc plated steel screw',(.46,.48,.50,1),.8,.35)
red=material('Red illustrative wire insulation',(.47,.045,.036,1),.0,.65)
ivory=material('White illustrative wire insulation',(.81,.80,.75,1),.0,.65)
dark=material('Gray lens access cover',(.34,.35,.34,1),.02,.72)
instances=[];assets={};datums={}
def rounded(w,d,r,x=0,z=0,N=12):
 r=min(r,w/2-.01,d/2-.01);pts=[]
 for cx,cz,a in [(w/2-r,d/2-r,0),(-w/2+r,d/2-r,90),(-w/2+r,-d/2+r,180),(w/2-r,-d/2+r,270)]:
  for k in range(N+1):
   t=math.radians(a+90*k/N);pts.append((x+cx+r*cos(t),z+cz+r*sin(t)))
 return pts
def prism_y(n,outline,lo,hi,mat,smooth=False):
 N=len(outline);vs=[(x,y,z) for y in (lo,hi) for x,z in outline]
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return mesh(n,vs,fs,mat,smooth)
def plate(n,w,d,r,x,z,lo,hi,mat):return prism_y(n,rounded(w,d,r,x,z),lo,hi,mat)
def hole(o,w,d,r,x,z,ylo=-30,yhi=30):cut(o,plate('_real_opening',w,d,r,x,z,ylo,yhi,gray))
def post(n,x,z,r,lo,hi,mat=gray):
 q=cyl(n,r,hi-lo,(x,(lo+hi)/2,z),mat,N=64)
 cut(q,cyl('_actual_screw_bore',2.6,hi-lo+8,(x,(lo+hi)/2,z),metal,N=48));return q
def capture(key,n,obs,base,group,explode,ref=None,origin=None):
 # Blender local assembly translated into the common car datum; model origin
 # is the centre unless explicitly specified, so individual models stay usable.
 shift=Vector(B(base))
 for o in obs:o.location+=shift
 if origin is not None:origin=tuple(a+b for a,b in zip(origin,base))
 name=key+'-'+n
 save(name,obs,origin);(OUT/('body-roof-'+name+'.glb')).rename(OUT/('body-interior-lamp-'+name+'.glb'))
 assets[name]=dict(p=pos[name],ref=ref)
 instances.append(dict(id=name,asset=name,p=pos[name],r=[0,0,0],ex=explode,group=key+'-'+group))
 return name
def curved_lens(n,w,d,r,cx,cz,holes,mat):
 outline=rounded(w,d,r,cx,cz);N=len(outline);rings=10;vs=[];fs=[]
 # A rounded domed thin-wall lens with finite thickness, not a solid block.
 for layer in (0,1):
  for j in range(rings):
   t=(j+.5)/rings
   for x,z in outline:
    y=-7.9+2.2*t*t+layer*1.9;vs.append((cx+(x-cx)*t,y,cz+(z-cz)*t))
  for x,z in outline:vs.append((x,-5.7+layer*1.9,z))
  vs.append((cx,-7.9+layer*1.9,cz))
 M=(rings+1)*N+1
 for layer in (0,1):
  a=layer*M;c=a+M-1
  for i in range(N):fs.append((c,a+i,a+(i+1)%N))
  for j in range(rings):
   for i in range(N):
    a0=a+j*N+i;b0=a+j*N+(i+1)%N;fs.append((a0,b0,b0+N,a0+N))
 for i in range(N):
  a=rings*N+i;b=rings*N+(i+1)%N;fs.append((a,b,b+M,a+M))
 q=mesh(n+'.domed_clear_shell',vs,fs,mat,True)
 # Triangulation keeps booleans on the curved shell deterministic.
 bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Triangulated shell','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=md.name)
 for x,z,dw,dd,rr in holes:hole(q,dw,dd,rr,x,z)
 # Real optical prism grid as low transparent pyramids on the outer face.
 # All cells are within the rounded lens edge and away from switch/access holes.
 V=[];F=[];pitch=3.2
 for ix in range(-int(w/(2*pitch)),int(w/(2*pitch))+1):
  for iz in range(-int(d/(2*pitch)),int(d/(2*pitch))+1):
   dx,dz=ix*pitch,iz*pitch
   if abs(dx)>w/2-3.5 or abs(dz)>d/2-3.5:continue
   if max(0,abs(dx)-(w/2-r))**2+max(0,abs(dz)-(d/2-r))**2>(r-2.8)**2:continue
   x,z=cx+dx,cz+dz
   if any(abs(x-hx)<hw/2+2.8 and abs(z-hz)<hd/2+2.8 for hx,hz,hw,hd,rr in holes):continue
   t=max(abs(dx)/(w/2),abs(dz)/(d/2));y=-7.9+2.2*t*t
   a=len(V);b=1.35;V.extend([(x-b,y,z-b),(x+b,y,z-b),(x+b,y,z+b),(x-b,y,z+b),(x,y-.63,z)])
   F.extend([(a,a+1,a+2,a+3),(a,a+1,a+4),(a+1,a+2,a+4),(a+2,a+3,a+4),(a+3,a,a+4)])
 # Return lip around the full edge brings the shell nearly to the face
 # flange without intersecting it; real lens snap profiles are approximate.
 lipvs=[];lipfs=[]
 for t,y in [(1,-3.8),(1,-2.35),(.974,-2.35),(.974,-3.8)]:
  lipvs += [(cx+(x-cx)*t,y,cz+(z-cz)*t) for x,z in outline]
 for j in range(4):
  k=(j+1)%4
  for i in range(N):h=(i+1)%N;lipfs.append((j*N+i,j*N+h,k*N+h,k*N+i))
 obs=[q,mesh(n+'.perimeter_return_lip',lipvs,lipfs,mat,True)]
 if V:obs.append(mesh(n+'.three_dimensional_optical_prisms',V,F,mat))
 return obs
def lathe_axis(n,profile,centre,axis,mat,N=48):
 x0,y0,z0=centre
 vs=[]
 for p,r in profile:
  for i in range(N):
   t=2*pi*i/N
   vs.append((x0+p,y0+r*cos(t),z0+r*sin(t)) if axis=='X' else (x0+r*cos(t),y0+r*sin(t),z0+p))
 fs=[]
 for j in range(len(profile)-1):
  for i in range(N):
   k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 fs.extend([tuple(reversed(range(N))),tuple(range((len(profile)-1)*N,len(profile)*N))])
 return mesh(n,vs,fs,mat,True)
def festoon(n,centre,axis):
 # Sealed service bulb: glass envelope and metal caps, visible coiled filament.
 prof=[(-10.5,2.8),(-9,3.8),(-7,4.5),(7,4.5),(9,3.8),(10.5,2.8),(10.5,2.45),(9,3.4),(7,4.10),(-7,4.10),(-9,3.4),(-10.5,2.45)]
 # closed wall profile; endpoints lie on annular rim, no solid glass core.
 x0,y0,z0=centre;N=64;vs=[];fs=[]
 for p,r in prof:
  for i in range(N):
   t=2*pi*i/N;vs.append((x0+p,y0+r*cos(t),z0+r*sin(t)) if axis=='X' else (x0+r*cos(t),y0+r*sin(t),z0+p))
 for j in range(len(prof)):
  k=(j+1)%len(prof)
  for i in range(N):h=(i+1)%N;fs.append((j*N+i,j*N+h,k*N+h,k*N+i))
 obs=[mesh(n+'.hollow_glass_envelope',vs,fs,glassmat,True)]
 for s in (-1,1):
  profile=[(s*10.25,.01),(s*10.25,3.25),(s*11.0,4.0),(s*13.2,4.0),(s*15.2,1.1),(s*15.5,.01)]
  obs.append(lathe_axis(n+'.metal_end_cap',profile,centre,axis,nickel))
 def p(t):
  a=2*pi*12*t;u=-7.5+15*t
  return (x0+u,y0+.57*cos(a),z0+.57*sin(a)) if axis=='X' else (x0+.57*cos(a),y0+.57*sin(a),z0+u)
 obs.append(tube(n+'.coiled_tungsten_filament',[p(k/240) for k in range(241)],.12,tungsten,N=8))
 for s in (-1,1):
  pts=[(x0+s*7.5,y0+.57,z0),(x0+s*10.6,y0,z0)] if axis=='X' else [(x0+.57,y0,z0+s*7.5),(x0,y0,z0+s*10.6)]
  obs.append(tube(n+'.filament_support',pts,.28,tungsten,N=8))
 return obs
def terminal(n,centre,axis,s):
 # Bent spring metal contact: base, inclined spring tongue, pierced upright
 # and small cup clearance, rather than generic solid blocks.
 x,y,z=centre;X=lambda u,v,w:(x+s*u,y+v,z+w) if axis=='X' else (x+w,y+v,z+s*u)
 # Sheet extruded over a polyline with finite thickness and width.
 line=[(16.1,0),(17.8,-3.8),(19.6,-3.8),(20.4,-1.9)]
 vs=[];fs=[]
 for layer in (0,1):
  for u,v in line:
   for w in (-3.3,3.3):vs.append(X(u,v+layer*.65,w))
 N=len(line)*2
 for i in range(len(line)-1):
  a=2*i;b=a+2;fs.extend([(a,a+1,b+1,b),(a+N,b+N,b+1+N,a+1+N),(a,b,b+N,a+N),(a+1,a+1+N,b+1+N,b+1)])
 fs.extend([(0,N,N+1,1),(N-2,N-1,2*N-1,2*N-2)])
 o=mesh(n+'.bent_spring_terminal',vs,fs,nickel)
 # Round dimple/hole in terminal foot.
 qp=X(18.8,-3.5,0);cut(o,cyl('_terminal_rivet_hole',1.15,8,qp,nickel,N=32))
 return [o]
def connector(n,x,z,y):
 # Small open two-contact nylon shell with a real cavity, separator and catch.
 q=box(n+'.connector_outer',(x,y,z),(13,9,11),white,1)
 cut(q,box('_connector_cavity',(x,y,z+3.5),(10.2,6.0,9.6),white,.5))
 for dx in (-3,3):
  entry=cyl('_wire_entry',1.1,5,(x+dx,y,z-5),white,N=32);entry.rotation_euler.x=pi/2;cut(q,entry)
 obs=[q,box(n+'.separator',(x,y,z+2.5),(1.0,5.5,5.9),white,.15),box(n+'.latch',(x,y+5.0,z-1.4),(5,1.7,4.5),white,.4)]
 for dx in (-3,3):obs.append(box(n+'.contact_pin',(x+dx,y,z+1),(1.3,1.2,6.0),nickel,.15))
 return obs
def screw(n,x,z,base):
 # Real cross-recessed pan head, shank and small helical thread; approximate.
 head=cyl(n+'.pan_head',4.25,2.7,(x,base-1.35,z),steel,N=48)
 for d in [(5.7,1.7,1.15),(1.15,1.7,5.7)]:cut(head,box('_cross_recess',(x,base-2.6,z),d,steel,.10))
 obs=[head,cyl(n+'.shank',1.7,10.8,(x,base+5.4,z),steel,N=40)]
 V=[];F=[];N=160
 for k in range(N+1):
  t=k/N;a=2*pi*6.2*t
  for dr,dy in [(0,-.28),(.5,0),(0,.28)]:V.append((x+(1.7+dr)*cos(a),base+.25+t*10.0+dy,z+(1.7+dr)*sin(a)))
 for k in range(N):
  for j in range(3):h=(j+1)%3;F.append((3*k+j,3*k+h,3*(k+1)+h,3*(k+1)+j))
 F.extend([(0,1,2),(3*N,3*N+2,3*N+1)]);obs.append(mesh(n+'.helical_thread',V,F,steel,True))
 return obs
for key,zc,w,d,aw,ad in [('map',-1240,134,82,100,54),('room',-2480,140,86,112,64)]:
 base=(CX,inner_y(CX,zc)-6.4,zc);datums[key]=dict(base=base,aperture=[108,63] if key=='map' else [120,72])
 ismap=key=='map';bodyref='81260-46010-B2' if ismap else '81240-46010-B2';lensref='81261-46010' if ismap else '81241-46010'
 # Flange below headlining; molded back chassis sits within actual hole.
 flange=plate(key+'.rounded_face_flange',w,d,12,0,0,-2.2,0,gray)
 if ismap:
  hole(flange,116,51,8,0,-9);hole(flange,54,12,4,0,26)
  lensholes=[(-16,-9,16,16,3),(16,-9,16,16,3)]
  lensargs=(114,49,8,0,-9,lensholes)
  mounts=[(-35,-17),(35,15)];bulb=(0,6,-3);axis='Z';sx,sz=0,26;conn=(-39,7,4)
 else:
  hole(flange,130,76,12,0,0);lensholes=[(-43,0,24,50,4)]
  lensargs=(138,84,12,0,0,lensholes)
  mounts=[(-16,-22),(39,18)];bulb=(12,6,0);axis='X';sx,sz=-43,0;conn=(-34,7,-8)
 for x,z in mounts:cut(flange,cyl('_actual_screw_head_passage',4.7,12,(x,-1,z),gray,N=48))
 obs=[flange]
 # The real slider sits in a shallow molded recess, not an open view to
 # the roof. Keep the central slot clear for its separate stem.
 if ismap:
  pocket=plate(key+'.switch_recess_back',53,11,3.7,0,26,.15,1.35,dark)
  hole(pocket,11,7.5,1,0,26)
 else:
  pocket=plate(key+'.switch_recess_back',22.5,48,3.7,-43,0,-4.9,-3.5,gray)
  hole(pocket,10.8,9.4,1,-43,0)
 obs.append(pocket)
 # The back perimeter has four open sections, molded ribs and actual
 # mounting bosses. Omit central switch span to keep its travel cavity open.
 for xx in (-aw/2+2.4,aw/2-2.4):
  if not ismap and xx<0:
   for zz in (-25,25):obs.append(box(key+'.back_wall',(xx,6.1,zz),(3.2,11.5,12),gray,.5))
  else:obs.append(box(key+'.back_wall',(xx,6.1,0),(3.2,11.5,ad-5.0),gray,.5))
 for zz in (-ad/2+2.3,ad/2-2.3):
  if ismap:
   for xx in (-32,32):obs.append(box(key+'.back_wall',(xx,6.1,zz),(31,11.5,3.2),gray,.5))
  else:obs.append(box(key+'.back_wall',(0,6.1,zz),(aw-6,11.5,3.2),gray,.5))
 for x,z in mounts:
  obs.append(post(key+'.pierced_mounting_tower',x,z,6.2,.5,12.5))
  # small structural webs offset from actual passage
  obs.append(box(key+'.tower_web',(x,3.2,z-8),(3.0,5.2,4.0),gray,.5))
 # Bulb rails are open around the glass envelope; switch back has lateral
 # molded guides, not a solid volume that would obscure the contacts.
 if ismap:
  for x in (-10.2,10.2):
   obs.append(box(key+'.bulb_bay_rib',(x,1.7,-3),(2,3,36),gray,.4))
  for x in (-23,23):obs.append(box(key+'.switch_guide',(x,2.1,26),(3,4,5),gray,.4))
 else:
  for z in (-10.2,10.2):obs.append(box(key+'.bulb_bay_rib',(12,1.7,z),(35,3,2),gray,.4))
  for z in (-21,21):obs.append(box(key+'.switch_guide',(-43,2.1,z),(5,4,3),gray,.4))
 capture(key,'housing',obs,base,'housing',[0,.075,0],bodyref)
 capture(key,'lens',curved_lens(key+'.lens',*lensargs,lensmat),base,'optics',[0,-.105,0],lensref)
 # Slider is separately inspectable, including stem. Exact contact operation
 # and pinout are deliberately not claimed.
 if ismap:
  slider=[box(key+'.finger_slider',(sx,-4.45,sz),(34,4,9.2),switchmat,1.6),box(key+'.slider_stem',(sx,.7,sz),(9,7,6),switchmat,.8)]
  strip=[box(key+'.brass_switch_strip',(sx,6.2,sz),(33,1.1,4.0),brass,.4)]
  for x in (-12,0,12):strip.append(cyl(key+'.three_contact_dimple',1.65,.55,(sx+x,5.45,sz),nickel,N=32))
 else:
  slider=[box(key+'.finger_slider',(sx,-9.0,sz),(13,4.3,15),switchmat,2),box(key+'.slider_stem',(sx,-2.7,sz),(8.5,8.2,7.5),switchmat,.8)]
  strip=[box(key+'.brass_switch_strip',(sx,4.0,sz),(4,1.2,34),brass,.4)]
  for z in (-11,0,11):strip.append(cyl(key+'.three_contact_dimple',1.6,.55,(sx,3.35,sz+z),nickel,N=32))
 capture(key,'slider',slider,base,'switch',[-.06,-.09,0])
 capture(key,'switch-contact',strip,base,'switch',[-.07,.07,0])
 capture(key,'bulb',festoon(key+'.festoon',bulb,axis),base,'optics',[.075,-.06,0],'90981-14004' if ismap else '90981-14011')
 for s in (-1,1):capture(key,'terminal-'+('one' if s<0 else 'two'),terminal(key+'.terminal',bulb,axis,s),base,'electrical',[s*.07,.06,0])
 x,y,z=conn
 capture(key,'connector',connector(key,x,z,y),base,'electrical',[-.075,.06,0])
 # Two short visible leads, no inferred electrical assignment or pinout.
 for j,mat in enumerate([red,ivory]):
  xx=x+(-3 if j==0 else 3);z0=z-6.4
  pts=[(xx,y,z0),(xx,y+3,z0-2),(xx+7,y+6,z0-3),(xx+13,y+8,z0-1)]
  capture(key,'wire-'+str(j+1),[tube(key+'.short_insulated_lead',pts,.7,mat,N=12)],base,'electrical',[-.08,.08,(j-.5)*.025])
 # Front two fasteners are catalogued. Central diagram depicts one later
 # fastener; other hole remains present but not populated by an invented screw.
 for j,(x,z) in enumerate(mounts if ismap else mounts[:1]):
  if j==0:capture(key,'screw',screw(key+'.screw',x,z,.45),base,'hardware',[-.04,-.075,.05],'90164-45006' if ismap else '93567-55014')
  else:
   a=assets[key+'-screw']['p'];instances.append(dict(id=key+'-screw-two',asset=key+'-screw',p=[a[0]+(x-mounts[0][0])*.001,a[1],a[2]+(z-mounts[0][1])*.001],r=[0,0,0],ex=[.04,-.075,.05],group=key+'-hardware'))
 if ismap:
  for j,x in enumerate((-16,16)):
   if j==0:capture(key,'access-cover',[plate(key+'.opaque_lens_insert',15.1,15.1,2.7,x,-9,-7.35,-5.7,dark)],base,'optics',[-.045,-.12,0])
   else:
    a=assets[key+'-access-cover']['p'];instances.append(dict(id=key+'-access-cover-two',asset=key+'-access-cover',p=[a[0]+.032,a[1],a[2]],r=[0,0,0],ex=[.045,-.12,0],group=key+'-optics'))
(P/'body_interior_lamps_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,datums=datums),indent=2)+'\n')
print('INTERIOR_LAMP_ASSETS',len(assets),'PHYSICAL',len(instances))
