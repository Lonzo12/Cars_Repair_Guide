"""Original EXZ10 manual HVAC air distribution housing (871273-D) and
rear fork 87215F. Six actual open interfaces join the prior educational
duct datum; no assertions about factory dimensions, flow or mechanisms.
"""
from pathlib import Path
import bpy,bmesh,math,json
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
src=(P/'build_front_air_ducts.py').read_text().split('# Center one-piece Y manifold')[0]
exec(src.replace('body-front-air-duct-','body-hvac-distributor-'))
# Use the exact prior ring-construction convention.
D=json.loads((P/'front_air_duct_positions.json').read_text())
assets={};instances=[];interfaces=[]
# A planar rectangular chamber face with actual cutout(s). Outer and
# inner faces are topologically joined to their necks at shared vertices.
def rect(a,b,c,d):return [(a,c),(b,c),(b,d),(a,d)]
def mapped(c,u,v,p):
 c,u,v=map(Vector,(c,u,v));return [tuple(c+x*u+y*v) for x,y in p]
def planar_patch(vs,fs,c,u,v,outer,holes):
 loops=[outer]+holes;pts=[];edges=[];faces=[]
 for r in loops:
  a=len(pts);pts.extend(r);edges.extend((a+j,a+(j+1)%len(r)) for j in range(len(r)));faces.append(list(range(a,a+len(r))))
 U,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,1e-6,True)
 tris=[tuple(q) for q,ids in zip(F,of) if len(q)==3 and 0 in ids and len(ids)==1]
 a=len(vs);vs.extend(mapped(c,u,v,[(p.x,p.y) for p in U]));fs.extend(tuple(a+i for i in q) for q in tris)
def r2(x,y,w,h):return rr(x,y,w,h,min(5,h/5,w/5))
def face(c,u,v,bounds,hole):
 outer=rect(*bounds);hole2=r2(*hole)
 planar_patch(VV,FF,c,u,v,outer,[hole2])
 return mapped(c,u,v,hole2)
def link(outer,inner):
 append_loft(VV,FF,outer);append_loft(VV,FF,inner[::-1]);join_ring(VV,FF,outer[-1],inner[-1])
def inlet_record(id,outer,inner,d,kind):
 interfaces.append(dict(id=id,center=mean(inner),direction=list(d),kind=kind,outer=outer,inner=inner))
