"""Validate real mesh openings and representative visual clearances, not OEM fit."""
import bpy,json,sys,math
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P))
from exhaust_datum import DOWNPIPE,smooth
data=json.loads((P/'assemblies.json').read_text())['assemblies']
bay=next(x for x in data if x['id']=='engine_bay')
parts={p['id']:p for p in json.loads((P/'parts.json').read_text())['parts']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(pid):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P.parent.parent/parts[pid]['asset']))
 return [o for o in bpy.context.scene.objects if o.type=='MESH']
def check(n,points,d):
 objs=load('engine.exhaust.pipe_'+n.replace('-','_'))
 for pt in points:
  for o in objs:
   inv=o.matrix_world.inverted()
   assert not o.ray_cast(inv@Vector(pt),(inv.to_3x3()@Vector(d)).normalized())[0],(n,pt,o.name)
check('front-flange',[(0,0,-.04),(-.033,0,-.04),(.031,0,-.04)],(0,0,1))
check('front-gasket',[(0,0,-.04)],(0,0,1))
check('centre-gasket',[(0,-.05,0)],(0,1,0))
check('catalyst-core',[(0,-.12,0),(.0045,-.12,.002598076),(-.0045,-.12,-.002598076)],(0,1,0))
check('flex-bellows',[(0,-.12,0)],(0,1,0))
check('flex-liner',[(0,-.12,0)],(0,1,0))
for n in ['catalyst-shell','resonator-shell','resonator-endplate','resonator-core','muffler-shell','muffler-endplate','muffler-core','muffler-baffle']:
 check(n,[(0,-.3,0)],(0,1,0))
for i in [i for g in bay['groups'] for i in g['instances'] if i['id'] in ['engine_core/shortblock/cylinder-block','engine_core/shortblock/crankshaft','engine_core/shortblock/engine.oil.pan']]:
 objs=load(i['partId']);x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 bvhs=[]
 for o in objs:
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(p.vertices) for p in o.data.polygons]
  if f:bvhs.append((o.name,BVHTree.FromPolygons(v,f)))
 for q in smooth(DOWNPIPE,24):
  xyz=C@Vector(tuple(v/1000 for v in q))
  for n,b in bvhs:
   loc,normal,index,dist=b.find_nearest(xyz,.022)
   assert loc is None or dist>=.022,(i['id'],n,q,dist)
print('EXHAUST_LAYOUT_GEOMETRY_PASS: real bores, honeycomb channels, clear oil pan/block/crankshaft')
