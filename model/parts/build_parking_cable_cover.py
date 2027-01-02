"""Original static visualization of EPC 580379A plastic cover, cap and clip.
Approximate fit to B154's virtual carpet relief, not exact factory geometry.
"""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
i=instances['body-front-floor-carpet/front-floor-carpet-pile']
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(ROOT/parts[i['partId']]['asset']))
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
T=C@Matrix.Translation(Vector(i['position']))@C.inverted();trees=[]
for o in bpy.context.scene.objects:
 if o.type=='MESH':
  w=T@o.matrix_world;trees.append(BVHTree.FromPolygons([w@v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]))
def height(x,z):
 vals=[l.z*1000 for t in trees if (l:=t.ray_cast(Vector(((x-103.45)*.001,-z*.001,.32)),Vector((0,0,-1)),.25)[0]) is not None]
 return max(vals,default=152)
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-parking-cable-cover-'+name+'.glb'"))
plastic=mat('Dark grey fine-grain molded trim',(.15,.16,.17),0,.68)
capmat=mat('Dark grey plastic removable cap',(.18,.19,.20),0,.61)
clipmat=mat('Dark grey nylon push retainer',(.09,.095,.10),0,.72)
def rr(x,z,w,d,r,N=12):
 return [(x+sx*(w/2-r)+r*math.cos(math.radians(k*90)+j*math.pi/(2*N)),z+sz*(d/2-r)+r*math.sin(math.radians(k*90)+j*math.pi/(2*N))) for k,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))) for j in range(N+1)]
def circle(x,z,r,N=52):return [(x+r*math.cos(k*2*math.pi/N),z+r*math.sin(k*2*math.pi/N)) for k in range(N)]
x,z=360,-1020
# Near the larger previously modeled rectangular mount relief. Actual cable
# penetration farther forward remains unchanged. Top slopes gently forward.
def roof(x,z):return 203-.15*(z+1020)+1.2*math.cos((x-360)*math.pi/105)
outer=rr(x,z,106,138,15);inside=rr(x,z,101,133,13);topouter=rr(x,z,94,121,13);topinner=rr(x,z,89,116,11)
cap_x,cap_z=360,-991;clip_x,clip_z=360,-1058
holes=[rr(cap_x,cap_z,38,32,6),circle(clip_x,clip_z,4.4)]
rim=[max(height(*p),height(*q))+2.3 for p,q in zip(outer,inside)]
verts=[];faces=[]
def ring(loop,ys):
 ids=list(range(len(verts),len(verts)+len(loop)));verts.extend((a,b,c) for (a,c),b in zip(loop,ys));return ids
def stitch(a,b):
 assert len(a)==len(b)
 for i in range(len(a)):
  j=(i+1)%len(a);faces.append((a[i],a[j],b[j],b[i]))
def lid(loop,dy):
 loops=[loop]+holes;pts=[];edges=[];fs=[]
 for l in loops:
  k=len(pts);pts.extend(l);edges.extend((k+i,k+(i+1)%len(l)) for i in range(len(l)));fs.append(list(range(k,k+len(l))))
 def inside(p,L):
  x,z=p;return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(L,L[1:]+L[:1]))%2==1
 def dist(p,L):
  p=Vector(p);ds=[]
  for a,b in zip(L,L[1:]+L[:1]):
   a,b=Vector(a),Vector(b);v=b-a;ds.append((p-(a+max(0,min(1,(p-a).dot(v)/v.length_squared))*v)).length)
  return min(ds)
 for a in range(310,411,4):
  for c in range(-1083,-955,4):
   q=(a+.14,c+.21)
   if inside(q,loop) and not any(inside(q,h) for h in holes) and all(dist(q,L)>1.2 for L in loops):pts.append(q)
 V,E,F,orig,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,fs,1,.00001,True)
 f=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1]
 base=len(verts);verts.extend((a,roof(a,c)+dy,c) for a,c in V);faces.extend(tuple(base+k for k in q) for q in f)
 lookup={n:base+k for k,ns in enumerate(orig) for n in ns};return [[lookup[k] for k in q] for q in fs]