# Manual / base SEPA uses 87220-16051 since 12/1997; automatic alternate
# 87220-46010 is not duplicated as an installed physical part.
# Overall chamber sits in the approximate gap between the two braces;
# its open branch ports extend to independently positioned prior ducts.
X0,X1=-54,112;Y0,Y1=520,566;Z0,Z1=-790,-738;t=2.2
VV=[];FF=[]
uX=(1,0,0);vY=(0,1,0);zP=(0,0,1);zM=(0,0,-1)
# Front/central outlet: broad rectangular connection on cabin-facing wall.
co=face((0,0,Z0),uX,vY,(X0,X1,Y0,Y1),(10,547,110,26))
ci=face((0,0,Z0+t),uX,vY,(X0+t,X1-t,Y0+t,Y1-t),(10,547,105.6,21.6))
# Left lateral wall with open outlet toward the long passenger duct.
lo=face((X0,0,0),zM,vY,(-Z1,-Z0,Y0,Y1),(776,543,25,26))
li=face((X0+t,0,0),zM,vY,(-Z1+t,-Z0-t,Y0+t,Y1-t),(776,543,20.6,21.6))
# Right lateral wall with open outlet toward the long driver duct.
ro=face((X1,0,0),zP,vY,(Z0,Z1,Y0,Y1),(-769,543,32,26))
ri=face((X1-t,0,0),zP,vY,(Z0+t,Z1-t,Y0+t,Y1-t),(-769,543,27.6,21.6))
# Upward opening seen in EPC/manual; no verified damper or evaporator
# details. Preserve separate interface for later upper duct geometry.
to=face((0,Y1,0),uX,zP,(X0,X1,Z0,Z1),(30,-765,96,30))
ti=face((0,Y1-t,0),uX,zP,(X0+t,X1-t,Z0+t,Z1-t),(30,-765,91.6,25.6))
# Lower outlet to rear-floor branch 87215F.
bo=face((0,Y0,0),uX,zP,(X0,X1,Z0,Z1),(30,-754,96,28))
bi=face((0,Y0+t,0),uX,zP,(X0+t,X1-t,Z0+t,Z1-t),(30,-754,91.6,23.6))
# Front-facing heater unit interface (toward firewall), actual large
# open window, heater assembly itself is a subsequent separate model.
ho=face((0,0,Z1),uX,vY,(X0,X1,Y0,Y1),(29,543,145,36))
hi=face((0,0,Z1-t),uX,vY,(X0+t,X1-t,Y0+t,Y1-t),(29,543,140.6,31.6))
# Exact last B166 center ring with 1.2 mm separated butt joint.
ce_o=ring((0,581,-809.8),144,32,uX,vY,6);ce_i=ring((0,581,-809.8),139.6,27.6,uX,vY,5)
cm_o=ring((10,563,-802),105,23,uX,vY,5);cm_i=ring((10,563,-802),100.6,18.6,uX,vY,5)
link([co,ring((10,547,-795),110,26,uX,vY,5),cm_o,ce_o],[ci,ring((10,547,-795),105.6,21.6,uX,vY,5),cm_i,ce_i]);inlet_record('center-register-connection',ce_o,ce_i,(0,0,-1),'duct')
# B166 terminal LH ring: reconstruct world basis from the final path
# tangent and the stable negative-Z guide used in build_front_air_ducts.
lt=Vector((0,-14,-1)).normalized();base=Vector((0,0,-1));lu=(base-lt*base.dot(lt)).normalized();lv=lt.cross(lu).normalized()
lc=Vector((-156,590,-809))+1.2*lt
le_o=ring(lc,43,31,lu,lv,5);le_i=ring(lc,38.6,26.6,lu,lv,5)
# Parallel X stations over the left-hand brace; early vertical bend
# transitions tangent frame gently from a downward outlet to horizontal.
L=[((-156,575,-809.5),42,33,zM,(1,0,0)),((-149,560,-812),35,29,zM,(.7071,.7071,0)),((-130,550,-816),29,26,zM,vY),((-100,543,-812),28,26,zM,vY),((-82,543,-799),27,26,zM,vY),((-62,543,-776),25,26,zM,vY)]
Lout=[ring(c,w,h,u,v,5) for c,w,h,u,v in L];Lin=[ring(c,w-(7.4 if j<2 else 4.4),h-(7.4 if j<2 else 4.4),u,v,5) for j,(c,w,h,u,v) in enumerate(L)]
link([lo,*reversed(Lout),le_o],[li,*reversed(Lin),le_i]);inlet_record('lh-register-connection',le_o,le_i,-lt,'duct')
# RH port uses matching width and height of the last prior RH long duct,
# bend runs to the cabin side of the beam/braces in the virtual datum.
re_o=ring((218.8,596,-808),48,34,zP,vY,5);re_i=ring((218.8,596,-808),43.6,29.6,zP,vY,5)
R=[((207,588,-821),36,30),((195,582,-824),35,30),((175,567,-824),35,30),((151,552,-815),35,29),((136,543,-796),33,27),((121,543,-769),32,26)]
Rout=[ring(c,w,h,zP,vY,5) for c,w,h in R];Rin=[ring(c,w-4.4,h-4.4,zP,vY,5) for c,w,h in R]
link([ro,*reversed(Rout),re_o],[ri,*reversed(Rin),re_i]);inlet_record('rh-register-connection',re_o,re_i,(1,0,0),'duct')
# Open upper and lower interface collars, with modest rolled outer lips.
te_o=ring((30,579,-765),100,34,uX,zP,5);te_i=ring((30,579,-765),91.6,25.6,uX,zP,5)
link([to,ring((30,575,-765),96,30,uX,zP,5),te_o],[ti,ring((30,575,-765),91.6,25.6,uX,zP,5),te_i])
inlet_record('upper-interface',te_o,te_i,(0,1,0),'future')
be_o=ring((30,508,-754),100,32,uX,zP,5);be_i=ring((30,508,-754),95.6,27.6,uX,zP,5)
link([bo,ring((30,512,-754),96,28,uX,zP,5),be_o],[bi,ring((30,512,-754),91.6,23.6,uX,zP,5),be_i])
inlet_record('rear-floor-joint',be_o,be_i,(0,-1,0),'joint')
he_o=ring((29,543,-731),147,38,uX,vY,5);he_i=ring((29,543,-731),140.6,31.6,uX,vY,5)
link([ho,ring((29,543,-735),145,36,uX,vY,5),he_o],[hi,ring((29,543,-735),140.6,31.6,uX,vY,5),he_i])
inlet_record('heater-interface',he_o,he_i,(0,0,1),'future')
q=mesh_weld('hvac.distributor.connected_six_port_hollow_case',VV,FF,ductmat)
asset('distributor',[q],'87220-16051','Распределитель воздуха отопителя: открытый корпус (ручное управление)','Air duct assembly, manual A/C',(30,543,-763),'distributor',[0,.10,.13])
# Rear-air fork 87215F, top mouth matches distributor lower rim exactly
# (tiny separation); two floor-facing outlets are left as future connections.
# Plane horizontal, one broad common tube, two necks, shared welded
# perforated outer and inner plates as in central B166 Y manifold.
VV=[];FF=[];ox=35;oz=-754
Ysplit=451.5;Yi=Ysplit+2.2
# Outer box-shaped transition, broad plate with two rounded rectangular
# hole boundaries; no duplicated closes/coplanar surfaces.
outer2=r2(ox,oz,132,34);inner2=r2(ox,oz,127.6,29.6)
oh=[];ih=[]
for side,x in [('lh',0),('rh',70)]:
 o2=r2(x,oz,48,27);i2=r2(x,oz,43.6,22.6);oh.append(o2);ih.append(i2)
 o0=mapped((0,Ysplit,0),uX,zP,o2);i0=mapped((0,Yi,0),uX,zP,i2)
 # Outlet end at a real open planar face, separate from future longitudinal ducts.
 xe=x+(-2 if side=='lh' else 2);o1=ring((xe,431,oz),46,29,uX,zP,5);i1=ring((xe,431,oz),41.6,24.6,uX,zP,5)
 link([o0,ring((x,440,oz),48,27,uX,zP,5),o1],[i0,ring((x,440,oz),43.6,22.6,uX,zP,5),i1])
 inlet_record('rear-'+side+'-outlet',o1,i1,(0,-1,0),'future')
