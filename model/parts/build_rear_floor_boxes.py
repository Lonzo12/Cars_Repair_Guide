"""Original EXZ10 SEPA under-deck molded side boxes based on EPC 580379A.
Contours and pocket locations are illustrative, fitted to the virtual deck.
"""
from pathlib import Path
import json,math,bpy,bmesh
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
P=Path(__file__).resolve().parent
d=json.loads((P/'rear_floor_carpet_positions.json').read_text())['datum']
zmin=-3287;zmax=-2765
widths={sg:{z:abs(x) for x,z in d['outline'] if sg*x>0} for sg in (-1,1)}
def width(z,sg):
 w=widths[sg];z0=max(k for k in w if k<=z);z1=min(k for k in w if k>=z)
 return w[z0] if z0==z1 else w[z0]+(w[z1]-w[z0])*(z-z0)/(z1-z0)
def roundcorners(c,frac=.15,steps=8):
 out=[]
 for i,b in enumerate(c):
  a=Vector(c[(i-1)%len(c)]);b=Vector(b);cc=Vector(c[(i+1)%len(c)])
  l=b+(a-b)*min(frac,9/(a-b).length);r=b+(cc-b)*min(frac,9/(cc-b).length)
  out.extend(tuple((1-t)**2*l+2*(1-t)*t*b+t*t*r) for t in (j/steps for j in range(steps+1)))
 return out
def area(L):return sum(a*d-b*c for (a,b),(c,d) in zip(L,L[1:]+L[:1]))
def ccw(L):return L if area(L)>0 else L[::-1]
def densify(L,ds=10):
 out=[]
 for a,b in zip(L,L[1:]+L[:1]):
  k=max(1,math.ceil(math.dist(a,b)/ds));out.extend(tuple(a[j]+(b[j]-a[j])*i/k for j in (0,1)) for i in range(k))
 return out
def shrink(L,f):
 # For convex rounded loops and star-shaped arcuate troughs: keep matching
 # perimeter vertices for the continuous draft wall.
 cx=sum(x for x,z in L)/len(L);cz=sum(z for x,z in L)/len(L)
 return [(cx+(x-cx)*f,cz+(z-cz)*f) for x,z in L]
def pocketrect(x0,x1,z0,z1,f=.15):
 return ccw(roundcorners([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],f,10))
