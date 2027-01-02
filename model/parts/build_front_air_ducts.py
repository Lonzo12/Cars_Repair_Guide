"""Original EXZ10 instrument register duct reconstruction (871273-D).
Open-ended lofts in the existing approximate dashboard datum. Interfaces
are based on previously built register collars, not measured factory CAD.
"""
from pathlib import Path
import math,json,bpy,bmesh
from mathutils import Vector,Matrix
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
src=(P/'build_instrument_panel.py').read_text().split('# Lower exterior edge')[0]
exec(src.replace("body-instrument-panel-","body-front-air-duct-"))
ductmat=mat('Dark molded polypropylene air duct',(.033,.037,.041),0,.79)
flangemat=mat('Satin duct reinforcement and interface collars',(.075,.081,.086),0,.66)
clipmat=mat('Black nylon split push retainer',(.028,.031,.034),0,.60)
D=json.loads((P/'dash_vent_positions.json').read_text());ports={p['id']:p for p in D['ports']}
assets={};instances=[];interfaces=[];mounts=[]
def V(p):return Vector(p)
def asset(n,objs,ref,ru,en,origin,group,ex):
 save(n,objs,origin);assets[n]=dict(ref=ref,ru=ru,en=en)
 if group:instances.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=ex))
def put(id,ref,p,r,ex):
 instances.append(dict(id=id,reuse=ref,p=[round((p[0]+CX)/1000,8),round(p[1]/1000,8),round(p[2]/1000,8)],r=r,group='hardware',ex=ex))
def add(i,n,p,r,group,ex):
 instances.append(dict(id=i,asset=n,p=[round((p[0]+CX)/1000,8),round(p[1]/1000,8),round(p[2]/1000,8)],r=r,group=group,ex=ex))
def ring(c,w,h,u=(1,0,0),v=(0,1,0),rad=5):
 c=V(c);u=V(u);v=V(v);return [tuple(c+x*u+y*v) for x,y in rr(0,0,w,h,min(rad,h/5,w/5))]
def reg_ring(id,outer=True,gap=1.1):
 p=ports[id];x,s=p['x'],p['s'];w=p['backw']+(6 if outer else 0);h=p['backh']+(6 if outer else 0)
 return [point(a,b,-p['depth']-gap) for a,b in rr(x,s,w,h,min(5,h/5))]
def mean(Q):return tuple(sum(q[i] for q in Q)/len(Q) for i in range(3))
def append_loft(v,f,rings):
 a=len(v);N=len(rings[0]);assert all(len(r)==N for r in rings)
 for r in rings:v.extend(r)
 for k in range(len(rings)-1):
  for j in range(N):l=(j+1)%N;f.append((a+k*N+j,a+k*N+l,a+(k+1)*N+l,a+(k+1)*N+j))
def join_ring(v,f,a,b):
 # End seal; weld shared ring positions afterward.
 append_loft(v,f,[a,b])
def mesh_weld(n,v,f,m,sm=True):
 q=mesh(n,v,f,m,sm);bm=bmesh.new();bm.from_mesh(q.data)
 bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-7)
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(q.data);bm.free();return q
def hollow(n,outer,inner,m=ductmat):
 v=[];f=[];append_loft(v,f,outer);append_loft(v,f,inner[::-1]);join_ring(v,f,outer[0],inner[0]);join_ring(v,f,outer[-1],inner[-1]);return mesh_weld(n,v,f,m)
def patch(v,f,outer,holes,z):
 # Exact triangulated planar junction with the two open ports. Ring
 # coordinates are shared with the connected outer/inner lofts.
 loops=[outer]+holes;pts=[];edges=[];faces=[]
 for r in loops:
  a=len(pts);pts.extend(r);edges.extend((a+j,a+(j+1)%len(r)) for j in range(len(r)));faces.append(list(range(a,a+len(r))))
 U,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,1e-6,True)
 fs=[tuple(q) for q,ids in zip(F,of) if len(q)==3 and 0 in ids and len(ids)==1]
 off=len(v);v.extend((p.x,p.y,z) for p in U);f.extend(tuple(off+i for i in q) for q in fs)
