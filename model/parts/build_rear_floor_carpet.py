"""Original EXZ10 SEPA rear carpet and two rigid deck boards, EPC 580379A.
Illustrative arrangement derived from virtual cabin, not factory dimensions.
"""
from pathlib import Path
import json,math,random,bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt
from collections import Counter
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
ids=['body-deck-side/board-rh','body-deck-side/board-lh','body-washer-rear-line/left-quarter','body-quarter/panel-rh','body-quarter/panel-lh','body-rear-belt-webbing/rear-belt-webbing-rh-ribbon','body-rear-belt-webbing/rear-belt-webbing-lh-ribbon']
trees=[]
for k in ids:
 i=instances[k];bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(ROOT/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];T=C@(Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z'))@C.inverted()
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   W=T@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
   if v and f:trees.append(BVHTree.FromPolygons(v,f))
def w(z,sg):
 vals=[]
 for y in (351,354,357,360,363,366):
  p=Vector((-.10345,-z*.001,y*.001))
  vals.extend(abs(l.x*1000+103.45) for t in trees if (l:=t.ray_cast(p,Vector((sg,0,0)),.73)[0]) is not None)
 return min(vals,default=700)
lo=-3295;hi=-2555;step=5
zvals=list(range(lo,hi+1,step))
# Smooth conservative envelope of nearby contours, clearing actual molded
# wheel arches, washer line and parked belt webbing in the virtual vehicle.
raw={s:{z:w(z,s) for z in range(lo-30,hi+31,step)} for s in (-1,1)}
def width(z,s):
 cap=min(raw[s][k]+.65*abs(z-k) for k in raw[s])-9
 # Flat rear edge has mildly rounded corners; front corners avoid the
 # back of the seats. Side width is deliberately modest at the threshold.
 r=min(1,max(0,(z-lo)/40));f=min(1,max(0,(hi-z)/40))
 return min(cap,605+30*r,555+105*f)-25*(1-r)**2-22*(1-f)**2
W={s:[(s*width(z,s),z) for z in zvals] for s in (-1,1)}
# Exact same sampled outline for both boards and the textile, insets keep
# their edges distinct. A narrow longitudinal seam between the two boards.
def interpolate_side(s,z):
 u=(z-lo)/step;j=min(len(zvals)-2,max(0,int(u)));f=u-j
 return W[s][j][0]*(1-f)+W[s][j+1][0]*f
def outline(s,inset=0):
 zz=[z for z in zvals if lo+inset<=z<=hi-inset]
 if zz[0]!=lo+inset:zz.insert(0,lo+inset)
 if zz[-1]!=hi-inset:zz.append(hi-inset)
 return [(s*(1.8+inset*.1),zz[0])]+[(interpolate_side(s,z)-s*inset,z) for z in zz]+[(s*(1.8+inset*.1),zz[-1])]
def densify(L,ds=9):
 result=[]
 for a,b in zip(L,L[1:]+L[:1]):
  n=max(1,math.ceil(math.dist(a,b)/ds));result.extend(tuple(a[k]+(b[k]-a[k])*i/n for k in (0,1)) for i in range(n))
 return result
def ccw(L):return L if sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))>0 else L[::-1]
def inside(p,L):
 x,z=p;return sum((a[1]>z)!=(b[1]>z) and x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0] for a,b in zip(L,L[1:]+L[:1]))%2==1
def distance(p,L):
 x,z=p;out=1e9
 for (a,b),(c,d) in zip(L,L[1:]+L[:1]):
  dx=c-a;dz=d-b;t=max(0,min(1,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz)));out=min(out,math.hypot(x-a-t*dx,z-b-t*dz))
 return out
