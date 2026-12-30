"""Check geometry openings and illustrative assembled fit, not production dimensions."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
by={a['id']:a for a in json.loads((P/'assemblies.json').read_text())['assemblies']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(p):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/parts[p]['asset']))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def ray(o,p,d):
 inv=o.matrix_world.inverted();hit,pt,_,_=o.ray_cast(inv@Vector(p),(inv.to_3x3()@Vector(d)).normalized());return hit,o.matrix_world@pt if hit else None
def clear(n,points,d):
 objs=load('engine.fuel.tank_'+n.replace('-','_'))
 for pt in points:
  for o in objs:
   assert not ray(o,pt,d)[0],(n,pt,o.name)
top=load('engine.fuel.tank_upper_shell')
for x,y in [(-.125,.015),(.015,-.083),(.235,.102)]:
 assert all(not ray(o,(x,y,.13),(0,0,-1))[0] for o in top),(x,y,'tank opening blocked')
sheet=next(o for o in top if o.name.startswith('tank.stamped_upper_shell'))
hit,pt=ray(sheet,(0,0,0),(0,0,1));assert hit and .085<pt.z<.09,('hollow top',hit,pt)
bottom=load('engine.fuel.tank_lower_shell');sheet=next(o for o in bottom if o.name.startswith('tank.stamped_lower_shell'))
hit,pt=ray(sheet,(0,0,0),(0,0,-1));assert hit and -.09<pt.z<-.085,('hollow bottom',hit,pt)
clear('pump-gasket',[(0,0,.02)]+[(.059*math.cos(t*math.pi/4),.059*math.sin(t*math.pi/4),.02) for t in range(8)],(0,0,-1))
clear('pump-carrier-plate',[(-.014,.010,.02),(.019,-.012,.02),(.006,.017,.02)]+[(.059*math.cos(t*math.pi/4),.059*math.sin(t*math.pi/4),.02) for t in range(8)],(0,0,-1))
clear('filler-gasket',[(0,0,.04)]+[(.031*math.cos(t*math.pi*2/5),.031*math.sin(t*math.pi*2/5),.04) for t in range(5)],(0,0,-1))
clear('vent-gasket',[(0,0,.04)]+[(.029*math.cos(math.pi/4+t*math.pi/2),.029*math.sin(math.pi/4+t*math.pi/2),.04) for t in range(4)],(0,0,-1))
clear('filler-flange',[(0,0,.04)],(0,0,-1))
clear('filler-breather-nipple',[(0,0,.04)],(0,0,-1))
clear('cap-gasket',[(0,0,.04)],(0,0,-1))
# True passage at end of filler neck, tube versus flange, and centre hole.
objs=load('engine.fuel.tank_inlet_pipe')
for o in objs:
 hit,pt=ray(o,(.720,-.245,.566),(-1,0,0))
 assert not hit or pt.x<.658,(o.name,'cap seat solid instead of open bore',pt)
# Selected geometry must lie inside tank or clear the wall; BVH mesh intersection
# test against the two stamped sheets (no presumption of real vehicle fit).
def build(i):
 objs=load(i['partId']);x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in objs:
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v))
 return out
allins=[i for g in by['fuel_tank']['groups'] for i in g['instances']]
surfaces=[]
for i in allins:
 if i['id'] in ('upper-shell','lower-shell'):
  surfaces.extend((n,b) for n,b,v in build(i) if n.startswith('tank.stamped'))
test_ids=['module/pump/outer-shell','module/pump/strainer','module/pump/cushion','module/pump/pump-hose','module/support','module/float-arm','module/float','module/sender-housing']
for i in allins:
 if i['id'] not in test_ids:continue
 for n,b,v in build(i):
  for s,w in surfaces:assert not b.overlap(w),(i['id'],n,s,'visual tank shell collision')
  if i['id'] not in ('module/support',):
   assert min(q.z for q in v)>-.09,(i['id'],'below bottom shell')
print('FUEL_TANK_GEOMETRY_PASS: real shell cavities, six interface bores, gasket bolt holes and selected installed component mesh clearances')
