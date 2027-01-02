"""Original standard-spare alternative floor pads and carpet clip.
EPC 640238-A lower illustration (standard spare), 580379-A clip.
No measured OEM proportions or confirmed standard-spare floor fit.
"""
from pathlib import Path
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
import bpy,bmesh,math,json,random
P=Path(__file__).resolve().parent
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-rear-floor-silencer-'+name+'.glb'"))
assets={};inst=[]
foam=mat('Grey pressed sound-damping material (estimated)',(.20,.21,.22),0,.97)
edge=mat('Dark cut fibre edge',(.105,.11,.115),0,.93)
board=mat('Charcoal textured spare deck board',(.15,.155,.16),0,.94)
clipmat=mat('Black moulded clip polymer',(.035,.037,.039),0,.73)
def tex(m,name,seed,level):
 img=bpy.data.images.new(name,64,64,alpha=True);rng=random.Random(seed);px=[]
 for j in range(64):
  for i in range(64):
   a=level+rng.uniform(-.04,.04)+.012*math.sin((i+j)*.8)
   px.extend((a*.96,a,a*1.03,1))
 img.pixels.foreach_set(px);img.pack()
 t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=img;t.extension='REPEAT'
 m.node_tree.links.new(t.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
tex(foam,'Original speckled fibre pad',159,.38);tex(board,'Original dark board fibre',160,.28)
def ccw(L):
 return L if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))>0 else L[::-1]
def roundcorners(L,r=8,steps=8):
 out=[]
 for i,p in enumerate(L):
  a,b,c=map(Vector,(L[i-1],p,L[(i+1)%len(L)]))
  l=b+(a-b)*min(.25,r/(a-b).length);q=b+(c-b)*min(.25,r/(c-b).length)
  out.extend(tuple((1-t)**2*l+2*(1-t)*t*b+t*t*q) for t in (k/steps for k in range(steps+1)))
 return ccw(out)
def inside(p,L):
 x,z=p;return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(L,L[1:]+L[:1]))%2==1
def distance(p,L):
 x,z=p;out=1e9
 for (a,b),(c,d) in zip(L,L[1:]+L[:1]):
  dx=c-a;dz=d-b;t=max(0,min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)));out=min(out,math.hypot(x-a-t*dx,z-b-t*dz))
 return out
def smooth(t):t=max(0,min(1,t));return t*t*(3-2*t)
def dense(L):
 q=[]
 for a,b in zip(L,L[1:]+L[:1]):
  n=max(1,math.ceil(math.dist(a,b)/9));q.extend(tuple(a[k]+(b[k]-a[k])*i/n for k in (0,1)) for i in range(n))
 return q
def solid(name,L,holes,bot,top,mat0):
 loops=[dense(L)]+holes;pts=[];edges=[];faces=[]
 for h in loops:
  k=len(pts);pts.extend(h);edges.extend((k+i,k+(i+1)%len(h)) for i in range(len(h)));faces.append(list(range(k,k+len(h))))
 for x in range(math.floor(min(p[0] for p in L)),math.ceil(max(p[0] for p in L)),7):
  for z in range(math.floor(min(p[1] for p in L)),math.ceil(max(p[1] for p in L)),7):
   p=(x+.173,z+.221)
   if inside(p,L) and not any(inside(p,h) for h in holes) and all(distance(p,h)>1.4 for h in loops):pts.append(p)
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
 fs=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1];used=sorted(set(i for f in fs for i in f));mp={k:i for i,k in enumerate(used)};V=[tuple(V[k]) for k in used];fs=[tuple(mp[k] for k in f) for f in fs];N=len(V)
 v=[(x,bot(x,z),z) for x,z in V]+[(x,top(x,z),z) for x,z in V]
 bd=Counter(tuple(sorted((a,b))) for f in fs for a,b in zip(f,f[1:]+f[:1]))
 o=mesh(name,v,fs+[tuple(N+k for k in reversed(f)) for f in fs]+[(a,b,b+N,a+N) for (a,b),n in bd.items() if n==1],mat0)
 o.data.materials.append(edge)
 uv=o.data.uv_layers.new(name='Original fibre repeat')
 for f in o.data.polygons:
  if f.index>=2*len(fs):f.material_index=1
  for k in f.loop_indices:
   p=o.data.vertices[o.data.loops[k].vertex_index].co;uv.data[k].uv=(p.x/.025,-p.y/.025)
 return o
def add(n,o,ref,ru,en,origin,group,ex,variant):
 save(n,[o],origin=origin);assets[n]=dict(ref=ref,ru=ru,en=en,variant=variant)
 inst.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=ex))