def tab(name,x,y,z,ref,axis='Y'):
 q=box(name,(x,y,z),(13,2.3,13),flangemat,1.1)
 rad=3.55 if ref=='clip' else 2.8
 cut(q,cyl('_actual_tab_hole',rad,9,(x,y,z),steel,'Y',48))
 mounts.append(dict(name=name,p=[x,y,z],r=rad,ref=ref))
 if ref!='clip':put(name+'-screw',ref,(x,y+1.4,z),[0,0,0],[0,.075,.02])
 return q
# Center one-piece Y manifold. Two rear outlets connect to the broad
# plenum by welded perforated planes, with a single downward inlet.
# The two terminal rings use the exact existing socket contour.
v=[];f=[]
cz=-847.0;ci=cz+2.1
outer2=rr(0,635,250,46,8);inner2=rr(0,633,239,40,7)
oh=[];ih=[]
for k,x in [('center-lh',-64.5),('center-rh',64.5)]:
 o0=reg_ring(k,True);i0=reg_ring(k,False)
 o2=rr(x,638,104,34,5);i2=rr(x,636.5,100,30,5)
 oh.append(o2);ih.append(i2)
 oa=[(a,b,cz) for a,b in o2];ia=[(a,b,ci) for a,b in i2]
 c0=V(mean(o0));sg=-1 if x<0 else 1
 # blend the curved face ring into the planar plenum station
 om=ring((sg*67.5,650,-861),108,36,(1,0,0),(0,1,0),5)
 im=ring((sg*67.5,651,-861),96,24,(1,0,0),(0,1,0),5)
 append_loft(v,f,[o0,om,oa]);append_loft(v,f,[ia,im,i0]);join_ring(v,f,o0,i0)
 interfaces.append(dict(id=k,center=mean(i0),direction=[float(q) for q in -normal(ports[k]['x'],ports[k]['s'])],kind='register'))
patch(v,f,outer2,oh,cz);patch(v,f,inner2,ih,ci)
# Continuous tapered common leg bending downward, with genuine open inlet.
out=[[(a,b,cz) for a,b in outer2],
 ring((0,623,-835),226,42,(1,0,0),(0,1,0),8),
 ring((0,605,-824),181,36,(1,0,0),(0,1,0),7),
 ring((0,581,-811),144,32,(1,0,0),(0,1,0),6)]
inn=[[(a,b,ci) for a,b in inner2],
 ring((0,623,-835),222,38,(1,0,0),(0,1,0),7),
 ring((0,605,-824),177,32,(1,0,0),(0,1,0),6),
 ring((0,581,-811),139.6,27.6,(1,0,0),(0,1,0),5)]
append_loft(v,f,out);append_loft(v,f,inn[::-1]);join_ring(v,f,out[-1],inn[-1])
main=mesh_weld('duct.center.one_piece_Y_open_manifold',v,f,ductmat)
# Two separate molded piercing ears, no actual OEM coordinates claimed.
obs=[main,tab('center_mount_lh',-132,635,-843,'93567-55016'),tab('center_mount_rh',132,635,-843,'93567-55016')]
interfaces.append(dict(id='center-inlet',center=mean(inn[-1]),direction=[0,0,1],kind='inlet'))
asset('center',obs,'55835-46010','Центральный воздуховод: два выхода и общий открытый вход','Center heater to register duct',(0,635,-843),'center',[0,-.13,.11])
# Transported cross-sections along gentle 3D elbows. Each station gives
# center, outer width and height, with reference up projected on tangent.
def transported(centers,widths,heights,n=None,up=(0,1,0)):
 outer=[];inner=[]
 for j,c in enumerate(centers):
  assert widths[j]>6 and heights[j]>6
  t=(V(centers[min(j+1,len(centers)-1)])-V(centers[max(j-1,0)])).normalized()
  v=(V(up)-t*V(up).dot(t)).normalized();u=v.cross(t).normalized()
  outer.append(ring(c,widths[j],heights[j],u,v,6));inner.append(ring(c,widths[j]-4.4,heights[j]-4.4,u,v,5))
 return outer,inner
