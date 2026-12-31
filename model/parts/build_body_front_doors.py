"""Original EXZ10 front door shell geometry, reconstructed from EPC outlines and
existing body apertures. Approximate educational forms, not measured CAD."""
from pathlib import Path
# Use only the established side-body mesh helpers, not its asset generation.
P=Path(__file__).resolve().parent
exec((P/'build_body_side.py').read_text().split("for suffix,sg in")[0])
from math import exp
CX=-103.45
paint=material('Exterior silver painted door steel',(.46,.52,.55,1),.7,.37)
inner=material('Pressed galvanized inner door steel',(.37,.43,.46,1),.72,.45)
beam=material('Door intrusion reinforcement steel',(.29,.33,.37,1),.74,.40)
black=material('Black window frame finish',(.065,.075,.08,1),.3,.52)
def interp(y,st):
 for (a,x),(b,z) in zip(st,st[1:]):
  if y<=b:return x+(z-x)*max(0,min(1,(y-a)/(b-a)))
 return st[-1][1]
# Leading and trailing seams follow the actual previously modelled A/B posts.
lower=[(222,-723,-1421),(300,-704,-1427),(415,-650,-1441),(530,-550,-1450),(590,-468,-1454)]
def edge(y,k):return interp(y,[(a,p[k]) for a,*p in lower])
def depth(y,z):
 # Slight side crown, lower rocker and shoulder transition, matching the
 # established EXZ10 body datum. No pretend factory surface dimensions.
 return interp(y,[(222,815),(300,830),(415,836),(530,831),(590,820)])+3*sin(pi*max(0,min(1,(z-edge(y,0))/(edge(y,1)-edge(y,0)))))
def pt(s,y,z,offset=0):return CX+s*(depth(y,z)+offset),y,z
def door_save(name,obs,origin=None):
 save(name,obs,origin)
 (OUT/('body-side-'+name+'.glb')).rename(OUT/('body-front-door-'+name+'.glb'))
def window_x(y):return interp(y,[(590,816),(650,808),(730,798),(800,785),(870,770),(940,752),(1010,733),(1080,712),(1103,704)])
def front(y):return interp(y,[(590,-474),(650,-553),(730,-635),(800,-720),(870,-808),(940,-895),(1010,-980),(1080,-1069),(1103,-1100)])
def rear(y):return interp(y,[(590,-1454),(730,-1464),(870,-1474),(1010,-1484),(1103,-1493)])
def windowpt(s,y,z,dx=0):return CX+s*(window_x(y)+dx),y,z
def round_cut_x(o,s,y,z,r):
 cut(o,cyl_x('_pierced_service_aperture',r,190,(CX+s*785,y,z)))
def rectangular_cut(o,s,y,z,dy,dz,r=16):
 q=box('_rounded_service_aperture',(CX+s*785,y,z),(180,dy,dz),zinc,r);cut(o,q)
