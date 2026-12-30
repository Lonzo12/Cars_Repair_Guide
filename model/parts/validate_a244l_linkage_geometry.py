"""Check actual visual bores and open tube mouths, not an engineering validation."""
from pathlib import Path
import bpy,sys
from mathutils import Vector
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from linkage_datum import COOLER_ROUTES,throttle_path
AS=P.parent.parent/'public'/'parts'/'raum-5efe'
def load(n):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(AS/('a244l-'+n+'.glb')))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def hits(objs,p,d=(0,0,1),limit=1e6):
 o=Vector(p)*.001;u=Vector(d).normalized();q=[]
 for ob in objs:
  inv=ob.matrix_world.inverted();hit,loc,_,_=ob.ray_cast(inv@o,(inv.to_3x3()@u).normalized())
  if hit:
   world=ob.matrix_world@loc
   if (world-o).length*1000<limit:q.append(tuple(world*1000))
 return q
for n,holes,solid in [('link-manual-lever',[(0,0),(18,9)],(8,9)),('link-external-lever',[(0,0),(42,28)],(15,15)),('link-pawl',[(0,0)],(18,7)),('link-pawl-stopper',[(0,0),(-13,-6),(13,14)],(9,-7)),('cooler-tube-clamp',[(0,-7),(0,5),(0,39.05)],(12,5))]:
 o=load(n)
 for x,y in holes:assert not hits(o,(x,y,-20)),(n,x,y)
 assert hits(o,(*solid,-20)),n
for n,wall in [('link-shaft-seal',9),('link-cam-guide',10.8),('link-spring-guide',8),('link-parking-lock-sleeve',8.5),('cooler-union-in',6),('cooler-union-out',6),('cooler-union-oring',7.7),('cooler-tube-cushion',6.4)]:
 o=load(n);assert not hits(o,(0,0,-40)),n
 assert hits(o,(wall,0,-40)) or hits(o,(0,wall,-40)),n
def open_end(name,pts,inn,out):
 o=load(name)
 for a,b in [(pts[0],pts[1]),(pts[-1],pts[-2])]:
  d=(Vector(b)-Vector(a)).normalized();p=Vector(a)-d*2
  u=d.cross(Vector((1,0,0))).normalized()
  assert not hits(o,p,d,3.5),(name,a,'blocked lumen')
  assert hits(o,p+u*((inn+out)/2),d,3.5),(name,a,'missing wall')
for key,r in COOLER_ROUTES.items():
 open_end('cooler-'+key+'-tube',r['tube'],3.5,5)
 open_end('cooler-'+key+'-hose',r['hose'],5.15,8.4)
open_end('link-throttle-sheath',throttle_path,1.7,3.7)
print('A244L_LINKAGE_GEOMETRY_PASS: open pawl and lever pivots, sleeve and union bores, hose/tube/sheath end lumens, support holes')