planar_patch(VV,FF,(0,Ysplit,0),uX,zP,outer2,oh)
planar_patch(VV,FF,(0,Yi,0),uX,zP,inner2,ih)
# Main fork top is single mouth at the exact lower distributor interface,
# then widens under the dashboard. Consistent Y planes avoid self folding.
ft_o=ring((30,506.8,-754),100,32,uX,zP,5);ft_i=ring((30,506.8,-754),95.6,27.6,uX,zP,5)
outer=[mapped((0,Ysplit,0),uX,zP,outer2),ring((35,467,-754),126,34,uX,zP,5),ring((32,486,-754),109,32,uX,zP,5),ft_o]
inner=[mapped((0,Yi,0),uX,zP,inner2),ring((35,467,-754),121.6,29.6,uX,zP,5),ring((32,486,-754),104.6,27.6,uX,zP,5),ft_i]
link(outer,inner);inlet_record('rear-fork-top',ft_o,ft_i,(0,1,0),'joint')
q=mesh_weld('hvac.rear_floor_fork.one_piece_open_branch',VV,FF,ductmat)
asset('rear-fork',[q],'87215-46010','Разветвитель воздуховодов к задней части салона №3','Rear air duct No.3, open fork',(35,465,-754),'rear',[0,-.14,.10])
(P/'hvac_distributor_positions.json').write_text(json.dumps(dict(assets=assets,instances=instances,interfaces=interfaces),ensure_ascii=False,indent=2)+'\n')
print('HVAC_DISTRIBUTOR',len(assets),len(instances))
