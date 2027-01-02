"""Original EXZ10 SEPA Type F molded front carpet and illustrative backing.
Visual-only geometry derived from this repository's reconstructed floor.
Factory dimensions, composition, retaining holes and fit are not measured.
"""
from pathlib import Path
import bpy,bmesh,json,math,random
from collections import Counter
from mathutils import Vector,Matrix
from mathutils.geometry import delaunay_2d_cdt
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
# Load only existing floor supports, using raw common coordinates.
ROOT=P.parent.parent
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
support_ids=['front-pan','front-side-rh','front-side-lh','front-rear-panel','front-rear-side-rh','front-rear-side-lh','center-pan','center-side-rh','center-side-lh','front-cross-one','front-cross-two','front-cross-three','front-seat-outside-bracket-rh','front-seat-outside-bracket-lh','center-floor-reinforcement-rh','center-floor-reinforcement-lh','rear-seat-mount-reinforcement','seat-belt-reinforcement','parking-brake-mount-plate','parking-brake-base-reinforcement','rear-seat-hinge-bracket-one','rear-seat-hinge-bracket-two','drain-plug-30-1','drain-plug-30-2','hole-plug-18-1','hole-plug-18-2','hole-plug-16-1','hole-plug-16-2','drain-plug-24-1','drain-plug-24-2']
trees=[]
for uid in support_ids:
 i=instances['body-floor/'+uid];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(ROOT/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  if v and f:trees.append(BVHTree.FromPolygons(v,f))
def height(x,z):
 p=Vector(((x-103.45)*.001,-z*.001,.31));ys=[]
 for t in trees:
  loc,_,_,_=t.ray_cast(p,Vector((0,0,-1)),.24)
  if loc is not None:ys.append(loc.z*1000)
 return max(ys,default=110.)
# The original floor is irregular and includes narrow transitions and ribs.
# Use a soft sloped envelope of sampled support height, rather than
# replicate metal surface directly through the textile.
x0=-665;z0=-2005;dx=6;nx=223;nz=225
base=[[height(x0+dx*i,z0+dx*j) for i in range(nx)] for j in range(nz)]
# Slope-limited envelope prevents slivers at crossmember/threshold steps.
neigh=[(i,j,.45*dx*math.hypot(i,j)) for i in range(-5,6) for j in range(-5,6) if i*i+j*j<=25]
env=[[max(base[min(nz-1,max(0,j+b))][min(nx-1,max(0,i+a))]-pen for a,b,pen in neigh) for i in range(nx)] for j in range(nz)]
def surface(x,z):
 u=min(nx-1.001,max(0,(x-x0)/dx));v=min(nz-1.001,max(0,(z-z0)/dx));i=int(u);j=int(v);p=u-i;q=v-j
 return (env[j][i]*(1-p)+env[j][i+1]*p)*(1-q)+(env[j+1][i]*(1-p)+env[j+1][i+1]*p)*q
# Fresh generator helpers, preserving the previously established body datum.
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-front-floor-carpet-'+name+'.glb'"))
h=(P/'build_front_seat_cushions.py').read_text()
exec(h[h.index('def rounded_rect('):h.index('# Actual through-apertures')])
h=(P/'build_front_belt_buckles.py').read_text()
exec(h[h.index('def roundcorners('):h.index('# The metal eye')])
h=(P/'build_front_belt_webbing.py').read_text();exec(h[h.index('def distance('):h.index('def dense_panel(')])
# Outline follows the cabin sill and toe board, including a stepped
# driver-end relief around the already modeled pedals; rear seat receiver
# relief is built in. Not a factory pattern.
L=roundcorners([(-620,-1957),(-380,-1977),(-347,-1977),(-347,-1907),(-292,-1907),(-292,-1977),(292,-1977),(292,-1907),(347,-1907),(347,-1977),(380,-1977),(620,-1957),(630,-1590),(628,-1480),(629,-1000),(615,-838),(572,-835),(440,-835),(440,-802),(375,-802),(332,-811),(300,-775),(112,-755),(-100,-742),(-520,-742),(-620,-786)],.12,5)
# Open mount clearances, not true Toyota placement/dimensions. The floor
# and all old seat hardware are kept intact.
H=[];holes=[]
def add(x,z,w,d,r,kind):
 H.append(rounded_rect(x,z,w,d,r,N=7));holes.append(dict(center=[x,z],size=[w,d],kind=kind))
for sg in (-1,1):
 for x,z,w,d in [(235,-1115,68,92),(235,-1450,68,108),(522,-1115,72,94),(561,-1440,116,118)]:
  add(sg*x,z,w,d,8,'seat mounting relief')
 for x,z,w,d in [(130,-1855,78,82)]:
  add(sg*x,z,w,d,8,'rear hinge bracket relief')
add(408,-848,66,77,10,'parking brake cable passage')
# Actual opening at parking cable/mount plate; top cover follows in B155.
add(360,-1020,90,118,12,'parking brake mount relief')
# Local visual aperture for catalogued carpet clip 90467-06016-C0. Exact position not measured.
add(45,-1935,8.0,8.0,3.9,'illustrative rear carpet clip aperture')
# Narrow peripheral underside edges and open holes are true geometry.
def ccw(loop):
 return loop if sum(a*d-b*c for (a,b),(c,d) in zip(loop,loop[1:]+loop[:1]))>0 else loop[::-1]
def densify(loop):
 result=[]
 for a,b in zip(loop,loop[1:]+loop[:1]):
  n=max(1,math.ceil(math.dist(a,b)/7.5));result.extend(tuple(a[k]+(b[k]-a[k])*i/n for k in (0,1)) for i in range(n))
 return result
loops=[densify(ccw(L))]+[densify(ccw(x)) for x in H];pts=[];edges=[];faces=[]
for loop in loops:
 k=len(pts);pts.extend(loop);edges.extend((k+i,k+(i+1)%len(loop)) for i in range(len(loop)));faces.append(list(range(k,k+len(loop))))
def inside(p,L):
 x,z=p;return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(L,L[1:]+L[:1]))%2==1