for side,s in [('rh',1),('lh',-1)]:
 # Continuous outer skin with pressed belt crease and rounded bottom.
 def outer(u,v):
  y=222+368*v;z=(1-u)*edge(y,0)+u*edge(y,1);return pt(s,y,z)
 o=sheet('front_door.'+side+'.painted_outer_stamp',outer,60,32,(-s*1.4,0,0),paint)
 rectangular_cut(o,s,522,-1316,35,144,10)
 for z in (-1400,-1232):round_cut_x(o,s,516,z,4.4)
 # Folded hem stays within its own component, behind the painted skin.
 for e in (0,1):
  def hem(u,v,e=e):
   y=226+360*u;z=edge(y,e)+(1 if e else -1)*12*v
   return pt(s,y,z,-1.8-8*v)
  sheet('front_door.'+side+'.hem',hem,35,4,(-s*1.2,0,0),paint)
 # Collect the two return hems with the skin.
 door_save('outer-'+side,[o]+[x for x in bpy.context.scene.objects if x.type=='MESH' and x.name.startswith('front_door.'+side+'.hem')])
 def inside(u,v):
  y=234+344*v;z=(1-u)*(edge(y,0)-17)+u*(edge(y,1)+17)
  formed=6*sin(pi*u)*sin(pi*v)-3*exp(-((y-500)/19)**2)
  return pt(s,y,z,-44+formed)
 q=sheet('front_door.'+side+'.pierced_inner_stamp',inside,60,32,(-s*1.8,0,0),inner)
 for y,z,dy,dz in [(378,-930,198,245),(383,-1265,188,190)]:rectangular_cut(q,s,y,z,dy,dz,22)
 for y,z,r in [(510,-810,9),(505,-1100,9),(510,-1350,9),(270,-800,7),(270,-1100,7),(270,-1375,7)]:round_cut_x(q,s,y,z,r)
 for y,z in [(270,-1210),(270,-900),(270,-820)]:round_cut_x(q,s,y,z,4.5)
 round_cut_x(q,s,327.3336851353904,-1112.4897536693345,8.1)
 for y,z in [(306.3336851353904, -1098.4897536693345), (345.3336851353904, -1099.4897536693345), (313.3336851353904, -1134.4897536693345)]:round_cut_x(q,s,y,z,6.4)
 for y,z in [(308,-738),(332,-726),(418,-683),(442,-671),(362,-713),(388,-700)]:round_cut_x(q,s,y,z,4.5)
 # Dedicated interior handle mounting holes in the pressed inner panel.
 for y,z in [(524,-910),(520,-849)]:round_cut_x(q,s,y,z,3.8)
 # Separate actuator mounting bracket on the reconstructed inner stamp.
 for y,z in [(490,-1395),(490,-1320),(425,-1411)]:round_cut_x(q,s,y,z,3.9)
 # Real apertures for the modeled door-trim retainers.
 for y,z in [(260,-950),(260,-1185),(265,-1350),(350,-1410),(540,-1415),(550,-680),(470,-730),(560,-1020)]:round_cut_x(q,s,y,z,5.0)
 # The separate speaker assembly can pass through the canonical inner stamping.
 round_cut_x(q,s,310,-815,33)
 for a in (30,150,210):round_cut_x(q,s,310+60*cos(a*pi/180),-815+60*sin(a*pi/180),2.35)
 # Separate external control-link guide mounts (illustrative).
 for y,z in [(523,-1080),(523,-1180),(560,-1375)]:round_cut_x(q,s,y,z,2.75)
 door_save('inner-'+side,[q])
 # Belt reinforcement, real open hat section, separate from thin skins.
 st=[(pt(s,561,z,-6),22,4) for z in (-602,-660,-850,-1050,-1250,-1425)]
 q=channel('front_door.'+side+'.belt_open_hat',st,s,beam);door_save('belt-reinf-'+side,[q])
 # Curved hollow impact beam with end mounting feet, placed between skins.
 pts=[pt(s,y,z,-15) for y,z in [(340,-740),(356,-840),(374,-1000),(391,-1180),(409,-1355)]]
 q=tube('front_door.'+side+'.side_beam_outer',pts,8,beam,N=24)
 cut(q,tube('_beam_lumen',[(x,y,z+3 if j==0 else z-3 if j==len(pts)-1 else z) for j,(x,y,z) in enumerate(pts)],5,beam,N=24))
 door_save('intrusion-beam-'+side,[q])
 # Window frame: complete hollow perimeter shape, with an actual open centre.
 # Frame below roof rail and clear of front/rear body posts.
 # Individual continuous ring perimeter with consistent vertex corners.
 outer_yz=[]; inner_yz=[]
 for j in range(41):
  t=j/40;y=595+502*t;outer_yz.append((y,front(y)));inner_yz.append((619+454*t,front(619+454*t)-26))
 for j in range(1,21):
  t=j/20;outer_yz.append((1097,front(1097)+(rear(1097)-front(1097))*t));inner_yz.append((1073,front(1073)-26+(rear(1073)+26-front(1073)+26)*t))
 for j in range(1,41):
  t=j/40;y=1097-502*t;outer_yz.append((y,rear(y)));yy=1073-454*t;inner_yz.append((yy,rear(yy)+26))
 for j in range(1,20):
  t=j/20;outer_yz.append((595,rear(595)+(front(595)-rear(595))*t));inner_yz.append((619,rear(619)+26+(front(619)-26-rear(619)-26)*t))
 N=len(outer_yz);vs=[windowpt(s,y,z,dx) for dx in (-4,-15) for yz in (outer_yz,inner_yz) for y,z in yz];fs=[]
 for j in range(N):
  k=(j+1)%N
  fs += [(j,k,N+k,N+j),(2*N+j,3*N+j,3*N+k,2*N+k),(j,2*N+j,2*N+k,k),(N+j,N+k,3*N+k,3*N+j)]
 q=mesh('front_door.'+side+'.continuous_window_aperture',vs,fs,black)
 # The belt cross-rail is now split into inner and outer lips: an actual slot
 # lets the separate 4 mm pane pass below the window opening.
 def slit(u,v):
  y=592+29*v;z=-1510+1090*u
  return windowpt(s,y,z,-12.4)
 cutter=sheet('_window_glass_through_slot',slit,64,12,(s*5.8,0,0),black)
 cut(q,cutter)
 door_save('window-frame-'+side,[q])
 # OEM lower glass guide rails (separate channels anchored below the belt).
 for key,z1,z2 in [('front-guide',-800,-654),('rear-guide',-1370,-1415)]:
  st=[(pt(s,y,z,-27),18,6) for y,z in [(252,z1),(350,(z1+z2)/2),(480,z2),(550,z2)]]
  q=channel('front_door.'+side+'.'+key,st,s,inner);door_save(key+'-'+side,[q])
(P/'body_front_door_positions.json').write_text(json.dumps(pos,indent=2)+'\n')
print('BODY_FRONT_DOOR_ASSETS',len(pos))