A=lid(topouter,0);Btop=lid(topinner,-2.3)
lo=ring(outer,rim);li=ring(inside,rim)
# Rounded lower lip, gradual taper, closed material shell, open cavity.
stitch(A[0],lo);stitch(lo,li);stitch(li,Btop[0])
for a,b in zip(A[1:],Btop[1:]):stitch(a,b)
o=mesh('cover.hollow_tapered_shell_with_two_true_apertures',verts,faces,plastic,True)
# Cap with integral downward locator, continuous closed bevel profile.
def volume(n,loops,ys,m):
 v=[];f=[];N=len(loops[0])
 for loop,y in zip(loops,ys):v.extend((a,y(a,c),c) for a,c in loop)
 for s in range(len(loops)-1):
  for k in range(N):j=(k+1)%N;f.append((s*N+k,s*N+j,(s+1)*N+j,(s+1)*N+k))
 f.extend([tuple(reversed(range(N))),tuple(range((len(loops)-1)*N,len(loops)*N))])
 return mesh(n,v,f,m,True)
def lev(d):return lambda a,c:roof(a,c)+d
cap=volume('cap.integral_stepped_locator_and_rounded_flange',[rr(cap_x,cap_z,35.5,29.5,5.1),rr(cap_x,cap_z,35.5,29.5,5.1),rr(cap_x,cap_z,43,37,7),rr(cap_x,cap_z,43,37,7),rr(cap_x,cap_z,40,34,6.5)],[lev(-6.8),lev(.55),lev(.85),lev(2.45),lev(3.75)],capmat)
# Separate illustrative ribbed polymer clip; single closed lathed mesh.
clip=volume('clip.round_head_and_tapered_retention_stem',[circle(clip_x,clip_z,r) for r,d in [(1.5,-16),(3.1,-13.8),(3.3,-11),(3.9,-10.4),(3.1,-8.4),(3.95,-7.5),(3.2,-5.7),(3.95,-4.8),(3.3,-3.0),(3.6,.55),(7.5,.85),(7.5,2.2),(6.4,3.2)]],[lev(d) for r,d in [(1.5,-16),(3.1,-13.8),(3.3,-11),(3.9,-10.4),(3.1,-8.4),(3.95,-7.5),(3.2,-5.7),(3.95,-4.8),(3.3,-3.0),(3.6,.55),(7.5,.85),(7.5,2.2),(6.4,3.2)]],clipmat)
assets={};inst=[]
for name,obj,ru,en,ref,group,ex in [
 ('shell',o,'Кожух троса стояночного тормоза','Parking brake cable cover','58269-46010-B2 (замена 58269-46020-B1)','shell',[0,.10,0]),
 ('cap',cap,'Заглушка сервисного отверстия кожуха','Parking brake hole cover','58941-46010-B2','hardware',[.04,.18,0]),
 ('clip',clip,'Клипса кожуха троса стояночного тормоза','Parking brake cable cover clip','90467-08144-B3 · вариант отделки, уточнить по VIN','hardware',[-.04,.22,0])]:
 origin=(x,203,z);save(name,[obj],origin=origin);assets[name]=dict(ru=ru,en=en,ref=ref);inst.append(dict(id=name,asset=name,p=positions[name],r=[0,0,0],group=group,ex=ex))
(P/'parking_cable_cover_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,datum=dict(origin=[x,203,z],cap=[cap_x,cap_z],clip=[clip_x,clip_z],rimMin=min(rim),rimMax=max(rim),mountRelief=[360,-1020,90,118],cablePassage=[408,-848,66,77])),ensure_ascii=False,indent=2)+'\n')
print('PARKING_CABLE_COVER',len(assets),len(inst),'rim',min(rim),max(rim))