# 9 mm interior mesh spacing, denser edges; deterministic triangulation.
for x in range(-630,631,9):
 for z in range(-1980,-735,9):
  p=(x+.13,z+.17)
  if inside(p,loops[0]) and not any(inside(p,h) for h in loops[1:]) and all(distance(p,h)>2.0 for h in loops):pts.append(p)
V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
F=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1]
used=sorted(set(k for f in F for k in f));mp={k:i for i,k in enumerate(used)};V=[tuple(V[k]) for k in used];F=[tuple(mp[k] for k in f) for f in F];N=len(V)
# For geometry clearance, include true support height at each sample in
# addition to the interpolated envelope. Interior felt lower surface is
# offset from the visual floor; textile top is a separate closed layer.
# Narrow upright flange edges can lie between the sampled grid columns.
# Explicit local envelope bounds derive from the corresponding virtual
# support geometry and bridge those flanges without piercing the textile.
relief=[(-565,-475,-1771,-1629,180),(475,565,-1771,-1629,180),
        (-39,39,-1368,-1272,172),(328,392,-1184,-1096,187),
        (-619,-561,-1438,-1352,171),(561,619,-1438,-1352,171)]
def flange(x,z):
 return max(h-.54*math.hypot(max(a-x,0,x-b),max(c-z,0,z-d)) for a,b,c,d,h in relief)
Y=[max(surface(x,z)+5.8,height(x,z)+5.8,flange(x,z)) for x,z in V]
boundary=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
cloth=mat('Dark graphite grey molded pile carpet',(.18,.19,.20),.0,.96)
felt=mat('Mottled blue-grey pressed fibre underlay',(.20,.25,.27),0,.98)
edge=mat('Dark textile binding edge',(.085,.09,.095),0,.94)
def texture(m,n,seed,grey):
 img=bpy.data.images.new(n,64,64,alpha=True);rng=random.Random(seed);px=[]
 for j in range(64):
  for i in range(64):
   a=grey+.028*(1 if (i%4<2)==(j%4<2) else -1)+rng.uniform(-.022,.022)+.01*math.sin(2*pi*(i+2*j)/9)
   px.extend((a*.83+rng.uniform(-.015,.015),a,a*1.09,1) if seed==155 else (a*.96,a,a*1.02,1))
 img.pixels.foreach_set(px);img.pack();node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=img;node.extension='REPEAT';m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
