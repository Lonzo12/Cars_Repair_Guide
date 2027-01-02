"""Strict mesh and dashboard collision checks in the common educational datum."""
import bpy,bmesh,json,math,subprocess
from pathlib import Path
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
by={a['id']:a for f in ['assemblies.json','vehicle_layouts.json'] for a in json.loads((P/'model/parts'/f).read_text())['assemblies']}
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(i,strict=False):
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 x,y,z=i.get('rotation',[0,0,0]);T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');M=C@T@C.inverted();out=[]
 for o in bpy.context.scene.objects:
  if o.type!='MESH':continue
  if strict:
   bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=1e-6)
   bad=[e for e in bm.edges if not e.is_manifold];deg=[f for f in bm.faces if f.calc_area()<1e-14]
   assert not bad and not deg,(i['id'],o.name,len(bad),len(deg))
   bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.verts.index_update();bm.verts.ensure_lookup_table()
   vv=[v.co.copy() for v in bm.verts];ff=[tuple(v.index for v in f.verts) for f in bm.faces]
   local=BVHTree.FromPolygons(vv,ff,all_triangles=True);clashes=[(i,j) for i,j in local.overlap(local) if i<j and not set(ff[i])&set(ff[j])]
   assert not clashes,(o.name,'self intersections',len(clashes));bm.free()
  W=M@o.matrix_world;v=[W@q.co for q in o.data.vertices];f=[tuple(q.vertices) for q in o.data.polygons]
  if v and f:out.append((o.name,BVHTree.FromPolygons(v,f),v,f))
 return out
def meshes(a):return {i['id']:i for g in by[a]['groups'] for i in g['instances']}
def report(a,b,first,second):
 n=0
 for an,at,av,af in first:
  for bn,bt,bv,bf in second:
   if hits:=at.overlap(bt):
    xy=[av[k] for i,j in hits for k in af[i]]
    print('OVERLAP',a,b,an,bn,len(hits),[(round(min(v[d] for v in xy)*1000,2),round(max(v[d] for v in xy)*1000,2)) for d in range(3)],flush=True);n+=1
 return n

all=meshes('vehicle_systems')
candidates=json.loads(subprocess.check_output(['node','test-instrument-panel-layout.mjs'],cwd=P,text=True))
assert len(candidates)==3
cache={cid:load(all[cid],True) for cid in candidates}
n=0;done=set()
for cid,others in candidates.items():
 for oid in others:
  key=tuple(sorted((cid,oid)))
  if key in done:continue
  done.add(key)
  if oid not in cache:cache[oid]=load(all[oid])
  n+=report(cid,oid,cache[cid],cache[oid])
assert n==0,('unexpected intersections',n)
src=(P/'model/parts/build_instrument_panel.py').read_text()
exec(src[src.index('def smooth('):src.index('def ccw(')])
exec(src[src.index('profile='):src.index('def solid(')])
def has_material(cid,x,s):
 pos=surface(x,s)+Vector((-103.45,0,0));nr=normal(x,s);start=C@((pos+15*nr)*.001);direction=C.to_3x3()@(-nr)
 return any(t.ray_cast(start,direction,.035)[0] is not None for _,t,_,_ in cache[cid])
for x,s in [(491,220),(0,235),(0,147),(0,84),(-383,100),(-383,356),(-605,207),(649,188),(-355,535),(355,535),(-573,400),(573,400)]:
 assert not has_material('body-instrument-panel/main',x,s),('blocked aperture',x,s)
for x,s in [(0,420),(-210,220),(220,420),(0,590)]:
 assert has_material('body-instrument-panel/main',x,s),('missing panel',x,s)
assert not has_material('body-instrument-panel/meter-bezel',491,220)
assert not has_material('body-instrument-panel/radio-bezel',0,235)
print('OPENINGS_PASS 12 shell apertures and 2 bezel apertures, material between openings')
print('INSTRUMENT_PANEL_GEOMETRY_PASS 3 manifold meshes, no self or canonical triangle intersections',len(done))
