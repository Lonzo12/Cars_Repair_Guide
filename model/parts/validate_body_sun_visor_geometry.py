"""Verify actual GLB surfaces and openings, not factory fit or weatherproofing."""
import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent.parent.parent
parts={p['id']:p for p in json.loads((P/'model/parts/parts.json').read_text())['parts']}
a=next(q for q in json.loads((P/'model/parts/assemblies.json').read_text())['assemblies'] if q['id']=='body_sun_visors_and_grips')
inst={i['id']:i for g in a['groups'] for i in g['instances']}
data=json.loads((P/'model/parts/body_sun_visor_positions.json').read_text())
C=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))
def load(n):
 i=inst[n];x,y,z=i['rotation'];T=Matrix.Translation(Vector(i['position']))@Matrix.Rotation(x,4,'X')@Matrix.Rotation(y,4,'Y')@Matrix.Rotation(z,4,'Z');W=C@T@C.inverted()
 bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=str(P/parts[i['partId']]['asset']))
 q=[(o,W@o.matrix_world) for o in bpy.context.scene.objects if o.type=='MESH'];assert q,n
 assert all(len(o.data.polygons)>0 and all(math.isfinite(k) for v in o.data.vertices for k in v.co) for o,M in q),n
 return q
def hits(obs,p,d,limit=1.2):
 p=C@Vector(p)*.001;d=C.to_3x3()@Vector(d).normalized();out=[]
 for o,M in obs:
  I=M.inverted();ok,b,_,_=o.ray_cast(I@p,(I.to_3x3()@d).normalized())
  if ok and (M@b-p).length<limit:out.append((o.name,(M@b-p).length*1000))
 return out
def extent(q):
 vs=[C.inverted()@M@v.co for o,M in q for v in o.data.vertices]
 return [1000*(max(v[k] for v in vs)-min(v[k] for v in vs)) for k in range(3)]




# Inspect actual surfaces in common world frame, including through-bores.
for p in data['probes']:
 q=load(p['name']);x,y,z=p['p']
 ray=lambda dx,dz:hits(q,(x+dx,y-65,z+dz),(0,1,0),.095)
 assert not ray(0,0),(p,'blocked real mount hole')
 assert ray(5.5 if p['kind']!='grip' else 8,0),(p,'mount rim missing')
for side,s in [('rh',1),('lh',-1)]:
 q=load('visor-'+side+'-panel');ex=extent(q);assert ex[0]>400 and ex[2]>130 and ex[1]>20,(side,ex)
 x=-103.45+s*(500-135); z=-1155-79
 # Mirror cavity has actual depth relative to neighboring padded material.
 a1=hits(q,(x,1000,z),(0,1,0));a2=hits(q,(x,1000,z+49),(0,1,0))
 assert a1 and a2 and min(y for _,y in a1)>min(y for _,y in a2)+6,(side,a1,a2)
 for key in ('mirror-frame','mirror-glass','mirror-cover','pivot-shaft','retaining-pin','holder'):
  assert load('visor-'+side+'-'+key)
for n in ('front-lh','rear-rh','rear-lh'):
 q=load('grip-'+n)
 x,y,z=[v*1000 for v in inst['grip-'+n]['position']]
 ex=extent(q);assert ex[1]>40 and ex[2]>175,(n,ex)
 assert not hits(q,(x-25,y-19,z),(1,0,0),.05),(n,'handhold obstructed')
 assert hits(q,(x,y-70,z),(0,1,0),.06),(n,'arched grip missing')
print('BODY_SUN_VISOR_GEOMETRY_PASS: genuine mount bores, recessed vanity mirrors, independent lids and pins, open grip arches; illustrative geometry')