# RH adaptor: starting collar and compact rounded elbow dropping from
# the dashboard register below the steel reinforcement. Joint plane is
# separately continuous with the long RH duct.
right_centers=[(640,675,-836),(638,661,-830),(632,636,-824),(615,614,-818),(598,600,-812)]
right_w=[34,32,30,29,29];right_h=[31,29,27,27,27]
o=[ring(c,w,h) for c,w,h in zip(right_centers,right_w,right_h)]
i=[ring(c,w-4.4,h-4.4) for c,w,h in zip(right_centers,right_w,right_h)]
o.insert(0,reg_ring('rh'));i.insert(0,reg_ring('rh',False))
right_adapter=hollow('duct.rh-adaptor.open_stepped_elbow',o,i)
a_in=tuple(mean(i[-1]));interfaces.append(dict(id='rh-register',center=mean(i[0]),direction=list(-normal(ports['rh']['x'],ports['rh']['s'])),kind='register'))
interfaces.append(dict(id='rh-adaptor-joint',center=a_in,direction=[-17,-14,6],kind='joint'))
# Short moulded mounting bridge reaches the approximate elbow flank;
# slight model seams separate the closed objects for BVH checks.
vv=[(x,y+dy,z+dz) for x,y,z in [(647.3,614,-818),(643.6,616.25,-820.8)] for dy,dz in [(-.85,-1.7),(-.85,1.7),(.85,1.7),(.85,-1.7)]]
ff=[(0,3,2,1),(4,5,6,7)]+[(j,(j+1)%4,(j+1)%4+4,j+4) for j in range(4)]
bridge=mesh('rh_adaptor_mount_extension',vv,ff,flangemat)
obs=[right_adapter,tab('rh_adaptor_mount',654,614,-818,'93568-15014'),bridge]
asset('rh-adaptor',obs,'55843-46010','Правый переходник воздуховода к водительскому дефлектору','Heater to register duct No.1, RH adaptor',(615,635,-820),'right',[.13,.07,.05])
# RH long branch: from above joint inward along the lower edge of the
# reinforcement toward the still-unmodeled 87220 distributor.
# Shift the exact final joint ring 1.4 mm along its tangent, preserving its shape.
o0=[(x,y,z+1.2) for x,y,z in o[-1]];i0=[(x,y,z+1.2) for x,y,z in i[-1]]
cen=[(587,602,-804),(570,605,-798),(545,607,-797),(515,609,-797),(466,611,-798),(396,611,-800),(328,608,-803),(265,602,-806),(234,597,-808),(220,596,-808)]
ww=[30,31,33,34,36,39,42,45,46,48];hh=[27,27,28,28,29,30,30,31,32,34]
angles=[30,55,87,90,90,90,90,90,90,90]
ro=[];ri=[]
for c,w,h,a in zip(cen,ww,hh,angles):
 a=math.radians(a);u=(math.cos(a),0,math.sin(a))
 ro.append(ring(c,w,h,u,(0,1,0),5));ri.append(ring(c,w-4.4,h-4.4,u,(0,1,0),5))
ro.insert(0,o0);ri.insert(0,i0)
right=hollow('duct.rh-long.open_formed_branch',ro,ri)
# A flat clip ear placed just outside the adaptor coupling. The push clip
# is an independent original geometry based on the exact black OEM photo.
cliptab=tab('rh_joint_clip_ear',579,602,-774,'clip')
interfaces.append(dict(id='rh-long-inlet',center=mean(ri[-1]),direction=[-1,0,0],kind='inlet'))
asset('rh-branch',[right,cliptab],'55844-46010','Длинный правый воздуховод от распределителя (до 04.2002)','Heater to register duct No.2, RH branch',(398,607,-810),'right',[.10,-.07,.14])
# LH long branch traverses the passenger side behind the trim, shallow
# near the metal beam, then turns down beside the future distributor.
# The initial broad curved collar is directly derived from the last vent.
# Shallow first planar transition, then a long lateral run. At the
# downward end use a stable lateral cross-section direction so the tube
# cannot twist at a near-vertical bend.
lo=[reg_ring('lh')];li=[reg_ring('lh',False)]
for c,w,h,a in [((-595,691,-835),85,21,0),((-590,703,-824),52,22,0),((-575,712,-813),27,22,0),((-550,714,-805),27,24,-45),((-522,714,-803),26,25,-85)]:
 a=math.radians(a);u=(math.cos(a),0,math.sin(a));lo.append(ring(c,w,h,u,(0,1,0),5));li.append(ring(c,w-4.4,h-4.4,u,(0,1,0),5))
