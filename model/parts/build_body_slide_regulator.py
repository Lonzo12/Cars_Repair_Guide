"""Original static, single-guide sliding door window regulator for EXZ10.
Manual p141 depicts a single upright guide and distinct lower motor. Internal
drive architecture and dimensions are unverified; not an operational CAD."""
from pathlib import Path
P=Path(__file__).resolve().parent
exec((P/'build_body_rear_sliding_doors.py').read_text().split('metadata={}')[0])
steel=material('Bright stamped regulator guide',(.53,.58,.63,1),.78,.34)
cast=material('Cast motor reduction housing',(.40,.44,.49,1),.62,.45)
black=material('Moulded black carriage polymer',(.085,.093,.105,1),.06,.6)
mtr=material('Pressed dark gray motor shell',(.19,.22,.24,1),.62,.42)
seal=material('Elastomer end seal',(.035,.039,.044,1),.01,.85)
wire=material('Black insulated motor pigtail',(.04,.045,.05,1),.02,.65)
def save_r(n,objs,origin=None):
 save(n,objs,origin);(OUT/('body-side-'+n+'.glb')).rename(OUT/('body-slide-reg-'+n+'.glb'))
def ring(n,r,ri,h,p,mat):
 o=cyl_x(n,r,h,p);o.data.materials.clear();o.data.materials.append(mat);cut(o,cyl_x('_bore',ri,h+6,p));return o
def rod(n,r,h,p,mat=zinc):
 o=cyl_x(n,r,h,p);o.data.materials.clear();o.data.materials.append(mat);return o
def xy(s,w,y,z):return (CX+s*w,y,z)
def inner_w(s,y,z):
 u=.5;v=.5
 for i in range(12):
  u=cl((edge(y,0)-15-z)/(edge(y,0)-edge(y,1)-30))
  v=cl((y-bottom(u)-12)/(belt(u)-21-bottom(u)-12))
 return depth(y,z,s)-47+6*sin(pi*u)*sin(pi*v)-3*exp(-((y-510)/23)**2)-1.8
def railz(y):return interp(y,[(300,-2018),(355,-2015),(470,-2003),(590,-1996)])
def section(n,s,prof,ys,mat):
 N=len(prof);v=[xy(s,750+x,y,railz(y)+z) for y in ys for x,z in prof]
 f=[tuple(reversed(range(N))),tuple(range((len(ys)-1)*N,len(ys)*N))]
 for j in range(len(ys)-1):
  for i in range(N):k=(i+1)%N;f.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 return mesh(n,v,f,mat)
def pierced_plate(n,s,w,y,z,h,bore,mat,th=2,width=28):
 q=box(n,xy(s,w,y,z),(th,h,width),mat,1);cut(q,cyl_x('_true_through_bore',bore,th+8,xy(s,w,y,z)));return q
