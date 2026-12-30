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

import subprocess
all={i['id']:i for g in by['vehicle_systems']['groups'] for i in g['instances']}
cand=json.loads(subprocess.check_output(['node','test-vehicle-layout.mjs','--json'],cwd=P,text=True))
memo={}
def get(id):
 if id not in memo:memo[id]=mesh(all[id])
 return memo[id]
pairs=[(id,oid) for id,others in cand['lines'].items() for oid in others]+[tuple(q) for q in cand['tankExhaust']+cand['evapBay']+cand['routePairs']+cand['guardPairs']]
# Only expected sleeve/nipple contacts at model interfaces; never crossing
# a different line, sheet of the tank, exhaust or a guard.
expected={
 ('fuel_long_lines/main-rear-hose','fuel_tank/module/delivery'),
 ('fuel_long_lines/return-rear-hose','fuel_tank/module/return'),
 ('fuel_long_lines/vapour-front-hose','evap_purge_system/canister/top'),
 ('fuel_long_lines/vapour-rear-hose','fuel_tank/vent-tube'),
 ('fuel_long_lines/main-tube','fuel_long_lines/main-front-hose'),
 ('fuel_long_lines/main-tube','fuel_long_lines/main-rear-hose'),
 ('fuel_long_lines/return-tube','fuel_long_lines/return-front-hose'),
 ('fuel_long_lines/vapour-tube','fuel_long_lines/vapour-front-hose'),
 ('fuel_long_lines/vapour-tube','fuel_long_lines/vapour-rear-hose'),
}
seen=set()
for id,oid in pairs:
 for n,b,v in get(id):
  for pn,h,w in get(oid):
   hits=b.overlap(h)
   if hits:
    assert (id,oid) in expected,('Unrelated visual mesh intersection',id,n,oid,pn,len(hits))
    seen.add((id,oid))
assert seen==expected,('Missing expected flexible model interfaces',expected-seen)
# Real through bores on representative straight ends and clip supports.
for n in ['holder-three','grommet-small','grommet-wide','clip-three']:
 i=dict(partId='engine.fuel.lines_'+n.replace('-','_'),position=[0,0,0],rotation=[0,0,0])
 for name,b,v in mesh(i):
  for x in [-.019,0,.019]:
   loc,_,_,_=b.ray_cast(Vector((x,-.030,0)),Vector((0,1,0)),.06)
   assert loc is None,(n,'axial line bore obstructed',x)
print('VEHICLE_SYSTEMS_GEOMETRY_PASS: selected tank/exhaust/EVAP/line/guard meshes clear, nine expected hose contacts, four true triple line supports')