# Asymmetric floor pads flank a standard-spare opening in the lower EPC view.
# Absolute placement is deliberately educational, not assembly on the
# temporary-spare configuration. Smooth raised edge on the long pad.
R=roundcorners([(301,-3318),(465,-3318),(495,-3292),(480,-3230),(459,-3195),(444,-3078),(428,-2970),(442,-2875),(410,-2820),(301,-2820)],14)
L=roundcorners([(-301,-3318),(-459,-3318),(-502,-3272),(-472,-3228),(-452,-3207),(-473,-3178),(-433,-3098),(-440,-3000),(-405,-2890),(-301,-2841)],14)
for side,sg,poly,ref,ru,en in [('rh',1,R,'58676-46010','Правая','Right'),('lh',-1,L,'58676-46020','Левая','Left')]:
 def bot(x,z):return 264+2.4*smooth((abs(x)-420)/50)
 def top(x,z):
  base=275.5+1.0*smooth((abs(x)-420)/50)
  # The long straight edge shown above one pad is integral, not another SKU.
  ridge=(7.3*smooth((abs(x)-302)/5)*smooth((330-abs(x))/7)*smooth((z+3300)/22)*smooth((-2840-z)/22)) if sg>0 else 2.8*smooth((abs(x)-303)/9)*smooth((333-abs(x))/9)
  return base+ridge
 q=solid('standard_spare_floor_pad_'+side+'.integral_shaped_fibre_slab',poly,[],bot,top,foam)
 add('pad-'+side,q,ref,ru+' шумоизоляционная накладка заднего пола (штатная запаска)',en+' rear floor silencer pad (standard spare)',(sg*360,274,-3075),'pads-'+side,[sg*.19,.08,0],'standard-spare')
cover=roundcorners([(-348,-3340),(-45,-3340),(-28,-3328),(35,-3328),(49,-3340),(348,-3340),(352,-2820),(312,-2770),(-312,-2770),(-352,-2820)],18)
hole=[(15.5*math.cos(2*pi*k/64),-3075+15.5*math.sin(2*pi*k/64)) for k in range(64)]
q=solid('standard_spare_cover.integral_board_and_open_finger_hole',cover,[ccw(hole)],lambda x,z:284.5,lambda x,z:291.5-1.1*smooth((-z-3315)/20),board)
add('standard-cover',q,'64770-46020','Крышка ниши полноразмерной запаски (альтернативная)','Standard-size spare wheel deck cover',(0,288,-3075),'cover',[0,.33,0],'standard-spare')
# Actual photo confirms broad domed head and one serrated tapered shaft.
# Build a single closed turned profile, with shallow circumferential teeth.
# Origin is the underside of the clip head. Sizes are estimated, not OEM.
profile=[(0,-14),(1.0,-13.9),(1.45,-12.7),(2.15,-10.5)]
for k in range(7):
 y=-10.2+k*1.35
 profile.extend([(2.35,y),(3.42,y+.35),(3.36,y+.52),(2.63,y+.78)])
profile.extend([(2.75,-.5),(3.0,-.1),(9.8,0),(11.6,.45),(12.1,1.05),(11.6,1.8),(9.5,2.45),(6.5,2.85),(3,3.1),(0,3.15)])
def turned(n,prof,N=80):
 v=[];rings=[]
 for r,y in prof:
  if r==0:rings.append([len(v)]);v.append((0,y,0))
  else:
   rings.append(list(range(len(v),len(v)+N)));v.extend((r*math.cos(2*pi*k/N),y,r*math.sin(2*pi*k/N)) for k in range(N))
 f=[]
 for a,b in zip(rings,rings[1:]):
  for k in range(N):
   j=(k+1)%N
   if len(a)==1:f.append((a[0],b[k],b[j]))
   elif len(b)==1:f.append((a[k],b[0],a[j]))
   else:f.append((a[k],b[k],b[j],a[j]))
 return mesh(n,v,f,clipmat,True)
profile=[(r,y*.86 if y<0 else y) for r,y in profile]
q=turned('carpet_clip.integral_domed_head_serrated_shaft',profile)
# Exact visual height is supplied by the independent carpet placement probe.
add('carpet-clip',q,'90467-06016-C0','Пистон крепления переднего ковра','Front floor carpet / deck board clip',(0,0,0),'clip',[0,.045,0],'carpet-clip')
(P/'rear_floor_silencer_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,datum={'clipRawCenter':[45,-1935],'clipHeadUndersideY':189.3,'clipHeadRadius':12.1,'clipStemMaxRadius':3.42,'clipTip':-12.04,'standardCoverHoleRadius':15.5,'standardCoverCenter':[0,-3075],'padTopMax':282.8}),ensure_ascii=False,indent=2)+'\n')
print('FLOOR_SILENCER_ASSETS',len(assets))