def triangulate(L,holes,spacing):
 loops=[densify(ccw(L))]+[ccw(x) for x in holes];pts=[];edges=[];faces=[]
 for loop in loops:
  k=len(pts);pts.extend(loop);edges.extend((k+i,k+(i+1)%len(loop)) for i in range(len(loop)));faces.append(list(range(k,k+len(loop))))
 # Conservative stable topology for planar board and woven fabric.
 for x in range(-650,651,spacing):
  for z in range(lo,hi+1,spacing):
   p=(x+.31,z+.19)
   if inside(p,loops[0]) and not any(inside(p,l) for l in loops[1:]) and all(distance(p,l)>1.6 for l in loops):pts.append(p)
 V,E,F,_,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True);F=[tuple(f) for f,ids in zip(F,of) if len(f)==3 and 0 in ids and len(ids)==1]
 used=sorted(set(k for f in F for k in f));mp={k:i for i,k in enumerate(used)};return [tuple(V[k]) for k in used],[tuple(mp[k] for k in f) for f in F]
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-rear-floor-carpet-'+name+'.glb'"))
board=mat('Dark grey compressed fibre board',(.19,.18,.17),0,.92)
edge=mat('Exposed compressed brown grey board edge',(.10,.088,.076),0,.91)
carpet=mat('Dark graphite grey luggage pile carpet',(.18,.19,.20),0,.96)
back=mat('Dark pressed textile backing',(.11,.12,.13),0,.98)
def texture(m,n,seed,grey):
 img=bpy.data.images.new(n,64,64,alpha=True);rng=random.Random(seed);px=[]
 for j in range(64):
  for i in range(64):
   a=grey+.024*(1 if (i%4<2)==(j%4<2) else -1)+rng.uniform(-.022,.022)+.008*math.sin(2*pi*(i+2*j)/9)
   px.extend((a*.97,a,a*1.04,1))
 img.pixels.foreach_set(px);img.pack();node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=img;node.extension='REPEAT';m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
texture(carpet,'Original charcoal luggage carpet pile repeat',156,.305);texture(back,'Original textile backing repeat',157,.225)
assets={};inst=[];origin=(0,357,-2925)
def slab(n,L,holes,bot,top,m,lower,sidem,spacing):
 V,F=triangulate(L,holes,spacing);N=len(V);verts=[(x,bot(x,z),z) for x,z in V]+[(x,top(x,z),z) for x,z in V]
 bd=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]));faces=F+[tuple(N+k for k in reversed(f)) for f in F]+[(a,b,b+N,a+N) for (a,b),d in bd.items() if d==1]
 o=mesh(n,verts,faces,m,False);o.data.materials.append(lower);o.data.materials.append(sidem)
 uv=o.data.uv_layers.new(name='Original repeat')
 for i,f in enumerate(o.data.polygons):
  f.material_index=1 if i<len(F) else 0 if i<2*len(F) else 2
  for k in f.loop_indices:
   v=o.data.vertices[o.data.loops[k].vertex_index].co;uv.data[k].uv=(v.x/.018,-v.y/.018)
 return o
def finish(n,o,ru,en,ref,group,ex):
 save(n,[o],origin=origin);assets[n]=dict(ru=ru,en=en,ref=ref);inst.append(dict(id=n,asset=n,p=positions[n],r=[0,0,0],group=group,ex=ex))
holedata={}
for side,s,num,ru,en,ref in [('rh',1,1,'Правая','Right','58415-46010'),('lh',-1,2,'Левая','Left','58416-46010')]:
 # EPC shows three small holes per board. Position and size estimative.
 hh=[(s*135,-3220,5.5),(s*220,-3020,5.5),(s*115,-2625,5.5)]
 holes=[[(x+r*math.cos(2*pi*k/40),z+r*math.sin(2*pi*k/40)) for k in range(40)] for x,z,r in hh]
 o=slab('rear_floor_board_'+side+'.solid_pierced_fibreboard',outline(s,3),holes,lambda x,z:351.5,lambda x,z:357.0,board,board,edge,15)
 finish('board-'+side,o,ru+' жёсткая панель заднего пола №'+str(num),en+' rear floor board No.'+str(num),ref,'boards',[s*.13,.14,0]);holedata[side]=hh
# One continuous removable flexible mat, conceals the central separation
# and board apertures; access to the original spare well by lifting in 3D.
L=W[-1]+list(reversed(W[1]))
def bot(x,z):return 358.1
def top(x,z):return 361.7-.60*max(0,1-distance((x,z),L)/11)
o=slab('rear_floor_carpet.continuous_woven_mat_with_bound_edges',L,[],bot,top,carpet,back,edge,12)
finish('pile',o,'Задний тёмно-серый ковёр пола багажника Toyota Raum','Rear dark grey luggage floor carpet','58571-46010-B2','carpet',[0,.33,0])
(P/'rear_floor_carpet_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,datum=dict(origin=origin,outline=L,holedata=holedata,boardY=[351.5,357.0],carpetY=[358.1,361.7],supportNotes='Illustrative elevated removable deck for SEPA; exact support and undertray arrangement unverified, boxes next.')),ensure_ascii=False,indent=2)+'\n')
print('REAR_FLOOR_CARPET',len(assets),len(inst),min(abs(x) for x,z in L),max(abs(x) for x,z in L))