texture(cloth,'Original charcoal carpet fibre repeat',154,.305);texture(felt,'Original mottled blue-grey pressed felt repeat',155,.46)
assets={};inst=[]
origin=(0,155,-1350)
def layer(name,lo,hi,m,ru,en,ref,faces,group,ex):
 ids=sorted(set(k for f in faces for k in f));index={k:i for i,k in enumerate(ids)};nn=len(ids)
 faces=[tuple(index[k] for k in f) for f in faces]
 bd=Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]))
 coords=[(V[k][0],Y[k]+d,V[k][1]) for d in (lo,hi) for k in ids]
 fs=faces+[tuple(nn+k for k in reversed(f)) for f in faces];fs.extend((a,b,b+nn,a+nn) for (a,b),n in bd.items() if n==1)
 o=mesh(name+'.closed_contoured_visual_layer',coords,fs,m,True);o.data.materials.append(edge)
 uv=o.data.uv_layers.new(name='Original textile repeat')
 for face in o.data.polygons:
  if face.index>=2*len(faces):face.material_index=1;face.use_smooth=False
  for k in face.loop_indices:
   v=o.data.vertices[o.data.loops[k].vertex_index].co;uv.data[k].uv=(v.x/.018,-v.y/.018)
 save(name,[o],origin=origin);assets[name]=dict(ru=ru,en=en,ref=ref);inst.append(dict(id=name,asset=name,p=[(origin[0]+CX)*.001,origin[1]*.001,origin[2]*.001],r=[0,0,0],group=group,ex=ex))
# Removed OEM carpet photos show separate blue-grey pressed-fibre areas
# bonded beneath the continuous grey carpet. Three educational pad areas
# use exactly the same sampled surface triangulation as the carpet, and
# are inset around edges and clearance holes (not asserted factory seams).
margin=[min(distance(p,h) for h in [L,*H])>9.5 for p in V]
def pad_faces(kind):
 def pred(k):
  x,z=V[k]
  if not margin[k] or not -1935<z<-785:return False
  if kind=='center':return -107<x<107
  if kind=='rh':return 143<x<605
  return -605<x<-143
 faces=[f for f in F if all(pred(k) for k in f)]
 # Retain coherent, edge-connected region; remove microscopic isolated
 # edge scraps generated by the sampled boundary around a hole.
 ed={}
 for i,f in enumerate(faces):
  for a,b in zip(f,f[1:]+f[:1]):ed.setdefault(tuple(sorted((a,b))),[]).append(i)
 adj=[set() for _ in faces]
 for ids in ed.values():
  if len(ids)==2:a,b=ids;adj[a].add(b);adj[b].add(a)
 remaining=set(range(len(faces)));components=[]
 while remaining:
  q=[remaining.pop()];component=[]
  while q:
   a=q.pop();component.append(a)
   for b in adj[a]&remaining:remaining.remove(b);q.append(b)
  components.append(component)
 biggest=max(components,key=len);out=[faces[i] for i in biggest]
 # All boundary vertices must have exactly two boundary edges.
 for _ in range(20):
  bd=Counter(tuple(sorted((a,b))) for f in out for a,b in zip(f,f[1:]+f[:1]));deg=Counter(k for e,n in bd.items() if n==1 for k in e)
  bad=[k for k,n in deg.items() if n!=2]
  if not bad:break
  for k in bad:
   candidates=[f for f in out if k in f]
   if candidates:
    # Remove an isolated corner wedge and re-evaluate topology.
    cand=min(candidates,key=lambda f:sum(1 for a,b in zip(f,f[1:]+f[:1]) if bd[tuple(sorted((a,b)))]==2))
    out.remove(cand)
 assert out
 return out
for n,ru,en,ex in [('rh','Правый волокнистый подслой переднего ковра (схема)','Illustrative right pressed-fibre backing pad',[.11,.085,0]),('lh','Левый волокнистый подслой переднего ковра (схема)','Illustrative left pressed-fibre backing pad',[-.11,.085,0]),('center','Центральный волокнистый подслой переднего ковра (схема)','Illustrative center pressed-fibre backing pad',[0,.065,0])]:
 layer('felt-'+n,0.,4.2,felt,ru,en,'Внутренний слой 58510-46011-B1; точные материал и границы не подтверждены',pad_faces(n),'felt',ex)
layer('pile',4.4,7.5,cloth,'Передний формованный тёмно-серый ковёр салона Toyota Raum','Front molded dark grey cabin carpet','58510-46011-B1 · передний ковёр в сборе',F,'pile',[0,.26,0])
(P/'front_floor_carpet_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,datum={'origin':origin,'outline':L,'holes':holes,'supportIds':support_ids,'meshVertices':N,'thickness':[4.2,3.1]}),ensure_ascii=False,indent=2)+'\n')
print('FRONT_FLOOR_CARPET',len(assets),len(inst),'vertices per surface',N,'faces',len(F))
