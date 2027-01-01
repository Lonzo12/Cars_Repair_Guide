"""Original solid-roof EXZ10 headlining, pads, ribbed side rail spacers and
fasteners. Shape follows EPC 640243-B and genuine removed-part photograph."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_roof.py').read_text().split("save('panel'")[0])
from math import exp
liner=material('Light gray moulded woven headlining',(.57,.58,.57,1),.0,.88)
padmat=material('Gray felt headlining insulation',(.29,.30,.29,1),0,.98)
spacermat=material('Dark graphite molded rail spacer',(.10,.11,.11,1),.02,.76)
clipmat=material('Light gray plastic headlining clip',(.65,.65,.62,1),.01,.70)
screwmat=material('Black zinc tapping screw',(.18,.19,.20,1),.70,.43)
def save_trim(n,obs,origin=None):
 save(n,obs,origin);(OUT/('body-roof-'+n+'.glb')).rename(OUT/('body-headlining-'+n+'.glb'))
def edge(z):
 # Molded rounded perimeter with slight indentation at grip pockets and
 # narrowing at the front/header and rear corners. The rim meets the old
 # pillar models in the educational datum, without penetrating them.
 t=max(0,min(1,(-z-1100)/1970))
 w=608+11*sin(pi*t)-57*exp(-((t)/.06)**2)-42*exp(-((1-t)/.055)**2)
 w-=18*exp(-((z+1550)/105)**4)+15*exp(-((z+2400)/110)**4)+23*exp(-((z+2520)/72)**4)
 return w
def inner_y(x,z):
 t=abs((x-CX)/max(1,edge(z)))
 crown=top(x,z)-61-8*t**4
 # Front lamp and center lamp shallow raised pad, smooth recesses for grips.
 crown+=5*exp(-((x-CX)/95)**6-((z+1240)/90)**6)
 crown+=5*exp(-((x-CX)/100)**6-((z+2480)/100)**6)
 crown+=6*exp(-((t-.89)/.11)**4)*sum(exp(-((z+c)/90)**4) for c in (1510,2380))
 return crown
def headpt(u,v):
 t=2*u-1;z=mix(-1095-55*t*t,-3084+49*t*t,v)
 x=CX+t*edge(z)
 return x,inner_y(x,z),z
q=sheet('headlining.continuous_curved_fabric_shell',headpt,90,112,(0,3.2,0),liner)
bpy.context.view_layer.objects.active=q;md=q.modifiers.new('Triangulated curved surface','TRIANGULATE');bpy.ops.object.modifier_apply(modifier=md.name)
holes=[]
for typ,x,z,dx,dz in [('front-lamp',CX,-1240,108,63),('center-lamp',CX,-2480,120,72),('front-small',CX,-1138,10,12)]:
 cut(q,box('_actual_'+typ,(x,inner_y(x,z),z),(dx,90,dz),liner,5 if typ!='front-small' else 2))
 holes.append(dict(type=typ,x=x,z=z,dx=dx,dz=dz))
# Mirror stay screw bores flanking its small central relief.
for x in (CX-12,CX+12):
 cut(q,cyl('_mirror_stay_screw_hole',3.6,80,(x,inner_y(x,-1138),-1138),clipmat,N=48));holes.append(dict(type='mirror-stay',x=x,z=-1138,r=3.6))
# Five illustrative clip seats, and paired visor/grab mounting points.
clips=[(CX-340,-1390),(CX+340,-1390),(CX,-2030),(CX-335,-2890),(CX+335,-2890)]
for j,(x,z) in enumerate(clips):
 cut(q,cyl('_clip_hole',3.25,80,(x,inner_y(x,z),z),clipmat,N=40));holes.append(dict(type='clip',x=x,z=z,r=3.25))
for s in (-1,1):
 for x,z,r in [(CX+s*500,-1167,3.5),(CX+s*500,-1143,3.5),(CX+s*205,-1155,3.5),(CX+s*552,-2310,3.5),(CX+s*552,-2470,3.5)]+([(CX+s*552,-1430,3.5),(CX+s*552,-1590,3.5)] if s==-1 else []):
  cut(q,cyl('_actual_accessory_mount',r,80,(x,inner_y(x,z),z),clipmat,N=40));holes.append(dict(type='accessory',x=x,z=z,r=r))
save_trim('shell',[q])
# Separate transverse insulating mats (diagram position 63341 and 63342),
# below roof steel and above liner in reconstructed free spaces. No new
# copies of previously modeled roof center 63345 or 63347 pads.
def insulation(n,z,w,L,yoffset):
 def fn(u,v):
  x=CX+(2*u-1)*w/2;zz=z+(v-.5)*L
  return x,top(x,zz)-yoffset,zz
 save_trim(n,[sheet(n+'.contoured_felt_layer',fn,48,18,(0,5.5,0),padmat)])
insulation('silencer-one',-1350,1044,145,43)
insulation('silencer-two',-1730,1080,240,43)
insulation('front-pad',-1170,98,42,43)
# Single reusable 63342 pad geometry, three physical positions.
instances=[dict(id='shell',asset='shell',p=pos['shell'],r=[0,0,0],ex=[0,-.30,0],group='shell'),
 dict(id='silencer-one',asset='silencer-one',p=pos['silencer-one'],r=[0,0,0],ex=[0,.10,.08],group='pads'),
 dict(id='front-pad',asset='front-pad',p=pos['front-pad'],r=[0,0,0],ex=[0,-.15,.16],group='pads')]
for j,z in enumerate((-1730,-2160,-2580)):
 p=pos['silencer-two'].copy();p[2]+=(z+1730)*.001
 instances.append(dict(id='silencer-two-'+str(j+1),asset='silencer-two',p=p,r=[0,0,0],ex=[0,.13,(j-1)*.07],group='pads'))
# Lathe around Y for genuine finite thickness, with center passage for ring.
def lathe_y(n,profile,mat,segments=64):
 vs=[(r*cos(2*pi*i/segments),y,r*sin(2*pi*i/segments)) for y,r in profile for i in range(segments)]
 fs=[]
 for j in range(len(profile)-1):
  for i in range(segments):
   k=(i+1)%segments;fs.append((j*segments+i,j*segments+k,(j+1)*segments+k,(j+1)*segments+i))
 fs.extend([tuple(reversed(range(segments))),tuple(range((len(profile)-1)*segments,len(profile)*segments))])
 return mesh(n,vs,fs,mat,True)
clip=lathe_y('clip.round_shallow_flanged_head_and_tapered_barbed_stem',[(-2.6,.01),(-2.6,6.8),(-2.2,8.0),(-.5,8),(-.2,6.9),(0,2.25),(3.6,2.25),(4.2,2.8),(5,2.2),(6.4,2.8),(7.4,2.2),(8.7,2.7),(10.6,.9),(11.3,.01)],clipmat)
save_trim('clip',[clip],(0,0,0))
for j,(x,z) in enumerate(clips):
 instances.append(dict(id='clip-'+str(j+1),asset='clip',p=[x*.001,(inner_y(x,z)-.45)*.001,z*.001],r=[0,0,0],ex=[0,-.15,.06 if j<2 else -.06],group='hardware'))
# Small pan-head tapping screw with real cross recess, helix and point.
screw=lathe_y('screw.pan_head_shank_point',[(-3.1,.01),(-3.1,3.2),(-2.6,4.5),(-.5,4.5),(0,4.0),(0,1.9),(10.7,1.9),(13.4,.2),(13.8,.01)],screwmat)
for d in [(6.0,2.0,1.25),(1.25,2.0,6.0)]:cut(screw,box('_cross_recess',(0,-3.05,0),d,screwmat,.1))
def helix():
 vs=[];fs=[];N=220
 for k in range(N+1):
  t=k/N;a=2*pi*7.3*t;y=.65+11.4*t;r=1.9*(1-.84*max(0,(t-.84)/.16))
  for dr,dy in [(0,-.36),(.55,0),(0,.34)]:vs.append(((r+dr)*cos(a),y+dy,(r+dr)*sin(a)))
 for k in range(N):
  for j in range(3):h=(j+1)%3;fs.append((3*k+j,3*k+h,3*(k+1)+h,3*(k+1)+j))
 fs.extend([(0,2,1),(N*3,N*3+1,N*3+2)])
 return mesh('screw.actual_helical_thread_ridge',vs,fs,screwmat,True)
save_trim('screw',[screw,helix()],(0,0,0))
# Handed four ribbed plastic side spacers, actual open lattice and bores.
# Diagram indicates three screws in each front spacer and two in rear.
for side,s in [('rh',1),('lh',-1)]:
 for key,zc,L,n in [('front',-1740,272,3),('rear',-2690,182,2)]:
  name='spacer-'+key+'-'+side;x=CX+s*565;y=top(x,zc)-41
  ob=[]
  for dx in (-12,12):ob.append(box(name+'.longitudinal_rail',(x+dx,y,zc),(3.5,13,L),spacermat,1))
  zsites=[zc+(k-(n-1)/2)*(L-38)/(n-1) for k in range(n)]
  for k in range(int(L/16)+1):
   z=zc-L/2+5+k*16
   if z>zc+L/2-3 or min(abs(z-zi) for zi in zsites)<10:continue
   ob.append(box(name+'.open_lattice_cross_web',(x,y,z),(21,11,2.5),spacermat,.4))
  for k,z in enumerate(zsites):
   boss=cyl(name+'.pierced_screw_boss',8,13,(x,y,z),spacermat,N=48)
   cut(boss,cyl('_real_fastener_bore',2.65,20,(x,y,z),screwmat,N=48));ob.append(boss)
   for dx in (-9.8,9.8):ob.append(box(name+'.boss_brace',(x+dx,y,z),(5,12,3),spacermat,.4))
   instances.append(dict(id='screw-'+key+'-'+side+'-'+str(k+1),asset='screw',p=[x*.001,(y-6.9)*.001,z*.001],r=[0,0,0],ex=[0,-.13,-.05],group='hardware'))
  save_trim(name,ob)
  instances.append(dict(id=name,asset=name,p=pos[name],r=[0,0,0],ex=[s*.11,-.08,0],group='spacers'))
(P/'body_headlining_positions.json').write_text(json.dumps(dict(assets=pos,instances=instances,holes=holes),indent=2)+'\n')
print('HEADLINING_ASSETS',len(pos),'PHYSICAL',len(instances))
