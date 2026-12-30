"""Check actual cable meshes, apertures, core/sheath separation and unrelated cable crossings.
Does not validate tensile forces, routing, operation, heat clearance or real vehicle fit.
"""
import bpy,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sys.path.insert(0,str(P))
from cable_routes import ROUTES,JACKET_RANGE
ASSET=ROOT/'public/parts/raum-5efe'
def load(name,prefix='control-'):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(ASSET/(prefix+name+'.glb')))
 items=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  v=[o.matrix_world@x.co for x in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  items.append((o.name,BVHTree.FromPolygons(v,f)))
 return items
m={n:{k:load(n+'-'+k) for k in ('sheath','core')} for n in ROUTES}
for n,parts in m.items():
 for a,b in parts['sheath']:
  for c,d in parts['core']:
   hits=b.overlap(d)
   assert not hits,('Cable core/jacket collision',n,a,c,len(hits))
 # A real hollow jacket: a radial ray from a centre control point encounters the inner surface first.
 points=ROUTES[n];start,end=JACKET_RANGE[n];end=end%len(points);idx=(start+end)//2;p=points[idx];p=Vector((p[0],-p[2],p[1]))*.001
 q=points[idx-1];r=points[idx+1];t=Vector((r[0]-q[0],q[2]-r[2],r[1]-q[1])).normalized()
 v=t.cross(Vector((0,0,1)) if abs(t.z)<.9 else Vector((0,1,0))).normalized()
 jacket=next(b for a,b in parts['sheath'] if '.outer_sheath' in a)
 for direction in (v,-v,t.cross(v).normalized(),-t.cross(v).normalized()):
  pos,_,_,distance=jacket.ray_cast(p,direction,.02)
  assert pos is not None and .00155<distance<.00195,('Inner lumen missing',n,distance)
names=list(m)
for i,n in enumerate(names):
 for k in names[i+1:]:
  for a,b in [q for z in m[n].values() for q in z]:
   for c,d in [q for z in m[k].values() for q in z]:
    hits=b.overlap(d);assert not hits,('Unrelated cable crossing',n,k,a,c,len(hits))
def open_ray(name,component,point,direction,length,prefix='control-'):
 mesh=next(v for k,v in load(name,prefix) if component in k)
 hit=mesh.ray_cast(Vector(point)*.001,Vector(direction),length*.001)
 assert hit[0] is None,('Expected open aperture',name,component,point,hit)
# Linkage, support, two revised brake backing apertures and the estimated second cam anchor:
for x in (-25,25):
 open_ray('parking-support','support.base',(x,0,10),(0,0,-1),20)
for x in (-20,20):
 open_ray('parking-support','integral_upright',(x,30,12),(0,-1,0),35)
for y in (-27,0,27):
 open_ray('parking-intermediate-lever','pressed_link',(0,y,10),(0,0,-1),20)
for side,sg in [('lh',-1),('rh',1)]:
 open_ray('backing-'+side,'integral_pressed_backing_shield',(-15,-sg*44,-65),(1,0,0),30,'rear-brake-')
open_ray('throttle-cam','illustrative_second_cable_ear',(-27,0,12),(0,0,-1),20,'manifold-')
print('CONTROL_CABLE_GEOMETRY_PASS: four actual hollow sheaths and separate cores, no unrelated cable mesh crossings')
