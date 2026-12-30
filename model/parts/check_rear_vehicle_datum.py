import bpy,json,math
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
by={a['id']:a for f in ['assemblies.json','vehicle_layouts.json'] for a in json.loads((P/'model/parts'/f).read_text())['assemblies']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def mesh(i):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i.get('rotation',[0,0,0]);T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted()
 out=[]
 for o in bpy.context.scene.objects:
  if o.type=='MESH':
   W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(q.vertices) for q in o.data.polygons]
   if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v))
 return out
def box(v):return ([round(min(x[k] for x in v)*1000,1) for k in range(3)],[round(max(x[k] for x in v)*1000,1) for k in range(3)])


import sys
sys.path.insert(0,str(P/'model'/'parts'));from rear_beam_datum import REAR_ORIGIN
all={i['id']:i for g in by['vehicle_systems']['groups'] for i in g['instances']}
# Deliberate diagnostic: verify the proposed rear axle origin (wheelbase)
# against previous provisional shell placement, not a measured CAD collision.
rear=mesh(dict(partId='engine.suspension.rear_beam_axle',position=[x/1000 for x in REAR_ORIGIN],rotation=[0,0,0]))
contacts=[]
for id in ('fuel_tank/upper-shell','fuel_tank/lower-shell','exhaust_system/muffler-shell','exhaust_system/centre-pipe'):
 other=mesh(all[id])
 for n,b,v in rear:
  for pn,c,w in other:
   h=b.overlap(c)
   if h:contacts.append((id,n,pn,len(h)));print('REAR_DATUM_INTERSECTION',id,n,pn,len(h),flush=True)
if contacts:
 assert not any(i['partId'].startswith('engine.suspension.rear_beam_') for i in all.values()),'Unresolved fit must not be represented as integrated'
 print('REAR_DATUM_RECONCILIATION_REQUIRED: beam intentionally separate pending tank/body datum correction')
else:print('REAR_DATUM_NO_SELECTED_SURFACE_INTERSECTION: still not measured factory fit')
