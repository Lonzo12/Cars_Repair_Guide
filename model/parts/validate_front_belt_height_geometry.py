"""Strict front shoulder-height parts and actual visual mounting openings. Not safety/fitment validation."""
import bpy,bmesh,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
car=next(a for a in json.loads((P/'model/parts/vehicle_layouts.json').read_text())['assemblies'] if a['id']=='vehicle_systems')
instances={i['id']:i for g in car['groups'] for i in g['instances']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(id,strict=False):
 i=instances[id]
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(id,o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(id,o.name,'self intersections',len(clashes))
   bm.free()
  W=M@o.matrix_world;out.append(BVHTree.FromPolygons([W@v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
 return out
def hits(trees,x,z,y,dy,limit=280):
 r=[]
 for t in trees:
  loc,n,idx,d=t.ray_cast(C@Vector((x*.001,y*.001,z*.001)),C.to_3x3()@Vector((0,dy,0)),limit*.001)
  if loc is not None:r.append((C.inverted()@loc).y*1000)
 return r
def top(t,x,z):return max(hits(t,x,z,350,-1))
def low(t,x,z):return min(hits(t,x,z,68,1))









d=json.loads((P/'model/parts/front_belt_height_positions.json').read_text())
prefix='body-front-belt-height/front-belt-height-'
allids={k:v for k,v in instances.items() if k.startswith(prefix)}
seen=set()
for uid,i in allids.items():
 if i['partId'] not in seen:load(uid,True);seen.add(i['partId'])
assert len(seen)==8 and len(allids)==18
def ray(t,p,dr,lim):
 c=C@Vector(p)*.001;dr=C.to_3x3()@Vector(dr).normalized()
 return [dist*1000 for q in t if (res:=q.ray_cast(c,dr,lim*.001))[0] is not None for dist in [res[3]]]
for a in d['datum']:
 side=a['side'];sg=1 if side=='rh' else -1;x=lambda raw:raw*sg-103.45;y=a['y'];z=a['z'];dr=(sg,0,0)
 get=lambda n:load(prefix+side+'-'+n)
 rail=get('rail');car=get('carrier');sleeve=get('sleeve');cover=get('cover');slider=get('slider');cap=get('cap')
 bp=load('body-side/b-pillar-'+side);trim=load('body-pillar-trim/b-upper-'+side)
 for yy,xx in zip(a['railHoleY'],a['railSurfaceX']):
  orig=(x(xx-25),yy,z)
  assert not ray(rail,orig,dr,40),(side,yy,'rail mount bore')
  assert ray(rail,(orig[0],yy,z+8),dr,40),(side,yy,'rail rim')
  assert not ray(bp,orig,dr,40),(side,yy,'pillar bore')
  assert ray(bp,(orig[0],yy,z+8),dr,40),(side,yy,'pillar rim')
 # Actual open guide slots and formed return rails.
 for yy in (-48,-24,0,24,48):
  assert not ray(rail,(x(675),y+yy,z),dr,115),(side,yy,'carrier rail window')
  assert ray(rail,(x(675),y+yy,z+7),dr,115),(side,yy,'rail window wall')
 for q in (car,sleeve,slider):
  assert not ray(q,(x(620),y,z),dr,180),(side,'axial bore')
  assert ray(q,(x(620),y,z+6.65 if q is sleeve else z+9.5 if q is car else z+8.4),dr,180),(side,'axial wall')
 for yy in (-50,0,50):
  assert not ray(cover,(x(640),y+yy,z),dr,120),(side,'bezel slot')
  assert ray(cover,(x(640),y+yy,z+13),dr,120),(side,'bezel edge')
  assert not ray(trim,(x(625),y+yy,z),dr,140),(side,'trim slot')
  assert ray(trim,(x(625),y+yy,z+14),dr,140),(side,'trim edge')
 tx=a['trimX']
 # Open back of cap and solid front crown.
 assert not ray(cap,(x(tx+1),y,z),(-sg,0,0),20),(side,'cap cavity blocked')
 assert ray(cap,(x(tx-36),y,z),dr,15),(side,'cap face absent')
print('FRONT_BELT_HEIGHT_GEOMETRY_PASS: 8 originals, shared LH/RH, actual rail apertures, pillar and trim holes, open boss and cap')