# All coordinates use the raw B156 body datum. Preserve earlier geometry.
exec((P/'build_body_floor.py').read_text().split('# Front passenger foot wells')[0].replace("'body-floor-'+name+'.glb'","'body-rear-floor-box-'+name+'.glb'"))
foam=mat('Charcoal molded luggage tray material (illustrative)',(.093,.098,.105),0,.86)
wellmat=mat('Dark charcoal molded compartment surface',(.078,.085,.091),0,.92)
rim=mat('Dark grey rounded tray rim',(.133,.14,.15),0,.80)
assets={};inst=[];datum={}
def mkbox(side,sg,ref,ru,en):
 # Inboard central gap preserves the original spare clamp and front gap
 # preserves the folded jack. Shape follows the actual registered carpet
 # contour, with additional conservative clearance for the existing trim.
 zs=[zmin,-3265,-3230,-3170,-3110,-3050,-2990,-2930,-2870,-2810,zmax]
 raw=[(50,zmin)]+[(width(z,sg)-12,z) for z in zs]+[(50,zmax)]
 O=ccw(roundcorners([(sg*x,z) for x,z in raw],.13,8))
 if sg<0:
  # Four separate wells, as suggested by the asymmetrical EPC diagram.
  # Long inboard compartment surrounds the original folded tool pouch.
  specifications=[('tool-pouch',pocketrect(-270,-58,-3271,-2861,.055),282.56,.94),
   ('rear-outboard',ccw(roundcorners([(-285,-3265),(-518,-3265),(-462,-3165),(-285,-3165)],.13,8)),289,.86),
   ('middle-outboard',ccw(roundcorners([(-285,-3152),(-450,-3152),(-365,-3020),(-285,-3020)],.15,8)),295,.86),
   ('forward-small',pocketrect(-242,-72,-2845,-2780,.15),290,.86)]
 else:
  # One broad asymmetric long well. Low ledge at the bottom preserves
  # the already registered folded chock; no fitted real tool dimensions.
  z=[-3270,-3230,-3170,-3110,-3050,-2990,-2930,-2870,-2815,-2785]
  Q=[(61,-3270)]+[(width(a,sg)-32,a) for a in z]+[(61,-2785)]
  specifications=[('long-rh',ccw(roundcorners(Q,.13,8)),282.56,.92)]
 loops=[O]+[a[1] for a in specifications]
 v=[];f=[];materials=[]
 def add_face(face,m=0):
  f.append(tuple(face));materials.append(m)
 def ring(L,y):
  b=len(v);v.extend((x,y,z) for x,z in L);return list(range(b,len(v)))
 def stitch(a,b,m=0):
  assert len(a)==len(b)
  for i,k in enumerate(a):
   j=(i+1)%len(a);add_face((k,a[j],b[j],b[i]),m)
 def planar(Ls,y,m):
  pts=[];edges=[];faces=[]
  for L in Ls:
   k=len(pts);pts.extend(L);edges.extend((k+i,k+(i+1)%len(L)) for i in range(len(L)));faces.append(list(range(k,k+len(L))))
  V,E,F,orig,_,of=delaunay_2d_cdt([Vector(p) for p in pts],edges,faces,1,.00001,True)
  sel=[tuple(q) for q,ids in zip(F,of) if len(q)==3 and 0 in ids and len(ids)==1]
  used=sorted(set(k for face in sel for k in face));mapping={k:len(v)+i for i,k in enumerate(used)};v.extend((V[k][0],y,V[k][1]) for k in used)
  for face in sel:add_face(tuple(mapping[k] for k in face),m)
  lookup={i:mapping[k] for k,ns in enumerate(orig) if k in mapping for i in ns}
  if any(k not in lookup for face in faces for k in face):
   print("MISSING",[(k,pts[k]) for face in faces for k in face if k not in lookup],flush=True)
  return [[lookup[k] for k in face] for face in faces]
 # Top plateau is pierced with true pocket boundaries. The outside is a
 # molded tapered skin down to a closed lower face, smooth bevels at lip.
 top=planar(loops,349.8,2)
 ob=planar([shrink(O,.965)],281.37,0)[0]
 edge1=ring(shrink(O,1.002),346.5);edge2=ring(shrink(O,.975),285.5)
 stitch(top[0],edge1,2);stitch(edge1,edge2,0);stitch(edge2,ob,0)
 for k,(name,L,bottom,scale) in enumerate(specifications,1):
  # Rounded and drafted inner wall, genuine recessed floor, not painted
  # black recess. Thin bottom beneath the deepest wells above old deck.
  upper=ring(shrink(L,.993),346.8);near=ring(shrink(L,scale),bottom+3.0);base=planar([shrink(L,scale*.988)],bottom,1)[0]
  stitch(top[k],upper,2);stitch(upper,near,1);stitch(near,base,1)
 # Recalculate normals without welding different loops. All components
 # are one closed manifold per molded part.
 o=mesh('rear_floor_box_'+side+'.integral_recessed_molded_tray',v,f,foam,True)
 o.data.materials.append(wellmat);o.data.materials.append(rim)
 for k,p in enumerate(o.data.polygons):
  p.material_index=materials[k]
  # Flat plateau and true bottom; smoothly shaded draft walls.
  if all(abs(v[i][1]-v[f[k][0]][1])<1e-5 for i in f[k]):p.use_smooth=False
 # The existing illustrative rear washer hose crosses transversely
 # at Y330/Z-3190. Preserve that GLB; cut a true clearance bore through
 # the molded high walls rather than mask interpenetrations.
 cut(o,cyl('_virtual_washer_route_clearance',9,1500,(0,330,-3190),foam,axis='X',N=80))
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=1e-6);bmesh.ops.triangulate(bm,faces=list(bm.faces));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free()
 origin=(sg*240,315,-3025);save('tray-'+side,[o],origin=origin);assets['tray-'+side]=dict(ru=ru,en=en,ref=ref);inst.append(dict(id='tray-'+side,asset='tray-'+side,p=positions['tray-'+side],r=[0,0,0],group=side,ex=[sg*.21,.18,0]))
 datum[side]=dict(outer=O,contours=[dict(name=n,opening=L,bottom=b,scale=s) for n,L,b,s in specifications],top=349.8,underside=281.37,origin=origin,washerClearance=[330,-3190,9])
mkbox('rh',1,'59317-46010','Правая формованная коробка заднего пола','Right molded rear floor box side panel')
mkbox('lh',-1,'59318-46010','Левая формованная коробка заднего пола (временная запаска)','Left molded rear floor box side panel (temporary spare)')
(P/'rear_floor_box_positions.json').write_text(json.dumps(dict(assets=assets,instances=inst,datum=datum),ensure_ascii=False,indent=2)+'\n')
print('REAR_FLOOR_BOXES',len(assets),len(inst),len(datum['rh']['contours']),len(datum['lh']['contours']))
