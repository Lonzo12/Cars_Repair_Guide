"""Original rear swing door shell for EXZ10. Pressed inner/outer panels
and separately inspectable educational reinforcements. Common body datum,
right hinges (legacy +X), no assumed factory dimensions or fit."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0])
from math import exp,sqrt
steel=material('Silver body-color rear door pressed steel',(.51,.58,.63,1),.59,.35)
innersteel=material('E-coated inner rear door pressing',(.41,.45,.48,1),.61,.46)
rein=material('Galvanized reinforcement steel',(.36,.40,.43,1),.7,.48)
def blend(a,b,t):return a+(b-a)*t
def clamp(t):return max(0,min(1,t))
def sm(t):t=clamp(t);return t*t*(3-2*t)
def interp(y,points):
 for (a,b),(c,d) in zip(points,points[1:]):
  if y<=c:return blend(b,d,clamp((y-a)/(c-a)))
 return points[-1][1]
# Contour measured only against existing reconstruction/reference photos.
# Upper corners slope inward; broad lower skin follows existing quarter.
def wide(y):return interp(y,[(426,640),(466,678),(532,696),(630,703),(675,698),(840,666),(1000,630),(1100,600),(1168,575)])
def bottom(t):return 429+11*t*t+26*t**10
def upper(t):return 1164-10*t*t-23*t**10
def edge_z(y):return interp(y,[(421,-3410),(461,-3417),(560,-3415),(657,-3406),(840,-3306),(1020,-3204),(1165,-3128)])
def surface(x,y):
 t=clamp(abs(x-CX)/max(1,wide(y)))
 crown=blend(21,7,sm((y-670)/480))*(1-t*t)
 return edge_z(y)-crown
def recess(x,y):
 # Genuine concave pressed licence pocket: wider at upper edge, rounded
 # tapered lower corners and broad bottom. No plate or trim painted on.
 ry=(y-515)/67;rw=blend(215,300,clamp((y-448)/134))
 d=((abs(x-CX)/rw)**5+abs(ry)**5)**.2
 return 36*sm((1-d)/.21)
def outer_z(x,y):return surface(x,y)+recess(x,y)
def outline(u,v,inset=0):
 t=2*u-1;y=blend(bottom(t)+inset,upper(t)-inset,v);x=CX+t*(wide(y)-inset)
 return x,y
def outer(u,v):
 # Concentrate samples in the lower middle embossed licence recess;
 # maintain the original outline/seam and camera datum.
 u=interp(u,[(0,0),(.22,.31),(.78,.69),(1,1)])
 v=interp(v,[(0,0),(.52,.30),(1,1)])
 x,y=outline(u,v);return x,y,outer_z(x,y)
# Sheet metal surface and actual polygon aperture cut along Z.
def poly_round(corners,rad=35,N=12):
 out=[]
 for i,p in enumerate(corners):
  p=Vector(p);a=Vector(corners[i-1])-p;b=Vector(corners[(i+1)%len(corners)])-p
  a=p+a.normalized()*min(rad,a.length*.31);b=p+b.normalized()*min(rad,b.length*.31)
  for k in range(N):
   t=k/(N-1);q=(1-t)**2*a+2*(1-t)*t*p+t*t*b;out.append(tuple(q))
 return out
window_corners=[(CX-648,674),(CX+648,674),(CX+535,1118),(CX-535,1118)]
window=poly_round(window_corners,64,14)
inner_window=poly_round([(CX-632,685),(CX+632,685),(CX+522,1108),(CX-522,1108)],59,14)
def prism(n,poly,mat,zmin=-3550,zmax=-3000):
 vs=[(x,y,z) for z in (zmin,zmax) for x,y in poly];N=len(poly)
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 return mesh(n,vs,fs,mat)
def zhole(n,x,y,r,z=None,depth=240):
 c=cyl(n,r,depth,(x,y,surface(x,y)+25 if z is None else z),rein,N=48,axis='Z')
 bpy.context.view_layer.update();return c
def rr_cut(o,name,x,y,w,h,r=5):
 cut(o,prism(name,poly_round([(x-w/2,y-h/2),(x+w/2,y-h/2),(x+w/2,y+h/2),(x-w/2,y+h/2)],r,10),rein))
def triang(q):
 bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Triangulated formed surface','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=md.name)
instances=[];assets={};probes=[]
def finish(n,obs,ref,ru,en,group=None,origin=None,ex=(0,.08,-.13),visible=True):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-back-door-'+n+'.glb'))
 assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:inst(n,n,pos[n],group,ex,visible)
def inst(n,asset,p,group,ex=(0,.08,-.13),visible=True):
 instances.append(dict(id=n,asset=asset,p=[round(x,9) for x in p],r=[0,0,0],ex=list(ex),group=group,visible=visible))
ref='67005-46010 / 46020 / 46030 / 46040 (в составе)'
# Smooth curved outer sheet, finely sampled around licence pocket.
out=sheet('back-door.stamped_outer_skin_concave_licence_recess',outer,150,124,(0,0,1.15),steel)
triang(out);cut(out,prism('_back_window_actual_aperture',window,steel))
# Lift handle left of center (vehicle LH in common frame), rear wiper
# central-RH, licence garnish lamp apertures and real mounting bores.
rr_cut(out,'_outside_handle_opening',CX-523,602,139,31,14)
for dx in (-75,75):cut(out,zhole('_outside_handle_mount',CX-523+dx,602,3.3))
for dx in (-103,103):
 rr_cut(out,'_licence_lamp_aperture',CX+dx,567,42,16,4)
 cut(out,zhole('_number_plate_mount',CX+dx,531,3.6))
for dx in (-236,0,236):cut(out,zhole('_licence_garnish_mount',CX+dx,568,3.25))
cut(out,zhole('_rear_wiper_spindle_passage',CX+83,615,11.5))
for dx in (-22,22):cut(out,zhole('_emblem_mount',CX+dx,615,2.4))
cut(out,zhole('_rear_washer_nozzle',CX,1140,4.5))
# Closed rolled perimeter flange integral with same skin, inboard of seam.
def boundary(inset=0):
 pts=[]
 for i in range(100):pts.append(outline(i/100,0,inset))
 for i in range(78):pts.append(outline(1,i/78,inset))
 for i in range(100):pts.append(outline(1-i/100,1,inset))
 for i in range(78):pts.append(outline(0,1-i/78,inset))
 return pts
def strip_loft(n,borders,zfunc,mat,thick=1.0):
 # Paired rings, physically thick sheet strip.
 N=len(borders[0]);M=len(borders);vs=[];fs=[]
 for layer in (0,1):
  for j,ring in enumerate(borders):
   for x,y in ring:vs.append((x,y,zfunc(x,y,j)+layer*thick))
 for layer in (0,1):
  for j in range(M-1):
   for i in range(N):k=(i+1)%N;a=layer*M*N+j*N;fs.append((a+i,a+k,a+N+k,a+N+i))
 for j in (0,M-1):
  for i in range(N):k=(i+1)%N;a=j*N;fs.append((a+i,a+k,M*N+a+k,M*N+a+i))
 return mesh(n,vs,fs,mat,True)
hem=strip_loft('back-door.integral_folded_perimeter_hem',[boundary(0),boundary(2.2),boundary(5.0)],lambda x,y,j:outer_z(x,y)+(0.6,5.8,8.7)[j],steel)
finish('outer-panel',[out,hem],ref,'Наружная штампованная панель задней двери багажника','Rear swing door pressed outer skin with plate recess','shell',ex=(0,0,-.28))
# Inner face follows outer profile with a thicker central cavity and
# gently pressed ribs; narrow flange around the real window opening.
def inner_z(x,y):
 side=wide(y)-abs(x-CX);t=(x-CX)/max(1,wide(y))
 gap=min(side,y-bottom(t),upper(t)-y)
 depth=10+45*sm(gap/46)
 # Narrow recessed rib tracks and two broad stamped embossments.
 rib=5*exp(-((y-638)/18)**4)+5*exp(-((y-473)/16)**4)
 return surface(x,y)+depth+rib
def i_face(u,v):
 x,y=outline(u,v,9.5);return x,y,inner_z(x,y)
inn=sheet('back-door.inner_stamped_sheet_service_cutouts',i_face,110,84,(0,0,1.3),innersteel)
triang(inn);cut(inn,prism('_inner_window_aperture',inner_window,rein))
# Visible open service holes based on actual stripped door photo. The two
# lateral holes and two central service openings remain separate.
for side,s in [('rh',1),('lh',-1)]:
 cx=CX+s*451;cy=544;w=302 if s<0 else 284
 poly=poly_round([(cx-w/2,cy-52),(cx+w/2-8,cy-52),(cx+w/2,cy-24),(cx+w/2,cy+49),(cx-w/2+18,cy+63),(cx-w/2,cy+36)],27,12)
 cut(inn,prism('_service_aperture_'+side,poly,rein));probes.append(dict(kind='service',p=[cx,cy]))
# Central upper irregular kidney-like service hole, and below it, small
# slot with rounded ends. Like photographed pressing, bridge between them.
central=poly_round([(CX-211,593),(CX-205,638),(CX-166,650),(CX+166,650),(CX+210,633),(CX+211,593),(CX+143,582),(CX-147,582)],19,12)
cut(inn,prism('_upper_center_service_aperture',central,rein));probes.append(dict(kind='service',p=[CX,615]))
lower=poly_round([(CX-146,484),(CX-149,517),(CX-126,527),(CX+120,527),(CX+146,517),(CX+146,489),(CX+116,481),(CX-118,481)],15,12)
cut(inn,prism('_lower_center_service_slot',lower,rein));probes.append(dict(kind='service',p=[CX,504]))
# Service and trim screw holes, genuine open bores. Further separate
# mounting hardware, glazings and trim are subsequent assemblies.
for dx,y in [(-603,620),(603,620),(-600,480),(600,480),(-322,640),(322,640),(-280,485),(280,485),(-176,548),(176,548),(-90,554),(90,554),(0,549)]:
 cut(inn,zhole('_inner_pierced_trim_mount',CX+dx,y,3.8));probes.append(dict(kind='inner-bore',p=[CX+dx,y]))
for dx in (-408,-135,135,408):
 rr_cut(inn,'_upper_window_garnish_clip_slot',CX+dx,1134,24,7,2)
for s in (-1,1):
 for y in (809,950,1067):
  x=CX+s*(interp(y,[(670,644),(1110,541)])+18)
  cut(inn,zhole('_side_garnish_mount',x,y,3.1))
# Two RH hinge mounting rectangles and LH latch flag on jamb strip,
# screw holes based on EPC placement (not exact factory distances).
hinge_sites=[(CX+642,775),(CX+654,505)]
for x,y in hinge_sites:
 for dy in (-17,17):
  cut(inn,zhole('_right_hinge_mount_bore',x,y+dy,4.6))
latch_mounts=[(8,-18),(-7,0),(8,18)]
for dx,dy in latch_mounts:cut(inn,zhole('_left_latch_mount_bore',CX-664+dx,551+dy,3.7))
# Three rear wiper carrier mounting bores around the central service opening.
for dx,dy in [(-57,-48),(49,42),(145,-48)]:cut(inn,zhole('_rear_wiper_carrier_mount',CX+83+dx,615+dy,3.65))
cut(inn,zhole('_lower_buffer_stem_bore',CX-568,488,5.5))
for xx in (CX-636-13,CX-636+13):cut(inn,zhole('_rear_locator_mount',xx,494,3.7))
rr_cut(inn,'_rear_check_strap_passage',CX+646,610,34,15,4)
for dy in (-19,19):cut(inn,zhole('_rear_check_mount_bore',CX+646,610+dy,3.8))
finish('inner-panel',[inn],ref,'Внутренняя штампованная панель задней двери с технологическими проёмами','Back door inner pressing with real service openings','shell',ex=(0,.06,.24))
# Window flange ring between sheets; stays within frame, with actual
# hollow opening. Face aligned for later adhesive bonded window.
# Independent educational pressed reinforcement, not an OEM part number.
def make_ring(n,outerpoly,innerpoly,zfunc,mat):
 return strip_loft(n,[outerpoly,innerpoly],lambda x,y,j:zfunc(x,y,j),mat,1.35)
# Closed perimeter glazing flange is an inboard support behind the outer
# glass aperture, so the visible surface of future glass remains smooth.
win_ring=make_ring('back-door.formed_window_seat_flange',poly_round([(CX-657,666),(CX+657,666),(CX+544,1127),(CX-544,1127)],67,14),poly_round([(CX-638,681),(CX+638,681),(CX+525,1112),(CX-525,1112)],60,14),lambda x,y,j:surface(x,y)+(8.2 if j==0 else 17.2),rein)
finish('window-seat',[win_ring],ref,'Внутренний фланец опоры заднего стекла','Formed continuous back-window seat flange','reinforcement',ex=(0,.18,.13))
# Hat-section anti-flex strips span within the door cavity, clear of the
# actual window and service openings, not solid blocks.
def cross_hat(n,y0,w,L,zoff,rise,mat):
 # z offset from the nominal outer surface; a formed folded sheet cross
 # section has a true open side and mounting lip.
 prof=[(-L/2-5,0),(-L/2,0),(-L/2+2.5,rise),(L/2-2.5,rise),(L/2,0),(L/2+5,0),(L/2+5,1.5),(L/2-1,1.5),(L/2-3.5,rise+1.5),(-L/2+3.5,rise+1.5),(-L/2+1,1.5),(-L/2-5,1.5)]
 vs=[];fs=[];N=len(prof);S=48
 for j in range(S+1):
  x=CX+w*(2*j/S-1)
  for k,(dy,dz) in enumerate(prof):
   y=y0+dy;lo=outer_z(x,y);gap=inner_z(x,y)-lo
   base=2.2+max(0,min(3.0,(gap-5)*.12));localrise=max(.7,min(rise,(gap-5)*.46))
   top=1.3 if k>=6 else 0;raw=dz-(1.5 if k>=6 else 0)
   vs.append((x,y,lo+base+localrise*(raw/rise)+top))
 for j in range(S):
  for k in range(N):l=(k+1)%N;fs.append((j*N+k,j*N+l,(j+1)*N+l,(j+1)*N+k))
 fs.extend([tuple(reversed(range(N))),tuple(range(S*N,(S+1)*N))])
 return mesh(n,vs,fs,mat)
# Across the top behind the upper window frame, and transverse lower rail
# above the rounded bottom hem. Real bolt/clip apertures in beams.
header=cross_hat('back-door.upper_header_formed_channel',1138,490,10,12,8,rein)
triang(header)
# Real central passage for rear washer inlet/terminal hose.
c=zhole('_rear_washer_hose_through_header',CX,1140,5.2,depth=48)
bpy.context.view_layer.objects.active=header
mod=header.modifiers.new('Pierced rear washer passage','BOOLEAN');mod.object=c;mod.operation='DIFFERENCE';mod.solver='FAST';mod.use_self=True
bpy.ops.object.modifier_apply(modifier=mod.name);bpy.data.objects.remove(c,do_unlink=True)
finish('upper-reinforcement',[header],ref,'Внутренняя поперечина верхней рамки задней двери','Formed upper window header reinforcement','reinforcement',ex=(0,.23,.17))
bottomrail=cross_hat('back-door.lower_formed_channel',465,594,16,11,14,rein)
triang(bottomrail)
# Drain and retainer holes are in the skin, not assumed in the rail.
finish('lower-reinforcement',[bottomrail],ref,'Нижний внутренний усилитель задней двери','Formed lower door reinforcement rail','reinforcement',ex=(0,-.18,.14))
# Side hinge/latch reinforcements follow the sloped rear surface under
# the inner jamb. Distinct thin formed plate with real spaced apertures.
def reinforce_plate(n,x,y,w,h,holes,mat):
 def f(u,v):
  xx=x+(u-.5)*w;yy=y+(v-.5)*h
  lo=outer_z(xx,yy);gap=inner_z(xx,yy)-lo
  return xx,yy,lo+2.4+max(.4,gap-6)*.34
 q=sheet(n,f,18,22,(0,0,2.1),mat)
 triang(q)
 for dx,dy,r in holes:cut(q,zhole('_actual_mount_bore',x+dx,y+dy,r))
 return q
for n,(x,y) in zip(('upper','lower'),hinge_sites):
 q=reinforce_plate('back-door.right_'+n+'_hinge_internal_doubler',x,y,24 if n=='lower' else 36,65,[(0,-17,4.6),(0,17,4.6)],rein)
 finish('hinge-reinforcement-'+n,[q],ref,'Усилительная пластина '+('верхней' if n=='upper' else 'нижней')+' правой петли','RH '+n+' hinge internal reinforcement plate','reinforcement',ex=(.16,.05,.12))
q=reinforce_plate('back-door.left_latch_internal_doubler',CX-664,551,35,67,[(8,-18,3.7),(-7,0,3.7),(8,18,3.7)],rein)
finish('latch-reinforcement',[q],ref,'Внутреннее усиление левого края под замок','LH latch internal reinforcement plate','reinforcement',ex=(-.16,.04,.14))
(P/'body_back_door_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,probes=probes,window=window,innerWindow=inner_window,datum=dict(cx=CX,hinges=hinge_sites,latch=[CX-664,551],outerHandle=[CX-523,602],wiper=[CX+83,615],licence=[CX,515])),ensure_ascii=False,indent=2)+'\n')
print('BODY_BACK_DOOR_ASSETS',len(assets),'PHYSICAL',len(instances))