# Model compact hardware once, with X as the attachment axis.
q=ring('regulator.guide_roller.actual_axle_bore',8.0,2.95,6,(0,0,0),black);save_r('roller',[q],(0,0,0))
q=rod('regulator.roller_pin',2.65,17,(0,0,0));save_r('pin',[q],(0,0,0))
q=ring('regulator.guide_end_stop.pierced',6.3,2.9,4,(0,0,0),seal);save_r('stop',[q],(0,0,0))
q=rod('regulator.mount_screw.shank',3.55,13,(0,0,0));h=rod('regulator.mount_screw.hex_head',6.2,3.4,(8.2,0,0)); # actual hex rather than fake threaded geometry
bpy.data.objects.remove(h,do_unlink=True);h=cyl('regulator.mount_screw.hex',6.2,3.4,(8.2,0,0),zinc,N=6);h.rotation_euler.y=pi/2
save_r('bolt',[q,h],(0,0,0))
q=ring('regulator.mount_washer',7.3,3.85,1.5,(0,0,0),zinc);save_r('washer',[q],(0,0,0))
q=ring('regulator.mount_nut',6.5,3.85,4.0,(0,0,0),zinc);save_r('nut',[q],(0,0,0))
datum={};shared=[];gg=json.loads((P/'body_slide_glazing_positions.json').read_text())
for side,s in [('rh',1),('lh',-1)]:
 def save_side(n,obs):save_r(n+'-'+side,obs)
 def I(n,w,y,z,j='',rev=False,ex=None):
  shared.append(dict(name=n,id=n+'-'+side+('-'+str(j) if j else ''),side=side,p=[x*.001 for x in xy(s,w,y,z)],rot=[0,pi if ((s<0)^rev) else 0,0],ex=ex or [s*.075,.03,.035]))
 # Rolled C-section, actual open slit for axle and finite-thickness end.
 prof=[(-8,-12),(8,-12),(8,-4.5),(6,-4.5),(6,-10),(-6,-10),(-6,10),(6,10),(6,4.5),(8,4.5),(8,12),(-8,12)]
 q=section('regulator.'+side+'.open_C_profile',s,prof,list(range(300,591,5)),steel);save_side('guide',[q])
 # Static carriage in closed-glass position: the two rolling surfaces and
 # link do not claim Toyota's internal gearing or dynamic travel.
 y=569;z=railz(y)
 I('roller',750,y,z);I('pin',756.8,y,z)
 # Separate polymer stop pads in the rail ends.
 I('stop',750,309,railz(309),1);I('stop',750,585,railz(585),2)
 shoe=[x for x in gg['shared'] if x['id']=='shoe-'+side+'-2'][0]['p']
 sw=(shoe[0]*1000-CX)*s;sy=shoe[1]*1000-14.5;sz=shoe[2]*1000
 p= pierced_plate('regulator.carrier.mounting_eye',s,sw-3.1,sy,sz,17,4.2,steel,2.4,22)
 a=pierced_plate('regulator.carrier.axle_eye',s,762.5,y,z,22,2.9,steel,2,18)
 # Bent continuous narrow strap connecting eye plates without passing
 # through the lower belt reinforcement or the glass edge.
 def bridge(u,v):
  W=mix(763.85,sw-3.1,max(0,(u-.35)/.65));Y=mix(y+9,sy+.5,min(1,u/.35))
  return xy(s,W,Y,z+mix(-6,6,v)+15*cl(u/.35))
 b=sheet('regulator.carrier.offset_bridge',bridge,12,2,(0,-1.8,0),steel,False)
 save_side('carrier',[p,a,b])
 I('bolt',sw-4.0,sy,sz,'shoe',rev=True)
 I('washer',sw-6.5,sy,sz,'shoe',rev=True)
 # Rail mounting foot plates and standoffs connect to established holes.
 mounts=[(505,-1998),(327,-2018),(354,-2018)]
 dd=[]
 for k,(my,mz) in enumerate(mounts,1):
  mw=inner_w(s,my,mz)
  # on inboard face of inner press; separate flange plus narrow offset arm
  q=pierced_plate('regulator.mount_'+str(k)+'.flange',s,mw-3.5,my,mz,19,4.5,steel,2,23)
  # offset tabs with genuine connecting web, positioned clear of screw
  W0=759.2;W1=mw-4.65;zz=railz(my);jz=mz-10
  def tab(u,v):return xy(s,mix(W0,W1,u),my+mix(-7,7,v),mix(zz-11.0,jz,u))
  b=sheet('regulator.mount_'+str(k)+'.offset_tab',tab,12,3,(0,0,-1.6),steel,False)
  save_side('mount-'+str(k),[q,b])
  I('bolt',mw-.5,my,mz,k,rev=True);I('washer',mw-5.8,my,mz,k,rev=True);I('nut',mw+5.7,my,mz,k)
  dd.append(xy(s,mw,my,mz))
 # Separate motor shell and reduction cover at the lower guide.
 # Motor is on cabin-facing side rather than occupying door glass path.
 mw=inner_w(s,339,-2052);W=727;my=339;mz=-2060
 q=box('regulator.motor.cast_reduction_case',xy(s,W,my,mz),(18,51,52),cast,8)
 cut(q,cyl_x('_motor_output_cavity',12,10,xy(s,W+7,my,mz)))
 save_side('motor-case',[q])
 q=ring('regulator.motor.output_bearing',11.1,5.5,5,xy(s,W+10.7,my,mz),cast);save_side('motor-output-bearing',[q])
 q=rod('regulator.motor.output_stub',5.1,11,xy(s,W+11,my,mz));save_side('motor-output-stub',[q])
 q=box('regulator.motor.separate_reducer_cover',xy(s,W-10.4,my,mz),(2.4,49,50),mtr,7)
 for dy,dz in [(-17,-17),(17,17)]:cut(q,cyl_x('_cover_fastener_bore',2.1,12,xy(s,W-10.4,my+dy,mz+dz)))
 save_side('motor-cover',[q])
 q=cyl('regulator.motor.steel_can',17,32,xy(s,W,my-42,mz),mtr,N=48);save_side('motor-can',[q])
 q=cyl('regulator.motor.endcap',16.5,3,xy(s,W,my-59.65,mz),black,N=48);save_side('motor-endcap',[q])
 q=box('regulator.motor.connector_shell',xy(s,W,my-67.5,mz-10),(12,12,12),black,2)
 cut(q,box('_actual_socket_cavity',xy(s,W,my-68.5,mz-16),(7.6,7.7,8),black,.8));save_side('motor-connector',[q])
 # short distinct flexible pigtail, no pinout or electrical claim
 q=tube('regulator.motor.short_pigtail',[xy(s,W,my-67.5,mz-2),xy(s,W-4,my-72,mz+8),xy(s,W-6,my-76,mz+25),xy(s,W-4,my-73,mz+44)],2.2,wire,N=14);save_side('motor-lead',[q])
 # Lower motor support links the case to existing fourth real panel mount.
 q=pierced_plate('regulator.motor.side_mount_flange',s,mw-3.5,my,-2052,22,4.5,steel,2,30)
 def mt(u,v):return xy(s,mix(W+9.8,mw-4.65,u),my+mix(-6,6,v),mix(mz+20,-2052-12.5,cl((u-.35)/.65)))
 b=sheet('regulator.motor.mounting_offset_web',mt,12,4,(0,0,-1.7),steel,False)
 save_side('motor-mount',[q,b])
 I('bolt',mw-.5,my,-2052,'motor',rev=True);I('washer',mw-5.8,my,-2052,'motor',rev=True);I('nut',mw+5.7,my,-2052,'motor')
 datum[side]=dict(roller=xy(s,750,y,z),shoe=xy(s,sw,sy,sz),mounts=dd,rail=[xy(s,750,y,railz(y)) for y in (320,450,540)],motor=xy(s,W,my,mz),motorMount=xy(s,mw,my,-2052))
(P/'body_slide_regulator_positions.json').write_text(json.dumps(dict(assets=pos,shared=shared,datum=datum),indent=2)+'\n')
print('SLIDE_REGULATOR',len(pos),len(shared))