left_centers=[(-490,713,-805),(-450,712,-805),(-400,711,-805),(-330,710,-805),(-260,708,-805),(-218,704,-805),(-183,696,-806),(-164,676,-807),(-157,650,-807),(-156,625,-807),(-156,604,-808),(-156,590,-809)]
lw=[26,27,28,28,28,30,30,32,34,36,40,43];lh=[25,25,25,25,25,26,26,27,28,29,30,31]
for j,c in enumerate(left_centers):
 prev=(-522,714,-803) if j==0 else left_centers[j-1];nx=left_centers[min(j+1,len(left_centers)-1)]
 t=(V(nx)-V(prev)).normalized();base=Vector((0,0,-1));u=(base-t*base.dot(t)).normalized();v=t.cross(u).normalized()
 lo.append(ring(c,lw[j],lh[j],u,v,5));li.append(ring(c,lw[j]-4.4,lh[j]-4.4,u,v,5))
left=hollow('duct.lh-long.open_bent_branch',lo,li)
# Three screw ears on the long branch, visible actual openings, adapted
# to the educational position without claiming OEM fastener engagement.
ltabs=[tab('lh_mount_outer',-512,712,-826,'93568-15014'),tab('lh_mount_mid',-392,711,-827,'93568-15014'),tab('lh_mount_inner',-258,708,-827,'93568-15014')]
interfaces.append(dict(id='lh-register',center=mean(li[0]),direction=list(-normal(ports['lh']['x'],ports['lh']['s'])),kind='register'))
interfaces.append(dict(id='lh-long-inlet',center=mean(li[-1]),direction=[0,-1,0],kind='inlet'))
asset('lh-branch',[left,*ltabs],'55845-46010','Длинный левый воздуховод пассажирской стороны','Heater to register duct No.3, LH branch',(-390,687,-844),'left',[-.12,-.04,.13])
# Black nylon 90467-07041-C0 split push clip, two distinct components.
# Photo shows flange, expanding split legs, and protruding top pin.
def lathe(n,prof,m,N=64,arc=360,start=0):
 vv=[];loops=[]
 for r,y in prof:
  if r==0:loops.append([len(vv)]);vv.append((0,y,0))
  else:
   ll=[]
   for j in range(N+(arc<360)):
    a=math.radians(start+arc*j/N);ll.append(len(vv));vv.append((r*math.cos(a),y,r*math.sin(a)))
   loops.append(ll)
 ff=[];closed=all(len(q)>1 for q in loops)
 pairs=list(zip(loops,loops[1:]))+([(loops[-1],loops[0])] if closed else [])
 for a,b in pairs:
  for j in range(N):
   k=(j+1)%len(a) if len(a)>1 else 0;l=(j+1)%len(b) if len(b)>1 else 0
   if len(a)==1:ff.append((a[0],b[l],b[j]))
   elif len(b)==1:ff.append((a[j],a[k],b[0]))
   else:ff.append((a[j],a[k],b[l],b[j]))
 if arc<360:
  assert closed
  ff.extend([tuple(t[0] for t in loops),tuple(t[-1] for t in loops[::-1])])
 return mesh(n,vv,ff,m,True)
flange=lathe('duct_clip.true_annular_flange',[(2.05,0),(7.2,0),(7.5,.55),(7.1,1.5),(2.1,1.5)],clipmat)
legs=[lathe('duct_clip.split_tapered_expansion_leg_'+str(k),[(2.1,-.2),(3.0,-.2),(3.25,-4),(3.0,-7),(1.65,-11.5),(.95,-11.5),(1.25,-7),(1.85,-3),(1.85,-.2)],clipmat,32,82,k*90+4) for k in range(4)]
asset('clip-body',[flange,*legs],'90467-07041-C0','Чёрная разжимная клипса стыка воздуховодов (корпус)','Duct joint push retainer body portion',(0,0,0),None,[0,0,0])
pin=lathe('duct_clip.separate_round_push_pin',[(0,-6),(1.0,-6),(1.65,-3),(1.75,2.1),(3.7,2.2),(3.9,3),(3.4,4.5),(0,4.5)],clipmat)
asset('clip-pin',[pin],None,'Нажимной штифт разжимной клипсы','Duct joint clip push pin, internal component',(0,0,0),None,[0,0,0])
add('clip-body','clip-body',(579,603.4,-774),[0,0,0],'hardware',[0,.06,.06])
add('clip-pin','clip-pin',(579,603.4,-774),[0,0,0],'hardware',[0,.085,.06])
(P/'front_air_duct_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,interfaces=interfaces,mounts=mounts),ensure_ascii=False,indent=2)+'\n')
print('FRONT_AIR_DUCTS',len(assets),len(instances))
